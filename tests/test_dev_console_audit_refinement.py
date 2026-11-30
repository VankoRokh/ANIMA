"""F01–F12 integration: no backend semantic changes or historical fixtures."""
import copy,json,os,subprocess,sys
from dataclasses import asdict,replace
from pathlib import Path
import pytest
from tests.test_dev_console_packaging import settings
from tests.test_dev_package import spec
from tests.test_dev_console_execution import setup
from scripts.dev_console import packaging as a


def test_classification_nested_roots_and_no_index_hash(spec,settings,monkeypatch):
    root=Path(settings.packages_root);root.mkdir()
    nested=root/'historical';nested.mkdir();(nested/'.anima-package-root').write_text(a.backend.VERSION+'\n')
    item=a.prepare(replace(settings,packages_root=str(nested)),spec)
    other=root/'unregistered';other.mkdir()
    partial=root/'partial';partial.mkdir();(partial/'package.zip').touch()
    unknown=root/'old';unknown.mkdir();(unknown/'plan.json').write_text('{"schema":"old/0"}')
    aggregate=root/'aggregate';aggregate.mkdir()
    for name in ('method.json','results.json'):(aggregate/name).write_text('{}')
    rows,_=a.index(settings);kinds={r['id']:r['state'] for r in rows}
    assert kinds==dict(historical='PACKAGE_ROOT',unregistered='UNREGISTERED',partial='PARTIAL',old='UNSUPPORTED',aggregate='AGGREGATE')
    monkeypatch.setattr(a.backend.runner,'digest',lambda p:pytest.fail('index must not hash ZIP'))
    assert a.index(settings,root=nested)[0][0]['id']==spec['package_id']
    assert a.open_plan(settings,item['directory'])['checksum']==item['checksum']


def test_roles_fields_declarations_are_not_permissions(spec,settings,monkeypatch):
    assert {'package_id','purpose','scope','candidate','reproduction','materials','required_roles'} <= {e.split(':')[0] for e in a.simple_errors(a.draft())}
    spec['report_selections']=[{'id':'x'}]
    assert set(a.role_options(spec))==set(a.backend.GENERATED_ROLES)|{m['role'] for m in spec['materials']}|{'validation-receipt','technical-report','report-completion','execution-plan'}
    spec['report_selections']=[];spec['materials'][0]['mode']='EXTERNAL'
    item=a.prepare(settings,spec);result=a.build(settings,a.confirm(settings,item,0),0)
    monkeypatch.setattr(a.backend.runner,'digest',lambda p:pytest.fail('declarations must not read external bytes'))
    value=a.declarations(result['zip'])
    assert value['external']==[spec['materials'][0]['source']]
    assert not value['runs']


