"""A7.1 synthetic profile contracts and actual A2/A3/A4 integration."""
import copy
import json
from pathlib import Path
import subprocess
import sys

import pytest

from scripts import dev_workflow_profiles as api
from scripts import dev_package as package
from scripts import dev_report as report
from scripts import dev_runner as runner
from tests.test_dev_runner import setup
from tests.test_dev_report import make, xml


@pytest.fixture
def profile():
    return api.load_profile(api.TEMPLATE)


def inputs(profile, base, directory, tmp_path):
    plan = runner.load(base)
    instructions = tmp_path / 'reproduction.md'
    instructions.write_text('Synthetic fixture: verify saved results with A3 --check and A4 verify.\n'
                            'Execution snapshot: {execution_sha}. Never restart completed {run_id}.\n'
                            'For reproduction prepare a fresh A2 plan with a NEW run ID, using the recorded argv/environment.\n')
    return dict(schema=api.TASK, package_id='profile-package', purpose='Проверка профиля', scope='Один synthetic run',
        snapshots=dict(candidate=dict(sha='a'*40, basis='Explicit synthetic candidate, not execution applicability'),
            implementation=[], preparation=[], historical=[dict(sha=plan['snapshot']['sha'], basis='Original synthetic execution')]),
        run=dict(id='test', run_id=plan['run_id'], directory=str(base), plan_sha256=runner.digest(base/'plan.json'), stage=plan['stage']),
        report=dict(mode='current', normalization='2'),
        inputs={'reproduction': dict(path=str(instructions), bytes=instructions.stat().st_size,
            sha256=runner.digest(instructions), snapshots=[])}, inclusion={}, fallback_files=['plan.json', 'state.json', 'terminal.json'])


@pytest.fixture
def resolved_inputs(setup, profile, tmp_path):
    base = make(setup, xml=xml())
    directory, _ = report.generate(base)
    task = inputs(profile, base, directory, tmp_path)
    return base, directory, task, api.selectors(profile, task)


def resolve(profile, task, grants):
    return api.resolve(profile, task, grants, expected_profile=api.binding(profile))


@pytest.mark.parametrize('fault', ['version', 'extra', 'type', 'id', 'roles', 'run-count', 'selector', 'path', 'dependency', 'cycle', 'access', 'mode', 'normalization'])
def test_strict_profile(profile, fault):
    if fault == 'version': profile['schema'] += '-unknown'
    if fault == 'extra': profile['extra'] = 1
    if fault == 'type': profile['revision'] = True
    if fault == 'id': profile['additional_materials'][1]['id'] = 'primary'
    if fault == 'roles': profile['required_roles'].remove('validation-receipt')
    if fault == 'run-count': profile['run_rules'].append(copy.deepcopy(profile['run_rules'][0]))
    if fault == 'selector': profile['additional_materials'][0]['selector']['kind'] = 'latest-success'
    if fault == 'path': profile['additional_materials'][0]['selector']['path'] = '../secret'
    if fault == 'dependency': profile['additional_materials'][1]['dependencies'] = ['undefined']
    if fault == 'cycle': profile['additional_materials'][1]['dependencies'] = ['reproduction']
    if fault == 'access': profile['access_requests'].append('everything')
    if fault == 'mode': profile['inclusion']['default'] = 'AUTO'
    if fault == 'normalization': profile['report_rules']['normalizations'] = ['3']
    with pytest.raises(ValueError): api.validate(profile)


def test_duplicate_json_canonical_revision_hash(profile, tmp_path):
    p = tmp_path/'bad.json'; p.write_text('{"schema":1,"schema":2}')
    with pytest.raises(ValueError): api.load_profile(p)
    target, bound = api.register_profile(profile, tmp_path/'profiles')
    assert target.read_bytes() == api.canonical(profile)
    assert api.load_profile(target, bound) == profile
    assert api.register_profile(profile, tmp_path/'profiles') == (target, bound)
    changed = copy.deepcopy(profile); changed['required_roles'].append('new-required-role')
    with pytest.raises(ValueError, match='Immutable'): api.register_profile(changed, tmp_path/'profiles')
    with pytest.raises(ValueError, match='binding'): api.load_profile(target, dict(bound, revision=2))
    with pytest.raises(ValueError, match='binding'): api.load_profile(target, dict(bound, sha256='0'*64))
    changed['revision'] = 2
    assert api.register_profile(changed, tmp_path/'profiles')[0] != target
    assert api.canonical(profile) == report.canonical(json.loads(api.canonical(profile)))


