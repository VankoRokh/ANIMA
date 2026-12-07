"""Bounded opt-in procfs and Runtime observations for the service owner."""
import argparse
from collections import Counter, deque
from dataclasses import dataclass
import errno
import hashlib
import json
import os
from pathlib import Path
import stat
import time
from uuid import UUID, uuid4

from anima.core.assembly import build_core
from anima.core.belief import PropertyRule
from anima.core.identity import Identity
from anima.core.ingress import SourceRegistration
from anima.linux_observation import DOMAIN, observation_registrations

PROCESS_SOURCE = "linux.proc.process.v1"
RUNTIME_SOURCE = "anima.runtime.telemetry.v1"
STATES = tuple("RSDZTtIXxKWP")
MAX_INT = 2**63 - 1


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True,
                      allow_nan=False)


class SourceError(ValueError):
    """Only fixed reason codes cross the diagnostic boundary."""


@dataclass(frozen=True)
class ProcessStat:
    pid: int
    state: str
    ticks: int
    starttime: int
    rss: int


def parse_stat(raw):
    if len(raw) > 4096 or not raw.endswith(b"\n"):
        raise SourceError("INVALID_UNIT")
    opening, closing = raw.find(b" ("), raw.rfind(b") ")
    if opening < 1 or closing <= opening:
        raise SourceError("INVALID_UNIT")
    pid = raw[:opening]
    fields = raw[closing+2:].split()
    if (len(fields) < 22 or not pid.isdigit()
            or any(not fields[i].isdigit() for i in (11, 12, 19, 21))):
        raise SourceError("INVALID_COUNTER")
    values = [int(pid), int(fields[11])+int(fields[12]), int(fields[19]), int(fields[21])]
    if any(v > MAX_INT for v in values) or values[0] == 0:
        raise SourceError("INVALID_COUNTER")
    try:
        state = fields[0].decode("ascii")
    except UnicodeError:
        raise SourceError("INVALID_UNIT") from None
    return ProcessStat(values[0], state, values[1], values[2], values[3])


def subject_for(key):
    return "proc." + hashlib.sha256(canonical(key).encode()).hexdigest()


class ProcReader:
    def __init__(self, instance):
        self.instance = instance
        self.fd = os.open("/proc", os.O_RDONLY | os.O_DIRECTORY | os.O_CLOEXEC)
        self.handles = []
        try:
            with open("/proc/sys/kernel/random/boot_id", "rb") as stream:
                boot = stream.read(38).strip().decode("ascii")
            if str(UUID(boot)) != boot:
                raise SourceError("IDENTITY_UNCERTAIN")
            self.boot = boot
            self.namespace = os.stat("/proc/self/ns/pid")
            self.root = os.fstat(self.fd)
            self.hz = os.sysconf("SC_CLK_TCK")
            self.page = os.sysconf("SC_PAGESIZE")
            if min(self.hz, self.page) <= 0:
                raise SourceError("INVALID_UNIT")
        except Exception:
            self.close()
            raise SourceError("IDENTITY_UNCERTAIN") from None

    def close(self):
        for handle in self.handles:
            os.close(handle)
        self.handles.clear()
        if self.fd is not None:
            os.close(self.fd)
            self.fd = None

    def key(self, record):
        return dict(instance_id=self.instance, boot_id=self.boot,
                    pid_ns_dev=self.namespace.st_dev, pid_ns_ino=self.namespace.st_ino,
                    pid=record.pid, starttime=record.starttime)

    def _record(self, fd):
        child = os.open("stat", os.O_RDONLY | os.O_NOFOLLOW | os.O_CLOEXEC, dir_fd=fd)
        try:
            raw = os.read(child, 4096)
            if len(raw) == 4096:
                raise SourceError("INVALID_UNIT")
            return parse_stat(raw)
        finally:
            os.close(child)

    def attach(self, pid=None, expected=None):
        own = pid is None
        if own:
            pid = os.getpid()
        if type(pid) is not int or not 0 < pid <= MAX_INT:
            raise SourceError("IDENTITY_UNCERTAIN")
        fd = None
        try:
            fd = os.open("self" if own else str(pid),
                         os.O_RDONLY | os.O_DIRECTORY | os.O_CLOEXEC |
                         (0 if own else os.O_NOFOLLOW), dir_fd=self.fd)
            record = self._record(fd)
            key = self.key(record)
            if record.pid != pid or (expected is not None and key != expected):
                raise SourceError("IDENTITY_UNCERTAIN")
        except (OSError, ValueError):
            if fd is not None:
                os.close(fd)
            if expected is None:
                raise SourceError("IDENTITY_UNCERTAIN") from None
            return dict(key=expected, fd=None, previous=None)
        self.handles.append(fd)
        return dict(key=key, fd=fd, previous=None)

    def read(self, target):
        if target["fd"] is None:
            raise SourceError("IDENTITY_UNCERTAIN")
        try:
            ns = os.stat("/proc/self/ns/pid")
            root = os.stat("/proc")
        except OSError:
            raise SourceError("IDENTITY_UNCERTAIN") from None
        if ((ns.st_dev, ns.st_ino) != (self.namespace.st_dev, self.namespace.st_ino)
                or (root.st_dev, root.st_ino) != (self.root.st_dev, self.root.st_ino)):
            raise SourceError("IDENTITY_UNCERTAIN")
        record = self._record(target["fd"])
        if self.key(record) != target["key"]:
            # The pinned descriptor is never replaced with a newly opened PID.
            raise SourceError("IDENTITY_UNCERTAIN")
        return record


