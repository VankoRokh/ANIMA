"""A7.2 bounded synthetic acceptance. Every killed process belongs to the fixture."""
import copy
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import time

import pytest

from scripts import dev_workflow as w, dev_workflow_records as store
from scripts import dev_runner as r, dev_report as a3, dev_package as a4
from scripts import dev_workflow_profiles as profiles
from tests.test_dev_runner import setup
from tests.test_dev_workflow_profiles import inputs


@pytest.fixture
def workflow(setup, tmp_path, monkeypatch, request):
    monkeypatch.setenv('XDG_STATE_HOME',str(tmp_path/'state'))
    repo,plan,root=setup
    marker=tmp_path/'executions'
    script=('from pathlib import Path; import sys,time; '
            'p=Path(sys.argv[1]); p.write_text((p.read_text() if p.exists() else "")+"START\\n"); '
            'print("PARTIAL",flush=True);time.sleep(float(sys.argv[2]));'
            'p.write_text(p.read_text()+"END\\n")')
    plan['steps'][0].update(argv=[sys.executable,'-B','-c',script,str(marker),'0.03'],timeout=3)
    plan['timeout']=5
    run=r.prepare(plan,root)
    profile=profiles.load_profile(profiles.TEMPLATE)
    data=inputs(profile,run,None,tmp_path)
    task=w.make_task('workflow','Synthetic workflow',data,plan,profile,
        workflow_root=tmp_path/'workflows',packages_root=tmp_path/'packages',summary=False)
    task['limits'].update(execution=10,reporting=5,resolver=5,prepare=5,build=5,verify=5)
    fixture=(task,profile,run,marker)
    yield fixture
    destination=os.environ.get('ANIMA_A72_TEST_EVIDENCE')
    if destination:
        import hashlib,shutil
        target=Path(destination)/(request.node.name.split('[')[0]+'-'+hashlib.sha256(request.node.nodeid.encode()).hexdigest()[:12])
        target.mkdir(parents=True,exist_ok=False)
        # Only this fixture's explicitly selected new trees; never the Evidence root.
        listings=[]
        for label,source in [('workflows',tmp_path/'workflows'),('runs',root),('packages',tmp_path/'packages'),('reservations',tmp_path/'state/anima-development-workflow/reservations')]:
            if not source.exists():continue
            for file in sorted(source.rglob('*')):
                if file.is_symlink():
                    listings.append(dict(tree=label,path=str(file.relative_to(source)),symlink=os.readlink(file)));continue
                if not file.is_file():continue
                data=file.read_bytes()
                assert len(data)<=store.MAX_RECORD,'Synthetic observation size bound'
                relative=Path(label)/file.relative_to(source);output=target/relative
                output.parent.mkdir(parents=True,exist_ok=True);output.write_bytes(data)
                listings.append(dict(tree=label,path=str(file.relative_to(source)),bytes=len(data),sha256=hashlib.sha256(data).hexdigest()))
        (target/'observation.json').write_bytes(a3.canonical(dict(test=request.node.nodeid,scope='New synthetic fixture byte snapshots; absolute original bindings preserved, not relocated registrations',files=listings)))


def prepared(fixture, approve=True):
    task,profile,run,marker=fixture
    base=w.prepare(task,profile)
    if approve:w.approve(base,a3.sha(a3.canonical(task)),owner='synthetic-fixture')
    return base


def final_data(base):
    base,task,profile,digest=w.load(base)
    c=dict(base=base,task=task,digest=digest)  # Read stored outcomes even when inputs are now invalid.
    return {stage:w.latest(c,stage) for stage in store.STAGES}


def wait_for(predicate, seconds=6):
    deadline=time.monotonic()+seconds
    while time.monotonic()<deadline:
        if predicate():return
        time.sleep(.01)
    assert predicate(), 'Bounded fixture observation deadline'