def test_no_unapproved_io_and_excess_grants(profile, resolved_inputs, monkeypatch, tmp_path):
    base, directory, task, grants = resolved_inputs
    def forbidden(*a, **k): raise AssertionError('Unauthorized filesystem access')
    with monkeypatch.context() as m:
        m.setattr(Path, 'open', forbidden); m.setattr(Path, 'stat', forbidden); m.setattr(Path, 'resolve', forbidden)
        assert api.selectors(profile, task) == grants
        result = resolve(profile, task, {'runs': [], 'files': []})
        assert result['status'] == 'BLOCKED' and result['diagnostics'][0]['code'] == 'ACCESS_REQUIRED'
        result = resolve(profile, task, dict(grants, files=[]))
        assert result['status'] == 'BLOCKED'
    extra = tmp_path/'private-extra'
    enriched = dict(grants, files=grants['files']+[str(extra)])
    original = runner.digest
    def guarded(path):
        assert Path(path) != extra
        return original(path)
    monkeypatch.setattr(runner, 'digest', guarded)
    result = resolve(profile, task, enriched)
    assert result['status'] == 'READY' and result['excess_grants']['files'] == [str(extra)]
    assert all(m['source'] != str(extra) for m in result['spec']['materials'])


@pytest.mark.parametrize('fault', ['candidate', 'basis', 'task-version', 'plan-hash', 'stage', 'input-binding', 'path', 'run-path', 'override', 'report-path', 'report-hash', 'input-hash'])
def test_bad_task_bindings(profile, resolved_inputs, fault):
    base, directory, task, grants = resolved_inputs
    task['report'] = api.bind_report(str(base), str(directory), '2', grants)
    if fault == 'candidate': task['snapshots']['candidate']['sha'] = None
    if fault == 'basis': task['snapshots']['historical'][0]['basis'] = ''
    if fault == 'task-version': task['schema'] += 'bad'
    if fault == 'plan-hash': task['run']['plan_sha256'] = '0'*64
    if fault == 'stage': task['run']['stage'] += 'bad'
    if fault == 'input-binding': task['inputs']['reproduction']['snapshots'] = ['b'*40]
    if fault == 'path': task['fallback_files'].append('../secret')
    if fault == 'run-path': task['run']['directory'] += '/../elsewhere'
    if fault == 'override': task['inclusion'] = {'primary:unknown': 'EXTERNAL'}
    if fault == 'report-path': task['report']['source_sha256'] = '0'*64
    if fault == 'report-hash': task['report']['receipt_sha256'] = '0'*64
    if fault == 'input-hash': task['inputs']['reproduction']['sha256'] = '0'*64
    result = resolve(profile, task, grants)
    assert result['status'] == 'BLOCKED' and result['spec'] is None


def test_deterministic_spec_and_preservation(profile, resolved_inputs):
    base, directory, task, grants = resolved_inputs
    before = report.inventory(base); saved = {p.name:p.read_bytes() for p in directory.iterdir()}
    task['report'] = api.bind_report(str(base), str(directory), '2', grants)
    a = resolve(profile, task, grants); b = resolve(profile, task, grants)
    assert a['status'] == 'READY', a
    assert report.canonical(a) == report.canonical(b)
    spec = a['spec']
    assert spec['snapshots']['candidate'] == 'a'*40
    assert spec['snapshots']['execution'] == [runner.load(base)['snapshot']['sha']]
    assert spec['snapshots']['candidate'] != spec['snapshots']['execution'][0]
    assert spec['report_selections'][0]['directory'] == str(directory)
    assert all(m['original_name'] != 'plan.json' for m in spec['materials'])
    assert api.check_spec_access(spec, a['access'])
    assert report.inventory(base) == before
    assert {p.name:p.read_bytes() for p in directory.iterdir()} == saved


