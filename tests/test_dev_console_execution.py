"""A6.2: synthetic repositories, реальные A2/A3 и независимость от GUI process."""
from dataclasses import replace
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time

import pytest
from scripts import dev_runner as r
from scripts.dev_console import execution as e
from scripts.dev_console.settings import defaults


@pytest.fixture
def setup(tmp_path):
    repo = tmp_path / 'repo'
    (repo / 'scripts').mkdir(parents=True)
    for name in ('dev_runner.py', 'dev_report.py', 'run_core_acceptance.py'):
        shutil.copyfile(Path(r.__file__).parent / name, repo / 'scripts' / name)
    (repo / 'scripts/__init__.py').write_text('')
    (repo / '.venv/bin').mkdir(parents=True)
    python = repo / '.venv/bin/python'
    python.write_text('#!/bin/sh\nexec ' + sys.executable + ' \"$@\"\n')
    python.chmod(0o755)
    (repo / 'tests').mkdir()
    (repo / 'tests/test_documentation.py').write_text('def test_small():\n    assert True\n')
    for args in (['init', '-q'], ['config', 'user.email', 'synthetic@example.invalid'], ['config', 'user.name', 'Synthetic'], ['add', '.'], ['commit', '-qm', 'fixture']):
        subprocess.run(['git', '-C', str(repo), *args], check=True)
    settings = replace(defaults(repo), runs_root=str(tmp_path / 'runs'), evidence_root=str(tmp_path / 'evidence'), python_executable=sys.executable)
    plan = r.documentation_plan(repo, 'synthetic')
    plan['steps'][0].update(id='one', argv=[sys.executable, '-B', '-c', 'print("hello", flush=True)'], producer=dict(name='python', version='3', kind='generic', junit=None), expected_artifacts=[])
    plan.update(timeout=12, grace=.1)
    return settings, plan, tmp_path


def prepared(setup):
    settings, plan, tmp = setup
    return r.prepare(plan, settings.runs_root)


def snapshot(base):
    return {str(p.relative_to(base)): p.read_bytes() for p in base.rglob('*') if p.is_file()}


def wait_terminal(base, seconds=8):
    until = time.monotonic() + seconds
    while time.monotonic() < until:
        if r.read_state(base)['status'] in r.TERMINAL and (base / 'reports').exists():
            reports = list((base / 'reports').glob('*/*/COMPLETE.json'))
            if reports:
                return
        time.sleep(.02)
    pytest.fail('bounded synthetic run timeout')


def test_documentation_prepare_import_and_open(setup):
    settings, plan, tmp = setup
    doc = e.prepare(settings)
    assert doc['state']['status'] == 'PREPARED'
    assert doc['plan']['steps'][0]['producer']['kind'] == 'pytest-junit'
    source = tmp / 'import.json'
    source.write_text(json.dumps(plan))
    view = e.prepare(settings, source)
    base = Path(view['directory'])
    before = snapshot(base)
    assert e.preview(settings, base)['checksum'] == view['checksum']
    assert snapshot(base) == before
    with pytest.raises(e.ServiceError):
        e.prepare(settings, source)


@pytest.mark.parametrize('kind', ['checksum', 'malformed', 'unsupported'])
def test_bad_plan(setup, kind):
    base = prepared(setup)
    if kind == 'checksum':
        (base / 'plan.sha256').write_text('bad')
    else:
        value = '{broken' if kind == 'malformed' else json.dumps(dict(setup[1], protocol_version='unsupported'))
        (base / 'plan.json').write_text(value)
        (base / 'plan.sha256').write_text(r.digest(base / 'plan.json'))
    with pytest.raises((ValueError, e.ServiceError)):
        e.preview(setup[0], base)


@pytest.mark.parametrize('kind', ['dirty', 'repo', 'snapshot'])
def test_mismatch_refuses_confirmation(setup, kind):
    settings, plan, tmp = setup
    if kind == 'snapshot':
        plan['snapshot']['sha'] = '0' * 40
    base = prepared(setup)
    if kind == 'dirty':
        (Path(settings.repository_path) / 'dirty').touch()
    if kind == 'repo':
        settings = replace(settings, repository_path=str(tmp))
    view = e.preview(settings, base)
    assert view['mismatches']
    with pytest.raises(e.ServiceError):
        e.confirm(settings, view, 0)