def test_wizard_draft_roles_widgets_and_stale_target(spec,settings,setup,tmp_path):
    if not os.environ.get('DISPLAY'):pytest.skip('desktop unavailable')
    from scripts import dev_runner as r,dev_report
    sr,plan,_=setup;run=r.prepare(plan,sr.runs_root);r.execute(run);report,_=dev_report.generate(run,check=True)
    settings=replace(settings,runs_root=sr.runs_root)
    code=r'''
import gc;gc.disable()
import tkinter as tk,json,sys,time
from pathlib import Path
from scripts.dev_console.app import Console
from scripts.dev_console.settings import validate
from tests.gui_audit_driver import children,click,approve,native_select
root=tk.Tk();app=Console(root,settings_path=Path(sys.argv[4])/'absent',initial_settings=validate(json.loads(sys.argv[1])),strict_callbacks=True)
a=app.audit;app.show_manual('Аудит');a.tabs.select(1)
def wait(p):
 end=time.monotonic()+8
 while not p() and not app.closed and time.monotonic()<end:root.update();time.sleep(.005)
 assert not app.closed and p(),app.details
wait(lambda:not app.settings_busy and app.dispatcher.pending==0)
click(a.next_button);root.update();assert a.wizard_step==0 and 'package_id' in a.notice.get()
value=json.loads(sys.argv[2]);value['materials']=[];value['required_roles']=[]
a.load_spec(value);click(a.next_button);root.update();assert a.wizard_step==1
# Select a registered run via a real native directory dialog, then concrete report via widgets.
native_select(root,sys.argv[3],directory=True)
next(w for w in children(a.steps[1]) if w.winfo_class()=='TButton' and w.cget('text')=='Выбрать run / report…').invoke()
wait(lambda:any(w.winfo_class()=='Toplevel' and w.title()=='Конкретный A3 report' for w in root.winfo_children()))
dialog=next(w for w in root.winfo_children() if w.winfo_class()=='Toplevel' and w.title()=='Конкретный A3 report')
combo=next(w for w in children(dialog) if w.winfo_class()=='TCombobox');combo.current(0)
click(next(w for w in children(dialog) if w.winfo_class()=='TButton'))
wait(lambda:len(a.spec.get('report_selections',[]))==1 and app.dispatcher.pending==0)
assert a.spec['required_roles']==[] # suggestions are never silently mandatory
for role in ('validation-receipt','technical-report'):
 click(next(w for w in a.role_frame.winfo_children() if '('+role+')' in w.cget('text')));root.update()
assert {'validation-receipt','technical-report'}==set(a.spec['required_roles'])
click(a.next_button);root.update();assert a.wizard_step==2
# JSON edits must be explicitly applied/discarded; never silently overwritten.
a.editor.insert('end',' ');root.update();assert a.pending_json
old=a.fields['purpose'].get();a.fields['purpose'].set('ignored?');assert a.fields['purpose'].get()==old
try:a.collect();raise AssertionError('pending JSON accepted')
except ValueError:pass
a.sync_editor();assert json.loads(a.editor.get('1.0','end'))==a.collect()
# Cancel is a real modal gesture; no operation occurs.
approve(root,'Подготовка плана',False);click(a.prepare_button);root.update();assert a.selected is None
approve(root,'Подготовка плана');click(a.prepare_button)
wait(lambda:a.selected is not None and app.dispatcher.pending==0);assert a.wizard_step==3
assert a.rows[int(a.table.selection()[0])]['id']==value['package_id']
click(next(w for w in children(a.steps[3]) if w.winfo_class()=='TButton' and str(w.cget('text')).startswith('Полный immutable')))
root.update();details=next(w for w in root.winfo_children() if w.winfo_class()=='Toplevel' and w.title()=='Локальные diagnostics')
text=next(w for w in children(details) if w.winfo_class()=='Text');assert a.selected['checksum'] in text.get('1.0','end')
click(next(w for w in children(details) if w.winfo_class()=='TButton'))
approve(root,'Сборка пакета');click(a.build_button);wait(lambda:a.result is not None and app.dispatcher.pending==0)
assert a.rows[int(a.table.selection()[0])]['state']=='COMPLETE_RECORDED_UNVERIFIED'
a.verify_selected();wait(lambda:bool(a.dependencies) and app.dispatcher.pending==0)
assert a.allowed_runs==[] and a.dependencies['runs']==[sys.argv[3]]
index=next(i for i,row in enumerate(a.dependency_rows) if row and row[0]=='runs');a.dependency_list.selection_set(index)
approve(root,'Предоставление доступа');a.allow_dependency();assert a.allowed_runs==[sys.argv[3]]
approve(root,'Проверка пакета');a.request_verify();wait(lambda:getattr(a,'last_verification',None) is not None and app.dispatcher.pending==0)
assert a.dimension_vars['Authenticity'].get()=='UNVERIFIED'
assert a.last_verification['result']['report_source_checks'][0]['primary_sources']=='MATCHED'
assert 'dict' not in a.verification.get() and a.raw_payload
# Changing a target clears grants, observation and raw bytes before asynchronous metadata delivery.
target=a.target;native_select(root,target);a.choose_zip()
assert a.target==target and a.allowed_runs==[] and a.allowed_sources==[] and a.raw_payload=='' and a.last_verification is None
wait(lambda:app.dispatcher.pending==0)
# All pages receive the common wheel tag; no new popup bindings.
for name,view in app.views.items():
 app.show(name);root.update();assert 'AnimaWheel' in view.bindtags()
app.close()
'''
    before={str(p.relative_to(run)):p.read_bytes() for p in run.rglob('*') if p.is_file()}
    subprocess.run([sys.executable,'-B','-c',code,json.dumps(asdict(settings)),json.dumps(spec),str(run),str(tmp_path)],env=dict(os.environ,XDG_STATE_HOME=str(tmp_path/'state')),check=True,timeout=30)
    assert before=={str(p.relative_to(run)):p.read_bytes() for p in run.rglob('*') if p.is_file()}