@pytest.mark.parametrize('version', ['1', '2'])
def test_exact_normalizations(profile, setup, tmp_path, version):
    base = make(setup, xml=xml())
    if version == '1':
        # New synthetic legacy fixture, never historical owner Evidence.
        (base/'lifecycle.json').unlink()
        (base/'execution.json').unlink()
        for suffix in ('launch', 'gate', 'permit', 'released'):
            (base/f'steps/one.{suffix}.json').unlink(missing_ok=True)
        terminal = runner.read_json(base, 'terminal.json')
        for key in ('schema', 'run_id', 'plan_sha256'): terminal.pop(key)
        (base/'terminal.json').write_bytes(report.canonical(terminal))
    directory, _ = report.generate(base)
    task = inputs(profile, base, directory, tmp_path); task['report']['normalization'] = version
    grants = api.selectors(profile, task)
    task['report'] = api.bind_report(str(base), str(directory), version, grants)
    result = resolve(profile, task, grants)
    assert result['status'] == 'READY', result
    package_dir = package.prepare(result['spec'], tmp_path/'packages')
    package.build(package_dir)
    outcome = package.verify(package_dir/'package.zip', allowed_runs=[str(base)])
    assert outcome['report_source_checks'][0]['primary_sources'] == 'MATCHED'


def test_a4_incompatible_and_stale_sources(profile, resolved_inputs):
    base, directory, task, grants = resolved_inputs
    task['report'] = api.bind_report(str(base), str(directory), '2', grants)
    task['report']['normalization'] = '1'
    task['report']['directory'] = str(base/'reports/dev-validation-1'/directory.name)
    result = resolve(profile, task, grants)
    assert result['diagnostics'][0]['code'] == 'A4_NORMALIZATION_INCOMPATIBLE'
    task['report'] = api.bind_report(str(base), str(directory), '2', grants)
    (base/'steps/one.stdout').write_text('changed')
    result = resolve(profile, task, grants)
    assert result['status'] == 'BLOCKED'
    assert result['diagnostics'][0]['code'] == 'A4_SOURCE_INCOMPATIBLE'


def test_external_missing_and_reproduction(profile, resolved_inputs, tmp_path):
    base, directory, task, grants = resolved_inputs
    task['inclusion'] = {'primary:steps/one.stdout': 'EXTERNAL'}
    assert resolve(profile, task, grants)['status'] == 'BLOCKED'
    grants = api.selectors(profile, task)
    result = resolve(profile, task, grants)
    assert result['status'] == 'READY'
    assert next(m for m in result['materials'] if m['ref'] == 'primary:steps/one.stdout')['mode'] == 'EXTERNAL'
    spec = result['spec']
    assert runner.digest(Path(task['inputs']['reproduction']['path'])) in spec['reproduction']
    assert '{run_id}' not in spec['reproduction'] and base.name in spec['reproduction']
    d = package.prepare(spec, tmp_path/'packages'); package.build(d)
    v = package.verify(d/'package.zip', allowed_runs=[str(base)])
    assert v['external'][0]['status'] == 'UNVERIFIED'
    v = package.verify(d/'package.zip', allowed_runs=[str(base)], allowed_sources=[str(base/'steps/one.stdout')])
    assert v['external'][0]['status'] == 'MATCHED'
    assert v['Authenticity']['status'] == 'UNVERIFIED'
    Path(task['inputs']['reproduction']['path']).unlink()
    result = resolve(profile, task, grants)
    assert result['status'] == 'DIAGNOSTIC'
    assert any(m['mode'] == 'MISSING' for m in result['spec']['materials'])


def test_missing_report_fallback_and_required_roles(profile, resolved_inputs, tmp_path):
    base, directory, task, grants = resolved_inputs
    (directory/'COMPLETE.json').unlink()
    result = resolve(profile, task, grants)
    assert result['status'] == 'DIAGNOSTIC', result
    spec = result['spec']; assert spec['report_selections'] == []
    assert set(spec['required_roles']) >= api.BASE_ROLES
    d = package.prepare(spec, tmp_path/'packages'); package.build(d)
    v = package.verify(d/'package.zip')
    assert v['checks']['Completeness']['status'] == 'FAILED'
    assert any('MISSING_ROLE:validation-receipt' == f for f in v['checks']['Completeness']['findings'])


def test_negative_and_diagnostic_reports(profile, setup, tmp_path):
    base = make(setup, xml=xml('<testcase classname="unit" name="negative"><failure/></testcase>'), code=1)
    directory, obj = report.generate(base)
    assert obj['execution']['status'] == 'COMPLETED' and obj['steps'][0]['normalized']['status'] == 'FAIL'
    task = inputs(profile, base, directory, tmp_path); grants = api.selectors(profile, task)
    assert resolve(profile, task, grants)['status'] == 'READY'
    (base/'artifacts/tests.xml').unlink()
    directory, _ = report.generate(base)
    result = resolve(profile, task, grants)
    assert result['status'] == 'DIAGNOSTIC'
    assert any(m['mode'] == 'MISSING' and m['original_name'] == 'tests.xml' for m in result['spec']['materials'])


