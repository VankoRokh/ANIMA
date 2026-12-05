"""Bounded F14 control, CPU windows, wait policy; no real timed workloads."""
import io
import json
import os
import tempfile
from types import SimpleNamespace
from pathlib import Path

import pytest

from anima.service import CpuWindow, FDControl, FRAME_LIMIT, ServiceFailure, ServiceLoop
from anima.core.assembly import build_core
from tests.test_core_p2c_runtime import _core
from tests.test_service_runtime import admit


class Clock:
    def __init__(self): self.wall=0.; self.cpu=0.
    def now(self): return self.wall
    def usage(self): return self.cpu


class Control:
    def __init__(self, clock, *, stop_at=3., commands=()):
        self.clock=clock;self.stop_at=stop_at;self.commands=list(commands)
        self.stop_reason=None;self.requested_at=None;self.peak_buffer=0;self.waits=[]
    def request_stop(self,reason):
        if self.stop_reason is None:self.stop_reason=reason;self.requested_at=self.clock.wall
    def read(self,timeout):
        assert 0<=timeout<=.25
        self.waits.append(timeout)
        self.clock.wall+=timeout
        if self.clock.wall>=self.stop_at:self.request_stop('TEST')
        if self.commands:return self.commands.pop(0)
        return None


def test_cpu_charges_foreground_crossing_window_and_blocks_next_unit():
    t=Clock();b=CpuWindow(t.now,t.usage)
    t.cpu=.101
    assert not b.allowed()
    t.wall=.8;assert not b.allowed()
    t.wall=1.01;assert b.allowed()
    t.wall=2.1;t.cpu+=.2
    assert not b.allowed()  # spanning command is charged, not erased by reset
    t.wall=3.1;assert b.allowed()
    assert b.total==pytest.approx(.301)


@pytest.mark.parametrize('payload', [b'\xff\n',b'{\n',b'['*1024+b'\n'])
def test_invalid_utf8_json_and_nesting_are_classified(payload):
    with tempfile.TemporaryFile() as f:
        f.write(payload);f.seek(0);control=FDControl(f)
        try:
            with pytest.raises(ServiceFailure,match='INVALID_FRAME'):control.read(0)
        finally:control.close()


def test_frame_boundary_and_no_prefetch_of_second_command():
    with tempfile.TemporaryFile() as f:
        f.write(b'{"op":"'+b'a'*(FRAME_LIMIT-9)+b'"}\n{"op":"stop"}\n');f.seek(0)
        c=FDControl(f)
        try:
            value=None
            for _ in range(17):
                value=c.read(0)
                if value is not None:break
            assert len(value['op'])==FRAME_LIMIT-9 and c.peak_buffer==FRAME_LIMIT and not c.buffer
            assert c.read(0)=={'op':'stop'}
        finally:c.close()


def test_oversized_input_stops_at_limit_without_materializing_remainder():
    with tempfile.TemporaryFile() as f:
        f.write(b'x'*(FRAME_LIMIT+100000));f.seek(0);c=FDControl(f)
        try:
            with pytest.raises(ServiceFailure,match='FRAME_TOO_LARGE'):
                for _ in range(17):c.read(0)
            assert len(c.buffer)==c.peak_buffer==FRAME_LIMIT
            assert os.lseek(f.fileno(),0,os.SEEK_CUR)==FRAME_LIMIT+1
        finally:c.close()


def test_partial_utf8_never_blocks_service_and_expires():
    read,write=os.pipe();t=Clock()
    with os.fdopen(read,'rb',buffering=0) as stream:
        c=FDControl(stream,clock=t.now)
        try:
            os.write(write,b'{"op":"status","x":"\xe2')
            assert c.read(0) is None and c.buffer
            t.wall=4.9;assert c.read(0) is None
            t.wall=5.
            with pytest.raises(ServiceFailure,match='FRAME_TIMEOUT'):c.read(0)
        finally:c.close();os.close(write)


@pytest.mark.parametrize('payload,reason', [(b'',None),(b'{"op":', 'TRUNCATED_FRAME')])
def test_eof_and_truncated_frame_are_distinct(payload,reason):
    with tempfile.TemporaryFile() as f:
        f.write(payload);f.seek(0);c=FDControl(f)
        try:
            if reason:
                with pytest.raises(ServiceFailure,match=reason):c.read(0)
            else:
                assert c.read(0) is None and c.stop_reason=='EOF'
        finally:c.close()


