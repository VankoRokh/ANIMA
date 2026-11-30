"""GUI adapter tests, backend A4 matrix остаётся в test_dev_package."""
from dataclasses import replace
from pathlib import Path
import copy
import json
import pytest
from tests.test_dev_package import spec
from tests.test_dev_console_execution import setup
from scripts.dev_console.settings import defaults
from scripts.dev_console import packaging as a
from scripts import dev_runner as r
from scripts import dev_report


@pytest.fixture
def settings(tmp_path):
    return replace(defaults(),packages_root=str(tmp_path/'packages'),evidence_root=str(tmp_path/'evidence'))


def test_prepare_build_verify_index_and_immutable(spec,settings,tmp_path,monkeypatch):
    monkeypatch.setenv('XDG_STATE_HOME',str(tmp_path/'state'))
    item=a.prepare(settings,spec);original=(Path(item['directory'])/'plan.json').read_bytes()
    token=a.confirm(settings,item,2)
    result=a.build(settings,token,2)
    assert result['bytes']>0 and len(result['sha256'])==64
    verified=a.verify(settings,result['zip'])
    assert verified['result']['checks']['Integrity']['status']=='MATCHED'
    assert verified['result']['Authenticity']['status']=='UNVERIFIED'
    assert a.open_plan(settings,item['directory'])['last_verification']['overall']=='TECHNICAL_CHECKS_ONLY'
    assert a.index(settings)[0][0]['state']=='COMPLETE_RECORDED_UNVERIFIED'
    assert (Path(item['directory'])/'plan.json').read_bytes()==original
    with pytest.raises(FileExistsError):a.prepare(settings,spec)
    assert a.build(settings,token,2)['sha256']==result['sha256']
    with pytest.raises(ValueError,match='Stale'):a.build(settings,token,3)
    with pytest.raises(ValueError):a.build(replace(settings,page_limit=2),token,2)
    assert a.verify(settings,Path(result['zip']).parent/'documentary')['result']==verified['result']


def test_external_missing_roles_corrupt_and_partial(spec,settings,tmp_path):
    spec['materials'][0]['mode']='EXTERNAL'
    spec['required_roles'].append('previous-independent-report')
    spec['materials'].append(a.backend.material('absent',None,'previous-independent-report'))
    item=a.prepare(settings,spec);result=a.build(settings,a.confirm(settings,item,0),0)
    unverified=a.verify(settings,result['zip'],record=False)['result']
    assert unverified['external'][0]['status']=='UNVERIFIED'
    assert unverified['checks']['Completeness']['status']=='FAILED'
    matched=a.verify(settings,result['zip'],allowed_sources=[spec['materials'][0]['source']],record=False)['result']
    assert matched['external'][0]['status']=='MATCHED'
    Path(result['zip']).write_bytes(b'corrupt')
    assert a.verify(settings,result['zip'],record=False)['result']['internal_integrity']['status']=='FAILED'
    (Path(item['directory'])/'BUILD_COMPLETE.json').unlink()
    assert a.open_plan(settings,item['directory'])['state']=='PARTIAL'


def test_pagination_malformed_and_unsupported(spec,settings):
    for i in range(3):
        value=copy.deepcopy(spec);value['package_id']='p'+str(i);a.prepare(settings,value)
    limited=replace(settings,page_limit=2)
    assert len(a.index(limited)[0])==2 and a.index(limited)[1]
    assert len(a.index(limited,2)[0])==1
    base=Path(settings.packages_root)/'bad';base.mkdir();(base/'plan.json').write_text('{broken')
    assert any(row['state']=='MALFORMED' for row in a.index(settings)[0])


