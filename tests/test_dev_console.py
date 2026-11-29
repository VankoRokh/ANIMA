"""Короткие headless проверки A6.1; Tk не импортируется."""
from dataclasses import asdict, replace
import os
from pathlib import Path
import subprocess
import sys
import threading
import time

import pytest

from scripts.dev_console import services as svc
from scripts.dev_console import settings as cfg
from scripts.dev_console.tasks import Dispatcher


def test_defaults_and_no_tk(tmp_path):
    settings = cfg.defaults(tmp_path)
    assert settings.repository_path == str(tmp_path)
    assert settings.runs_root == str(Path(settings.evidence_root) / 'runs')
    assert settings.schema == cfg.SCHEMA
    assert cfg.validate(asdict(settings)) == settings
    # Fresh interpreter proves headless module imports do not load Tk.
    code = ('import sys; import scripts.dev_console.settings, scripts.dev_console.tasks, '
            'scripts.dev_console.services; assert "tkinter" not in sys.modules')
    subprocess.run([sys.executable, '-B', '-c', code], check=True)


def test_xdg_resolution(tmp_path):
    assert cfg.config_path({'XDG_CONFIG_HOME': str(tmp_path)}, home='/unused') == tmp_path / cfg.APP / 'settings.json'
    assert cfg.config_path({}, home=tmp_path) == tmp_path / '.config' / cfg.APP / 'settings.json'
    assert cfg.config_path({'XDG_CONFIG_HOME': 'relative'}, home=tmp_path) == cfg.config_path({}, home=tmp_path)


def test_roundtrip_atomic_and_permissions(tmp_path, monkeypatch):
    settings = cfg.defaults(tmp_path / 'repo')
    path = tmp_path / 'config/settings.json'
    actual_replace = os.replace
    calls = []

    def observed(source, target):
        assert cfg.load(source) == settings
        assert Path(source).parent == path.parent
        calls.append(target)
        return actual_replace(source, target)

    monkeypatch.setattr(cfg.os, 'replace', observed)
    cfg.save(path, settings)
    assert cfg.load(path) == settings
    assert calls == [path]
    assert path.stat().st_mode & 0o777 == 0o600
    assert sorted(p.name for p in path.parent.iterdir()) == ['settings.json']
    assert not Path(settings.evidence_root).is_relative_to(tmp_path)  # no fixture Evidence created


def test_atomic_failure_preserves_original(tmp_path, monkeypatch):
    path = tmp_path / 'settings.json'
    settings = cfg.defaults(tmp_path / 'repo')
    cfg.save(path, settings)
    original = path.read_bytes()

    def fail(*args):
        raise OSError('synthetic replace failure')

    monkeypatch.setattr(cfg.os, 'replace', fail)
    with pytest.raises(OSError):
        cfg.save(path, replace(settings, page_limit=20))
    assert path.read_bytes() == original
    assert list(tmp_path.glob('.settings-*')) == []


@pytest.mark.parametrize('raw', [b'{broken', b'{"schema":"unsupported"}',
                                      b'{"schema":1,"schema":2}', b'[]', b'\xff'])
def test_malformed_preserved_and_explicit_restore(tmp_path, raw):
    path = tmp_path / 'settings.json'
    path.write_bytes(raw)
    settings = cfg.defaults(tmp_path / 'repo')
    with pytest.raises(cfg.SettingsError):
        cfg.load(path)
    with pytest.raises(cfg.SettingsError):
        cfg.save(path, settings)
    assert path.read_bytes() == raw
    backup = cfg.save(path, settings, restore=True)
    assert backup.read_bytes() == raw
    assert cfg.load(path) == settings


@pytest.mark.parametrize(('field', 'value'), [
    ('schema', 'anima.dev-console-settings/9'), ('schema', None),
    ('repository_path', 12), ('repository_path', 'relative'), ('python_executable', ''),
    ('font_scale', True), ('font_scale', float('nan')), ('font_scale', 3),
    ('page_limit', True), ('page_limit', '100'), ('page_limit', 0),
    ('theme', []), ('theme', ''), ('log_limit_bytes', 1024),
])
def test_invalid_types_versions_values(tmp_path, field, value):
    data = asdict(cfg.defaults(tmp_path))
    data[field] = value
    with pytest.raises(cfg.SettingsError):
        cfg.validate(data)


def test_settings_not_written_inside_checkout_or_symlink(tmp_path):
    repo = tmp_path / 'repo'
    repo.mkdir()
    settings = cfg.defaults(repo)
    with pytest.raises(cfg.SettingsError):
        cfg.save(repo / 'settings.json', settings)
    target = tmp_path / 'target.json'
    target.write_bytes(b'original')
    link = tmp_path / 'link.json'
    link.symlink_to(target)
    with pytest.raises(cfg.SettingsError):
        cfg.save(link, settings, restore=True)
    assert target.read_bytes() == b'original'


@pytest.fixture
def repo(tmp_path):
    path = tmp_path / 'repo'
    path.mkdir()
    def git(*args):
        return subprocess.check_output(['git', '-C', str(path), *args], text=True).strip()
    git('init', '-q')
    git('config', 'user.email', 'synthetic@example.invalid')
    git('config', 'user.name', 'Synthetic')
    (path / 'file').write_text('initial')
    git('add', 'file')
    git('commit', '-qm', 'fixture')
    return path, git


def test_git_clean_dirty_detached(repo):
    path, git = repo
    clean = svc.git_state(path)
    assert clean.status == 'CLEAN'
    assert clean.sha == git('rev-parse', 'HEAD')
    assert clean.branch == git('branch', '--show-current')
    (path / 'file').write_text('changed')
    assert svc.git_state(path).status == 'DIRTY'
    (path / 'file').write_text('initial')
    (path / 'untracked').write_text('untracked')
    assert svc.git_state(path).status == 'DIRTY'
    git('checkout', '--detach', '-q')  # only synthetic test repo
    assert svc.git_state(path).branch == 'detached HEAD'


