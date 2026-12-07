"""Explicit single-owner F14 service. python -m anima.service --data-dir DIR.

Local operator JSONL, not a remote authentication boundary. No Sleep, tools,
model or autonomous goals. The ordinary release_v01 server is unchanged.
"""
import argparse
from contextlib import contextmanager
import json
import os
import resource
import select
import shutil
import signal
import sys
import time
from pathlib import Path

from anima.release_v01 import (
    ProtocolError, _exact_keys, _single_writer, _release_configuration,
    _make_core, _make_session,
)

PROTOCOL = "anima.service/1"
FRAME_LIMIT = 64 * 1024


class ServiceFailure(RuntimeError):
    def __init__(self, code):
        super().__init__(code)
        self.code = code


class CpuWindow:
    """Conservative process-CPU charging, including foreground and control I/O."""
    def __init__(self, clock=time.monotonic, cpu=time.process_time):
        self.clock, self.cpu = clock, cpu
        self.started, self.last = clock(), cpu()
        self.used = 0.0
        self.total = 0.0
        self.peak_window = 0.0
        self.max_overshoot = 0.0

    def allowed(self):
        now, sample = self.clock(), self.cpu()
        delta = max(0.0, sample - self.last)
        if now - self.started >= 1.0:
            self.started += int(now - self.started)
            # Charge a spanning operation to the ending window; never erase it.
            self.used = delta
        else:
            self.used += delta
        self.last = sample
        self.total += delta
        self.peak_window = max(self.peak_window, self.used)
        self.max_overshoot = max(self.max_overshoot, self.used - .1)
        return self.used < 0.1

    def next_window(self):
        return self.started + 1.0


class BackgroundCpuWindow(CpuWindow):
    """Explicit full-unit charges; legacy CpuWindow SELF sampling stays intact."""
    def _advance(self, now):
        if now - self.started >= 1.0:
            self.started += int(now - self.started)
            self.used = 0.0

    def allowed(self):
        self._advance(self.clock())
        self.last = self.cpu()  # An observable process sample, never a charge.
        return self.used < .1

    def charge(self, seconds, finished_at):
        self._advance(finished_at)
        self.used += seconds  # A spanning unit is charged in full to ending window.
        self.total += seconds
        self.peak_window = max(self.peak_window, self.used)
        self.max_overshoot = max(self.max_overshoot, self.used - .1)


class ResourceCheck:
    """Admission checks only; not a hard CPU/RAM/disk limiter."""
    def __init__(self, root, clock=time.monotonic):
        self.root, self.clock, self.checked = Path(root), clock, float('-inf')

    def __call__(self):
        now = self.clock()
        if now - self.checked < 1.0:
            return
        available = int(next(line.split()[1] for line in
                             Path('/proc/meminfo').read_text().splitlines()
                             if line.startswith('MemAvailable:'))) * 1024
        disk = shutil.disk_usage(self.root)
        rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * 1024
        if available < 2 * 1024**3:
            raise ServiceFailure('MEMORY_AVAILABLE_BUDGET')
        if disk.free < max(2 * 1024**3, .2 * disk.total):
            raise ServiceFailure('DISK_BUDGET')
        if rss > 256 * 1024**2:
            raise ServiceFailure('SELF_RSS_BUDGET')
        self.checked = now


