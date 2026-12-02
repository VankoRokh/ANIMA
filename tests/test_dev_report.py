"""Synthetic A3 validation, determinism and failure-isolation contracts."""
import copy
import json
from pathlib import Path
import sys

import pytest

from scripts import dev_report as report
from scripts import dev_runner as runner
from tests.test_dev_runner import setup  # shared bounded synthetic repository fixture


def make(setup, xml=None, code=0, required=None, kind='generic'):
    repo, plan, root = setup
    step = plan['steps'][0]
    if xml is not None:
        step['producer'].update(kind='pytest-junit', junit='artifacts/tests.xml')
        if required is not None:
            step['producer']['required_tests'] = required
        step['expected_artifacts'] = [dict(path='artifacts/tests.xml', required=True, format='JUnit XML', sha256=None)]
        step['argv'] = [sys.executable, '-B', '-c',
                        'from pathlib import Path; import sys; Path(sys.argv[1]).write_text(sys.argv[2]); raise SystemExit(int(sys.argv[3]))',
                        '{run_dir}/artifacts/tests.xml', xml, str(code)]
    else:
        step['argv'] = [sys.executable, '-B', '-c', f'raise SystemExit({code})']
    base = runner.prepare(plan, root)
    runner._execute(base)
    return base


def xml(body='<testcase classname="unit" name="test_ok" time=".1"/>', **attributes):
    return '<testsuites><testsuite ' + ' '.join(f'{k}="{v}"' for k,v in attributes.items()) + '>' + body + '</testsuite></testsuites>'


def read(base):
    destination, obj = report.generate(base)
    assert (destination / 'COMPLETE.json').is_file()
    return destination, obj


def mutate(base, name, fn):
    p = base / name; obj = json.loads(p.read_text()); fn(obj)
    p.write_bytes(report.canonical(obj))


def test_success_idempotent_and_stored_snapshot(setup):
    base = make(setup, xml=xml(tests=1, errors=0, failures=0, skipped=0))
    before = report.inventory(base)
    destination, obj = read(base)
    assert obj['validation']['status'] == 'CONSISTENT'
    assert obj['validation']['authoritative_final']
    assert obj['steps'][0]['normalized']['counts']['passed'] == 1
    assert obj['steps'][0]['normalized']['status'] == 'PASS'
    assert obj['execution_snapshot'] == setup[1]['snapshot']
    assert report.inventory(base) == before
    saved = {p.name: p.read_bytes() for p in destination.iterdir()}
    assert report.generate(base, check=True)[0] == destination
    assert {p.name: p.read_bytes() for p in destination.iterdir()} == saved


@pytest.mark.parametrize('body,code,key,status', [
    ('<testcase classname="unit" name="failure" time="0"><failure/></testcase>', 1, 'failed', 'FAIL'),
    ('<testcase classname="unit" name="error" time="0"><error/></testcase>', 1, 'errors', 'FAIL'),
    ('<testcase classname="unit" name="skip" time="0"><skipped/></testcase>', 0, 'skipped', 'UNKNOWN'),
    ('<testcase classname="unit" name="collection"><error/></testcase>', 2, 'errors', 'FAIL'),
])
def test_junit_outcomes(setup, body, code, key, status):
    _, obj = read(make(setup, xml=xml(body), code=code))
    parsed = obj['steps'][0]['normalized']
    assert parsed['counts'][key] == 1 and parsed['status'] == status
    if code == 1:
        assert obj['execution']['status'] == 'COMPLETED'


@pytest.mark.parametrize('text,code,issue', [
    ('<broken>', 0, 'INVALID_JUNIT'),
    (xml('<testcase classname="unit" name="bad"><failure/></testcase>'), 0, 'JUNIT_PROCESS_MISMATCH'),
    (xml(tests=10), 0, 'JUNIT_COUNTS_MISMATCH'),
    (xml('<testcase classname="unit" name="x"/><testcase classname="unit" name="x"/>'), 0, 'DUPLICATE_TEST_IDENTITY'),
])
def test_bad_junit_is_diagnostic(setup, text, code, issue):
    _, obj = read(make(setup, xml=text, code=code))
    assert issue in [i['code'] for i in obj['validation']['issues']]
    assert not obj['validation']['authoritative_final']
    assert obj['steps'][0]['normalized']['status'] != 'PASS'


@pytest.mark.parametrize('required', [dict(classname='unit', name='absent'), dict(classname='unit', name='test_ok')])
def test_required_missing_or_skipped(setup, required):
    base = make(setup, xml=xml('<testcase classname="unit" name="test_ok"><skipped/></testcase>'), required=[required])
    _, obj = read(base)
    assert obj['steps'][0]['normalized']['status'] == 'UNKNOWN'
    assert 'REQUIRED_TEST_NOT_PASSED' in [i['code'] for i in obj['validation']['issues']]