def test_missing_repository_and_python(tmp_path):
    settings = replace(cfg.defaults(tmp_path / 'missing'), python_executable=str(tmp_path / 'missing-python'))
    result = svc.overview(settings)
    assert result['git'] is None and result['git_error']
    assert result['paths']['python']['status'] == 'UNAVAILABLE'
    assert result['paths']['repository_path']['status'] == 'MISSING'
    assert not (tmp_path / 'missing').exists()


def test_existing_not_git(tmp_path):
    with pytest.raises(svc.ServiceError):
        svc.git_state(tmp_path)


def test_selected_python_and_paths(tmp_path):
    settings = replace(cfg.defaults(tmp_path), python_executable=sys.executable,
                       evidence_root=str(tmp_path / 'evidence-not-created'))
    paths = svc.inspect_paths(settings)
    assert paths['python']['status'] == 'AVAILABLE'
    assert paths['python']['version'].startswith('Python ')
    assert paths['evidence_root']['status'] == 'MISSING'
    assert not (tmp_path / 'evidence-not-created').exists()


def test_subprocess_failure_timeout():
    with pytest.raises(svc.ServiceError, match='code 7'):
        svc.command([sys.executable, '-c', 'raise SystemExit(7)'])
    with pytest.raises(svc.ServiceError, match='Timeout'):
        svc.command([sys.executable, '-c', 'import time; time.sleep(2)'], timeout=0.05)
    with pytest.raises(svc.ServiceError, match='запустить'):
        svc.command(['/definitely/not/an/executable'])


def drain_until(dispatcher, revision, count=1):
    results = []
    deadline = time.monotonic() + 2
    while len(results) < count and time.monotonic() < deadline:
        results.extend(dispatcher.drain(revision))
        if len(results) < count:
            threading.Event().wait(0.005)
    assert len(results) == count
    return results


def test_dispatcher_bound_and_duplicate():
    gate = threading.Event()
    dispatcher = Dispatcher(workers=2, capacity=2)
    try:
        first = dispatcher.submit('refresh', 0, lambda: gate.wait(2))
        assert first
        assert dispatcher.submit('refresh', 0, lambda: None) is None
        assert dispatcher.submit('settings', 0, lambda: gate.wait(2))
        assert dispatcher.submit('extra', 0, lambda: None) is None
        assert dispatcher.pending == 2
        gate.set()
        assert all(r.state == 'SUCCEEDED' for r in drain_until(dispatcher, 0, 2))
        assert dispatcher.pending == 0
    finally:
        gate.set()
        dispatcher.close()


def test_worker_exception_and_thread():
    main_thread = threading.get_ident()
    dispatcher = Dispatcher()
    def fail():
        assert threading.get_ident() != main_thread
        raise RuntimeError('synthetic worker failure')
    try:
        dispatcher.submit('failure', 0, fail)
        result = drain_until(dispatcher, 0)[0]
        assert result.state == 'FAILED'
        assert 'synthetic worker failure' in result.error
        assert 'Traceback' in result.details
    finally:
        dispatcher.close()


def test_stale_result_ignored_and_capacity_released():
    finished = threading.Event()
    dispatcher = Dispatcher()
    try:
        dispatcher.submit('overview', 0, lambda: finished.set())
        assert finished.wait(1)
        deadline = time.monotonic() + 1
        while dispatcher.pending and time.monotonic() < deadline:
            assert dispatcher.drain(1) == []
            threading.Event().wait(0.005)
        assert dispatcher.pending == 0
        assert dispatcher.submit('overview', 1, lambda: 'current')
        assert drain_until(dispatcher, 1)[0].value == 'current'
    finally:
        dispatcher.close()


def test_dispatcher_close_does_not_wait_or_publish():
    gate = threading.Event()
    started = threading.Event()
    dispatcher = Dispatcher()
    def operation():
        started.set()
        gate.wait(2)
    dispatcher.submit('blocked', 0, operation)
    assert started.wait(1)
    before = time.monotonic()
    dispatcher.close()
    assert time.monotonic() - before < 0.2
    assert dispatcher.submit('late', 0, lambda: None) is None
    assert dispatcher.drain(0) == []
    gate.set()


def test_missing_display_diagnostic():
    env = dict(os.environ, DISPLAY='')
    result = subprocess.run([sys.executable, '-B', '-m', 'scripts.dev_console'], env=env,
                            capture_output=True, text=True, timeout=5)
    assert result.returncode == 2
    assert 'display' in result.stderr
    assert 'Traceback' not in result.stderr


def test_dispatcher_does_not_hold_interpreter_open():
    code = """
from scripts.dev_console.tasks import Dispatcher
import threading
started = threading.Event()
gate = threading.Event()
def work():
    started.set()
    gate.wait(30)
d = Dispatcher()
d.submit('read', 0, work)
assert started.wait(1)
d.close()
"""
    subprocess.run([sys.executable, '-B', '-c', code], check=True, timeout=2)


def test_settings_unknown_field_and_large_file(tmp_path):
    value = asdict(cfg.defaults(tmp_path))
    value['credentials'] = 'not-allowed'
    with pytest.raises(cfg.SettingsError):
        cfg.validate(value)
    path = tmp_path / 'large.json'
    path.write_bytes(b' ' * 65537)
    with pytest.raises(cfg.SettingsError, match='64 KiB'):
        cfg.load(path)