class FDControl:
    """One bounded, unfinished frame; readiness never turns into readline()."""
    def __init__(self, stream, *, clock=time.monotonic):
        self.fd = stream.fileno()
        self.blocking = os.get_blocking(self.fd)
        os.set_blocking(self.fd, False)
        self.clock = clock
        self.buffer = bytearray()
        self.started = None
        self.stop_reason = None
        self.requested_at = None
        self.eof = False
        self.peak_buffer = 0
        self.waits = 0
        # Only the latest frame; timestamps use the same injected monotonic clock.
        self._frame = self._empty_frame()

    @staticmethod
    def _empty_frame():
        return dict(first_byte_at=None, deadline_at=None, completed_at=None,
                    accepted_at=None, expired_at=None, rejected_at=None,
                    outcome=None, reason=None)

    def frame_status(self):
        """Independent O(1) metadata; expiry and failure registration differ."""
        return dict(self._frame)

    def _begin_frame(self, read_at):
        if self.started is None:
            self.started = read_at  # Sampled immediately after the first os.read byte.
            self._frame = self._empty_frame()
            self._frame.update(first_byte_at=self.started,
                               deadline_at=self.started + 5.0)

    def _reject(self, reason, *, at=None):
        at = self.clock() if at is None else at
        self._frame.update(rejected_at=at, outcome='REJECTED', reason=reason)
        if reason == 'FRAME_TIMEOUT':
            self._frame['expired_at'] = self._frame['deadline_at']
        raise ServiceFailure(reason)

    def request_stop(self, reason):
        if self.stop_reason is None:
            self.stop_reason, self.requested_at = reason, self.clock()

    def expired(self, now=None):
        if self.started is not None:
            now = self.clock() if now is None else now
            if now >= self._frame['deadline_at']:
                self._reject('FRAME_TIMEOUT', at=now)

    def read(self, timeout):
        self.expired()
        if self.stop_reason is not None:
            return None
        timeout = max(0.0, min(.25, timeout))
        if self.started is not None:
            timeout = min(timeout, max(0.0, self.started + 5.0 - self.clock()))
        self.waits += 1
        readable, _, _ = select.select([self.fd], [], [], timeout)
        self.expired()
        if not readable or self.stop_reason is not None:
            return None
        # A finite read quantum preserves stop/service fairness even for a long
        # stream without newline. One-byte reads avoid prefetching extra frames.
        for _ in range(4096):
            if self.stop_reason is not None:
                return None
            try:
                data = os.read(self.fd, 1)
            except BlockingIOError:
                break
            read_at = self.clock()
            if not data:
                self.eof = True
                if self.buffer:
                    self._reject('TRUNCATED_FRAME')
                self.request_stop('EOF')
                return None
            self._begin_frame(read_at)
            if data == b'\n':
                self._frame['completed_at'] = read_at
            # A byte/newline can cross the deadline inside this read quantum.
            # Check before clearing started or decoding/accepting the frame.
            self.expired(read_at)
            if data == b'\n':
                raw = bytes(self.buffer)
                self.buffer.clear()
                self.started = None
                if not raw.strip():
                    self._frame['outcome'] = 'IGNORED'
                    return None
                try:
                    value = json.loads(raw.decode('utf-8'))
                except (UnicodeError, ValueError, RecursionError):
                    self._reject('INVALID_FRAME')
                # None is the wait/no-frame sentinel. A JSON null (or another
                # non-command value) must never disappear as an idle wakeup.
                if type(value) is not dict or type(value.get('op')) is not str:
                    self._reject('INVALID_CONTROL')
                self._frame.update(accepted_at=self.clock(), outcome='ACCEPTED')
                return value
            if len(self.buffer) == FRAME_LIMIT:
                self._reject('FRAME_TOO_LARGE')
            self.buffer.extend(data)
            self.peak_buffer = max(self.peak_buffer, len(self.buffer))
        self.expired()
        return None

    def close(self):
        os.set_blocking(self.fd, self.blocking)


class FDOutput:
    """Finite local output wait; a blocked consumer cannot trap shutdown forever."""
    def __init__(self, stream, control, clock=time.monotonic):
        self.fd, self.control, self.clock = stream.fileno(), control, clock
        self.blocking = os.get_blocking(self.fd)
        os.set_blocking(self.fd, False)

    def __call__(self, value):
        data = (json.dumps(value, ensure_ascii=False, allow_nan=False,
                           sort_keys=True) + '\n').encode('utf-8')
        started = self.clock()
        offset = 0
        while offset < len(data):
            if self.clock() - started >= 5.0:
                raise ServiceFailure('OUTPUT_TIMEOUT')
            _, writable, _ = select.select([], [self.fd], [], .25)
            if writable:
                try:
                    offset += os.write(self.fd, data[offset:])
                except BlockingIOError:
                    pass
            if self.control.stop_reason is not None and offset < len(data):
                raise ServiceFailure('OUTPUT_INTERRUPTED')

    def close(self):
        os.set_blocking(self.fd, self.blocking)


