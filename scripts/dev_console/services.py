"""Read-only service boundary A6.1. Никаких runner/report/package операций."""
from dataclasses import dataclass
import os
from pathlib import Path
import subprocess
import tempfile


class ServiceError(RuntimeError):
    pass


@dataclass(frozen=True)
class GitState:
    repository: str
    branch: str
    sha: str
    short_sha: str
    status: str


def command(argv, *, timeout=5, allowed=(0,)):
    """argv only; ограниченные память и время, полный environment не регистрируется."""
    try:
        with tempfile.TemporaryFile() as stdout, tempfile.TemporaryFile() as stderr:
            result = subprocess.run(argv, stdin=subprocess.DEVNULL, stdout=stdout,
                                    stderr=stderr, timeout=timeout, check=False)
            stdout.seek(0)
            stderr.seek(0)
            output = stdout.read(65536).decode('utf-8', errors='replace').strip()
            error = stderr.read(8192).decode('utf-8', errors='replace').strip()
        if result.returncode not in allowed:
            raise ServiceError(f'Команда завершилась с code {result.returncode}: {error or output}')
        return result.returncode, output
    except subprocess.TimeoutExpired as exc:
        raise ServiceError(f'Timeout ({timeout} s) при read-only операции.') from exc
    except OSError as exc:
        raise ServiceError(f'Не удалось запустить инструмент: {exc}') from exc


def git_state(repository):
    path = Path(repository)
    if not path.is_dir():
        raise ServiceError(f'Repository отсутствует: {path}')
    prefix = ['git', '--no-optional-locks', '-C', str(path)]
    _, root = command(prefix + ['rev-parse', '--show-toplevel'])
    _, sha = command(prefix + ['rev-parse', '--verify', 'HEAD'])
    _, short = command(prefix + ['rev-parse', '--short', 'HEAD'])
    code, branch = command(prefix + ['symbolic-ref', '--quiet', '--short', 'HEAD'], allowed=(0, 1))
    _, status = command(prefix + ['status', '--porcelain=v1', '--untracked-files=normal'])
    return GitState(root, 'detached HEAD' if code else branch, sha, short, 'DIRTY' if status else 'CLEAN')


def inspect_paths(settings):
    paths = {}
    for name in ('repository_path', 'evidence_root', 'runs_root', 'packages_root', 'workflows_root'):
        path = Path(getattr(settings, name))
        paths[name] = {'path': str(path), 'status': (
            'MISSING' if not path.exists() else 'NOT_DIRECTORY' if not path.is_dir()
            else 'READABLE' if os.access(path, os.R_OK | os.X_OK) else 'UNREADABLE')}
    python = Path(settings.python_executable)
    if not python.is_file() or not os.access(python, os.X_OK):
        paths['python'] = {'path': str(python), 'status': 'UNAVAILABLE', 'version': None}
    else:
        _, version = command([str(python), '--version'])
        paths['python'] = {'path': str(python), 'status': 'AVAILABLE', 'version': version}
    return paths


def overview(settings):
    # Отдельные diagnostics: ошибка Git никогда не становится CLEAN.
    result = {'git': None, 'git_error': None, 'paths': None, 'paths_error': None}
    try:
        result['git'] = git_state(settings.repository_path)
    except ServiceError as exc:
        result['git_error'] = str(exc)
    try:
        result['paths'] = inspect_paths(settings)
    except (OSError, ServiceError) as exc:
        result['paths_error'] = str(exc)
    return result