def test_stale_confirmation_startup_failure_repeat(setup, monkeypatch):
    settings, plan, tmp = setup
    base = prepared(setup)
    token = e.confirm(settings, e.preview(settings, base), 4)
    with pytest.raises(e.ServiceError):
        e.launch(settings, token, 5, tmp / 'operations')
    with pytest.raises(e.ServiceError):
        e.launch(replace(settings, page_limit=3), token, 4, tmp / 'operations')
    def fail(*args, **kwargs):
        raise OSError('synthetic startup failure')
    current = e.preview(settings, base)
    with monkeypatch.context() as patch:
        patch.setattr(e, 'preview', lambda *args: current)
        patch.setattr(e.subprocess, 'Popen', fail)
        with pytest.raises(OSError):
            e.launch(settings, token, 4, tmp / 'operations')
    result = e.launch(settings, token, 4, tmp / 'operations')
    assert result['submission'] == 'DISPATCHED_NOT_ACCEPTED'
    wait_terminal(base)
    with pytest.raises(e.ServiceError):
        e.launch(settings, token, 4, tmp / 'operations')


def test_lock_unknown_and_legacy_negative_records(setup, monkeypatch):
    settings, plan, tmp = setup
    base = prepared(setup)
    with r.lock(base):
        with pytest.raises(ValueError, match='locked'):
            e.reconcile(settings, base)
    # Legacy state без lifecycle не получает современных гарантий.
    (base / 'lifecycle.json').unlink()
    r.state(base, 'RUNNING', runner=None, step='one')
    before = snapshot(base)
    rows, more = e.list_runs(settings)
    assert rows[0]['status'] == 'RUNNING'
    assert rows[0]['observation'] == 'Живость не проверена'
    assert snapshot(base) == before
    monkeypatch.setattr(r, 'signal_group', lambda *args: pytest.fail('no signals from GUI'))
    assert e.reconcile(settings, base)['decision'] == 'UNKNOWN'
    assert r.read_state(base)['status'] == 'RUNNING'
    r.state(base, 'BLOCKED', reason='synthetic negative')
    assert e.list_runs(settings)[0][0]['status'] == 'BLOCKED'
    (base / 'state.json').write_text('{broken')
    assert e.list_runs(settings)[0][0]['diagnostic']


def test_logs_bounded_safe_changed_and_readonly(setup):
    settings, plan, tmp = setup
    base = prepared(setup)
    log = base / 'steps/one.stdout'
    log.write_bytes(b'x' * 1000000)
    before = snapshot(base)
    first = e.log_chunk(settings, base, 'one', 'stdout')
    assert len(first['data']) <= settings.log_initial_bytes
    assert first['truncated']
    assert e.log_chunk(settings, base, 'one', 'stdout', first['cursor'])['data'] == b''
    assert snapshot(base) == before
    log.write_bytes(b'replaced')
    assert e.log_chunk(settings, base, 'one', 'stdout', first['cursor'])['reset']
    for step, stream in (('../outside', 'stdout'), ('one', '../../outside')):
        with pytest.raises(e.ServiceError):
            e.log_chunk(settings, base, step, stream)
    log.unlink()
    log.symlink_to(tmp / 'private')
    with pytest.raises(ValueError):
        e.log_chunk(settings, base, 'one', 'stdout')


