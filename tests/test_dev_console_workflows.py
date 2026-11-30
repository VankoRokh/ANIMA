"""A7.4 service and real Tk/CLI integration over new, owned synthetic workflows."""
from dataclasses import asdict,replace
import copy
import json
import os
from pathlib import Path
import subprocess
import sys
import time
from types import SimpleNamespace
from unittest.mock import Mock

import pytest
from scripts import dev_workflow as w,dev_workflow_records as rec,dev_report as a3,dev_runner as r
from scripts.dev_console import workflows as api,settings as cfg
from tests.test_dev_workflow import workflow
from tests.test_dev_runner import setup


@pytest.fixture
def task(workflow):
    old,profile,run,marker=workflow
    task=w.make_task(old['workflow_id'],old['title'],old['inputs'],old['plan'],profile,workflow_root=old['outputs']['workflow_root'],packages_root=old['outputs']['packages_root'])
    base=w.prepare(task,profile)
    settings=replace(cfg.defaults(w.ROOT),workflows_root=str(base.parent),runs_root=str(run.parent),packages_root=task['outputs']['packages_root'],python_executable=sys.executable)
    return settings,task,base,run,marker


def test_settings_compatible_readonly(tmp_path):
    current=cfg.defaults();raw=asdict(current);raw.pop('workflows_root');raw['evidence_root']=str(tmp_path/'evidence');file=tmp_path/'settings.json';file.write_text(json.dumps(raw));before=file.read_bytes()
    assert cfg.load(file).workflows_root==str(tmp_path/'evidence/workflows') and file.read_bytes()==before
    raw['workflows_root']=False
    with pytest.raises(cfg.SettingsError):cfg.validate(raw)


def test_bounded_discovery_pagination_diagnostics(task):
    settings,_,base,_,_=task
    (base.parent/'partial').mkdir();(base.parent/'partial/state.json').write_text('{}')
    (base.parent/'unregistered').mkdir();settings=replace(settings,page_limit=1)
    rows=api.index(settings,limit=2);assert rows['partial'] and rows['more'] and rows['indexed']==2
    assert api.index(settings,page=1,limit=2)['rows'][0]['status']=='PARTIAL'
    assert api.index(settings,status='PREPARED')['matched']==1
    assert api.index(settings,query=base.name)['rows'][0]['id']==base.name
    (base/'task.json').write_text('{broken')
    assert api.observe(settings,base)['status']=='CORRUPT'


def test_unsupported_and_exact_paths(task,tmp_path):
    settings,_,base,_,_=task;raw=rec.read(base/'task.json');raw['schema']='unsupported';(base/'task.json').write_bytes(a3.canonical(raw))
    assert api.index(settings)['rows'][0]['status'] in ('CORRUPT','UNSUPPORTED')
    with pytest.raises(ValueError):api.inspect(settings,tmp_path)
    link=base.parent/'link';link.symlink_to(base,target_is_directory=True)
    with pytest.raises(ValueError):api.inspect(settings,link)


def test_preview_no_private_reads_or_approval(task,monkeypatch):
    settings,task,base,run,_=task;original=Path.open;private={Path(v['path']) for v in task['inputs']['inputs'].values() if v['path']}
    def guarded(self,*a,**kw):
        assert not self.is_relative_to(run) and self not in private
        return original(self,*a,**kw)
    with monkeypatch.context() as m:
        m.setattr(Path,'open',guarded);item=api.observe(settings,base);token=api.confirmation(settings,item,3)
    assert token.task_sha256==item['preview']['preview']['task_sha256'] and not (base/'approval.json').exists()
    assert item['summary']['status']=='NOT_STARTED'


def test_confirmation_binding_changed_settings_task(task):
    settings,_,base,_,_=task;item=api.observe(settings,base);token=api.confirmation(settings,item,2)
    with pytest.raises(ValueError,match='revision'):api.dispatch(settings,token,3)
    with pytest.raises(ValueError):api.dispatch(replace(settings,page_limit=1),token,2)
    raw=rec.read(base/'task.json');raw['title']='changed';(base/'task.json').write_bytes(a3.canonical(raw))
    with pytest.raises(ValueError):api.dispatch(settings,token,2)
    assert not (base/'approval.json').exists()