def crash(base, point, tmp_path):
    helper=tmp_path/('crash-'+point+'.py')
    helper.write_text('''import os,signal,sys
sys.path.insert(0,sys.argv[1])
from scripts import dev_workflow as w
def boundary(point,base):
    if point==sys.argv[3]:os.kill(os.getpid(),signal.SIGKILL)
w._boundary=boundary
w.run(sys.argv[2])
''')
    result=subprocess.run([sys.executable,'-B',str(helper),str(w.ROOT),str(base),point],cwd=w.ROOT,
        stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE,timeout=15,start_new_session=True)
    assert result.returncode==-signal.SIGKILL,result.stderr.decode()


@pytest.mark.parametrize('fault',['version','extra','mode','criteria','plan','candidate','profile','limits','recovery','access','outputs','tool'])
def test_strict_task(workflow,fault):
    task,profile,_,_=workflow
    if fault=='version':task['schema']+='bad'
    if fault=='extra':task['extra']=1
    if fault=='mode':task['mode']='latest-success'
    if fault=='criteria':task['criteria'][0]['input_ref']='private'
    if fault=='plan':task['plan']['stage']='different'
    if fault=='candidate':task['inputs']['snapshots']['candidate']['sha']=None
    if fault=='profile':task['profile_binding']['revision']=True
    if fault=='limits':task['limits']['build']=True
    if fault=='recovery':task['recovery']['execution_retry']=True
    if fault=='access':task['access']['files'].append('/private')
    if fault=='outputs':task['outputs']['packages_root']=task['inputs']['run']['directory']
    if fault=='tool':task['tool']['sources']['unknown.py']='0'*64
    with pytest.raises((ValueError,TypeError)):w.validate(task,profile)


def test_immutable_task_profile_and_approval(workflow):
    base=prepared(workflow)
    assert w.status(base)['status']=='APPROVED'
    original=(base/'task.json').read_bytes();task=store.read(base/'task.json');task['title']='changed'
    (base/'task.json').write_bytes(a3.canonical(task))
    with pytest.raises(ValueError,match='Changed'):w.run(base)
    (base/'task.json').write_bytes(original)
    approval=store.read(base/'approval.json');approval['owner']='tampered'
    (base/'approval.json').write_bytes(a3.canonical(approval))
    with pytest.raises(ValueError,match='checksum'):w.run(base)


def test_preview_and_missing_grants_do_not_read_materials(workflow,monkeypatch):
    task,profile,run,_=workflow;base=prepared(workflow,False)
    private=Path(task['inputs']['inputs']['reproduction']['path'])
    original_open=Path.open;original_stat=Path.stat
    def guarded_open(self,*a,**kw):
        assert self!=private and not self.is_relative_to(run)
        return original_open(self,*a,**kw)
    def guarded_stat(self,*a,**kw):
        assert self!=private and not self.is_relative_to(run)
        return original_stat(self,*a,**kw)
    with monkeypatch.context() as patch:
        patch.setattr(Path,'open',guarded_open);patch.setattr(Path,'stat',guarded_stat)
        preview=w.inspect(base)
        assert preview['preview']['task']['plan']==task['plan']
        with pytest.raises(ValueError):w.approve(base,preview['preview']['task_sha256'],dict(runs=[],files=[],repositories=[]))
    assert not (base/'approval.json').exists()


def test_conflicting_persistent_reservations(workflow):
    task,profile,run,_=workflow;base=prepared(workflow)
    other=copy.deepcopy(task);other['workflow_id']='other';other['outputs']['workflow_root']+='_other'
    second=w.prepare(other,profile)
    with pytest.raises(ValueError,match='Reservation conflict'):w.approve(second,a3.sha(a3.canonical(other)))
    assert not (second/'approval.json').exists()
    assert w.status(base)['status']=='APPROVED' and r.read_state(run)['status']=='PREPARED'


def test_workflow_lock_conflict(workflow):
    base=prepared(workflow)
    with store.locked(base):
        with pytest.raises(ValueError,match='busy'):w.run(base)
        with pytest.raises(ValueError,match='busy'):w.run(base,continuing=True)


