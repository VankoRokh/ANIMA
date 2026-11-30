"""A7.3 bounded fixtures: no historical owner execution or primary writes on view."""
import copy
import os
from pathlib import Path
import subprocess
import sys

import pytest

from scripts import dev_summary as s, dev_workflow as w, dev_workflow_records as store
from scripts import dev_runner as r, dev_report as a3, dev_workflow_profiles as profiles
from tests.test_dev_runner import setup
from tests.test_dev_report import make, xml
from tests.test_dev_workflow_profiles import inputs
from tests.test_dev_workflow import workflow, prepared, crash


@pytest.fixture
def terminal(setup,tmp_path,monkeypatch):
    monkeypatch.setenv('XDG_STATE_HOME',str(tmp_path/'state'))
    def factory(body=None,code=0,required=None,version='2',kind='pytest'):
        run=make(setup,xml=xml(body or '<testcase classname="unit" name="ok" time=".1"/>') if kind=='pytest' else None,code=code,required=required)
        if version=='1':
            for name in ['lifecycle.json','execution.json',*[f'steps/one.{x}.json' for x in ('launch','gate','permit','released')]]:(run/name).unlink(missing_ok=True)
            t=store.read(run/'terminal.json')
            for key in ('schema','run_id','plan_sha256'):t.pop(key)
            (run/'terminal.json').write_bytes(a3.canonical(t))
        directory,_=a3.generate(run,version=version);profile=profiles.load_profile(profiles.TEMPLATE)
        data=inputs(profile,run,directory,tmp_path);data['report']=profiles.bind_report(str(run),str(directory),version,dict(runs=[str(run)],files=[]))
        task=w.make_task('summary-fixture','Synthetic summary',data,r.load(run),profile,mode='attach-terminal',workflow_root=tmp_path/'workflows',packages_root=tmp_path/'packages')
        task['summary']['labels']=[dict(run_id=run.name,step_id='one',label='Синтетическая группа')]
        base=w.prepare(task,profile);w.approve(base,a3.sha(a3.canonical(task)));c=w.context(base)
        w.observe_execution(c);w.set_state(c,'RUNNING','reporting');assert w.operation(c,'reporting')['status']=='DONE'
        return c,run,directory
    return factory


def collect(c):return s.collect(c['base'],dict(runs=[str(c['run'])],files=[]))


@pytest.mark.parametrize('version',['1','2'])
def test_exact_versions_and_determinism(terminal,version):
    c,run,directory=terminal(version=version);before=a3.inventory(run)
    p=collect(c);assert p['kind']=='A3_SUMMARY' and p['report']['normalization']==version
    assert p['testcase_counts']==dict(total=1,passed=1,failed=0,errors=0,skipped=0)
    assert p['groups'][0]['label']=='Синтетическая группа'
    assert p['groups'][0]['criterion']==dict(original='UNKNOWN',normalized='PASS',trusted=True)
    assert a3.canonical(p)==a3.canonical(collect(c)) and s.markdown(p)==s.markdown(collect(c))
    assert p['execution_steps']['planned']==1 and p['durations']['execution_wall']!=p['groups'][0]['testcase_durations']['sum_cases']
    ref=s.primary(c)['reference'];original=store.read_bytes(store.safe(c['base'],ref['directory']+'/summary.json'))
    assert s.primary(c)['reference']==ref and a3.inventory(run)==before
    assert original==store.read_bytes(store.safe(c['base'],ref['directory']+'/summary.json'))


@pytest.mark.parametrize('body,code,field,status,required',[
 ('<testcase classname="unit" name="bad"><failure/></testcase>',1,'failed','FAIL',None),
 ('<testcase classname="unit" name="bad"><error/></testcase>',1,'errors','FAIL',None),
 ('<testcase classname="unit" name="skip"><skipped/></testcase>',0,'skipped','UNKNOWN',[dict(classname='unit',name='skip')]),
 ('<error message="collection"/>',2,None,'FAIL',None),
])
def test_negative_required_skipped_and_collection(terminal,body,code,field,status,required):
    c,_,_=terminal(body,code,required);p=collect(c);g=p['groups'][0]
    assert g['criterion']['normalized']==status and p['problems']
    if field:assert (g['testcase_counts'] or g['recorded_counts'])[field]==1
    else:assert g['collection_errors']==1 and 'Ошибки collection' in s.compact(p)
    assert 'ТРЕБУЕТ ВНИМАНИЯ' in s.compact(p)
    if field=='skipped':assert g['skip_reasons']=='Не зарегистрированы A3' and not g['criterion']['trusted']


