"""Bounded Linux runner contract tests; all workloads and repos are synthetic."""
import copy
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import time

import pytest

from scripts import dev_runner as r

CLI = Path(r.__file__).resolve()


@pytest.fixture
def setup(tmp_path):
    repo = tmp_path / 'repo'; repo.mkdir()
    for args in (['init', '-q'], ['config', 'user.email', 'test@example.invalid'],
                 ['config', 'user.name', 'Runner Test']):
        subprocess.run(['git', '-C', str(repo), *args], check=True)
    (repo / 'source').write_text('synthetic')
    subprocess.run(['git', '-C', str(repo), 'add', '.'], check=True)
    subprocess.run(['git', '-C', str(repo), 'commit', '-qm', 'fixture'], check=True)
    plan = r.documentation_plan(repo, 'synthetic')
    step = plan['steps'][0]
    step.update(id='one', argv=[sys.executable, '-B', '-c', 'print("hello", flush=True)'],
                timeout=1, expected_artifacts=[], producer=dict(name='python', version=sys.version, kind='generic', junit=None))
    plan.update(timeout=5, grace=.15, inputs=[])
    return repo, plan, tmp_path / 'runs'


def prepared(setup, script=None):
    repo, plan, root = setup
    if script:
        plan['steps'][0]['argv'] = [sys.executable, '-B', '-c', script]
    return r.prepare(plan, root)


def test_prepare_immutable_and_refuse_reuse(setup):
    base = prepared(setup)
    before = (base / 'plan.json').read_bytes()
    assert r.execute(base)['status'] == 'COMPLETED'
    assert (base / 'plan.json').read_bytes() == before
    assert r.digest(base / 'plan.json') == (base / 'plan.sha256').read_text().strip()
    assert json.loads((base / 'terminal.json').read_text())['outcomes'][0]['criterion'] == 'UNKNOWN'
    with pytest.raises(FileExistsError):
        r.prepare(setup[1], setup[2])
    with pytest.raises(ValueError):
        r.execute(base)


def test_sequential_steps(setup):
    plan = setup[1]
    step = copy.deepcopy(plan['steps'][0]); step.update(id='two', dependencies=['one'])
    plan['steps'].append(step)
    result = r.execute(prepared(setup))
    assert result['status'] == 'COMPLETED'
    assert [s['id'] for s in result['outcomes']] == ['one', 'two']


@pytest.mark.parametrize('code,status', [(1, 'COMPLETED'), (3, 'FAILED')])
def test_negative_vs_unexpected(setup, code, status):
    result = r.execute(prepared(setup, f'raise SystemExit({code})'))
    assert result['status'] == status
    if code == 1:
        assert result['outcomes'][0]['criterion'] == 'FAIL'


def test_real_failing_pytest_junit(setup):
    repo, plan, _ = setup
    (repo / 'test_small.py').write_text('def test_negative():\n    assert False\n')
    subprocess.run(['git', '-C', str(repo), 'add', '.'], check=True)
    subprocess.run(['git', '-C', str(repo), 'commit', '-qm', 'test'], check=True)
    plan['snapshot'].update(sha=r.git(repo, 'rev-parse', 'HEAD'), tree=r.git(repo, 'rev-parse', 'HEAD^{tree}'))
    step = plan['steps'][0]
    step.update(argv=[sys.executable, '-B', '-m', 'pytest', '-q', '-p', 'no:cacheprovider',
                      'test_small.py', '--junitxml={run_dir}/artifacts/test.xml'], timeout=10)
    step['producer'].update(kind='pytest-junit', junit='artifacts/test.xml')
    step['expected_artifacts'] = [dict(path='artifacts/test.xml', required=True, format='JUnit XML', sha256=None)]
    plan['timeout'] = 15
    result = r.execute(prepared(setup))
    assert result['status'] == 'COMPLETED'
    assert result['outcomes'][0]['criterion'] == 'FAIL'


@pytest.mark.parametrize('fault', ['executable', 'resources', 'dirty', 'sha', 'input', 'cwd'])
def test_blocked_and_dependents(setup, fault):
    repo, plan, _ = setup
    step = plan['steps'][0]
    if fault == 'executable': step['argv'][0] = '/nonexistent/anima-test-command'
    if fault == 'resources': plan['resources'] = {'ram_bytes': 1000}
    if fault == 'dirty': (repo / 'unexpected').write_text('dirty')
    if fault == 'sha': plan['snapshot']['sha'] = '0' * 40
    if fault == 'input': plan['inputs'] = [dict(path=str(repo / 'missing'), sha256='0'*64, bytes=0)]
    if fault == 'cwd': step['cwd'] = str(repo / 'missing')
    second = copy.deepcopy(step); second.update(id='two', dependencies=['one']); plan['steps'].append(second)
    result = r.execute(prepared(setup))
    assert result['status'] == 'BLOCKED'
    assert result['outcomes'][1]['outcome'] == 'SKIPPED'
    assert not (setup[2] / plan['run_id'] / 'steps/one.stdout').exists()