def test_generic_has_no_inferred_pass(setup):
    _, obj = read(make(setup))
    assert obj['steps'][0]['normalized']['status'] == 'UNKNOWN'
    assert obj['adoption_decision']['value'] is None
    assert obj['independent_audit_verdict']['value'] is None


@pytest.mark.parametrize('fault', ['artifact', 'checksum', 'counts', 'plan', 'terminal_order', 'extra', 'unsafe'])
def test_records_integrity(setup, fault):
    base = make(setup, xml=xml())
    if fault == 'artifact': (base/'artifacts/tests.xml').unlink()
    if fault == 'checksum': (base/'steps/one.stdout').write_text('tampered')
    if fault == 'counts': mutate(base, 'terminal.json', lambda o:o.update(counts={'planned':999}))
    if fault == 'plan': (base/'plan.sha256').write_text('0'*64)
    if fault == 'terminal_order': mutate(base, 'terminal.json', lambda o:o.update(outcomes=[]))
    if fault == 'extra': (base/'steps/unexpected.result.json').write_text('{}')
    if fault == 'unsafe':
        mutate(base,'steps/one.result.json',lambda o:o.update(artifacts=[dict(path='../escape')]))
    if fault == 'unsafe':
        with pytest.raises(ValueError): report.generate(base)
    else:
        _,obj=read(base)
        assert not obj['validation']['authoritative_final']


@pytest.mark.parametrize('mode', ['BLOCKED','INTERRUPTED','reconciled','terminal_running','RUNNING'])
def test_partial_and_state_contradiction(setup, mode):
    if mode == 'BLOCKED':
        setup[1]['steps'][0]['argv'][0] = '/missing/anima-test'
        base = runner.prepare(setup[1], setup[2]); runner._execute(base)
    elif mode == 'INTERRUPTED':
        setup[1]['steps'][0]['argv']=[sys.executable,'-B','-c','import time; time.sleep(5)']
        setup[1]['steps'][0]['timeout']=.05
        base=runner.prepare(setup[1], setup[2]);runner._execute(base)
    else:
        base=make(setup)
        if mode == 'terminal_running':
            # Reproduce the A2 crash window: terminal written, last state still RUNNING.
            events=[json.loads(line) for line in (base/'events.jsonl').read_text().splitlines()]
            events=events[:-1]
            (base/'events.jsonl').write_text(''.join(json.dumps(e)+'\n' for e in events))
            last={k:v for k,v in events[-1].items() if k!='type'}
            (base/'state.json').write_bytes(report.canonical(last))
        else:
            (base/'terminal.json').unlink()
            runner.state(base,'RUNNING',runner=None,step='one')
            if mode=='reconciled':
                runner.record(base,'reconciliation/synthetic.json',{'decision':'CONFIRMED_LOSS','previous':{'status':'RUNNING'}})
                runner.state(base,'INTERRUPTED',reason='confirmed loss')
    _,obj=read(base)
    if mode == 'terminal_running':
        assert obj['execution']['status']=='RUNNING'
        assert 'TERMINAL_STATE_CONTRADICTION' in [i['code'] for i in obj['validation']['issues']]
    if mode in ('reconciled','terminal_running','RUNNING'):
        assert not obj['validation']['authoritative_final']
    assert obj['execution']['status'] in ('BLOCKED','INTERRUPTED','RUNNING')


def test_unsupported_producer(setup):
    base=make(setup)
    mutate(base,'plan.json',lambda o:o['steps'][0]['producer'].update(kind='experimental-json/v42'))
    (base/'plan.sha256').write_text(runner.digest(base/'plan.json'))
    _,obj=read(base)
    assert obj['normalization']['status']=='UNSUPPORTED' and obj['unsupported']


def test_refuse_overwrite_and_partial_report(setup):
    base=make(setup);dest,_=read(base)
    (dest/'report.md').write_text('preserve')
    with pytest.raises(ValueError,match='Refusing'): report.generate(base)
    (dest/'COMPLETE.json').unlink()
    with pytest.raises(ValueError,match='Partial report'): report.generate(base)
    assert (dest/'report.md').read_text()=='preserve'


def test_new_sources_and_version_get_new_reports(setup, monkeypatch):
    base=make(setup);first,_=read(base)
    runner.record(base,'reconciliation/additional.json',{'decision':'UNCHANGED'})
    second,_=read(base);assert first!=second
    # Explicit legacy normalization remains a separate immutable namespace.
    third,_=report.generate(base,version='1');assert third!=second
    assert first.is_dir() and second.is_dir()


