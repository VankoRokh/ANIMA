"""A5-R1: actual fault subprocesses and strict local lifecycle recovery."""
import copy
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import time
from unittest import mock

import pytest

from scripts import dev_runner as r
from scripts import dev_report as report
from tests.test_dev_runner import setup

ROOT=Path(r.__file__).resolve().parents[1]


def observe(name,base,**extra):
    destination=os.environ.get('ANIMA_R1_OBSERVATIONS')
    if not destination:return
    folder=Path(destination);folder.mkdir(parents=True,exist_ok=True)
    data={'name':name,'run':str(base),'files':{str(f.relative_to(base)):{'sha256':r.digest(f),'bytes_hex':f.read_bytes().hex()} for f in base.rglob('*') if f.is_file() and not str(f.relative_to(base)).startswith(('reports/','run.lock'))},**extra}
    r.exclusive(folder/(name+'-'+__import__('uuid').uuid4().hex+'.json'),report.canonical(data))


def fixture_run(setup,status='COMPLETED'):
    repo,plan,root=setup
    marker=repo.parent/'marker'
    plan['steps'][0]['argv']=[sys.executable,'-B','-c','from pathlib import Path; import sys,time; Path(sys.argv[1]).write_text("EXECUTED"); time.sleep(.15)',str(marker)]
    plan['steps'][0]['timeout']=2
    if status=='FAILED':plan['steps'][0]['argv']=[sys.executable,'-B','-c','raise SystemExit(3)']
    if status=='BLOCKED':plan['steps'][0]['argv']=['/missing/r1-executable']
    if status=='INTERRUPTED':plan['steps'][0]['timeout']=.05
    return r.prepare(plan,root),marker


def fault(base,point,marker):
    helper=base.parent.parent/('fault-'+point+'.py')
    helper.write_text('''import sys,os,signal,time,json
sys.path.insert(0,sys.argv[1])
from scripts import dev_runner as r
base=r.Path(sys.argv[2]);point=sys.argv[3];marker=r.Path(sys.argv[4])
event,state,record,write=r.event,r.state,r.record,r.os.write
popen=r.subprocess.Popen
def die():os.kill(os.getpid(),signal.SIGKILL)
def spawn(*a,**kw):
    child=popen(*a,**kw)
    if a and isinstance(a[0],list) and r.GATE in a[0]:
        (base.parent.parent/'fixture-child.json').write_text(json.dumps(r.identity(child.pid)))
    return child
def on_event(base,obj):
    event(base,obj)
    if point==obj.get('type'):die()
    if point=='workload_started' and obj.get('type')=='launch_released':
        end=time.monotonic()+3
        while not marker.exists() and time.monotonic()<end:time.sleep(.005)
        die()
def on_state(base,status,**fields):
    if point=='terminal' and (base/'terminal.json').exists():die()
    result=state(base,status,**fields)
    if point=='running' and status=='RUNNING':die()
    return result
def on_record(base,name,obj):
    if point=='workload_finished' and name.endswith('.result.json'):die()
    return record(base,name,obj)
def on_write(fd,value):
    result=write(fd,value)
    if point=='after_permission' and value==b'G':die()
    return result
r.subprocess.Popen=spawn;r.event=on_event;r.state=on_state;r.record=on_record;r.os.write=on_write
r.execute(base)
''')
    child=subprocess.Popen([sys.executable,'-B',str(helper),str(ROOT),str(base),point,str(marker)],stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)
    _,stderr=child.communicate(timeout=5)
    assert child.returncode==-signal.SIGKILL,stderr.decode()
    return child.returncode


def wait_loss(base):
    path=base.parent.parent/'fixture-child.json'
    if not path.exists():return
    ident=json.loads(path.read_text());end=time.monotonic()+3
    while r.workload_state(ident)!='LOST' and time.monotonic()<end:time.sleep(.01)
    assert r.workload_state(ident)=='LOST'