def test_missing_artifact_and_changing_checkout(setup):
    step = setup[1]['steps'][0]
    step['expected_artifacts'] = [dict(path='artifacts/missing', required=True, format='text', sha256=None)]
    assert r.execute(prepared(setup))['status'] == 'FAILED'
    setup[1]['run_id'] = 'changed'
    step['expected_artifacts'] = []
    result = r.execute(prepared(setup, 'from pathlib import Path; Path("source").write_text("changed")'))
    assert result['status'] == 'FAILED' and 'dirty' in result['reason']


def test_timeout_and_partial_logs(setup):
    result = r.execute(prepared(setup, 'import sys,time; print("out",flush=True); print("err",file=sys.stderr,flush=True); time.sleep(30)'))
    assert result['status'] == 'INTERRUPTED'
    base = setup[2] / setup[1]['run_id']
    assert 'out' in (base / 'steps/one.stdout').read_text()
    assert 'err' in (base / 'steps/one.stderr').read_text()
    assert result['outcomes'][0]['signal'] == signal.SIGTERM


def wait_state(base):
    deadline = time.monotonic() + 5
    while time.monotonic() < deadline:
        current = json.loads((base / 'state.json').read_text())
        if current.get('workload'):
            return current
        time.sleep(.01)
    raise AssertionError('runner never started')