def test_positive_execution_one_shot_and_recovery(workflow):
    base=prepared(workflow);task,_,run,marker=workflow
    assert w.run(base)['status']=='COMPLETED'
    data=final_data(base)
    assert data['execution']['data']['saved_state']['status']=='COMPLETED'
    verify=data['verify']['data'];assert verify['cli_exit']==0
    assert w.status(base)['delivery']['package_record']['zip']==data['build']['data']['zip']
    assert w.status(base)['delivery']['summary']=='NOT_IMPLEMENTED; A7.3'
    assert w.status(base)['run_observation']['acceptance']['status']=='RECORDED'
    assert (base/w.status(base)['delivery']['canonical_spec']).read_bytes()==a3.canonical(data['resolver']['data']['spec'])
    assert verify['raw']['overall']=='TECHNICAL_CHECKS_ONLY'
    assert verify['raw']['Authenticity']['status']=='UNVERIFIED'
    assert marker.read_text()=='START\nEND\n'
    before=a3.inventory(run);zip_path=Path(data['build']['data']['zip']);digest=r.digest(zip_path)
    with pytest.raises(ValueError,match='consumed'):w.run(base)
    assert w.run(base,continuing=True)['status']=='COMPLETED'
    assert r.digest(zip_path)==digest and a3.inventory(run)==before and marker.read_text()=='START\nEND\n'
    observations=list((base/'operations').glob('verify-*.result.json'))
    assert len(observations)==2


@pytest.mark.parametrize('point',['after_execution_terminal','after_automatic_reporting','after_reporting','after_resolver','after_prepare','after_build','after_verify','before_completion'])
def test_postprocessing_crash_windows(workflow,tmp_path,point):
    base=prepared(workflow);task,_,run,marker=workflow
    crash(base,point,tmp_path)
    wait_for(lambda:r.read_state(run)['status'] in r.TERMINAL)
    before=a3.inventory(run)
    result=w.run(base,continuing=True)
    assert result['status']=='COMPLETED',result
    assert marker.read_text()=='START\nEND\n'
    assert a3.inventory(run)==before
    packages=[p for p in Path(task['outputs']['packages_root']).iterdir() if p.is_dir()]
    assert len(packages)==1


@pytest.mark.parametrize('point',['before_execution_intent','after_execution_intent','after_dispatch'])
def test_execution_crash_windows_no_retry(workflow,tmp_path,point):
    base=prepared(workflow);task,_,run,marker=workflow
    crash(base,point,tmp_path)
    if point=='after_dispatch':
        wait_for(lambda:marker.exists() and marker.read_text().endswith('END\n'))
        wait_for(lambda:r.read_state(run)['status'] in r.TERMINAL)
        assert w.run(base,continuing=True)['status']=='COMPLETED'
        assert marker.read_text()=='START\nEND\n'
    else:
        result=w.run(base,continuing=True)
        assert result['status']=='WAITING' and not marker.exists()
        assert r.read_state(run)['status']=='PREPARED'
        if point=='before_execution_intent':assert w.run(base)['status']=='COMPLETED'
        else:
            assert 'UNCERTAIN_DISPATCH' in result['diagnostic']['reason']
            with pytest.raises(ValueError):w.run(base)


def test_detached_launcher_process_really_exits(workflow):
    base=prepared(workflow);_,_,run,marker=workflow
    launcher=subprocess.run([sys.executable,'-B','-c','from scripts.dev_workflow import dispatch; import sys; print(dispatch(sys.argv[1]))',str(base)],
        cwd=w.ROOT,capture_output=True,text=True,timeout=5)
    assert launcher.returncode==0,launcher.stderr
    wait_for(lambda:marker.exists() and 'START' in marker.read_text())
    wait_for(lambda:w.status(base)['status']=='COMPLETED',10)
    assert marker.read_text()=='START\nEND\n'
    assert r.read_state(run)['status']=='COMPLETED'