@pytest.mark.parametrize('point,executed',[
    ('running',False),('launch_intent',False),('gated_child_created',False),
    ('gate_identity_saved',False),('launch_authorized',False),('after_permission',True),
    ('workload_started',True),('workload_finished',True)])
def test_launch_fault_boundaries(setup,point,executed):
    base,marker=fixture_run(setup)
    plan_before=(base/'plan.json').read_bytes()
    fault(base,point,marker);wait_loss(base)
    assert marker.exists()==executed
    observed=r.reconcile(base)
    assert r.read_state(base)['status']=='INTERRUPTED'
    assert observed['decision'] in ('PRE_EXECUTION_INTERRUPTION','CONFIRMED_LOSS')
    assert (base/'plan.json').read_bytes()==plan_before
    assert not (base/'terminal.json').exists()
    obj=report.generate(base)[1]
    assert obj['execution']['end_utc'] is None and not obj['validation']['authoritative_final']
    assert marker.exists()==executed  # no resume / retry by reconcile
    observe('launch-'+point,base,marker_executed=executed,reconciliation=observed,validation=obj['validation'])


@pytest.mark.parametrize('outcome',['COMPLETED','FAILED','BLOCKED','INTERRUPTED'])
def test_terminal_recovery(setup,outcome):
    base,marker=fixture_run(setup,outcome);fault(base,'terminal',marker);wait_loss(base)
    original={f:r.digest(f) for f in base.rglob('*') if f.is_file() and f.name not in ('state.json','events.jsonl','run.lock')}
    prefix=(base/'events.jsonl').read_bytes()
    result=r.reconcile(base)
    assert result['decision']=='RECOVERED_TERMINAL'
    assert r.read_state(base)['status']==outcome
    assert all(r.digest(f)==digest for f,digest in original.items())
    assert (base/'events.jsonl').read_bytes().startswith(prefix)
    first=(base/'events.jsonl').read_bytes();r.reconcile(base)
    assert (base/'events.jsonl').read_bytes()==first
    obj=report.generate(base)[1]
    if outcome=='COMPLETED':assert obj['validation']['authoritative_final'],obj['validation']
    observe('terminal-'+outcome,base,validation=obj['validation'])


@pytest.mark.parametrize('window',['before_event','after_event','after_staging'])
def test_reconciliation_crash_is_idempotent(setup,window):
    base,marker=fixture_run(setup);fault(base,'terminal',marker);wait_loss(base)
    helper=base.parent.parent/'reconcile-crash.py'
    helper.write_text('''import sys,os,signal
sys.path.insert(0,sys.argv[1])
from scripts import dev_runner as r
point=sys.argv[3];record,publish,replace=r.record,r.publish_state,r.os.replace
def die():os.kill(os.getpid(),signal.SIGKILL)
def rec(base,name,obj):
    result=record(base,name,obj)
    if point=='before_event' and name.startswith('reconciliation/'):die()
    return result
def pub(base,obj):
    if point=='after_event':die()
    return publish(base,obj)
def rep(src,dst):
    if point=='after_staging' and str(dst).endswith('/state.json'):die()
    return replace(src,dst)
r.record=rec;r.publish_state=pub;r.os.replace=rep
r.reconcile(r.Path(sys.argv[2]))
''')
    proc=subprocess.run([sys.executable,'-B',str(helper),str(ROOT),str(base),window],capture_output=True,timeout=5)
    assert proc.returncode==-signal.SIGKILL,proc.stderr
    r.reconcile(base);r.reconcile(base)
    states=r.journal(base)
    assert sum(s['status']=='COMPLETED' for s in states)==1
    assert r.read_state(base)['status']=='COMPLETED'
    obj=report.generate(base)[1];assert obj['validation']['authoritative_final'],obj['validation']
    observe('reconcile-crash-'+window,base,validation=obj['validation'])