class ServiceLoop:
    """Stage-specific cooperative policy; owns no storage and creates no work."""
    def __init__(self, session, control, emit, *, clock=time.monotonic,
                 cpu=time.process_time, resource_check=lambda: None,
                 observer=None, observations=None, process_observations=None):
        self.session, self.runtime = session, session.core.runtime
        self.control, self.emit, self.clock = control, emit, clock
        self.resource_check, self.observer = resource_check, observer
        self.observations = observations
        self.process_observations = process_observations
        self.phase_costs = {}
        self.cpu = BackgroundCpuWindow(clock, cpu)
        self.epoch_cpu_started = cpu()
        self.command_cpu_total = 0.0
        self.phase = 'STARTING'
        self.counters = dict(turns=0, units=0, processed=0, commands=0,
                             command_failures=0, wall_overruns=0)
        self.max_turn_seconds = 0.0
        self.next_service = clock()

    def mark(self, name, **fields):
        if self.observer is not None:
            self.observer(name, self.clock(), fields)

    def status(self):
        sample = self.cpu.cpu()
        epoch = max(0.0, sample - self.epoch_cpu_started)
        accounting = dict(scope='background_units', background_seconds=self.cpu.total,
                          commands_seconds=self.command_cpu_total,
                          epoch_self_seconds=epoch, process_self_seconds=sample,
                          other_epoch_seconds=max(0.0, epoch-self.cpu.total-self.command_cpu_total))
        result = dict(schema=PROTOCOL, phase=self.phase,
                    runtime=self.runtime.service_status(), counters=dict(self.counters),
                    max_turn_seconds=self.max_turn_seconds,
                    input_peak_bytes=self.control.peak_buffer,
                    cpu_accounting=accounting,
                    cpu_window_seconds=self.cpu.used,
                    cpu_max_overshoot_seconds=self.cpu.max_overshoot)

        if self.observations is not None:
            result["linux_observation"] = dict(counts=dict(self.observations.counts),
                uncertain=self.observations.uncertain,
                phases={name: dict(values) for name, values in self.phase_costs.items()})
        if self.process_observations is not None:
            result["process_observation"] = self.process_observations.status()
        return result

    def allowed(self):
        self.resource_check()
        return self.cpu.allowed()

    @contextmanager
    def background_unit(self, phase="delivery", sensor=None):
        started, cpu_start = self.clock(), self.cpu.cpu()
        try:
            yield
        finally:
            cost = max(0.0, self.cpu.cpu() - cpu_start)
            finished = self.clock()
            self.cpu.charge(cost, finished)
            if self.observations is not None:
                values = self.phase_costs.setdefault(phase, dict(calls=0, cpu_s=0., wall_s=0.))
                values["calls"] += 1
                values["cpu_s"] += cost
                values["wall_s"] += finished-started
            detail = dict(phase=phase, sensor=sensor) if self.observations is not None else {}
            self.mark('observation_phase' if sensor else 'background_unit', **detail, started=started, finished=finished,
                      cpu_seconds=cost, used_seconds=self.cpu.used,
                      window_started=self.cpu.started)

    def run(self):
        self.phase = 'RUNNING'
        self.mark('ready')
        self.emit(dict(op='ready', ok=True, result=self.status()))
        if self.observations is not None:
            self.observations.start()
        if self.process_observations is not None:
            self.process_observations.start()
        while self.control.stop_reason is None:
            self.resource_check()
            self.cpu.allowed()
            # Read at most one control frame BEFORE admitting due background
            # work. A ready stop must not sit behind another service turn.
            self.phase = 'WAITING'
            deadline = self.next_service
            if self.observations is not None:
                deadline = min(deadline, self.observations.due)
            if self.process_observations is not None:
                deadline = min(deadline, self.process_observations.due)
            request = self.control.read(min(.25, max(0.0, deadline-self.clock())))
            self.phase = 'RUNNING'
            if self.control.stop_reason is not None:
                break
            if request is not None:
                command_cpu_started = self.cpu.cpu()
                self.mark('command_start')
                try:
                    if type(request) is not dict or type(request.get('op')) is not str:
                        raise ProtocolError('expected an operator command')
                    if request['op'] == 'stop':
                        _exact_keys(request, {'op'})
                        self.control.request_stop('CONTROL')
                        break
                    if request['op'] == 'status':
                        _exact_keys(request, {'op'})
                        result = dict(op='status', ok=True, result=self.status())
                    else:
                        result = self.session.handle(request)
                    self.counters['commands'] += 1
                    self.emit(result)
                except ProtocolError:
                    self.counters['command_failures'] += 1
                    self.emit(dict(op='error', ok=False, reason='PROTOCOL_ERROR'))
                except Exception:
                    self.counters['command_failures'] += 1
                    raise
                finally:
                    self.command_cpu_total += max(0.0, self.cpu.cpu()-command_cpu_started)
                    self.cpu.allowed()
                    self.mark('command_end')
            now = self.clock()
            if now >= self.next_service and self.control.stop_reason is None:
                if self.cpu.allowed():
                    self.mark('turn_start')
                    outcome = self.runtime.service_turn(
                        should_stop=lambda: self.control.stop_reason is not None,
                        cpu_allowed=self.allowed, monotonic=self.clock,
                        unit_context=self.background_unit,
                    )
                    self.mark('turn_end', status=outcome['status'],
                              units=outcome['units'], processed=outcome['processed'])
                    self.counters['turns'] += 1
                    self.counters['units'] += outcome['units']
                    self.counters['processed'] += outcome['processed']
                    self.counters['wall_overruns'] += outcome['wall_overshoot_seconds'] > 0
                    self.max_turn_seconds = max(self.max_turn_seconds,
                                                outcome['duration_seconds'])
                    delay = 1.0 if outcome['status'] in ('IDLE', 'NOT_CONFIGURED') else .1
                    self.next_service = self.clock() + delay
                else:
                    self.next_service = max(now + .001, self.cpu.next_window())
            if self.observations is not None and self.control.stop_reason is None:
                observation_deadline = self.clock() + .1
                self.observations.poll(
                    lambda: self.control.stop_reason is None and self.clock() < observation_deadline
                    and self.allowed(), self.background_unit)
                if self.process_observations is not None:
                    self.process_observations.poll(
                        lambda: self.control.stop_reason is None and self.clock() < observation_deadline
                        and self.allowed(), self.background_unit, self.runtime)
        self.phase = 'STOPPING'
        self.mark('stop_safe', reason=self.control.stop_reason,
                  requested_at=self.control.requested_at)