def test_detached_actual_gui_process(setup):
    settings, plan, tmp = setup
    marker = tmp / 'started'
    finished = tmp / 'finished'
    release = tmp / 'release-after-gui-exit'
    plan['steps'][0]['argv'] = [sys.executable, '-B', '-c',
        f'import pathlib,time; pathlib.Path({str(marker)!r}).touch(); print("start",flush=True)\nrelease=pathlib.Path({str(release)!r}); deadline=time.monotonic()+5\nwhile not release.exists() and time.monotonic()<deadline: time.sleep(.02)\nif not release.exists(): raise SystemExit(8)\npathlib.Path({str(finished)!r}).touch(); print("end",flush=True)']
    base = prepared(setup)
    code = '''
import json,sys,time,tkinter as tk
from pathlib import Path
from scripts.dev_console.app import Console
from scripts.dev_console.settings import validate
from scripts.dev_console import execution as e
settings=validate(json.loads(sys.argv[1]));base=sys.argv[2];marker=Path(sys.argv[3]);ops=sys.argv[4]
root=tk.Tk();app=Console(root,settings_path=Path(ops).parent/'absent-settings.json',initial_settings=settings,strict_callbacks=True)
root.update()  # cold mapping before unchanged execution observer deadline
start=time.monotonic()
def launch():
    if app.settings_busy:
        root.after(20,launch);return
    app._apply(settings)
    view=e.preview(settings,base);token=e.confirm(settings,view,app.revision)
    app.execution.task('launch',lambda:e.launch(settings,token,app.revision,ops),lambda result:None)
    watch()
def watch():
    if marker.exists():
        app.close();return
    if time.monotonic()-start>5:
        app.exit_code=1;app.close();return
    root.after(20,watch)
root.after(20,launch);root.mainloop();sys.exit(app.exit_code)
'''
    from dataclasses import asdict
    result = subprocess.run([sys.executable, '-B', '-c', code, json.dumps(asdict(settings)), str(base), str(marker), str(tmp / 'operations')], capture_output=True, text=True, timeout=12)
    if result.returncode and 'no display' in result.stderr.lower():
        pytest.skip('Tk display unavailable')
    assert result.returncode == 0, result.stderr
    assert marker.exists() and not finished.exists(), 'GUI must exit before workload finishes'
    release.touch()  # workload разрешается завершиться только после доказанного GUI exit
    wait_terminal(base)
    assert finished.exists()
    assert r.read_state(base)['status'] == 'COMPLETED'
    assert (base / 'steps/one.stdout').read_text() == 'start\nend\n'
    # Новый GUI process получает persistent rows без прежних Popen objects.
    reopen = '''
import json,sys,tkinter as tk
from scripts.dev_console.app import Console
from scripts.dev_console.settings import validate
s=validate(json.loads(sys.argv[1]))
root=tk.Tk();app=Console(root,smoke=True,initial_settings=s,strict_callbacks=True)
def check():
    if app.settings_busy:root.after(20,check);return
    app._apply(s)
    def verify(value):
        rows,more=value
        assert rows[0]['status']=='COMPLETED'
        assert rows[0]['reporting'].startswith(('READY','DIAGNOSTIC'))
        app.close()
    from scripts.dev_console.execution import list_runs
    app.execution.task('runs',lambda:list_runs(s),verify)
root.after(20,check);root.mainloop()
'''
    subprocess.run([sys.executable, '-B', '-c', reopen, json.dumps(asdict(settings))], check=True, timeout=12)
    if os.environ.get('ANIMA_CONSOLE_ACCEPTANCE_ROOT'):
        evidence = Path(os.environ['ANIMA_CONSOLE_ACCEPTANCE_ROOT'])
        evidence.mkdir(parents=True, exist_ok=False)
        shutil.copytree(base, evidence / 'primary-run-copy')
        (evidence / 'observation.json').write_text(json.dumps({'gui_exit_code': result.returncode,
            'gui_exited_before_workload_completion': True, 'workload_started_before_gui_exit': True,
            'workload_completed_after_gui_exit': True, 'reopened_gui_loaded_completed_records': True,
            'execution': r.read_state(base), 'original_run_directory': str(base)}, indent=2))


def test_negative_completion_primary_unchanged(setup):
    settings, plan, tmp = setup
    plan['steps'][0]['argv'] = [sys.executable, '-B', '-c', 'raise SystemExit(1)']
    plan['steps'][0]['outcomes'] = {'0': 'UNKNOWN', '1': 'FAIL'}
    base = prepared(setup)
    assert r.execute(base)['status'] == 'COMPLETED'
    before = snapshot(base)
    row = e.list_runs(settings)[0][0]
    assert row['status'] == 'COMPLETED'
    result = json.loads((base / 'steps/one.result.json').read_text())
    assert 'FAIL' in str(result)
    assert snapshot(base) == before


def test_changed_plan_invalidates_token(setup):
    settings, plan, tmp = setup
    base = prepared(setup)
    token = e.confirm(settings, e.preview(settings, base), 0)
    plan['stage'] = 'changed'
    (base / 'plan.json').write_text(json.dumps(plan))
    (base / 'plan.sha256').write_text(r.digest(base / 'plan.json'))
    with pytest.raises(e.ServiceError):
        e.launch(settings, token, 0, tmp / 'operations')


def test_tools_and_unregistered_path_rejected(setup):
    settings, plan, tmp = setup
    base = prepared(setup)
    with pytest.raises(e.ServiceError):
        e.preview(settings, tmp / 'outside')
    (Path(settings.repository_path) / 'scripts/dev_runner.py').write_text('different')
    with pytest.raises(e.ServiceError, match='отличаются'):
        e.cli(settings, ['status', str(base)])