@pytest.mark.parametrize('kind',['NOT_STARTED','EXECUTION_PENDING','PENDING','ERROR','PARTIAL','CORRUPT','READY'])
def test_summary_pending_error_partial_corrupt_distinct(task,monkeypatch,kind):
    _,task,base,_,_=task;state=dict(status='PREPARED',stages={})
    if kind=='EXECUTION_PENDING':state['status']='RUNNING'
    if kind=='PENDING':state.update(status='RUNNING',stages=dict(reporting=dict(status='DONE')))
    if kind in ('ERROR','CORRUPT','READY'):
        state['stages']['summary']=dict(status='ERROR' if kind=='ERROR' else 'DONE',record='error.json')
        rec.new(base,'error.json',dict(error=dict(reason='Synthetic registered reporter exception')))
    if kind=='PARTIAL':(base/'summaries/primary').mkdir(parents=True);(base/'summaries/primary/partial').write_text('partial')
    if kind=='CORRUPT':monkeypatch.setattr(api.summary,'view',Mock(side_effect=ValueError('checksum mismatch')))
    if kind=='READY':monkeypatch.setattr(api.summary,'view',Mock(return_value=dict(kind='A3_SUMMARY')))
    result=api.summary_state(base,task,state);assert result['status']==kind
    if kind=='READY':assert result['delivery']=='PENDING'


def test_v1_read_only_no_retrospective(workflow):
    task,profile,run,_=workflow;base=w.prepare(task,profile);settings=replace(cfg.defaults(),workflows_root=str(base.parent))
    item=api.observe(settings,base);assert item['summary']['status']=='LEGACY_NO_SUMMARY'
    with pytest.raises(ValueError,match='v1'):api.confirmation(settings,item,0)
    assert not (base/'summaries').exists()


def test_dispatch_duplicate_and_primary_preservation(task):
    settings,_,base,run,marker=task;item=api.observe(settings,base)
    with pytest.raises((ValueError,OSError)):w.dispatch(base)  # no approval
    assert not marker.exists()
    token=api.confirmation(settings,item,0);result=api.dispatch(settings,token,0);assert result['submission']=='DISPATCHED_NOT_ACCEPTED'
    deadline=time.monotonic()+12
    while time.monotonic()<deadline:
        value=api.observe(settings,base)
        if value['status']=='COMPLETED':break
        time.sleep(.05)
    assert value['status']=='COMPLETED' and value['summary']['status']=='READY'
    assert set(value['state']['stages'])==set(rec.STAGES_V2)
    before=a3.inventory(run);saved=(base/'events.jsonl').read_bytes()
    assert api.observe(settings,base)['state']['delivery']['verification_observation']['raw']['Authenticity']['status']=='UNVERIFIED'
    assert a3.inventory(run)==before and (base/'events.jsonl').read_bytes()==saved
    with pytest.raises(ValueError):api.dispatch(settings,token,0)
    assert marker.read_text()=='START\nEND\n' and api.operation_log(result['operation_log'])['text']


def test_subprocess_startup_failure(task,monkeypatch):
    settings,_,base,_,_=task;token=api.confirmation(settings,api.observe(settings,base),0)
    monkeypatch.setattr(api.subprocess,'Popen',Mock(side_effect=OSError('synthetic startup failure')))
    with pytest.raises(OSError):api.dispatch(settings,token,0)
    assert not (base/'approval.json').exists()


def test_stale_context_and_worker_error():
    from scripts.dev_console.workflow_views import WorkflowViews
    owner=WorkflowViews.__new__(WorkflowViews);panel=SimpleNamespace(token=lambda:('new',),fail=Mock(),enable=Mock(),busy=True,refreshes=0)
    callback=Mock();owner.callbacks={1:(panel,('old',),callback)};owner.deliver(SimpleNamespace(operation_id=1,state='SUCCEEDED',value={}))
    callback.assert_not_called();owner.callbacks={2:(panel,('new',),callback)};owner.deliver(SimpleNamespace(operation_id=2,key='workflow:Испытания:dispatch:1',state='FAILED',error='diagnostic',details='traceback'))
    panel.fail.assert_called_once_with('diagnostic','traceback');assert not panel.busy