def test_symlinks_and_scope_guard(profile, resolved_inputs, tmp_path):
    base, directory, task, grants = resolved_inputs
    instructions = Path(task['inputs']['reproduction']['path'])
    outside = tmp_path/'outside.md'; instructions.rename(outside); instructions.symlink_to(outside)
    assert resolve(profile, task, grants)['status'] == 'BLOCKED'
    instructions.unlink(); outside.rename(instructions)
    result = resolve(profile, task, grants)
    spec = result['spec']; spec['materials'][0]['source'] = str(tmp_path/'private')
    with pytest.raises(ValueError, match='scope'): api.check_spec_access(spec, grants)
    with pytest.raises(ValueError, match='Broad'): api.check_access(grants, dict(grants, runs=[str(Path.home()/'ANIMA-Evidence')]))


@pytest.mark.parametrize('negative', [False, True])
def test_real_documentation_integration(profile, setup, tmp_path, negative):
    repo, plan, root = setup
    (repo/'README.md').write_text('# Synthetic documentation\n')
    (repo/'test_documentation.py').write_text('from pathlib import Path\ndef test_documentation():\n    assert Path("README.md").read_text().startswith("# ")\n' +
        ('def test_negative():\n    assert False, "deliberate criterion failure"\n' if negative else ''))
    subprocess.run(['git','-C',str(repo),'add','.'], check=True)
    subprocess.run(['git','-C',str(repo),'commit','-qm','synthetic documentation'], check=True)
    plan['snapshot'].update(sha=runner.git(repo,'rev-parse','HEAD'), tree=runner.git(repo,'rev-parse','HEAD^{tree}'))
    step = plan['steps'][0]
    step.update(argv=[sys.executable, '-B', '-m', 'pytest', '-q', '-p', 'no:cacheprovider',
        'test_documentation.py', '--junitxml={run_dir}/artifacts/tests.xml'], timeout=10,
        expected_artifacts=[dict(path='artifacts/tests.xml', required=True, format='JUnit XML', sha256=None)])
    step['producer'].update(kind='pytest-junit', junit='artifacts/tests.xml')
    plan['timeout'] = 15
    base = runner.prepare(plan, root); terminal = runner.execute(base)
    assert terminal['status'] == 'COMPLETED'
    directory, receipt = report.generate(base, check=True)
    before = report.inventory(base)
    task = inputs(profile, base, directory, tmp_path); grants = api.selectors(profile, task)
    result = resolve(profile, task, grants)
    assert result['status'] == 'READY', result
    d = package.prepare(result['spec'], tmp_path/'packages'); package.build(d)
    verification = package.verify(d/'package.zip', allowed_runs=grants['runs'])
    assert verification['overall'] == 'TECHNICAL_CHECKS_ONLY'
    assert verification['checks']['Integrity']['status'] == 'MATCHED'
    assert verification['checks']['Completeness']['status'] == 'COMPLETE'
    assert verification['checks']['Provenance']['status'] == 'CONSISTENT'
    assert verification['Authenticity']['status'] == 'UNVERIFIED'
    assert receipt['steps'][0]['normalized']['counts']['failed'] == int(negative)
    assert report.inventory(base) == before
    embedded = {m['original_name'] for m in runner.parse_json((d/'plan.json').read_bytes())['materials']}
    assert {'state.json', 'terminal.json', 'tests.xml', 'reproduction.md', 'plan.json'} <= embedded


def test_registered_bytes_and_template_portability(profile, tmp_path):
    destination, bound = api.register_profile(profile, tmp_path/'profiles')
    destination.write_text(json.dumps(profile))
    with pytest.raises(ValueError, match='canonical'): api.load_profile(destination, bound)
    data = api.TEMPLATE.read_text()
    assert '/home/' not in data and 'ANIMA-Evidence' not in data
    assert 'HEAD' not in data and 'latest' not in data