def test_automatic_failure_does_not_change_execution(setup,monkeypatch):
    base=runner.prepare(setup[1],setup[2])
    def fail(*a,**kw): raise OSError('synthetic report failure')
    monkeypatch.setattr(report,'generate',fail)
    result=runner.execute(base)
    assert result['status']=='COMPLETED'
    assert json.loads((base/'state.json').read_text())['status']=='COMPLETED'
    assert list((base/'reporting-errors').glob('*.json'))
    monkeypatch.undo()
    assert read(base)[1]['execution']['status']=='COMPLETED'


def test_active_lock_refused(setup):
    base=runner.prepare(setup[1],setup[2])
    with runner.lock(base):
        with pytest.raises(ValueError,match='Active/conflicting'): report.generate(base)


def test_changing_sources_refused(setup,monkeypatch):
    base=make(setup);original=report.inventory;calls=[]
    def changed(p):
        rows=original(p);calls.append(1)
        return rows if len(calls)==1 else rows+[{'path':'new','bytes':0,'sha256':'x'}]
    monkeypatch.setattr(report,'inventory',changed)
    with pytest.raises(ValueError,match='Sources changing'): report.generate(base)
    assert not (base/'reports').exists()


def test_partial_report_recovery_is_separate_and_idempotent(setup):
    base=make(setup);first,_=read(base)
    (first/'COMPLETE.json').unlink()
    partial={p.name:p.read_bytes() for p in first.iterdir()}
    recovered,obj=report.generate(base,recover_partial=True)
    assert first!=recovered
    assert {p.name:p.read_bytes() for p in first.iterdir()}==partial
    assert report.generate(base,recover_partial=True)[0]==recovered
    assert report.generate(base,recover_partial=True,check=True)[1]==obj


def test_repeated_source_records_detected(setup):
    base=make(setup)
    with (base/'events.jsonl').open('a') as out:
        out.write((base/'events.jsonl').read_text().splitlines()[-1]+'\n')
    _,obj=read(base)
    assert 'INVALID_STATE_TRANSITION' in [i['code'] for i in obj['validation']['issues']]


def test_bad_provenance_is_not_rebound_to_current_head(setup):
    base=make(setup)
    mutate(base,'steps/one.result.json',lambda o:o['checkout_after'].update(sha='0'*40))
    _,obj=read(base)
    assert obj['execution_snapshot']['sha']==setup[1]['snapshot']['sha']
    assert 'CHECKOUT_PROVENANCE_MISMATCH' in [i['code'] for i in obj['validation']['issues']]


def test_suite_collection_error_and_bad_log_metadata(setup):
    base=make(setup,xml=xml('<error message="collection failed"/>',tests=0,errors=1),code=2)
    _,obj=read(base)
    parsed=obj['steps'][0]['normalized']
    assert parsed['collection_errors']==1 and parsed['status']=='FAIL'
    mutate(base,'steps/one.result.json',lambda o:o.update(logs={'stdout':'invalid'}))
    _,obj=read(base)
    assert 'INVALID_LOG_REFERENCE' in [i['code'] for i in obj['validation']['issues']]


@pytest.mark.parametrize('required', ['wrong-type',[{'classname':'unit','name':'x'},{'classname':'unit','name':'x'}],[{'classname':'unit','name':False}]])
def test_required_identity_schema_rejected(setup,required):
    plan=setup[1]
    plan['steps'][0]['producer'].update(kind='pytest-junit',junit='artifacts/tests.xml',required_tests=required)
    with pytest.raises(ValueError): runner.validate(plan)


def test_invalid_time_is_diagnostic(setup):
    base=make(setup)
    mutate(base,'terminal.json',lambda o:o.update(end_utc='not-a-time'))
    _,obj=read(base)
    assert 'INVALID_OR_MISSING_UTC' in [i['code'] for i in obj['validation']['issues']]


def test_owner_summary_missing_counts_explains_process_and_artifact():
    receipt = dict(execution=dict(status='FAILED', state=dict(reason='[Errno 3] No such process')),
                   validation=dict(status='INCOMPLETE', authoritative_final=False, issues=[]),
                   missing=['artifacts/full-regression.xml'],
                   steps=[dict(id='full-regression', normalized=dict(counts=None, status='UNKNOWN', trusted=False,
                               reason='No completed process result'))])
    text = report.owner_summary(receipt)
    assert 'число тестов недоступно' in text and 'No such process' in text
    assert 'artifacts/full-regression.xml' in text and 'None' not in text


def test_owner_summary_does_not_confirm_partial_counts():
    receipt = dict(execution=dict(status='FAILED', state=None), validation=dict(status='INCOMPLETE', authoritative_final=False),
                   missing=[], steps=[dict(id='one', normalized=dict(trusted=True,
                       counts=dict(passed=3, failed=1, errors=0, skipped=0)))])
    text = report.owner_summary(receipt)
    assert 'не подтверждённые итоговым отчётом' in text and 'failed=1' in text