def test_generic_metrics_unknown(terminal):
    c,_,_=terminal(kind='generic');p=collect(c)
    assert p['groups'][0]['criterion']['normalized']=='UNKNOWN' and p['testcase_counts'] is None
    assert p['groups'][0]['testcase_durations'] is None


@pytest.mark.parametrize('fault',['missing','corrupt','receipt','complete'])
def test_bad_derived_records_notice_no_metrics(terminal,fault):
    c,_,d=terminal()
    if fault=='missing':(d/'receipt.json').unlink()
    elif fault=='corrupt':(d/'receipt.json').write_text('{broken')
    elif fault=='receipt':(d/'receipt.json').write_bytes((d/'receipt.json').read_bytes()+b' ')
    else:(d/'COMPLETE.json').write_text('{}')
    p=collect(c);assert p['kind']=='WORKFLOW_NOTICE' and not p['groups'] and p['testcase_counts'] is None
    assert p['problems'][0]['code']=='A3_SUMMARY_UNAVAILABLE'


def test_no_unapproved_primary_reads(terminal,monkeypatch):
    c,run,_=terminal();original=Path.open
    def guarded(self,*args,**kwargs):
        assert not self.is_relative_to(run),'Unapproved primary read'
        return original(self,*args,**kwargs)
    with monkeypatch.context() as m:
        m.setattr(Path,'open',guarded)
        with pytest.raises(profiles.Blocked):s.collect(c['base'],dict(runs=[],files=[]))


@pytest.mark.parametrize('fault',['run','plan','snapshot','source','normalization','criteria'])
def test_wrong_bound_receipt_returns_notice(terminal,monkeypatch,fault):
    c,_,d=terminal();obj=store.read(d/'receipt.json');outcome=copy.deepcopy(w.latest(c,'reporting'))
    if fault=='run':obj['run']['run_id']='foreign'
    if fault=='plan':obj['plan']['sha256']='0'*64
    if fault=='snapshot':obj['execution_snapshot']['sha']='a'*40
    if fault=='criteria':outcome['data']['criteria'][0]['normalized']='FAIL'
    if fault=='source':outcome['data']['binding']['source_sha256']='0'*64
    if fault=='normalization':outcome['data']['binding']['normalization']='1'
    # Rebind synthetic derived hashes, leaving original primary unchanged; no evaluator.
    raw=a3.canonical(obj);done=store.read(d/'COMPLETE.json');done['files']['receipt.json']=dict(bytes=len(raw),sha256=a3.sha(raw))
    (d/'receipt.json').write_bytes(raw);(d/'COMPLETE.json').write_bytes(a3.canonical(done))
    outcome['data']['binding'].update(receipt_sha256=a3.sha(raw),complete_sha256=a3.sha(a3.canonical(done)))
    original=s._outcomes
    def changed(base,state):
        values=original(base,state);values['reporting']=outcome;return values
    monkeypatch.setattr(s,'_outcomes',changed)
    assert collect(c)['kind']=='WORKFLOW_NOTICE'


def test_partial_summary_preserved(terminal):
    c,_,_=terminal();folder=c['base']/'summaries/primary';folder.mkdir(parents=True);(folder/'summary.md').write_text('partial')
    with pytest.raises(OSError):s.primary(c)
    assert (folder/'summary.md').read_text()=='partial' and not (folder/'COMPLETE.json').exists()


def test_legacy_readonly_and_no_new_operation_under_v1(workflow,tmp_path):
    base=prepared(workflow);c=w.context(base)
    with pytest.raises(ValueError):w.operation(c,'summary')
    assert not (base/'summaries').exists()
    with pytest.raises(ValueError,match='Legacy'):s.view(base)