def gui_run(argv, timeout, label):
    import uuid
    try:
        result=subprocess.run(argv,capture_output=True,text=True,timeout=timeout)
        data=dict(label=label,input_method=os.environ.get('XMODIFIERS'),timeout=timeout,exit_code=result.returncode,stdout=result.stdout,stderr=result.stderr)
    except subprocess.TimeoutExpired as exc:
        data=dict(label=label,input_method=os.environ.get('XMODIFIERS'),timeout=timeout,exit_code=None,diagnostic='TIMEOUT',stdout=(exc.stdout or b'').decode(errors='replace') if isinstance(exc.stdout,bytes) else exc.stdout,stderr=(exc.stderr or b'').decode(errors='replace') if isinstance(exc.stderr,bytes) else exc.stderr)
        raise
    finally:
        output=os.environ.get('ANIMA_A74_TEST_EVIDENCE')
        if output:
            destination=Path(output)/'gui-observations';destination.mkdir(parents=True,exist_ok=True)
            rec.new(destination,uuid.uuid4().hex+'.json',data)
    return result


GUI_SCRIPT=r'''
import sys,json,time,tkinter as tk
from pathlib import Path
from scripts.dev_console.app import Console
from scripts.dev_console.settings import validate
from tests.gui_audit_driver import click,approve,native_select
from tests.gui_workflow_capture import wait_for
from scripts import dev_workflow as w,dev_workflow_records as rec,dev_report as a3
settings=validate(json.loads(sys.argv[1]));directory=sys.argv[2];action=sys.argv[3]
print('GUI startup',time.monotonic(),flush=True)
r=tk.Tk();app=Console(r,initial_settings=settings,settings_path=Path(sys.argv[4])/'absent.json',strict_callbacks=True)
print('GUI constructed',time.monotonic(),flush=True)
wait_for(r,app,lambda:r.winfo_viewable() and not app.settings_busy and app.overview_count>0 and app.dispatcher.pending==0)
app.show('Испытания');p=app.workflows.panels['Испытания'];wait_for(r,app,lambda:p.table.winfo_viewable() and bool(p.rows) and app.dispatcher.pending==0)
# Exact row selection through actual Treeview, not a controller shortcut.
p.table.see(directory);r.update_idletasks();x,y,width,height=p.table.bbox(directory)
p.table.event_generate('<ButtonPress-1>',x=x+5,y=y+5);p.table.event_generate('<ButtonRelease-1>',x=x+5,y=y+5,state=0x100)
wait_for(r,app,lambda:p.value is not None and app.dispatcher.pending==0)
assert p.directory==directory and p.value['summary']['status']=='NOT_STARTED'
assert p.result_fields['Тесты'].get().startswith('Неизвестно')
# Cancellation and scope disclosure use a real modal dialog and pointer gesture.
approve(r,'Запуск workflow',accept=action!='cancel');click(p.buttons['start'])
if action=='cancel':
 wait_for(r,app,lambda:app.dispatcher.pending==0)
 assert not (Path(directory)/'approval.json').exists()
 app.close();sys.exit(app.exit_code)
wait_for(r,app,lambda:bool(p.log))
if action=='close':
 run=Path(rec.read(Path(directory)/'task.json')['inputs']['run']['directory']);marker=Path(sys.argv[5])
 wait_for(r,app,lambda:marker.exists())
 assert 'END' not in marker.read_text(),'Workload completed before GUI close; invalid independence observation'
 app.close();sys.exit(app.exit_code)
wait_for(r,app,lambda:p.value and p.value['status'] in ('COMPLETED','BLOCKED'),seconds=10)
assert p.value['summary']['status']=='READY',p.notice.get()
assert p.result_fields['Тесты'].get() and p.result_fields['Исполнение'].get().startswith('COMPLETED')
if action=='negative':
 assert p.value['summary']['payload']['testcase_counts']['failed']==1 and 'ТРЕБУЕТ ВНИМАНИЯ' in p.result_fields['Проблемы'].get()
# Manual panes still exist; exact workflow report is chosen, not first report.
p.open_report();wait_for(r,app,lambda:app.browser.current is not None)
assert app.mode_tabs['Отчёты'].index('current')==1
expected=p.value['state']['delivery']['exact_report']['directory'];assert str(Path(app.browser.directory)/app.browser.choice.get())==expected
app.close();sys.exit(app.exit_code)
'''