@pytest.mark.parametrize('sig', [signal.SIGTERM, signal.SIGKILL])
def test_signal_and_reconcile(setup, sig):
    setup[1]['steps'][0]['timeout'] = 10
    base = prepared(setup, 'import time; print("started",flush=True); time.sleep(.6)')
    runner = subprocess.Popen([sys.executable, '-B', str(CLI), 'run', str(base)], stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    try:
        saved = wait_state(base)
        if sig == signal.SIGKILL:
            with pytest.raises(ValueError, match='locked'):
                r.execute(base)
        runner.send_signal(sig); runner.wait(timeout=5)
        if sig == signal.SIGKILL:
            observed = r.reconcile(base)
            assert observed['decision'] == 'WORKLOAD_ACTIVE_OR_IDENTITY_UNKNOWN'
            assert json.loads((base / 'state.json').read_text())['status'] == 'RUNNING'
            # Wait for our synthetic child via its identity; never signal an unrelated PID.
            deadline = time.monotonic() + 4
            while r.members(saved['workload']['process']['pgid']) and time.monotonic() < deadline:
                time.sleep(.02)
            assert r.reconcile(base)['decision'] == 'CONFIRMED_LOSS'
        assert json.loads((base / 'state.json').read_text())['status'] == 'INTERRUPTED'
    finally:
        if runner.poll() is None:
            runner.terminate(); runner.wait(timeout=5)


def test_unknown_identity_reconciliation(setup):
    base = prepared(setup)
    r.state(base, 'RUNNING', runner=None, step='one')
    assert r.reconcile(base)['decision'] == 'UNKNOWN'
    assert json.loads((base / 'state.json').read_text())['status'] == 'RUNNING'
    ident = r.identity(os.getpid()); ident['process']['start'] += 1
    assert r.alive(ident) == 'UNKNOWN'


def test_changed_plan(setup):
    base = prepared(setup)
    (base / 'plan.json').write_text('{}')
    with pytest.raises(ValueError, match='Changed plan'):
        r.execute(base)


@pytest.mark.parametrize('fault', ['version', 'type', 'id', 'dependency', 'artifact', 'env', 'symlink'])
def test_validation_and_paths(setup, fault):
    repo, plan, root = setup
    if fault == 'version': plan['protocol_version'] = 'future'
    if fault == 'type': plan['timeout'] = True
    if fault == 'id': plan['steps'].append(copy.deepcopy(plan['steps'][0]))
    if fault == 'dependency': plan['steps'][0]['dependencies'] = ['later']
    if fault == 'artifact': plan['steps'][0]['expected_artifacts'] = [dict(path='artifacts/../../escape', required=True, format='x', sha256=None)]
    if fault == 'env': plan['environment']['TOKEN'] = 'never-record'
    if fault == 'symlink':
        root.symlink_to(repo, target_is_directory=True)
    with pytest.raises(ValueError):
        r.prepare(plan, root)


def test_artifact_symlink(setup):
    base = prepared(setup)
    (base / 'artifacts/link').symlink_to(setup[0] / 'source')
    with pytest.raises(ValueError, match='Symlink'):
        r.safe(base, 'artifacts/link')


def test_sigkill_escalation_and_descendant_cleanup(setup):
    script = 'import signal,time; signal.signal(signal.SIGTERM,signal.SIG_IGN); print("ready",flush=True); time.sleep(30)'
    setup[1]['steps'][0]['timeout'] = .15
    result = r.execute(prepared(setup, script))
    assert result['status'] == 'INTERRUPTED'
    assert result['outcomes'][0]['signal'] == signal.SIGKILL
    assert not r.members(result['outcomes'][0]['identity']['process']['pgid'])


def test_corrupt_artifact_and_duplicate_json(setup):
    step = setup[1]['steps'][0]
    step['argv'] = [sys.executable, '-B', '-c', 'import sys; from pathlib import Path; Path(sys.argv[1]).write_text("bad")', '{run_dir}/artifacts/result']
    step['expected_artifacts'] = [dict(path='artifacts/result', required=True, format='text', sha256='0'*64)]
    assert r.execute(prepared(setup))['status'] == 'FAILED'
    with pytest.raises(ValueError, match='Duplicate JSON'):
        r.parse_json('{"a": 1, "a": 2}')


def test_output_and_record_symlink_protection(setup):
    repo, plan, root = setup
    with pytest.raises(ValueError, match='checkout'):
        r.prepare(plan, repo / 'nested' / 'runs')
    base = prepared(setup)
    (base / 'state.json').unlink()
    (base / 'state.json').symlink_to(repo / 'source')
    with pytest.raises(ValueError, match='Symlink'):
        r.execute(base)
    assert (repo / 'source').read_text() == 'synthetic'


def test_confirmed_active_runner_is_not_stale(setup):
    base = prepared(setup)
    r.state(base, 'RUNNING', runner=r.identity(os.getpid()), step='one')
    assert r.reconcile(base)['decision'] == 'ACTIVE_RUNNER'


def test_group_identity_refuses_signal(setup):
    saved = r.identity(os.getpid())
    saved['process']['start'] += 1
    with pytest.raises(ValueError, match='Unconfirmed'):
        r.signal_group(saved, signal.SIGTERM)


def test_existing_terminal_prevents_execution(setup):
    base = prepared(setup)
    (base / 'terminal.json').write_text('preserved')
    with pytest.raises(ValueError, match='Existing execution outputs'):
        r.execute(base)
    assert (base / 'terminal.json').read_text() == 'preserved'
    assert not (base / 'steps/one.stdout').exists()


def test_overall_timeout_across_steps(setup):
    plan = setup[1]
    plan['timeout'] = .3
    plan['steps'][0]['argv'] = [sys.executable, '-B', '-c', 'import time; time.sleep(.2)']
    second = copy.deepcopy(plan['steps'][0]); second.update(id='two', dependencies=['one'])
    plan['steps'].append(second)
    result = r.execute(prepared(setup))
    assert result['status'] == 'INTERRUPTED'


def test_escaped_group_not_signalled(setup):
    # Exercise rejection through synthetic identity only, without creating foreign workloads.
    ident = r.identity(os.getpid())
    ident['process']['pgid'] = ident['process']['pid'] + 100000
    with pytest.raises(ValueError, match='Unconfirmed'):
        r.signal_group(ident, signal.SIGTERM)


def test_argv_braces_are_literal(setup):
    result = r.execute(prepared(setup, 'print({"literal": 1})'))
    assert result['status'] == 'COMPLETED'


@pytest.mark.parametrize('error', [FileNotFoundError(2, 'gone'), ProcessLookupError(3, 'gone')])
def test_proc_disappearing_stat_is_absent(monkeypatch, error):
    original = Path.read_text
    def disappearing(path, *args, **kwargs):
        if str(path) == '/proc/99999999/stat':
            raise error
        return original(path, *args, **kwargs)
    monkeypatch.setattr(Path, 'read_text', disappearing)
    assert r.proc(99999999) is None


def test_unrelated_process_exit_does_not_abort_workload(setup, monkeypatch):
    original_entries = Path.iterdir
    original_read = Path.read_text
    def entries(path):
        if path == Path('/proc'):
            return iter([Path('/proc/99999999'), *original_entries(path)])
        return original_entries(path)
    def disappearing(path, *args, **kwargs):
        if str(path) == '/proc/99999999/stat':
            raise ProcessLookupError(3, 'No such process')
        return original_read(path, *args, **kwargs)
    monkeypatch.setattr(Path, 'iterdir', entries)
    monkeypatch.setattr(Path, 'read_text', disappearing)
    result = r.execute(prepared(setup, 'import time; time.sleep(.05); print("completed")'))
    assert result['status'] == 'COMPLETED'
    assert result['outcomes'][0]['exit_code'] == 0
    assert (Path(setup[2])/'synthetic/steps/one.stdout').read_text().strip() == 'completed'


@pytest.mark.parametrize('error', [PermissionError(13, 'denied'), OSError(5, 'I/O failure')])
def test_proc_read_errors_are_not_confirmed_absence(monkeypatch, error):
    original = Path.read_text
    def broken(path, *args, **kwargs):
        if str(path) == '/proc/99999999/stat':
            raise error
        return original(path, *args, **kwargs)
    monkeypatch.setattr(Path, 'read_text', broken)
    with pytest.raises(type(error)):
        r.proc(99999999)