@pytest.mark.parametrize('fault',['renderer','label','unknown','limits','approval'])
def test_strict_v2_extension(workflow,fault):
    old,profile,run,_=workflow;task=w.make_task(old['workflow_id'],old['title'],old['inputs'],old['plan'],profile,workflow_root=old['outputs']['workflow_root'],packages_root=old['outputs']['packages_root'])
    if fault=='renderer':task['summary']['renderer']='3'
    if fault=='label':task['summary']['labels']=[dict(run_id='wrong',step_id='one',label='Bad')]
    if fault=='unknown':task['summary']['unknown']=True
    if fault=='limits':task['limits'].pop('summary')
    if fault!='approval':
        with pytest.raises(ValueError):w.validate(task,profile)
    else:
        base=w.prepare(task,profile);w.approve(base,a3.sha(a3.canonical(task)));approval=store.read(base/'approval.json');approval['schema']=store.APPROVAL
        (base/'approval.json').write_bytes(a3.canonical(approval));store.atomic(base,'approval-binding.json',dict(sha256=a3.sha(a3.canonical(approval))))
        with pytest.raises(ValueError,match='Approval binding'):w.context(base)


@pytest.mark.parametrize('failure',[False,True])
def test_actual_prepared_pytest_workflow(workflow,failure):
    old,profile,oldrun,_=workflow;repo=Path(old['plan']['snapshot']['repo'])
    (repo/'test_small.py').write_text('def test_small():\n    assert '+str(not failure)+'\n')
    for args in [('add','.'),('commit','-qm','summary actual pytest fixture')]:subprocess.run(['git','-C',str(repo),*args],check=True)
    plan=copy.deepcopy(old['plan']);plan['run_id']='summary-pytest';plan['snapshot'].update(sha=r.git(repo,'rev-parse','HEAD'),tree=r.git(repo,'rev-parse','HEAD^{tree}'))
    step=plan['steps'][0];step.update(argv=[sys.executable,'-B','-m','pytest','-q','-p','no:cacheprovider','test_small.py','--junitxml={run_dir}/artifacts/tests.xml'],timeout=10,expected_artifacts=[dict(path='artifacts/tests.xml',required=True,format='JUnit XML',sha256=None)])
    step['producer'].update(kind='pytest-junit',junit='artifacts/tests.xml');plan['timeout']=15
    run=r.prepare(plan,oldrun.parent);data=copy.deepcopy(old['inputs']);data['run'].update(run_id=run.name,directory=str(run),plan_sha256=r.digest(run/'plan.json'))
    task=w.make_task('summary-workflow','Actual pytest',data,plan,profile,workflow_root=old['outputs']['workflow_root'],packages_root=old['outputs']['packages_root'])
    base=w.prepare(task,profile);w.approve(base,a3.sha(a3.canonical(task)));assert w.run(base)['status']=='COMPLETED'
    p=s.view(base);assert p['testcase_counts']['failed']==int(failure);assert p['delivery']['dimensions']['Authenticity']=='UNVERIFIED'
    assert (base/'summaries/primary/COMPLETE.json').is_file()
    rows=store.ledger(base);stages=[x['payload']['stage'] for x in rows if x['type']=='outcome'];assert stages.index('summary')<stages.index('resolver')
    before=a3.inventory(run);assert s.view(base)==p;assert a3.inventory(run)==before


@pytest.mark.parametrize('boundary',['before_build','before_prepare','before_summary','before_resolver'])
def test_summary_survives_packaging_and_reporting_failure(workflow,monkeypatch,boundary):
    old,profile,run,_=workflow;task=w.make_task(old['workflow_id'],old['title'],old['inputs'],old['plan'],profile,workflow_root=old['outputs']['workflow_root'],packages_root=old['outputs']['packages_root'])
    base=w.prepare(task,profile);w.approve(base,a3.sha(a3.canonical(task)))
    def fault(point,base):
        if point!=boundary:return
        if boundary=='before_summary':
            folder=base/'summaries/primary';folder.mkdir(parents=True);(folder/'partial').write_text('unchanged')
        else:
            assert (base/'summaries/primary/COMPLETE.json').is_file()
            raise ValueError('Synthetic packaging error')
    monkeypatch.setattr(w,'_boundary',fault);state=w.run(base)
    if boundary=='before_summary':
        assert state['status']=='COMPLETED';assert not s.view(base)['delivery']['summary_available'];assert (base/'summary-errors').exists() is False
    else:
        assert state['status']=='BLOCKED';assert s.view(base)['delivery']['workflow_state']=='BLOCKED'
    assert a3.inventory(run)