def test_reproduction_no_evaluation(profile, resolved_inputs):
    base, directory, task, grants = resolved_inputs
    path = Path(task['inputs']['reproduction']['path'])
    path.write_text('Forbidden expression: {__import__("os")}')
    task['inputs']['reproduction'].update(bytes=path.stat().st_size, sha256=runner.digest(path))
    assert resolve(profile, task, grants)['status'] == 'BLOCKED'


def test_explicit_missing_input_and_role(profile, resolved_inputs, tmp_path):
    base, directory, task, grants = resolved_inputs
    task['inputs']['reproduction'] = dict(path=None, bytes=None, sha256=None, snapshots=[])
    profile['required_roles'].append('owner-method')
    result = resolve(profile, task, api.selectors(profile, task))
    assert result['status'] == 'DIAGNOSTIC'
    assert any(d['code'] == 'MISSING_ROLE' and d['detail'] == 'owner-method' for d in result['diagnostics'])
    assert 'No execution commands inferred' in result['spec']['reproduction']


def test_primary_symlink_rejected(profile, resolved_inputs, tmp_path):
    base, directory, task, grants = resolved_inputs
    path = base/'steps/one.stdout'; outside = tmp_path/'private'
    path.rename(outside); path.symlink_to(outside)
    assert resolve(profile, task, grants)['status'] == 'BLOCKED'


def test_oversize_requires_explicit_external_or_missing(profile, resolved_inputs, monkeypatch):
    base, directory, task, grants = resolved_inputs
    # Small documentary ceiling exercises explicit missing handling using a primary log.
    (base/'steps/one.stdout').write_text('x'*40000)
    directory, _ = report.generate(base)
    monkeypatch.setattr(package, 'MAX_FILE', 32768)
    result = resolve(profile, task, grants)
    assert result['status'] == 'DIAGNOSTIC', result
    assert any(m['ref'] == 'primary:steps/one.stdout' and m['mode'] == 'MISSING' for m in result['materials'])


def test_cli_resolve_and_profile_hash(profile, resolved_inputs, tmp_path):
    base, directory, task, grants = resolved_inputs
    config = tmp_path/'profile.json'; config.write_bytes(api.canonical(profile))
    for name, value in [('task', task), ('grants', grants)]: (tmp_path/(name+'.json')).write_bytes(report.canonical(value))
    argv = [sys.executable, '-B', '-m', 'scripts.dev_workflow_profiles', 'resolve', '--profile', str(config),
            '--task', str(tmp_path/'task.json'), '--grants', str(tmp_path/'grants.json'), '--profile-sha256', api.binding(profile)['sha256']]
    result = subprocess.run(argv, capture_output=True, text=True, timeout=5)
    assert result.returncode == 0 and json.loads(result.stdout)['status'] == 'READY', result.stderr
    argv[-1] = '0'*64
    result = subprocess.run(argv, capture_output=True, text=True, timeout=5)
    assert result.returncode == 2 and json.loads(result.stdout)['status'] == 'BLOCKED'


@pytest.mark.parametrize('kind', ['blocked', 'interrupted', 'skipped', 'generic'])
def test_nonpositive_execution_is_not_filtered(profile, setup, tmp_path, kind):
    if kind in ('skipped', 'generic'):
        base = make(setup, xml=xml('<testcase classname="unit" name="skip"><skipped/></testcase>') if kind == 'skipped' else None)
    else:
        plan = setup[1]
        if kind == 'blocked': plan['resources'] = {'ram_bytes': 1}
        else:
            plan['steps'][0].update(argv=[sys.executable, '-B', '-c', 'import time;time.sleep(1)'], timeout=.05)
        base = runner.prepare(plan, setup[2]); runner._execute(base)
    directory, receipt = report.generate(base)
    task = inputs(profile, base, directory, tmp_path); grants = api.selectors(profile, task)
    result = resolve(profile, task, grants)
    assert result['status'] in ('READY', 'DIAGNOSTIC'), result
    assert result['spec']['report_selections'][0]['directory'] == str(directory)
    assert (directory/'receipt.json').read_bytes() == report.canonical(receipt)
    if kind in ('skipped', 'generic'): assert receipt['steps'][0]['normalized']['status'] == 'UNKNOWN'
    if kind == 'blocked': assert receipt['execution']['status'] == 'BLOCKED'
    if kind == 'interrupted': assert receipt['execution']['status'] == 'INTERRUPTED'