def test_concrete_a3_reports_and_snapshots(setup,settings,spec):
    settings_run,plan,tmp=setup;root=settings_run.runs_root
    plan['steps'][0]['argv'][-1]='raise SystemExit(1)'
    base=r.prepare(plan,root);r.execute(base)
    source={str(p.relative_to(base)):p.read_bytes() for p in base.rglob('*') if p.is_file()}
    selected,obj=dev_report.generate(base,check=True)
    assert obj['steps'][0]['normalized']['status']=='FAIL'
    value=a.add_report(spec,'a3',selected,base)
    assert value['snapshots']['candidate']!=value['snapshots']['execution'][0]
    item=a.prepare(settings,value);built=a.build(settings,a.confirm(settings,item,0),0)
    no_allow=a.verify(settings,built['zip'],record=False)['result']
    assert no_allow['report_source_checks'][0]['primary_sources']=='UNVERIFIED'
    allowed=a.verify(settings,built['zip'],allowed_runs=[str(base)],record=False)['result']
    assert allowed['report_source_checks'][0]['primary_sources']=='MATCHED'
    assert source=={str(p.relative_to(base)):p.read_bytes() for p in base.rglob('*') if p.is_file()}
    # Explicit normalization 1 selection is preserved, never replaced by latest v2.
    legacy,_=dev_report.generate(base,version='1')
    another=a.add_report(spec,'legacy',legacy,base)
    assert another['report_selections'][0]['directory']==str(legacy)
    assert a.prepare(replace(settings,packages_root=str(Path(settings.packages_root).parent/'legacy-packages')),another)['plan']['reports'][0]['directory']==str(legacy)


def test_audit_stale_delivery_and_permissions():
    from types import SimpleNamespace
    from unittest.mock import Mock
    from scripts.dev_console.audit_views import AuditViews
    view=AuditViews.__new__(AuditViews);view.app=SimpleNamespace(revision=2,error=Mock());view.generation=3;view.active_operations=1
    callback=Mock();view.callbacks={1:(callback,(2,2),True)}
    view.deliver(SimpleNamespace(operation_id=1,state='SUCCEEDED',value='old'))
    assert view.active_operations==0;callback.assert_not_called()


def test_gui_package_cycle_and_reopen(spec,settings,setup,tmp_path,monkeypatch):
    import os,subprocess,sys
    from dataclasses import asdict
    if not os.environ.get('DISPLAY'):pytest.skip('desktop unavailable')
    run_settings,plan,tmp=setup;settings=replace(settings,runs_root=run_settings.runs_root);base=r.prepare(plan,run_settings.runs_root);r.execute(base)
    report,_=dev_report.generate(base,check=True)
    before={str(p.relative_to(base)):p.read_bytes() for p in base.rglob('*') if p.is_file()}
    env=dict(os.environ,XDG_STATE_HOME=str(tmp_path/'state'))
    script='''
import gc;gc.disable()
import tkinter as tk,json,sys,time
from pathlib import Path
from scripts.dev_console.app import Console
from scripts.dev_console.settings import validate
from tests.gui_audit_driver import click,approve,native_select
root=tk.Tk();app=Console(root,settings_path=Path(sys.argv[2]).parent/'absent-settings',initial_settings=validate(json.loads(sys.argv[1])),strict_callbacks=True)
a=app.audit;app.show_manual('Аудит')
root.update()
def wait(predicate):
 end=time.monotonic()+10
 while not predicate() and not app.closed and time.monotonic()<end:root.update();time.sleep(.01)
 assert not app.closed and predicate(), getattr(app,'details','')
wait(lambda:not app.settings_busy and app.dispatcher.pending==0)
a.load_spec(json.loads(sys.argv[2]));a.add_report(sys.argv[3],sys.argv[4])
wait(lambda:len(a.spec.get('report_selections',[]))==1 and app.dispatcher.pending==0)
approve(root,'Подготовка плана');a.request_prepare();wait(lambda:a.selected is not None and app.dispatcher.pending==0)
approve(root,'Сборка пакета');a.request_build();wait(lambda:a.result is not None and app.dispatcher.pending==0)
a.set_target(a.result['zip']);wait(lambda:bool(a.dependencies) and app.dispatcher.pending==0)
approve(root,'Предоставление доступа');a.grant('runs',sys.argv[3]);approve(root,'Проверка пакета');a.request_verify()
wait(lambda:getattr(a,'last_verification',None) is not None and app.dispatcher.pending==0)
assert a.last_verification['result']['checks']['Integrity']['status']=='MATCHED'
assert a.last_verification['result']['Authenticity']['status']=='UNVERIFIED'
app.close()
'''
    # Settings file locator is unrelated to JSON argument; keep it synthetic.
    script=script.replace("Path(sys.argv[2]).parent/'absent-settings'","Path(sys.argv[3]).parent/'absent-settings'")
    subprocess.run([sys.executable,'-B','-c',script,json.dumps(asdict(settings)),json.dumps(spec),str(base),str(report)],env=env,check=True,timeout=30)
    package=Path(settings.packages_root)/spec['package_id']
    outcome=a.verify(settings,package/'package.zip',allowed_runs=[str(base)],record=False)['result']
    assert outcome['report_source_checks'][0]['primary_sources']=='MATCHED'
    assert before=={str(p.relative_to(base)):p.read_bytes() for p in base.rglob('*') if p.is_file()}
    reopen='''
import tkinter as tk,json,sys,time
from pathlib import Path
from scripts.dev_console.app import Console
from scripts.dev_console.settings import validate
root=tk.Tk();app=Console(root,settings_path=Path(sys.argv[2]).parent/'absent-settings',initial_settings=validate(json.loads(sys.argv[1])),strict_callbacks=True)
from tests.gui_audit_driver import wait_for
wait_for(root,app,lambda:not app.settings_busy and app.dispatcher.pending==0,8)
app.audit.open_plan(sys.argv[2])
wait_for(root,app,lambda:app.audit.selected is not None,8)
assert app.audit.selected['state']=='COMPLETE_RECORDED_UNVERIFIED'
assert app.audit.selected['last_verification'] is not None
app.close()
'''
    subprocess.run([sys.executable,'-B','-c',reopen,json.dumps(asdict(settings)),str(package)],env=env,check=True,timeout=15)


