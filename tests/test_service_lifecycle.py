"""F14 explicit composition: failure cleanup never replays a failed unit."""
import json
import os
import select
import signal
import subprocess
import sys
import tempfile
from pathlib import Path

import pytest

import anima.service as svc
from anima.release_v01 import _single_writer, _release_configuration
from tests.test_core_p2c_runtime import _core
from tests.test_service_runtime import admit


@pytest.fixture(autouse=True)
def functional_resource_admission(monkeypatch):
    # These are in-process functional tests, not isolated SELF-RSS measurements.
    # The pytest host may already exceed the service process envelope. Real CLI
    # subprocesses below and resource probes use the unmodified admission guard.
    monkeypatch.setattr(svc, 'ResourceCheck', lambda root: lambda: None)


def run_service(root, payload=b'{"op":"stop"}\n', **kwargs):
    with tempfile.TemporaryFile() as src, tempfile.TemporaryFile() as dst:
        src.write(payload);src.seek(0)
        before=os.get_blocking(src.fileno())
        code=svc.serve(root,instream=src,outstream=dst,**kwargs)
        assert os.get_blocking(src.fileno())==before
        dst.seek(0);rows=[json.loads(line) for line in dst]
    return code,rows


def test_normal_lifecycle_one_session_and_lock_release_before_stopped(tmp_path):
    marks=[]
    code,rows=run_service(tmp_path,b'{"op":"report","text":"bounded service"}\n{"op":"status"}\n{"op":"stop"}\n',observer=lambda *x:marks.append(x))
    assert code==0 and rows[-1]['phase']=='STOPPED'
    state=json.loads((tmp_path/'state.json').read_text())
    assert state['status']=='sleeping' and state['session']==1
    names=[x[0] for x in marks]
    assert names.index('stop_safe')<names.index('state_saved')<names.index('lock_released')<names.index('exit')
    with _single_writer(tmp_path):pass
    assert not (tmp_path/'sleep.db').exists()
    assert rows[-1]['result']['runtime']['dispatch']['attempted']==4  # startup,empty turn,report,stop lifecycle; status no drain


def test_cooperative_lock_conflict_cannot_start_runtime(tmp_path):
    with _single_writer(tmp_path):
        code,rows=run_service(tmp_path)
    assert code==1 and rows[-1]['phase']=='FAILED'
    assert not (tmp_path/'state.json').exists()


def test_foreign_capability_profile_is_not_rewritten(tmp_path):
    _release_configuration(tmp_path,True)
    before=(tmp_path/'release_profile.json').read_bytes()
    code,rows=run_service(tmp_path)
    assert code==1 and rows[-1]['phase']=='FAILED'
    assert (tmp_path/'release_profile.json').read_bytes()==before


@pytest.mark.parametrize('field',['sleep_runtime','core_execution','core_autonomy'])
def test_service_rejects_incompatible_assembly_before_wake(tmp_path,field):
    def factory(root):
        c=_core(root);setattr(c.runtime,field,object());return c
    code,rows=run_service(tmp_path,core_factory=factory)
    assert code==1 and rows[-1]['reason']=='INCOMPATIBLE_CAPABILITIES'
    assert json.loads((tmp_path/'state.json').read_text())['session']==0


@pytest.mark.parametrize('stage',['after_legacy_append','after_legacy_projection','after_core_ack'])
def test_fault_is_attempted_once_cleanup_never_sleeps_then_manual_recovery(tmp_path,stage):
    captured={};faults=[]
    def factory(root):
        c=_core(root);captured['core']=c;wake=c.runtime.wake
        def startup():
            wake();captured['ids']=admit(c,1)
            def fault(at,event_id):
                if at==stage:faults.append(event_id);raise RuntimeError('injected')
            c.core_events.fault_hook=fault
        c.runtime.wake=startup
        return c
    code,rows=run_service(tmp_path,b'{"op":"status"}\n{"op":"stop"}\n',core_factory=factory)
    assert code==1 and rows[-1]['phase']=='FAILED' and faults==captured['ids']
    assert not any(row.get('phase')=='STOPPED' for row in rows)
    assert json.loads((tmp_path/'state.json').read_text())['status']=='awake'
    assert captured['core'].runtime.service_status()['dispatch']['attempted']==2
    records=captured['core'].event_log.load_events()
    assert [e['type'] for e in records].count('system.sleep')==0
    with _single_writer(tmp_path):
        reopened=_core(tmp_path);reopened.runtime.wake()
    assert reopened.core_events.ingress.pending_event_ids()==()
    records=reopened.event_log.load_events()
    assert [e['id'] for e in records].count(captured['ids'][0])==1
    assert reopened.state.get()['events_processed']==reopened.event_processing.finalized_count()