def test_kill_coordinator_active_workload_continues(workflow,monkeypatch,tmp_path):
    task,profile,run,marker=workflow
    # Fresh synthetic plan only; registered immutable plan is never edited.
    replacement=copy.deepcopy(task['plan']);replacement['run_id']='longer'
    replacement['steps'][0]['argv'][-1]='.7'
    newrun=r.prepare(replacement,run.parent)
    task['plan']=replacement;task['inputs']['run'].update(run_id='longer',directory=str(newrun),plan_sha256=r.digest(newrun/'plan.json'))
    task['access']=w.requests(task,profile)
    base=w.prepare(task,profile);w.approve(base,a3.sha(a3.canonical(task)))
    child=subprocess.Popen([sys.executable,'-B','-m','scripts.dev_workflow','start',str(base)],cwd=w.ROOT,
        stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,start_new_session=True)
    wait_for(lambda:marker.exists() and marker.read_text()=='START\n')
    child.kill();assert child.wait(timeout=3)==-signal.SIGKILL
    wait_for(lambda:marker.read_text().endswith('END\n'))
    wait_for(lambda:r.read_state(newrun)['status'] in r.TERMINAL)
    before=a3.inventory(newrun)
    assert w.run(base,continuing=True)['status']=='COMPLETED'
    assert a3.inventory(newrun)==before and marker.read_text()=='START\nEND\n'


def test_attach_terminal_never_dispatches(workflow,monkeypatch):
    task,profile,run,marker=workflow
    r.execute(run);directory,_=a3.generate(run,check=True)
    task['mode']='attach-terminal';task['recovery']['report_generation']=False
    task['inputs']['report']=profiles.bind_report(str(run),str(directory),'2',{k:task['access'][k] for k in ('runs','files')})
    before=a3.inventory(run);base=prepared(workflow)
    monkeypatch.setattr(w,'launch_execution',lambda c:pytest.fail('Attach dispatched A2'))
    assert w.run(base)['status']=='COMPLETED'
    assert a3.inventory(run)==before and marker.read_text()=='START\nEND\n'
    assert not (base/'dispatch.json').exists()


@pytest.mark.parametrize('stage',['prepare','build'])
def test_changed_report_source_before_packaging(workflow,stage,monkeypatch):
    base=prepared(workflow);_,_,run,_=workflow
    def boundary(point,base):
        if point=='before_'+stage:(run/'steps/one.stdout').write_text('changed after resolver')
    monkeypatch.setattr(w,'_boundary',boundary)
    result=w.run(base)
    assert result['status']=='BLOCKED',result
    assert 'changed' in str(result).lower() or 'mismatch' in str(result).lower()
    assert not list(Path(workflow[0]['outputs']['packages_root']).glob('*/package.zip'))


def test_unapproved_material_change_blocks_build(workflow,monkeypatch):
    base=prepared(workflow)
    source=Path(workflow[0]['inputs']['inputs']['reproduction']['path'])
    def boundary(point,base):
        if point=='before_build':source.write_text('not approved')
    monkeypatch.setattr(w,'_boundary',boundary)
    assert w.run(base)['status']=='BLOCKED'


def test_malformed_and_partial_ledger_preserved(workflow):
    base=prepared(workflow);original=(base/'events.jsonl').read_bytes()
    (base/'events.jsonl').write_bytes(original[:-1]);before=(base/'events.jsonl').read_bytes()
    with pytest.raises(ValueError,match='Partial ledger'):w.status(base)
    with pytest.raises(ValueError,match='Partial ledger'):w.run(base,continuing=True)
    assert (base/'events.jsonl').read_bytes()==before


def test_corrupt_index_rebuilt_only_by_explicit_continue(workflow):
    base=prepared(workflow);(base/'state.json').write_text('{broken')
    with pytest.raises(ValueError):w.status(base)
    assert w.run(base,continuing=True)['status']=='WAITING'
    assert any(p.read_bytes()==b'{broken' for p in (base/'index-observations').iterdir())
    assert not workflow[3].exists()