@pytest.mark.parametrize('boundary',['after_summary','before_delivery_publication','after_delivery_publication'])
def test_crash_publication_recovery_no_execution_retry(workflow,tmp_path,boundary):
    old,profile,run,marker=workflow;task=w.make_task(old['workflow_id'],old['title'],old['inputs'],old['plan'],profile,workflow_root=old['outputs']['workflow_root'],packages_root=old['outputs']['packages_root'])
    base=w.prepare(task,profile);w.approve(base,a3.sha(a3.canonical(task)));crash(base,boundary,tmp_path)
    primary=(base/'summaries/primary/summary.json').read_bytes();before=a3.inventory(run)
    assert w.run(base,continuing=True)['status']=='COMPLETED';assert a3.inventory(run)==before and marker.read_text()=='START\nEND\n'
    assert (base/'summaries/primary/summary.json').read_bytes()==primary


def test_retrospective_never_changes_legacy(workflow,tmp_path):
    task,_,run,_=workflow;base=prepared(workflow);assert w.run(base)['status']=='COMPLETED'
    def inventory(root):return {str(p.relative_to(root)):p.read_bytes() for p in root.rglob('*') if p.is_file()}
    before=inventory(base);primary=a3.inventory(run)
    output,ref=s.retrospective(base,tmp_path/'retrospective',dict(runs=[str(run)],files=[]))
    p=s.read_bundle(output,ref);assert p['delivery']['workflow_state']=='COMPLETED'
    assert inventory(base)==before and a3.inventory(run)==primary
    assert s.retrospective(base,tmp_path/'retrospective',dict(runs=[str(run)],files=[]))[1]==ref
    with pytest.raises(ValueError,match='v2'):s.primary(w.context(base))


@pytest.mark.parametrize('overlap',[False,True])
def test_groups_no_heterogeneous_or_overlapping_total(terminal,monkeypatch,overlap):
    c,_,_=terminal();original=s._receipt
    def groups(task,outcome,grants):
        obj,binding=original(task,outcome,grants);second=copy.deepcopy(obj['steps'][0]);second['id']='group-two'
        if not overlap:second['normalized']['cases'][0]['name']='different'
        obj['steps'].append(second);return obj,binding
    monkeypatch.setattr(s,'_receipt',groups);p=collect(c)
    assert p['testcase_counts'] is None and len(p['groups'])==2
    assert any('Пересекающиеся' in x for x in p['limitations'])==overlap


def test_reporting_error_notice_before_packaging(workflow,monkeypatch):
    old,profile,run,_=workflow;task=w.make_task(old['workflow_id'],old['title'],old['inputs'],old['plan'],profile,workflow_root=old['outputs']['workflow_root'],packages_root=old['outputs']['packages_root'])
    task['recovery']['report_generation']=False;task['recovery']['diagnostic_packaging']=False
    base=w.prepare(task,profile);w.approve(base,a3.sha(a3.canonical(task)))
    def fault(point,base):
        if point=='before_reporting':
            for p in run.glob('reports/dev-validation-2/*/receipt.json'):p.write_text('synthetic corrupt derived receipt')
    monkeypatch.setattr(w,'_boundary',fault);assert w.run(base)['status']=='BLOCKED'
    p=s.view(base);assert p['kind']=='WORKFLOW_NOTICE' and p['testcase_counts'] is None
    assert p['delivery']['packaging_state']=='NOT_BUILT' and (base/'summaries/primary/COMPLETE.json').is_file()


def test_negative_verification_overlay(terminal):
    c,_,_=terminal();data=s.primary(c)
    operation='fixture-summary';store.append(c['base'],'intent',dict(stage='summary',operation=operation,kind='mechanical'))
    value=w.result_record(c,'summary',operation,'DONE',data);w.save_outcome(c,value)
    operation='fixture-verify';store.append(c['base'],'intent',dict(stage='verify',operation=operation,kind='mechanical'))
    value=w.result_record(c,'verify',operation,'DONE',dict(raw=dict(checks=dict(Integrity=dict(status='MISMATCH')),Authenticity=dict(status='UNVERIFIED')),cli_exit=3,readiness=False))
    w.save_outcome(c,value);ref=s.delivery(c);p=s.read_bundle(c['base'],ref)
    assert p['delivery']['dimensions']['Integrity']=='MISMATCH' and p['delivery']['dimensions']['Authenticity']=='UNVERIFIED'
    assert p['problems'][0]['code']=='VERIFICATION_REQUIRES_REVIEW'