def test_target_fingerprint_and_invalid_draft(spec,settings,tmp_path):
    with pytest.raises(ValueError,match='scope'):a.validate_draft(dict(spec,scope=[]))
    item=a.prepare(settings,spec);built=a.build(settings,a.confirm(settings,item,0),0)
    identity=a.target_identity(built['zip'])
    with Path(built['zip']).open('ab') as stream:stream.write(b'changed')
    with pytest.raises(ValueError,match='bytes changed'):
        a.verify(settings,built['zip'],record=False,expected_identity=identity)


def test_stale_package_callbacks_are_discarded():
    from types import SimpleNamespace
    from unittest.mock import Mock
    from scripts.dev_console.audit_views import AuditViews
    view=AuditViews.__new__(AuditViews);view.app=SimpleNamespace(revision=4);view.generation=6;view.active_operations=1
    callback=Mock();view.callbacks={2:(callback,(5,4),True)}
    view.deliver(SimpleNamespace(operation_id=2,state='SUCCEEDED',value='old ZIP'))
    callback.assert_not_called();assert view.active_operations==0


def test_native_zip_after_reopening(spec,settings,tmp_path):
    if not os.environ.get('DISPLAY'):pytest.skip('desktop unavailable')
    settings=replace(settings,runs_root=str(tmp_path/'runs'))
    item=a.prepare(settings,spec);built=a.build(settings,a.confirm(settings,item,0),0)
    code="""
import gc;gc.disable()
import tkinter as tk,json,sys
from pathlib import Path
from scripts.dev_console.app import Console
from scripts.dev_console.settings import validate
from tests.gui_audit_driver import native_select,wait_for,click,children
import time,faulthandler;faulthandler.dump_traceback_later(6)
print('startup',time.monotonic(),flush=True)
r=tk.Tk();app=Console(r,settings_path=Path(sys.argv[2]).parent/'absent',initial_settings=validate(json.loads(sys.argv[1])),strict_callbacks=True)
print('constructed',time.monotonic(),flush=True)
wait_for(r,app,lambda:not app.settings_busy and app.dispatcher.pending==0)
print('initialized',time.monotonic(),flush=True)
app.show_manual('Аудит');wait_for(r,app,lambda:app.dispatcher.pending==0)
print('indexed',time.monotonic(),flush=True)
for index in range(2):
 print('native-open',index,flush=True)
 label='Открыть ZIP…' if index==0 else 'Выбрать ZIP…'
 button=next(w for w in children(app.views['Аудит']) if w.winfo_class()=='TButton' and w.cget('text')==label)
 native_select(r,sys.argv[2]);click(button);print('native-returned',index,flush=True)
 wait_for(r,app,lambda:bool(app.audit.dependencies) and app.dispatcher.pending==0)
 assert app.audit.target==sys.argv[2] and app.audit.allowed_runs==[] and app.audit.allowed_sources==[]
 assert not app.audit.raw_payload and app.audit.dimension_vars['Integrity'].get()=='NOT_CHECKED'
app.close()
"""
    before=Path(built['zip']).read_bytes()
    subprocess.run([sys.executable,'-B','-c',code,json.dumps(asdict(settings)),built['zip']],env=dict(os.environ,XDG_STATE_HOME=str(tmp_path/'state')),check=True,timeout=15)
    assert Path(built['zip']).read_bytes()==before


def test_refresh_uses_one_current_selected_observation(monkeypatch):
    from types import SimpleNamespace
    from unittest.mock import Mock
    from scripts.dev_console.audit_views import AuditViews
    view=AuditViews.__new__(AuditViews);view.app=SimpleNamespace(settings='s');view.offset=2;view.index_root=None
    view.selected={'directory':'new','state':'PREPARED'};view.result={'sha256':'stale'}
    for name in ('task','previous','next','render_rows','pin','summary','build_summary'):setattr(view,name,Mock())
    fresh={'directory':'new','state':'COMPLETE_RECORDED_UNVERIFIED'}
    monkeypatch.setattr(a,'index',lambda *args:([{'directory':'other'}],False))
    monkeypatch.setattr(a,'open_plan',lambda *args:fresh)
    view.summary_text=lambda item:item['state']
    view.refresh();observe,display=view.task.call_args.args[1:]
    display(observe())
    assert view.selected is fresh and view.result is None
    view.pin.assert_called_once_with(fresh);assert view.summary.set.call_args.args[0].startswith(fresh['state'])