def _pin_object(pairs):
    result = {}
    for key,value in pairs:
        if key in result:
            raise SourceError("INVALID_PIN")
        result[key] = value
    return result


def load_pin(path, reader):
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_CLOEXEC | os.O_NONBLOCK)
    try:
        info = os.fstat(fd)
        if not stat.S_ISREG(info.st_mode) or info.st_uid != os.getuid() or info.st_mode & 0o077:
            raise SourceError("INVALID_PIN")
        raw = os.read(fd, 2049)
    finally:
        os.close(fd)
    try:
        value = json.loads(raw, object_pairs_hook=_pin_object)
        key = value["identity"]
        if (len(raw) > 2048 or set(value) != {"schema", "identity"}
                or value["schema"] != "anima.process-pin/1"
                or set(key) != {"instance_id", "boot_id", "pid_ns_dev", "pid_ns_ino", "pid", "starttime"}
                or any(type(key[x]) is not int or not 0 <= key[x] <= MAX_INT
                       for x in ("pid", "starttime", "pid_ns_dev", "pid_ns_ino"))
                or key["pid"] == 0 or key["instance_id"] != reader.instance
                or type(key["boot_id"]) is not str or str(UUID(key["boot_id"])) != key["boot_id"]):
            raise SourceError("INVALID_PIN")
        # Wrong boot/namespace stays an old, unavailable incarnation.
        if key["pid"] == os.getpid():
            raise SourceError("INVALID_PIN")
        return reader.attach(key["pid"], key)
    except (KeyError, TypeError, ValueError, UnicodeError):
        raise SourceError("INVALID_PIN") from None


@dataclass(frozen=True)
class Property:
    slot: str
    subject: str
    code: str
    predicate: str
    kind: str
    threshold: int = 0

    @property
    def source(self):
        return RUNTIME_SOURCE if self.slot == "rt" else PROCESS_SOURCE