@pytest.mark.parametrize('action',['cancel','complete','negative','close'])
def test_real_gui_workflow(task,tmp_path,action):
    if not os.environ.get('DISPLAY'):pytest.skip('Desktop unavailable')
    settings,task,base,run,marker=task
    if action=='negative':
        repo=Path(task['plan']['snapshot']['repo']);(repo/'test_negative.py').write_text('def test_negative():\n    assert False, "intentional GUI criterion failure"\n')
        for args in [('add','.'),('commit','-qm','GUI negative fixture')]:subprocess.run(['git','-C',str(repo),*args],check=True)
        plan=copy.deepcopy(task['plan']);plan['run_id']='negative-gui';plan['snapshot'].update(sha=r.git(repo,'rev-parse','HEAD'),tree=r.git(repo,'rev-parse','HEAD^{tree}'));plan['timeout']=15
        step=plan['steps'][0];step.update(argv=[sys.executable,'-B','-m','pytest','-q','-p','no:cacheprovider','test_negative.py','--junitxml={run_dir}/artifacts/tests.xml'],timeout=10,expected_artifacts=[dict(path='artifacts/tests.xml',required=True,format='JUnit XML',sha256=None)]);step['producer'].update(kind='pytest-junit',junit='artifacts/tests.xml')
        run=r.prepare(plan,run.parent);data=copy.deepcopy(task['inputs']);data['run'].update(run_id=run.name,directory=str(run),plan_sha256=r.digest(run/'plan.json'))
        profile=rec.read(base/'profile.json');task=w.make_task('negative-task','Negative GUI pytest',data,plan,profile,workflow_root=base.parent,packages_root=settings.packages_root);base=w.prepare(task,profile)
    if action=='close':
        # Separate PREPARED run: original fixture is not rewritten.
        plan=copy.deepcopy(task['plan']);plan['run_id']='detached-gui';plan['steps'][0]['argv'][-1]='2';plan['steps'][0]['timeout']=4;plan['timeout']=6
        run=r.prepare(plan,run.parent);data=copy.deepcopy(task['inputs']);data['run'].update(run_id=run.name,directory=str(run),plan_sha256=r.digest(run/'plan.json'))
        profile=rec.read(base/'profile.json');task=w.make_task('detached-task','Detached GUI synthetic',data,plan,profile,workflow_root=base.parent,packages_root=settings.packages_root);base=w.prepare(task,profile)
    result=gui_run([sys.executable,'-B','-c',GUI_SCRIPT,json.dumps(asdict(settings)),str(base),action,str(tmp_path),str(marker)],25,'workflow-'+action)
    assert result.returncode==0,result.stdout+result.stderr
    if action=='close':
        assert marker.read_text().startswith('START') and 'END' not in marker.read_text(), 'Workload must remain active after actual GUI process exit'
        deadline=time.monotonic()+10
        while time.monotonic()<deadline:
            state=api.observe(settings,base)
            if state['status']=='COMPLETED':break
            time.sleep(.05)
        assert state['status']=='COMPLETED' and marker.read_text()=='START\nEND\n'
        # Reopen actual GUI process, recovering selection from registered records.
        script=r'''
import sys,json,time,tkinter as tk
from pathlib import Path
from scripts.dev_console.app import Console
from scripts.dev_console.settings import validate
from tests.gui_workflow_capture import wait_for
r=tk.Tk();app=Console(r,initial_settings=validate(json.loads(sys.argv[1])),settings_path=Path(sys.argv[2]).parent/'absent',strict_callbacks=True)
wait_for(r,app,lambda:not app.settings_busy and app.overview_count>0 and r.winfo_viewable())
app.open_workflow(sys.argv[2],'Отчёты');p=app.workflows.panels['Отчёты'];wait_for(r,app,lambda:p.value is not None)
assert p.value['status']=='COMPLETED' and p.value['summary']['status']=='READY'
assert p.value['state']['delivery']['package_record']['ready'];app.close();sys.exit(app.exit_code)
'''
        before=a3.inventory(run);reopened=gui_run([sys.executable,'-B','-c',script,json.dumps(asdict(settings)),str(base)],12,'reopen')
        assert reopened.returncode==0,reopened.stdout+reopened.stderr
        assert a3.inventory(run)==before and len([e for e in rec.ledger(base) if e['type']=='intent' and e['payload']['kind']=='dispatch'])==1