def test_unknown_or_foreign_worker_identity_no_signal(workflow,monkeypatch):
    base=prepared(workflow);c=w.context(base);operation='reporting-pending'
    store.append(base,'intent',dict(stage='reporting',operation=operation,kind='mechanical'))
    store.new(base,'operations/'+operation+'.claim.json',dict(task_sha256=c['digest'],operation=operation,
        identity=dict(r.host(),process=None),utc=r.utc()))
    monkeypatch.setattr(r,'signal_group',lambda *a:pytest.fail('Unconfirmed signal'))
    with pytest.raises(w.Waiting,match='UNKNOWN'):w.operation(c,'reporting')


def test_execution_wait_timeout_does_not_cancel(workflow):
    task,profile,run,marker=workflow;task['limits']['execution']=.001
    base=prepared(workflow)
    result=w.run(base)
    assert result['status']=='WAITING' and 'not cancelled' in result['diagnostic']['reason']
    wait_for(lambda:marker.exists() and marker.read_text().endswith('END\n'))
    wait_for(lambda:r.read_state(run)['status'] in r.TERMINAL)
    assert w.run(base,continuing=True)['status']=='COMPLETED'
    assert marker.read_text()=='START\nEND\n'


def test_partial_report_preserved_diagnostic_package(workflow):
    task,profile,run,marker=workflow
    r.execute(run);directory,_=a3.generate(run,check=True);(directory/'COMPLETE.json').unlink()
    task['mode']='attach-terminal'  # Explicit current/missing report rule permits diagnostic fallback.
    before={p.name:p.read_bytes() for p in directory.iterdir()}
    base=prepared(workflow)
    assert w.run(base)['status']=='COMPLETED'
    data=final_data(base)
    assert data['reporting']['status']=='ERROR' and data['resolver']['status']=='DIAGNOSTIC'
    assert data['verify']['data']['cli_exit']==3
    assert data['verify']['data']['raw']['checks']['Completeness']['status']=='FAILED'
    assert {p.name:p.read_bytes() for p in directory.iterdir()}==before


def test_worker_initialization_failure_is_durable(workflow,monkeypatch):
    base=prepared(workflow)
    source=Path(workflow[0]['inputs']['inputs']['reproduction']['path'])
    def boundary(point,base):
        if point=='before_prepare':source.write_text('changed after stage intent')
    monkeypatch.setattr(w,'_boundary',boundary)
    assert w.run(base)['status']=='BLOCKED'
    assert 'Approved input bytes changed' in final_data(base)['prepare']['error']['reason']


def test_stage_limit_includes_initialization(workflow,monkeypatch):
    task,profile,_,_=workflow;task['limits']['reporting']=.02
    base=prepared(workflow);c=w.context(base);operation='reporting-deadline'
    store.new(base,'operations/'+operation+'.json',dict(schema=store.STAGE,task_sha256=c['digest'],operation=operation,stage='reporting'))
    store.append(base,'intent',dict(stage='reporting',operation=operation,kind='mechanical'))
    monkeypatch.setattr(w,'context',lambda base:time.sleep(1))
    w.worker(base,operation)
    outcome=store.read(base/('operations/'+operation+'.result.json'))
    assert outcome['status']=='ERROR' and outcome['error']['reason']=='STAGE_TIMEOUT'