@pytest.mark.parametrize('mutation',['malformed','step-mismatch','reason','artifact','identity','event-reason','duration','end-time'])
def test_conflicting_terminal_is_not_trusted(setup,mutation):
    base,marker=fixture_run(setup);fault(base,'terminal',marker);wait_loss(base)
    terminal=base/'terminal.json'
    if mutation=='malformed':terminal.write_bytes(b'{')
    elif mutation=='step-mismatch':
        obj=json.loads(terminal.read_text());obj['outcomes'][0]['exit_code']=3;terminal.write_bytes(report.canonical(obj))
    elif mutation=='reason':
        obj=json.loads(terminal.read_text());obj['reason']='invented';terminal.write_bytes(report.canonical(obj))
    elif mutation=='artifact':(base/'steps/one.stdout').unlink()
    elif mutation in ('duration','end-time'):
        row=json.loads((base/'steps/one.result.json').read_text())
        if mutation=='duration':row['duration']=True
        else:row['end_utc']='not-UTC'
        (base/'steps/one.result.json').write_bytes(report.canonical(row))
        obj=json.loads(terminal.read_text());obj['outcomes'][0]=row;terminal.write_bytes(report.canonical(obj))
    elif mutation=='identity':
        obj=r.read_state(base);obj['runner']['process']['start']+=1
        # Deliberately corrupt state plus its journal fixture; never authorize a signal.
        (base/'state.json').write_bytes(report.canonical(obj))
        lines=[json.loads(x) for x in (base/'events.jsonl').read_text().splitlines()];lines[-1]['runner']=obj['runner'];(base/'events.jsonl').write_bytes(b''.join(report.canonical(x) for x in lines))
    else:r.event(base,dict(type='state',status='COMPLETED',reason='conflicting'))
    before=(base/'state.json').read_bytes()
    result=r.reconcile(base)
    assert result['decision']=='UNKNOWN'
    assert (base/'state.json').read_bytes()==before
    assert not report.generate(base)[1]['validation']['authoritative_final']
    observe('invalid-terminal-'+mutation,base,reconciliation=result,primary_state_unchanged=True)


@pytest.mark.parametrize('state',[
    b'{',b'{"status":"PREPARED","status":"RUNNING","utc":"2026-11-29T00:00:00+00:00"}',
    b'{"status":"ALIEN","utc":"2026-11-29T00:00:00+00:00"}',
    b'{"status":"PREPARED","utc":12}',
    b'{"status":"RUNNING","utc":"2026-11-29T00:00:00+00:00","runner":{"host":"bad"},"step":"one"}',
    b'{"status":"COMPLETED","utc":"2026-11-29T00:00:00+00:00","reason":true}',
])
def test_status_rejects_bad_records_without_writing(setup,state):
    base=r.prepare(setup[1],setup[2]);(base/'state.json').write_bytes(state)
    response=subprocess.run([sys.executable,'-B','-m','scripts.dev_runner','status',str(base)],cwd=ROOT,capture_output=True,text=True,timeout=3)
    assert response.returncode!=0 and response.stderr and not response.stdout
    assert (base/'state.json').read_bytes()==state
    observe('invalid-status',base,exit_code=response.returncode,stdout=response.stdout,stderr=response.stderr)


def test_structural_identity_is_not_liveness(setup):
    base=r.prepare(setup[1],setup[2]);fake=r.identity(os.getpid());fake['process']['start']+=100
    r.state(base,'RUNNING',runner=fake,step='one')
    assert r.read_state(base)['runner']==fake
    assert r.reconcile(base)['decision']=='UNKNOWN'


def test_legacy_run_not_granted_gate_proof(setup):
    base=r.prepare(setup[1],setup[2]);(base/'lifecycle.json').unlink()
    fake=r.identity(999999999)
    r.state(base,'RUNNING',runner=fake,step='one')
    assert r.reconcile(base)['decision']=='UNKNOWN'
    assert r.read_state(base)['status']=='RUNNING'