def test_idle_wait_polls_no_more_than_one_hz_and_never_snapshots(tmp_path,monkeypatch):
    core=_core(tmp_path);core.runtime.wake();before=core.event_log.log_file.read_bytes()
    t=Clock();control=Control(t);emits=[]
    monkeypatch.setattr(core.runtime,'snapshot',lambda:pytest.fail('full snapshot heartbeat'))
    loop=ServiceLoop(SimpleNamespace(core=core),control,emits.append,clock=t.now,cpu=t.usage)
    before_dispatch=core.runtime.service_status()['dispatch']['attempted'];loop.run()
    assert loop.counters['turns']==3
    assert core.runtime.service_status()['dispatch']['attempted']-before_dispatch==3
    assert control.waits.count(0)<=1 and len(control.waits)<=13
    assert core.event_log.log_file.read_bytes()==before and core.state.get()['session']==1


def test_busy_turn_spacing_and_backlog_readback(tmp_path):
    core=_core(tmp_path);core.runtime.wake();ids=admit(core,20)
    t=Clock();control=Control(t,stop_at=.5);marks=[]
    loop=ServiceLoop(SimpleNamespace(core=core),control,lambda row:None,clock=t.now,cpu=t.usage,
                     observer=lambda name,now,data:marks.append((name,now,data)))
    loop.run();turns=[x for x in marks if x[0]=='turn_start']
    assert all(b[1]-a[1]>=.1-1e-10 for a,b in zip(turns,turns[1:]))
    assert loop.counters['processed']==20 and core.core_events.ingress.pending_event_ids()==()
    assert [e['id'] for e in core.event_log.load_events() if e['type']=='world.observation']==ids


def test_resource_exhaustion_never_starts_unit(tmp_path):
    core=_core(tmp_path);core.runtime.wake();ids=admit(core,1);t=Clock()
    def resource():raise ServiceFailure('DISK_BUDGET')
    loop=ServiceLoop(SimpleNamespace(core=core),Control(t),lambda row:None,
                     clock=t.now,cpu=t.usage,resource_check=resource)
    with pytest.raises(ServiceFailure,match='DISK_BUDGET'):loop.run()
    assert core.core_events.ingress.pending_event_ids()==tuple(ids)


@pytest.mark.parametrize('condition,expected',[('rss','SELF_RSS_BUDGET'),('mem','MEMORY_AVAILABLE_BUDGET'),('disk','DISK_BUDGET'),('ok',None)])
def test_real_resource_policy_thresholds_are_not_bypassed(tmp_path,monkeypatch,condition,expected):
    import anima.service as service
    from anima.service import ResourceCheck
    original=Path.read_text
    monkeypatch.setattr(Path,'read_text',lambda p,*a,**k:
                        'MemAvailable: '+('1024' if condition=='mem' else '8000000')+' kB\n'
                        if str(p)=='/proc/meminfo' else original(p,*a,**k))
    monkeypatch.setattr(service.resource,'getrusage',lambda who:SimpleNamespace(
        ru_maxrss=300*1024 if condition=='rss' else 32*1024))
    monkeypatch.setattr(service.shutil,'disk_usage',lambda root:SimpleNamespace(
        total=20*1024**3,free=(1 if condition=='disk' else 10)*1024**3))
    check=ResourceCheck(tmp_path)
    if expected:
        with pytest.raises(ServiceFailure,match=expected):check()
    else:check()


def test_ready_control_stop_precedes_due_background_unit(tmp_path):
    core=_core(tmp_path);core.runtime.wake();ids=admit(core,1)
    t=Clock();control=Control(t,commands=[{'op':'stop'}]);loop=ServiceLoop(
        SimpleNamespace(core=core),control,lambda row:None,clock=t.now,cpu=t.usage)
    loop.run()
    assert loop.counters['units']==0 and core.core_events.ingress.pending_event_ids()==tuple(ids)


def test_broken_output_is_finite_and_does_not_operate_storage(monkeypatch):
    from anima.service import FDOutput
    read,write=os.pipe()
    with os.fdopen(write,'wb',buffering=0) as stream:
        ctl=SimpleNamespace(stop_reason=None)
        out=FDOutput(stream,ctl);os.close(read)
        try:
            with pytest.raises(BrokenPipeError):out({'op':'ready'})
        finally:out.close()


@pytest.mark.parametrize('payload',[b'null\n',b'true\n',b'[]\n',b'{}\n'])
def test_json_values_cannot_be_mistaken_for_no_control_frame(payload):
    with tempfile.TemporaryFile() as f:
        f.write(payload);f.seek(0);c=FDControl(f)
        try:
            with pytest.raises(ServiceFailure,match='INVALID_CONTROL'):c.read(0)
        finally:c.close()