@pytest.mark.parametrize('state',['INTERRUPTED','BLOCKED','UNKNOWN'])
def test_execution_diagnostic_notice(terminal,monkeypatch,state):
    c,_,_=terminal();original=s._outcomes
    def altered(base,index):
        values=original(base,index);values['execution']['data']['saved_state']['status']=state;values['reporting']['status']='ERROR';values['reporting']['error']=dict(type='Synthetic',reason='Registered error');return values
    monkeypatch.setattr(s,'_outcomes',altered);p=collect(c)
    assert p['kind']=='WORKFLOW_NOTICE' and p['execution']['status']==state and p['testcase_counts'] is None
    assert p['problems'][0]['code']=='EXECUTION_'+state


def test_view_cli_readonly_and_publication_boundaries(terminal,monkeypatch):
    c,run,_=terminal();primary=s.primary(c);operation='summary-fixture'
    store.append(c['base'],'intent',dict(stage='summary',operation=operation,kind='mechanical'))
    w.save_outcome(c,w.result_record(c,'summary',operation,'DONE',primary));before=a3.inventory(run)
    assert s.view(c['base'])['report']['normalization']=='2'
    # No report generation or verifier may be called by view.
    monkeypatch.setattr(a3,'generate',lambda *a,**kw:pytest.fail('View generated report'))
    assert s.compact(s.view(c['base'])) and a3.inventory(run)==before
    cli = subprocess.run([sys.executable, '-B', '-m', 'scripts.dev_workflow', 'summary', str(c['base'])],
                         capture_output=True, text=True, check=True)
    assert 'Подробные журналы:' in cli.stdout
    assert a3.inventory(run) == before


@pytest.mark.parametrize('case,expected', [
    ('pending', 'PENDING'), ('prepared', 'NOT_STARTED'),
    ('partial', 'PARTIAL'), ('error', 'ERROR'), ('waiting', 'WAITING'),
])
def test_unpublished_summary_explains_saved_state_without_writes(terminal, monkeypatch, case, expected):
    c, run, _ = terminal()
    if case == 'partial':
        folder = c['base']/'summaries/primary'
        folder.mkdir(parents=True)
        (folder/'summary.md').write_text('preserved partial')
    if case in ('error', 'waiting'):
        row = dict(status=expected, error=dict(reason='synthetic failure'))
        monkeypatch.setattr(w, 'latest', lambda *args: row)
    if case == 'prepared':
        original = store.derive
        def prepared_state(*args):
            state = original(*args)
            state.update(status='PREPARED', stage=None)
            return state
        monkeypatch.setattr(store, 'derive', prepared_state)
    before = a3.inventory(c['base']); primary = a3.inventory(run)
    with pytest.raises(ValueError, match=expected) as error:
        s.view(c['base'])
    assert 'Действия:' in str(error.value) and '/operations/' in str(error.value)
    if case == 'pending': assert 'Дождаться' in str(error.value)
    assert before == a3.inventory(c['base']) and primary == a3.inventory(run)


def test_owner_cli_preserves_renderer_and_explains_generic_unknown(terminal):
    c, _, _ = terminal(kind='generic')
    payload = collect(c)
    payload['delivery'] = dict(workflow_state='COMPLETED', packaging_state='DONE',
                               dimensions={}, zip=None, stages={'summary': {'status': 'DONE'}})
    before = a3.canonical(payload); rendered = s.markdown(payload)
    text = s.owner_text(payload)
    assert 'Сводка — DONE' in text and 'Испытания — NOT_RUN' in text
    assert 'UNKNOWN требует чтения специализированного научного отчёта' in text
    assert 'Подробные журналы:' in text
    assert s.markdown(payload) == rendered and a3.canonical(payload) == before


def test_owner_cli_does_not_explain_skipped_pytest_as_generic(terminal):
    c, _, _ = terminal('<testcase classname="unit" name="skip"><skipped/></testcase>',
                       required=[dict(classname='unit', name='skip')])
    payload = collect(c)
    assert payload['groups'][0]['criterion']['normalized'] == 'UNKNOWN'
    assert 'generic process' not in s.owner_text(payload)