def test_queued_stale_operation_never_runs():
    from scripts.dev_console.workflow_views import WorkflowViews
    owner=WorkflowViews.__new__(WorkflowViews);queued=[];owner.callbacks={};owner.app=SimpleNamespace(revision=1,dispatcher=SimpleNamespace(submit=lambda *args:queued.append(args[2]) or 1))
    state=[1];panel=SimpleNamespace(token=lambda:(state[0],),section='Испытания',generation=1)
    work=Mock();owner.task(panel,'dispatch',work,Mock());state[0]=2
    with pytest.raises(ValueError,match='Stale'):queued[0]()
    work.assert_not_called()


def test_summary_stage_failure_package_failure_historical_gui(task,tmp_path,monkeypatch):
    if not os.environ.get('DISPLAY'):pytest.skip('Desktop unavailable')
    settings,task,base,run,_=task;w.approve(base,a3.sha(a3.canonical(task)))
    def fail(point,base):
        if point=='before_build':raise ValueError('Synthetic package failure after primary summary')
    monkeypatch.setattr(w,'_boundary',fail);assert w.run(base)['status']=='BLOCKED'
    before={str(p.relative_to(base)):p.read_bytes() for p in base.rglob('*') if p.is_file()};primary=a3.inventory(run)
    script=r'''
import json,sys,tkinter as tk
from pathlib import Path
from scripts.dev_console.app import Console
from scripts.dev_console.settings import validate
from tests.gui_workflow_capture import wait_for
from scripts import dev_package as a4,dev_report as a3
r=tk.Tk();app=Console(r,initial_settings=validate(json.loads(sys.argv[1])),settings_path=Path(sys.argv[2]).parent/'absent',strict_callbacks=True)
wait_for(r,app,lambda:not app.settings_busy and app.overview_count>0 and r.winfo_viewable())
def forbidden(*a,**k):raise AssertionError('Navigation performed backend generation/verification')
a3.generate=forbidden;a4.verify=forbidden
app.open_workflow(sys.argv[2],'История');p=app.workflows.panels['История'];wait_for(r,app,lambda:p.value is not None)
assert p.value['status']=='BLOCKED' and p.value['summary']['status']=='READY'
assert p.value['summary']['payload']['delivery']['packaging_state']=='NOT_BUILT'
assert 'UNKNOWN' in p.result_fields['Критерии'].get()
# Different sections retain independent exact selections and reveal manual tools explicitly.
app.open_workflow(sys.argv[2],'Отчёты');q=app.workflows.panels['Отчёты'];wait_for(r,app,lambda:q.value is not None)
assert p.directory==q.directory and p is not q
q.generation+=1;assert p.value is not None
for name in app.mode_tabs:
 app.show_manual(name);r.update_idletasks();assert app.manual_views[name].winfo_viewable()
app.close();sys.exit(app.exit_code)
'''
    result=gui_run([sys.executable,'-B','-c',script,json.dumps(asdict(settings)),str(base)],15,'historical-package-failure')
    assert result.returncode==0,result.stdout+result.stderr
    assert before=={str(p.relative_to(base)):p.read_bytes() for p in base.rglob('*') if p.is_file()} and a3.inventory(run)==primary