def test_empty_double_click_does_not_enter_previous_root():
    from types import SimpleNamespace
    from unittest.mock import Mock
    from scripts.dev_console.audit_views import AuditViews
    view=AuditViews.__new__(AuditViews);view.table=Mock();view.table.identify_row.return_value='';view.open_index=Mock()
    view.enter_root(SimpleNamespace(y=900))
    view.table.selection.assert_not_called();view.open_index.assert_not_called()


def test_operation_refusals_use_visible_error_channel():
    from unittest.mock import Mock
    from scripts.dev_console.audit_views import AuditViews
    view=AuditViews.__new__(AuditViews);view.selected=None;view.target=None;view.fail=Mock();view.task=Mock()
    view.request_build();view.request_verify()
    assert view.fail.call_count==2;view.task.assert_not_called()


def test_target_change_clears_notice_and_all_previous_payloads():
    from types import SimpleNamespace
    from unittest.mock import Mock
    from scripts.dev_console.audit_views import AuditViews
    view=AuditViews.__new__(AuditViews);view.app=SimpleNamespace(execution=Mock());view.generation=3
    for name in ('notice','dependency_list','raw','verification','permissions','tabs','load_dependencies'):setattr(view,name,Mock())
    view.dimension_vars={'Integrity':Mock()};view.raw_payload='OLD';view.allowed_runs=['old'];view.allowed_sources=['old'];view.last_verification={'target':'old'}
    view.set_target('/tmp/new.zip')
    assert view.target=='/tmp/new.zip' and view.allowed_runs==[] and view.allowed_sources==[] and not view.raw_payload and view.last_verification is None
    view.notice.set.assert_called_once_with('');view.dimension_vars['Integrity'].set.assert_called_once_with('NOT_CHECKED')


def test_pinned_selection_is_scrolled_into_view():
    from unittest.mock import Mock
    from scripts.dev_console.audit_views import AuditViews
    view=AuditViews.__new__(AuditViews);view.table=Mock();view.table.get_children.return_value=[];view.rows=[{'id':'old','directory':'old','state':'PREPARED'},{'id':'new','directory':'new','state':'PREPARED'}];view.selected={'directory':'new'}
    view.render_rows();view.table.selection_set.assert_called_once_with('1');view.table.see.assert_called_once_with('1')


def test_multiline_error_keeps_status_bounded_and_details_complete():
    from types import SimpleNamespace
    from unittest.mock import Mock
    from scripts.dev_console.audit_views import AuditViews
    view=AuditViews.__new__(AuditViews);view.notice=Mock();view.app=SimpleNamespace(error=Mock())
    view.fail('field: required\nsecond: required')
    assert '\n' not in view.app.error.call_args.args[0]
    assert view.app.error.call_args.args[1]=='field: required\nsecond: required'


def test_build_confirmation_exposes_exact_immutable_sources():
    from types import SimpleNamespace
    from unittest.mock import Mock
    from scripts.dev_console.audit_views import AuditViews
    view=AuditViews.__new__(AuditViews);view.app=SimpleNamespace(settings='s',revision=2);view.generation=3
    view.selected={'plan':{'package_id':'one','scope':'selected only','materials':[{'source':'/tmp/explicit-source'}]}}
    view.ask=Mock(return_value=False);view.task=Mock()
    view.request_build();callback=view.task.call_args.args[2];callback(SimpleNamespace(checksum='a'*64,directory='/tmp/one'))
    details=view.ask.call_args.args[2];assert '/tmp/explicit-source' in details and 'a'*64 in details
    assert view.task.call_count==1  # Refusal does not submit build.


def test_failed_open_does_not_show_previous_package():
    from types import SimpleNamespace
    from unittest.mock import Mock
    from scripts.dev_console.audit_views import AuditViews
    view=AuditViews.__new__(AuditViews);view.app=SimpleNamespace(settings='s',revision=1);view.generation=0;view.selected={'directory':'old'};view.task=Mock();view.summary=Mock();view.build_summary=Mock()
    view.open_plan('/tmp/new')
    assert view.selected is None and view.row_selection=='/tmp/new'
    assert '/tmp/new' in view.summary.set.call_args.args[0] and 'old' not in view.summary.set.call_args.args[0]