def test_shutdown_save_failure_is_not_stopped_and_not_retried(tmp_path):
    attempts=[]
    def factory(root):
        c=_core(root);write=c.state._write_state
        def save(state):
            if state['status']=='sleeping':attempts.append(1);raise OSError('save fault')
            return write(state)
        c.state._write_state=save
        return c
    code,rows=run_service(tmp_path,core_factory=factory)
    assert code==1 and rows[-1]['phase']=='STOP_FAILED' and attempts==[1]
    assert json.loads((tmp_path/'state.json').read_text())['status']=='awake'
    with _single_writer(tmp_path):pass


def test_startup_recovery_error_never_calls_sleep(tmp_path):
    def factory(root):
        c=_core(root)
        def fail():raise ValueError('recovery fault')
        c.event_processing.recover=fail
        c.runtime.sleep=lambda:pytest.fail('cleanup replayed lifecycle')
        return c
    code,rows=run_service(tmp_path,core_factory=factory)
    assert code==1 and rows[-1]['reason']=='ValueError'
    assert json.loads((tmp_path/'state.json').read_text())['session']==0


@pytest.mark.parametrize('payload,reason',[(b'\xff\n','INVALID_FRAME'),(b'{','TRUNCATED_FRAME'),(b'x'*65537,'FRAME_TOO_LARGE')],ids=['utf8','truncated','oversized'])
def test_terminal_control_error_does_not_fake_normal_shutdown(tmp_path,payload,reason):
    code,rows=run_service(tmp_path,payload)
    assert code==1 and rows[-1]['reason']==reason
    assert json.loads((tmp_path/'state.json').read_text())['status']=='awake'


@pytest.mark.parametrize('sig',[signal.SIGINT,signal.SIGTERM])
@pytest.mark.parametrize('partial',[False,True])
def test_real_signal_wait_and_partial_frame_stop(tmp_path,sig,partial):
    proc=subprocess.Popen([sys.executable,'-B','-m','anima.service','--data-dir',str(tmp_path)],
                          stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,
                          start_new_session=True)
    try:
        assert select.select([proc.stdout],[],[],5)[0]
        assert json.loads(proc.stdout.readline())['op']=='ready'
        if partial:proc.stdin.write(b'{"op":');proc.stdin.flush()
        proc.send_signal(sig)
        assert select.select([proc.stdout],[],[],5)[0]
        last=json.loads(proc.stdout.readline())
        assert last['phase']=='STOPPED' and last['reason']==sig.name
        _,stderr=proc.communicate(timeout=5)
        assert proc.returncode==0,stderr
        assert json.loads((tmp_path/'state.json').read_text())['status']=='sleeping'
    finally:
        if proc.poll() is None:proc.kill();proc.communicate(timeout=5)


@pytest.mark.parametrize('phase',['startup','unit'])
@pytest.mark.parametrize('sig',[signal.SIGINT,signal.SIGTERM])
def test_real_signal_inside_noninterruptible_phase_finishes_safely(tmp_path,phase,sig):
    script='''
import os,sys,time
from anima.service import serve
from tests.test_core_p2c_runtime import _core
from tests.test_service_runtime import admit
phase=sys.argv[2]
def factory(root):
 c=_core(root)
 if phase=='startup':
  os.write(2,b'IN_PHASE\\n');time.sleep(.15)
 else:
  wake=c.runtime.wake
  def startup():
   wake();admit(c,2)
   old=c.core_events.drain
   def drain(*,max_events=32):
    if max_events==1:os.write(2,b'IN_PHASE\\n');time.sleep(.15)
    return old(max_events=max_events)
   c.core_events.drain=drain
  c.runtime.wake=startup
 return c
raise SystemExit(serve(sys.argv[1],core_factory=factory))
'''
    proc=subprocess.Popen([sys.executable,'-B','-c',script,str(tmp_path),phase],
                          stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,
                          start_new_session=True)
    try:
        assert select.select([proc.stderr],[],[],5)[0]
        assert proc.stderr.readline()==b'IN_PHASE\n'
        proc.send_signal(sig)
        # Keep stdin open: EOF must not race with the signal under test.
        rows=[]
        for _ in range(3):
            assert select.select([proc.stdout],[],[],5)[0]
            raw=proc.stdout.readline()
            if not raw:break
            rows.append(json.loads(raw))
            if rows[-1].get('phase')=='STOPPED':break
        _,err=proc.communicate(timeout=5)
        assert proc.returncode==0,err
        assert rows[-1]['phase']=='STOPPED' and rows[-1]['reason']==sig.name
        assert json.loads((tmp_path/'state.json').read_text())['session']==1
        if phase=='unit':
            assert rows[-1]['result']['runtime']['service']['units_attempted']==1
            events=[json.loads(x) for x in (tmp_path/'events.jsonl').read_text().splitlines()]
            assert sum(e['type']=='world.observation' for e in events)==2
    finally:
        if proc.poll() is None:proc.kill();proc.communicate(timeout=5)