def test_actual_selection_change_while_worker_pending(task,tmp_path):
    if not os.environ.get('DISPLAY'):pytest.skip('Desktop unavailable')
    settings,task,base,_,_=task;other=copy.deepcopy(task);other['workflow_id']='other';other['inputs']['package_id']='other-package';b=w.prepare(other,rec.read(base/'profile.json'))
    script=r'''
import sys,json,time,tkinter as tk
from pathlib import Path
from scripts.dev_console.app import Console
from scripts.dev_console.settings import validate
from scripts.dev_console import workflows as api
from tests.gui_workflow_capture import wait_for
r=tk.Tk();app=Console(r,initial_settings=validate(json.loads(sys.argv[1])),settings_path=Path(sys.argv[2]).parent/'absent',strict_callbacks=True);wait_for(r,app,lambda:not app.settings_busy and app.overview_count>0 and r.winfo_viewable())
original=api.observe
def delayed(settings,path):time.sleep(.15);return original(settings,path)
api.observe=delayed
app.open_workflow(sys.argv[2]);p=app.workflows.panels['Испытания'];p.open(sys.argv[3])
wait_for(r,app,lambda:p.value is not None);assert p.value['directory']==sys.argv[3] and p.directory==sys.argv[3]
assert p.value['preview']['preview']['task']['workflow_id']=='other'
app.open_workflow(sys.argv[2],'Процессы');q=app.workflows.panels['Процессы'];wait_for(r,app,lambda:q.value is not None)
assert q.directory==sys.argv[2] and p.directory==sys.argv[3]
# An older index refresh cannot overwrite the selected observation's row.
row=next(v for v in api.index(app.settings)['rows'] if v['directory']==q.directory);row['status']='STALE'
q.show_index(dict(rows=[row],scope='Synthetic older index',matched=1,indexed=1,page=0,partial=False,more=False))
assert q.table.item(q.directory,'values')[2]==q.value['status']
app.close();sys.exit(app.exit_code)
'''
    result=gui_run([sys.executable,'-B','-c',script,json.dumps(asdict(settings)),str(base),str(b)],15,'selection')
    assert result.returncode==0,result.stdout+result.stderr


def test_full_queue_defers_only_latest_read():
    import threading
    from scripts.dev_console.tasks import Dispatcher
    from scripts.dev_console.workflow_views import WorkflowViews
    dispatcher=Dispatcher();gate=threading.Event()
    try:
        for i in range(4):assert dispatcher.submit('held-'+str(i),1,lambda:gate.wait(1)) is not None
        app=SimpleNamespace(revision=1,current_section='Испытания',dispatcher=dispatcher,mode_tabs={'Испытания':SimpleNamespace(index=lambda name:0)})
        owner=WorkflowViews.__new__(WorkflowViews);owner.app=app;owner.callbacks={}
        panel=SimpleNamespace(section='Испытания',generation=1,token=lambda:(1,1,'exact-B'),needs_observation=False,enable=Mock(),notice=Mock(),busy=False)
        executed=Mock(return_value='exact-B');callback=Mock()
        panel.observe=lambda:owner.task(panel,'observe',executed,callback);owner.panels={'Испытания':panel}
        panel.observe();assert panel.needs_observation and not executed.called
        gate.set();deadline=time.monotonic()+1
        while dispatcher.pending and time.monotonic()<deadline:dispatcher.drain(1);time.sleep(.005)
        assert not dispatcher.pending
        owner.flush_reads();assert not panel.needs_observation
        while time.monotonic()<deadline:
            values=dispatcher.drain(1)
            if values:
                for value in values:owner.deliver(value)
                break
            time.sleep(.005)
        callback.assert_called_once_with('exact-B');executed.assert_called_once()
        owner.flush_reads();assert not dispatcher.pending  # no tight polling/retry
    finally:gate.set();dispatcher.close()