class ProcessObservation:
    def __init__(self, reader, pin=None, *, clock=time.monotonic,
                 utc_ms=lambda: time.time_ns() // 1_000_000):
        self.reader, self.clock, self.utc_ms = reader, clock, utc_ms
        self.targets = {"p0": reader.attach()}
        if pin is not None:
            self.targets["p1"] = load_pin(pin, reader)
        self.properties = []
        for slot, target in self.targets.items():
            subject = subject_for(target["key"])
            for code, predicate, kind, threshold in (
                    ("present", "present", "boolean", 0), ("state", "state", "symbol", 0),
                    ("cpu", "cpu_core_bp", "integer", 500), ("rss", "rss_bytes", "integer", 16*1024**2)):
                self.properties.append(Property(slot, subject, code, "process."+predicate, kind, threshold))
        for code, predicate in (("lifecycle", "lifecycle"), ("pending", "pending_band"),
                                ("outbox", "outbox_availability")):
            self.properties.append(Property("rt", "rt."+reader.instance, code, "runtime."+predicate, "symbol"))
        self.subjects = {slot: subject_for(target["key"]) for slot,target in self.targets.items()}
        self.ingress = None
        self.due = clock()
        self.started = self.due
        self.sequence = 0
        self.epoch = str(uuid4())
        self.last, self.waiting = {}, {}
        self.admissions = deque(maxlen=4)
        self.counts = Counter()
        self.uncertain = None
        self.current_band = "unknown"

    def core(self, root):
        sources, rules = observation_registrations()
        for source, producer in ((PROCESS_SOURCE, "anima.linux.process.v1"),
                                 (RUNTIME_SOURCE, "anima.runtime.service.v1")):
            sources[source] = SourceRegistration(source, producer, ("state.property", "sensor.unavailable"))
        for p in self.properties:
            symbols = STATES if p.code == "state" else {
                "lifecycle": ("awake",), "pending": ("empty", "low", "high"),
                "outbox": ("configured", "not_configured"),
            }.get(p.code, ())
            rules[p.subject, p.predicate] = PropertyRule(p.subject, p.predicate, p.kind,
                                                        DOMAIN, (p.source,), 300000, symbols)
        core = build_core(root, sources=sources, properties=rules, goal_actions={},
                          enable_event_retrieval=True)
        self.ingress = core.core_events.ingress
        for p in self.properties:
            view = self.ingress.read_belief(p.subject, p.predicate)
            if view["revision"]:
                self.last[p] = (view["observed_tick"], self.clock(), view["value"])
        return core

    def start(self):
        self.due = self.started = self.clock()
        for p, (tick, _, value) in self.last.items():
            self.last[p] = tick, self.started, value

    def status(self):
        return dict(counts=dict(self.counts), uncertain=self.uncertain,
                    pending_band=self.band(), subjects=dict(self.subjects))

    def band(self):
        n = len(self.ingress.pending_event_ids(limit=8))
        return "empty" if n == 0 else "low" if n < 8 else "high"

    def _sample(self, target):
        tick = self.utc_ms()
        try:
            record = self.reader.read(target)
            now, tick = self.clock(), self.utc_ms()
            rss = record.rss * self.reader.page
            if rss > MAX_INT:
                raise SourceError("INVALID_UNIT")
            old = target["previous"]
            target["previous"] = (now, tick, record.ticks)
            cpu = (None, "WARMUP", 0)
            if old is not None:
                elapsed = now-old[0]
                if not 4.5 <= elapsed <= 5.5 or abs(tick-old[1]-elapsed*1000) > 250:
                    target["previous"] = None
                    cpu = (None, "INVALID_INTERVAL", 0)
                elif record.ticks < old[2]:
                    target["previous"] = None
                    cpu = (None, "INVALID_COUNTER", 0)
                else:
                    value = (record.ticks-old[2])*10000*1_000_000_000 // (self.reader.hz*round(elapsed*1e9))
                    cpu = (value, None, round(elapsed*1e6)) if value <= MAX_INT else (None,"INVALID_COUNTER",0)
            state = (record.state, None, 0) if record.state in STATES else (None,"UNRECOGNIZED_STATE",0)
            return tick, dict(present=(True,None,0), state=state, cpu=cpu, rss=(rss,None,0))
        except (OSError, SourceError) as error:
            target["previous"] = None
            if isinstance(error, SourceError):
                reason = str(error)
            elif error.errno in (errno.EACCES, errno.EPERM):
                reason = "ACCESS_DENIED"
            elif error.errno == errno.ESRCH:
                reason = "PROCESS_EXITED"
            else:
                reason = "READ_ERROR"
            values = {code:(None,reason,0) for code in ("present","state","cpu","rss")}
            if reason == "PROCESS_EXITED":
                values["present"] = (False,None,0)
            return tick, values

    def poll(self, permitted, phase, runtime):
        now = self.clock()
        if now < self.due:
            return
        self.counts["missed_slots"] += int((now-self.due)//5)
        self.due = now+5
        self.sequence += 1
        if self.sequence > MAX_INT:
            raise RuntimeError("PROCESS_SEQUENCE_LIMIT")
        samples = {}
        for slot, target in self.targets.items():
            if not permitted():
                target["previous"] = None
                self.counts["budget_skipped"] += 1
                continue
            with phase("process_read", slot):
                tick, values = self._sample(target)
            samples[slot] = tick, values
        if permitted():
            with phase("telemetry_read", "rt"):
                self.current_band = self.band()
                status = runtime.service_status()
                samples["rt"] = self.utc_ms(), dict(
                    lifecycle=("awake" if status["state"]=="awake" else None, None if status["state"]=="awake" else "READ_ERROR",0),
                    pending=(self.current_band,None,0),
                    outbox=("configured" if status["outbox"]=="CONFIGURED" else "not_configured",None,0))
        candidates = []
        for p in self.properties:
            if p.slot not in samples:
                continue
            tick, values = samples[p.slot]
            value, reason, duration = values[p.code]
            if reason == "WARMUP":
                self.counts["warmup"] += 1
                continue
            if reason:
                self.counts[reason] += 1
            typed = None if reason else dict(type=p.kind,value=value)
            old = self.last.get(p)
            if old:
                if tick <= old[0]:
                    self.counts["clock_fault"] += 1
                    continue
                age = now-old[1]
                changed = typed != old[2]
                if typed is not None and old[2] is not None and p.threshold:
                    changed = abs(value-old[2]["value"]) >= p.threshold
                if age < 120 or (not changed and age < 240):
                    self.waiting.pop(p,None)
                    self.counts["suppressed"] += 1
                    continue
            self.waiting.setdefault(p,now)
            candidates.append((self.waiting[p],p.slot,p.code,p,tick,typed,reason,duration))
        if not candidates or now-self.started < 60:
            return
        while self.admissions and now-self.admissions[0] >= 60:
            self.admissions.popleft()
        if len(self.admissions)==4:
            self.counts["rate_deferred"] += 1
            return
        if not permitted():
            self.counts["budget_deferred"] += 1
            return
        with phase("process_admission", "new"):
            self.current_band = self.band()
            if self.current_band == "high":
                self.counts["backpressure"] += 1
                return
            _, _, _, p, tick, typed, reason, duration = min(candidates, key=lambda c:c[:3])
            # Re-sample telemetry at admission; never publish a deferred high.
            if p.code == "pending" and p.slot == "rt":
                tick, typed = self.utc_ms(), dict(type="symbol",value=self.current_band)
            self._admit(p,tick,typed,reason,duration,permitted)

    def _admit(self, p, tick, value, reason, duration, permitted):
        if not permitted():
            self.counts["budget_deferred"] += 1
            return
        observed = dict(domain=DOMAIN,value=tick)
        payload = dict(subject_ref=p.subject,predicate_ref=p.predicate,observed_at=observed,
                       temporal_scope=dict(kind="instant",at=observed),source_revision=tick)
        payload["reason" if reason else "value"] = reason if reason else value
        if len(canonical(payload).encode()) > 1024:
            raise RuntimeError("PROCESS_PAYLOAD_LIMIT")
        occurrence = f"a12/{self.epoch}/{p.slot}/{p.code}/{self.sequence}/{duration}"
        self.uncertain = occurrence
        outcome = self.ingress.admit(dict(contract="core.event/0.1",kind="sensor.unavailable" if reason else "state.property",
                            occurrence_id=occurrence,occurrence_version=1,payload=payload),source_ref=p.source)
        if outcome.status not in ("ACCEPTED","ALREADY_SEEN"):
            raise RuntimeError("PROCESS_ADMISSION_"+outcome.status)
        projected = self.ingress.observation_outcome(outcome.event_id)
        if projected is None or projected["outcome"] not in ("ACCEPTED_NEW","UPDATED_LATER","MARKED_UNKNOWN"):
            raise RuntimeError("PROCESS_PROJECTION_CONFLICT")
        now = self.clock()
        self.last[p] = tick,now,value
        self.admissions.append(now)
        self.waiting.pop(p,None)
        self.counts["published"] += 1
        self.uncertain = None


def main():
    parser = argparse.ArgumentParser(description="Create a private, explicitly selected process pin.")
    parser.add_argument("--data-dir",type=Path,required=True)
    parser.add_argument("--pid",type=int,required=True)
    parser.add_argument("--output",type=Path,required=True)
    args = parser.parse_args()
    from anima.release_v01 import _single_writer
    with _single_writer(args.data_dir) as root:
        instance = Identity(root/"identity.json").get()["instance_id"]
        reader = ProcReader(instance)
        try:
            target = reader.attach(args.pid)
            value = dict(schema="anima.process-pin/1",identity=target["key"])
            fd = os.open(args.output,os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW,0o600)
            with os.fdopen(fd,"w") as stream:
                stream.write(canonical(value)+"\n")
        finally:
            reader.close()


if __name__ == "__main__":
    main()