def serve(root, *, instream=None, outstream=None, core_factory=None, observer=None, linux_observation=False,
          process_observation=False, process_pin=None):
    """Opt-in service composition; factory/observer are trusted diagnostic hooks."""
    root = Path(root)
    instream = sys.stdin if instream is None else instream
    outstream = sys.stdout if outstream is None else outstream
    control = FDControl(instream)
    output = FDOutput(outstream, control)
    old_handlers = {}
    loop = None
    process_reader = None
    code = 1
    locked = False
    result = None
    def mark(name, **fields):
        if observer is not None:
            observer(name, time.monotonic(), fields)
    try:
        for sig in (signal.SIGINT, signal.SIGTERM):
            old_handlers[sig] = signal.getsignal(sig)
            signal.signal(sig, lambda number, frame: control.request_stop(signal.Signals(number).name))
        mark('startup_start')
        with _single_writer(root) as data_dir:
            locked = True
            mark('lock_acquired')
            guard = ResourceCheck(data_dir)
            guard()
            _release_configuration(data_dir, False)
            process_observations = None
            if process_pin is not None and not process_observation:
                raise ServiceFailure("PROCESS_PROFILE_REQUIRED")
            if process_observation:
                from anima.process_observation import ProcReader, ProcessObservation
                from anima.core.identity import Identity
                if core_factory is not None:
                    raise ServiceFailure("INCOMPATIBLE_CORE_FACTORY")
                process_reader = ProcReader(Identity(data_dir/"identity.json").get()["instance_id"])
                process_observations = ProcessObservation(process_reader, process_pin)
                core_factory = process_observations.core
                linux_observation = True
            if linux_observation:
                from anima.linux_observation import LinuxObservation, observation_core
                if not process_observation:
                    if core_factory is not None:
                        raise ServiceFailure("INCOMPATIBLE_CORE_FACTORY")
                    core_factory = observation_core
            core = core_factory(data_dir) if core_factory is not None else _make_core(data_dir, False)[0]
            runtime = core.runtime
            if any(x is not None for x in (runtime.sleep_runtime, runtime.core_execution,
                                           runtime.core_autonomy)):
                raise ServiceFailure('INCOMPATIBLE_CAPABILITIES')
            session = _make_session(core)
            runtime.wake()
            mark('startup_end')
            observations = LinuxObservation(core.core_events.ingress) if linux_observation else None
            loop = ServiceLoop(session, control, output, resource_check=guard, observer=observer,
                               observations=observations, process_observations=process_observations)
            loop.run()
            # Only the normal path attempts sleep, exactly once. No finally retry.
            mark('shutdown_start')
            try:
                runtime.sleep()
            except Exception as error:
                raise ServiceFailure('STOP_FAILED') from error
            mark('state_saved')
            result = dict(op='stopped', ok=True, phase='STOPPED', reason=control.stop_reason,
                          result=loop.status())
        locked = False
        mark('lock_released')
        loop.phase = 'STOPPED'
        result['result'] = loop.status()
        output(result)
        code = 0
    except Exception as error:
        if locked:
            locked = False
            mark('lock_released')
        reason = error.code if isinstance(error, ServiceFailure) else type(error).__name__
        phase = ('STOP_FAILED' if reason == 'STOP_FAILED' else
                 'BUDGET_EXHAUSTED' if reason.endswith('_BUDGET') else 'FAILED')
        if loop is not None:
            loop.phase = phase
        mark('failure', reason=reason, phase=phase)
        try:
            extra = {}
            if loop is not None and loop.process_observations is not None:
                extra['uncertain_process_occurrence'] = loop.process_observations.uncertain
            if loop is not None and loop.observations is not None:
                extra['uncertain_occurrence'] = loop.observations.uncertain
            output(dict(op='failed', ok=False, phase=phase, reason=reason, **extra,
                        result=loop.status() if loop else None))
        except Exception:
            pass  # Broken output never triggers another storage operation.
    finally:
        if process_reader is not None:
            process_reader.close()
        for sig, previous in old_handlers.items():
            signal.signal(sig, previous)
        output.close()
        control.close()
        mark('exit', code=code)
    return code


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--data-dir', type=Path, required=True)
    parser.add_argument("--linux-observation", action="store_true")
    parser.add_argument("--process-observation", action="store_true")
    parser.add_argument("--process-pin", type=Path)
    args = parser.parse_args(argv)
    return serve(args.data_dir, linux_observation=args.linux_observation,
                 process_observation=args.process_observation, process_pin=args.process_pin)


if __name__ == '__main__':
    raise SystemExit(main())