def test_gate_control_pipe_not_inherited_by_workload(setup):
    repo,plan,root=setup;marker=repo.parent/'fds.json'
    script='''import os,json,sys
from pathlib import Path
pipes=[]
for fd in os.listdir('/proc/self/fd'):
    try:target=os.readlink('/proc/self/fd/'+fd)
    except FileNotFoundError:continue
    if target.startswith('pipe:'):pipes.append(target)
Path(sys.argv[1]).write_text(json.dumps(pipes))
'''
    plan['steps'][0]['argv']=[sys.executable,'-B','-c',script,str(marker)]
    base=r.prepare(plan,root);assert r.execute(base)['status']=='COMPLETED'
    assert json.loads(marker.read_text())==[]


def test_missing_producer_artifact_blocks_terminal_recovery(setup):
    repo,plan,root=setup;marker=repo.parent/'marker'
    plan['steps'][0]['argv']=[sys.executable,'-B','-c','import sys; from pathlib import Path; Path(sys.argv[1]).write_text("result")','{run_dir}/artifacts/result']
    plan['steps'][0]['expected_artifacts']=[dict(path='artifacts/result',required=True,format='text',sha256=None)]
    base=r.prepare(plan,root);fault(base,'terminal',marker);wait_loss(base)
    (base/'artifacts/result').unlink();old=(base/'state.json').read_bytes()
    assert r.reconcile(base)['decision']=='UNKNOWN'
    assert (base/'state.json').read_bytes()==old
    assert not report.generate(base)[1]['validation']['authoritative_final']


def test_corrupt_launch_proof_is_not_absence_of_workload(setup):
    base,marker=fixture_run(setup);fault(base,'launch_intent',marker)
    launch=base/'steps/one.launch.json';record=json.loads(launch.read_text());record['plan_sha256']='0'*64;launch.write_bytes(report.canonical(record))
    assert r.reconcile(base)['decision']=='UNKNOWN'
    assert r.read_state(base)['status']=='RUNNING' and not marker.exists()


def test_registered_terminal_event_before_state_is_reused(setup):
    base,marker=fixture_run(setup);fault(base,'terminal',marker);wait_loss(base)
    terminal=json.loads((base/'terminal.json').read_text())
    r.event(base,dict(type='state',status=terminal['status'],reason=terminal['reason']))
    prefix=(base/'events.jsonl').read_bytes()
    assert r.reconcile(base)['decision']=='RECOVERED_TERMINAL'
    assert (base/'events.jsonl').read_bytes()==prefix
    assert report.generate(base)[1]['validation']['authoritative_final']


def test_unknown_saved_workload_does_not_authorize_terminal(setup):
    base,marker=fixture_run(setup);fault(base,'terminal',marker);wait_loss(base)
    state=r.read_state(base);state['workload']['process']['start']+=1
    (base/'state.json').write_bytes(report.canonical(state))
    events=[json.loads(line) for line in (base/'events.jsonl').read_text().splitlines()]
    events[-1]['workload']=state['workload'];(base/'events.jsonl').write_bytes(b''.join(report.canonical(e) for e in events))
    with mock.patch.object(os,'killpg') as signals:
        assert r.reconcile(base)['decision']=='UNKNOWN'
        assert not signals.called
    assert r.read_state(base)['status']=='RUNNING'


def test_boot_change_does_not_prove_preexecution(setup,monkeypatch):
    base,marker=fixture_run(setup);fault(base,'launch_intent',marker)
    previous=r.host();changed=dict(previous,boot='different-boot')
    monkeypatch.setattr(r,'host',lambda:changed)
    with mock.patch.object(os,'killpg') as signals:
        result=r.reconcile(base)
        assert result['decision']=='UNKNOWN' and not signals.called
    assert r.read_state(base)['status']=='RUNNING' and not marker.exists()


def test_metadata_records_sync_parent_directory(setup,monkeypatch):
    base=r.prepare(setup[1],setup[2]);synced=[]
    original=r.sync_directory
    def track(path):synced.append(Path(path));return original(path)
    monkeypatch.setattr(r,'sync_directory',track)
    r.record(base,'steps/proof.json',{'proof':'durable'})
    assert base/'steps' in synced