@pytest.mark.parametrize('negative',[False,True])
def test_real_pytest_positive_and_fail(workflow,negative):
    task,profile,run,marker=workflow;repo=Path(task['plan']['snapshot']['repo'])
    (repo/'README.md').write_text('# Synthetic documentation\n')
    (repo/'test_documentation.py').write_text('from pathlib import Path\ndef test_readme():\n    assert Path("README.md").is_file()\n'+
        ('def test_negative():\n    assert False, "intentional A7.2 criterion failure"\n' if negative else ''))
    subprocess.run(['git','-C',str(repo),'add','.'],check=True)
    subprocess.run(['git','-C',str(repo),'commit','-qm','actual pytest fixture'],check=True)
    plan=copy.deepcopy(task['plan']);plan['run_id']='pytest-fixture'
    plan['snapshot'].update(sha=r.git(repo,'rev-parse','HEAD'),tree=r.git(repo,'rev-parse','HEAD^{tree}'))
    step=plan['steps'][0];step.update(argv=[sys.executable,'-B','-m','pytest','-q','-p','no:cacheprovider','test_documentation.py','--junitxml={run_dir}/artifacts/tests.xml'],timeout=10)
    step['producer'].update(name='pytest',version=pytest.__version__,kind='pytest-junit',junit='artifacts/tests.xml')
    step['expected_artifacts']=[dict(path='artifacts/tests.xml',required=True,format='JUnit XML',sha256=None)];plan['timeout']=15
    run=r.prepare(plan,run.parent);task['plan']=plan;task['inputs']['run'].update(run_id=run.name,directory=str(run),plan_sha256=r.digest(run/'plan.json'))
    task['access']=w.requests(task,profile)
    base=w.prepare(task,profile);w.approve(base,a3.sha(a3.canonical(task)))
    assert w.run(base)['status']=='COMPLETED'
    data=final_data(base);directory=Path(data['reporting']['data']['binding']['directory'])
    receipt=store.read(directory/'receipt.json')
    assert receipt['execution']['status']=='COMPLETED' and receipt['steps'][0]['normalized']['counts']['failed']==int(negative)
    assert receipt['steps'][0]['normalized']['status']==('FAIL' if negative else 'PASS')
    assert data['verify']['data']['raw']['checks']['Provenance']['status']=='CONSISTENT'
    assert data['verify']['data']['raw']['Authenticity']['status']=='UNVERIFIED'


@pytest.mark.parametrize('outcome',['FAILED','BLOCKED','INTERRUPTED'])
def test_negative_terminal_execution_attach(workflow,outcome):
    task,profile,oldrun,marker=workflow
    plan=copy.deepcopy(task['plan']);plan['run_id']='terminal-'+outcome.lower()
    if outcome=='FAILED':plan['steps'][0]['argv']=[sys.executable,'-B','-c','raise SystemExit(3)']
    if outcome=='BLOCKED':plan['resources']={'ram_bytes':1}
    if outcome=='INTERRUPTED':plan['steps'][0]['timeout']=.01
    run=r.prepare(plan,oldrun.parent);assert r.execute(run)['status']==outcome
    task['mode']='attach-terminal';task['plan']=plan
    task['inputs']['run'].update(run_id=run.name,directory=str(run),plan_sha256=r.digest(run/'plan.json'));task['access']=w.requests(task,profile)
    before=a3.inventory(run);base=prepared(workflow)
    assert w.run(base)['status']=='COMPLETED'
    assert final_data(base)['execution']['data']['saved_state']['status']==outcome
    assert a3.inventory(run)==before


def test_partial_package_preserved_no_new_id(workflow,monkeypatch,tmp_path):
    base=prepared(workflow)
    helper=tmp_path/'partial-build.py'
    helper.write_text('''import sys
sys.path.insert(0,sys.argv[1])
from scripts import dev_workflow as w,dev_package as a4
original=a4.runner.exclusive
def fault(path,data):
    original(path,data)
    if 'documentary' in path.parts:raise OSError('Synthetic interrupted documentary write')
a4.runner.exclusive=fault
w.worker(sys.argv[2],sys.argv[3])
''')
    original=subprocess.Popen
    def launch(argv,**kw):
        if len(argv)>6 and argv[3]=='scripts.dev_workflow' and argv[4]=='_worker' and argv[6].startswith('build-'):
            argv=[sys.executable,'-B',str(helper),str(w.ROOT),argv[5],argv[6]]
        return original(argv,**kw)
    monkeypatch.setattr(subprocess,'Popen',launch)
    assert w.run(base)['status']=='BLOCKED'
    data=final_data(base);assert data['reporting']['status']=='DONE' and data['resolver']['status']=='DONE'
    package=Path(data['prepare']['data']['directory']);assert (package/'documentary').is_dir() and not (package/'BUILD_COMPLETE.json').exists()
    before={str(p.relative_to(package)):r.digest(p) for p in package.rglob('*') if p.is_file()}
    monkeypatch.setattr(subprocess,'Popen',original)
    assert w.run(base,continuing=True)['status']=='BLOCKED'
    assert before=={str(p.relative_to(package)):r.digest(p) for p in package.rglob('*') if p.is_file()}
    assert len([p for p in package.parent.iterdir() if p.is_dir()])==1