def test_audit_layout_themes(tmp_path,settings):
    import os,subprocess,sys
    from dataclasses import asdict
    if not os.environ.get('DISPLAY'):pytest.skip('desktop unavailable')
    code='''
import gc;gc.disable()
import tkinter as tk,json,sys
from pathlib import Path
from dataclasses import replace
from scripts.dev_console.app import Console
from scripts.dev_console.settings import validate
root=tk.Tk();s=validate(json.loads(sys.argv[1]));app=Console(root,settings_path=Path(sys.argv[2]),initial_settings=s,strict_callbacks=True)
root.update()
for theme in ('light','dark','graphite'):
 for size in ('760x540','900x900','1440x900'):
  root.geometry(size);app._apply(replace(s,theme=theme));app.show_manual('Аудит');root.update_idletasks()
  for index in range(3):app.audit.tabs.select(index);root.update_idletasks()
  assert app.views['Аудит'].winfo_width()>100
app.settings_busy=False;app.close()
'''
    subprocess.run([sys.executable,'-B','-c',code,json.dumps(asdict(settings)),str(tmp_path/'absent')],check=True,timeout=25)


def test_import_and_checksum_guard(spec,settings,tmp_path):
    path=tmp_path/'spec.json';path.write_text(json.dumps(spec))
    imported=a.read(path);assert imported==spec
    item=a.prepare(settings,imported);token=a.confirm(settings,item,0)
    (Path(item['directory'])/'plan.sha256').write_text('changed')
    with pytest.raises(ValueError,match='checksum'):a.build(settings,token,0)


def test_two_execution_snapshots(setup,settings,spec):
    import subprocess
    run_settings,plan,tmp=setup;root=run_settings.runs_root
    first=r.prepare(plan,root);r.execute(first);one,_=dev_report.generate(first,check=True)
    repo=Path(plan['snapshot']['repo']);(repo/'another-source').write_text('new')
    subprocess.run(['git','-C',str(repo),'add','.'],check=True)
    subprocess.run(['git','-C',str(repo),'commit','-qm','second synthetic snapshot'],check=True)
    second_plan=copy.deepcopy(plan);second_plan['run_id']='second';second_plan['snapshot']['sha']=r.git(repo,'rev-parse','HEAD');second_plan['snapshot']['tree']=r.git(repo,'rev-parse','HEAD^{tree}')
    second=r.prepare(second_plan,root);r.execute(second);two,_=dev_report.generate(second,check=True)
    value=a.add_report(spec,'one',one,first);value=a.add_report(value,'two',two,second)
    assert len(value['snapshots']['execution'])==2
    item=a.prepare(settings,value);result=a.build(settings,a.confirm(settings,item,0),0)
    verification=a.verify(settings,result['zip'],allowed_runs=[str(first),str(second)],record=False)['result']
    assert all(row['primary_sources']=='MATCHED' for row in verification['report_source_checks'])


def test_desktop_open_captures_exact_selection(monkeypatch):
    from unittest.mock import Mock
    from scripts.dev_console.audit_views import AuditViews
    view=AuditViews.__new__(AuditViews);view.selected={'directory':'A'};view.task=Mock()
    opener=Mock();monkeypatch.setattr(a,'open_directory',opener)
    view.open_folder();view.selected={'directory':'B'}
    view.task.call_args.args[1]()
    opener.assert_called_once_with('A')