def test_verification_failure_is_delivered_without_false_ready(workflow,monkeypatch):
    base=prepared(workflow)
    def boundary(point,base):
        if point=='before_verify':
            package=Path(final_data(base)['build']['data']['zip']);package.write_bytes(b'broken ZIP')
    monkeypatch.setattr(w,'_boundary',boundary)
    assert w.run(base)['status']=='COMPLETED'
    result=final_data(base)['verify']['data']
    assert result['cli_exit']==3 and result['raw']['checks']['Integrity']['status']=='FAILED'
    assert result['target_binding']=='MISMATCH' and not result['readiness']
    completion=w.status(base)['completion'];done=store.read(base/completion['record'])
    assert not done['package']['ready'] and done['next_actions']


def test_foreign_worker_identity_is_observed_not_signalled(workflow,monkeypatch):
    base=prepared(workflow);c=w.context(base);operation='reporting-foreign'
    child=subprocess.Popen([sys.executable,'-B','-c','import time;time.sleep(2)'],start_new_session=True)
    try:
        store.append(base,'intent',dict(stage='reporting',operation=operation,kind='mechanical'))
        store.new(base,'operations/'+operation+'.claim.json',dict(task_sha256=c['digest'],operation=operation,identity=r.identity(child.pid),utc=r.utc()))
        monkeypatch.setattr(r,'signal_group',lambda *a:pytest.fail('Foreign process signalled'))
        with pytest.raises(w.Waiting,match='UNKNOWN'):w.operation(c,'reporting')
        assert child.poll() is None
    finally:child.terminate();child.wait(timeout=3)


def test_exact_attach_cannot_generate_or_substitute(workflow):
    task,profile,run,marker=workflow;r.execute(run);directory,_=a3.generate(run,check=True)
    task['mode']='attach-terminal';task['recovery']['report_generation']=False
    scope={k:task['access'][k] for k in ('runs','files')}
    task['inputs']['report']=profiles.bind_report(str(run),str(directory),'2',scope)
    task['inputs']['report']['receipt_sha256']='0'*64
    base=prepared(workflow);before={p.name:p.read_bytes() for p in directory.iterdir()}
    assert w.run(base)['status']=='BLOCKED'
    assert {p.name:p.read_bytes() for p in directory.iterdir()}==before
    assert not Path(task['outputs']['packages_root']).exists()


def test_approval_schema_rejects_extra_fields(workflow):
    base=prepared(workflow)
    approval=store.read(base/'approval.json');approval['auto_retry']=True
    (base/'approval.json').write_bytes(a3.canonical(approval))
    with pytest.raises(ValueError):w.run(base)


def test_changed_plan_and_unsafe_run_no_dispatch(workflow):
    task,profile,run,marker=workflow;base=prepared(workflow)
    plan=store.read(run/'plan.json');plan['stage']='changed'
    (run/'plan.json').write_bytes(a3.canonical(plan))
    with pytest.raises(ValueError,match='Changed plan'):w.run(base)
    assert not marker.exists()


def test_completed_a4_plan_mismatch_blocks_build(workflow,monkeypatch):
    base=prepared(workflow)
    def boundary(point,base):
        if point=='after_prepare':
            # At this fault seam the outcome file exists but has not reached the ledger.
            path=next((Path(workflow[0]['outputs']['packages_root'])).glob('*/plan.json'))
            plan=store.read(path);plan['required_roles'].append('unapproved-role')
            path.write_bytes(a3.canonical(plan));path.with_name('plan.sha256').write_text(r.digest(path)+'\n')
    monkeypatch.setattr(w,'_boundary',boundary)
    assert w.run(base)['status']=='BLOCKED'
    assert not list(Path(workflow[0]['outputs']['packages_root']).glob('*/package.zip'))



def test_two_real_coordinators_cannot_dispatch_twice(workflow):
    base=prepared(workflow)
    children=[subprocess.Popen([sys.executable,'-B','-m','scripts.dev_workflow','start',str(base)],cwd=w.ROOT,
        stdout=subprocess.DEVNULL,stderr=subprocess.PIPE) for _ in range(2)]
    codes=[p.communicate(timeout=10)[1] for p in children]
    assert sorted(p.returncode for p in children)==[0,2],codes
    assert workflow[3].read_text()=='START\nEND\n'


def test_attach_missing_report_generation_and_busy(workflow):
    task,profile,run,marker=workflow
    r._execute(run)  # New terminal sources; automatic A3 deliberately never called.
    task['mode']='attach-terminal';base=prepared(workflow);before=a3.inventory(run)
    with r.lock(run):
        state=w.run(base)
    assert state['status']=='WAITING'
    assert len(list((base/'operations').glob('reporting-*.result.json')))==1
    assert w.run(base,continuing=True)['status']=='COMPLETED'
    assert a3.inventory(run)==before and marker.read_text()=='START\nEND\n'
    assert not (base/'dispatch.json').exists()


def test_normalization_policy_never_substituted(workflow):
    workflow[0]['inputs']['report']['normalization']='1'
    base=prepared(workflow)
    assert w.run(base)['status']=='BLOCKED'
    assert not (workflow[2]/'reports/dev-validation-1').exists()
    assert 'A4_NORMALIZATION_INCOMPATIBLE' in str(final_data(base)['reporting'])


def test_legacy_attach_normalization_one(workflow):
    task,profile,run,marker=workflow;r._execute(run)
    (run/'lifecycle.json').unlink();(run/'execution.json').unlink()
    for suffix in ('launch','gate','permit','released'):(run/f'steps/one.{suffix}.json').unlink(missing_ok=True)
    terminal=store.read(run/'terminal.json')
    for key in ('schema','run_id','plan_sha256'):terminal.pop(key)
    (run/'terminal.json').write_bytes(a3.canonical(terminal))
    directory,_=a3.generate(run,version='1')
    task['mode']='attach-terminal';task['recovery']['report_generation']=False
    task['inputs']['report']=profiles.bind_report(str(run),str(directory),'1',{k:task['access'][k] for k in ('runs','files')})
    base=prepared(workflow);before=a3.inventory(run)
    assert w.run(base)['status']=='COMPLETED'
    assert final_data(base)['reporting']['data']['binding']['normalization']=='1'
    assert a3.inventory(run)==before



def test_validation_guard_has_finite_limit(workflow,monkeypatch):
    task,_,_,marker=workflow;task['limits']['validation']=.02;base=prepared(workflow)
    monkeypatch.setattr(w,'context',lambda base:time.sleep(1))
    with pytest.raises(ValueError,match='VALIDATION_TIMEOUT'):w.run(base)
    assert not marker.exists() and list((base/'refusals').glob('*.json'))


@pytest.mark.parametrize('broad',['/',str(Path.home()/'ANIMA-Evidence')])
def test_unused_broad_repository_grant_is_rejected(workflow,broad):
    task,profile,run,marker=workflow;base=prepared(workflow,False)
    grants=copy.deepcopy(task['access']);grants['repositories'].append(broad)
    with pytest.raises(ValueError,match='exact selected repository'):
        w.approve(base,a3.sha(a3.canonical(task)),grants)
    assert not (base/'approval.json').exists() and not marker.exists()
