"""Версионированные локальные настройки без зависимости от Tk."""
from dataclasses import asdict, dataclass
import json
import math
import os
from pathlib import Path
import sys
import tempfile
import uuid

SCHEMA = 'anima.dev-console-settings/1'
APP = 'anima-development-console'


class SettingsError(ValueError):
    pass


@dataclass(frozen=True)
class Settings:
    schema: str
    repository_path: str
    evidence_root: str
    runs_root: str
    packages_root: str
    python_executable: str
    theme: str = 'system'
    font_scale: float = 1.0
    log_initial_bytes: int = 262144
    log_limit_bytes: int = 1048576
    page_limit: int = 100
    workflows_root: str = ''


def defaults(workspace=None):
    repo = Path(workspace or Path(__file__).resolve().parents[2]).absolute()
    evidence = Path.home() / 'ANIMA-Evidence'
    python = repo / '.venv/bin/python'
    return Settings(SCHEMA, str(repo), str(evidence), str(evidence / 'runs'),
                    str(evidence / 'packages'), str(python if python.is_file() else Path(sys.executable).absolute()), workflows_root=str(evidence/'workflows'))


def config_path(environ=None, home=None):
    env = os.environ if environ is None else environ
    base = env.get('XDG_CONFIG_HOME', '')
    # XDG требует абсолютные paths; относительное значение игнорируется.
    root = Path(base) if base and Path(base).is_absolute() else Path(home or Path.home()) / '.config'
    return root / APP / 'settings.json'


def _pairs(pairs):
    value = {}
    for key, item in pairs:
        if key in value:
            raise SettingsError(f'Повторяющееся поле: {key}')
        value[key] = item
    return value


def validate(value):
    # Additive schema/1 compatibility: old exact field set is accepted in memory.
    if isinstance(value,dict) and set(value)==set(Settings.__dataclass_fields__)-{'workflows_root'}:
        value=dict(value,workflows_root=str(Path(value['evidence_root'])/'workflows') if isinstance(value.get('evidence_root'),str) else '')
    if not isinstance(value, dict) or set(value) != set(Settings.__dataclass_fields__):
        raise SettingsError('Неверная структура settings: нужны только поля schema/1.')
    if value['schema'] != SCHEMA:
        raise SettingsError('Неподдерживаемая schema settings.')
    for key in ('repository_path', 'evidence_root', 'runs_root', 'packages_root', 'python_executable', 'workflows_root'):
        path = value[key]
        if not isinstance(path, str) or not path or '\x00' in path or not Path(path).is_absolute():
            raise SettingsError(f'{key}: требуется абсолютный путь.')
    theme = value['theme']
    if not isinstance(theme, str) or not theme or len(theme) > 64 or any(ord(c) < 32 for c in theme):
        raise SettingsError('theme: неверное имя.')
    scale = value['font_scale']
    if type(scale) not in (int, float) or not math.isfinite(scale) or not 0.75 <= scale <= 2.0:
        raise SettingsError('font_scale: допустимо 0.75–2.0.')
    for key, low, high in (('log_initial_bytes', 1024, 1048576),
                           ('log_limit_bytes', 1024, 16777216), ('page_limit', 1, 1000)):
        if type(value[key]) is not int or not low <= value[key] <= high:
            raise SettingsError(f'{key}: требуется integer {low}–{high}.')
    if value['log_initial_bytes'] > value['log_limit_bytes']:
        raise SettingsError('log_initial_bytes превышает log_limit_bytes.')
    return Settings(**value)


def load(path):
    try:
        with Path(path).open('rb') as stream:
            raw = stream.read(65537)
        if len(raw) > 65536:
            raise SettingsError('Settings больше 64 KiB.')
        return validate(json.loads(raw, object_pairs_hook=_pairs))
    except (OSError, ValueError, UnicodeError) as exc:
        raise SettingsError(f'Не удалось прочитать settings: {exc}') from exc


def _destination(path, settings):
    path = Path(path)
    if path.is_symlink():
        raise SettingsError('Settings symlink не перезаписывается.')
    resolved = path.resolve()
    for repo in (Path(settings.repository_path).resolve(), Path(__file__).resolve().parents[2]):
        if resolved.is_relative_to(repo):
            raise SettingsError('Settings должны находиться вне Git checkout.')
    # Не писать и в другой checkout, если XDG ошибочно указывает туда.
    if any((parent / '.git').exists() for parent in resolved.parents):
        raise SettingsError('Settings directory находится внутри Git checkout.')
    return path


def save(path, settings, *, restore=False):
    """Явный restore сохраняет оригинальные bytes; обычный Save не чинит corruption."""
    settings = validate(asdict(settings))
    path = _destination(path, settings)
    original = path.read_bytes() if path.exists() else None
    if original is not None and not restore:
        load(path)  # Не перезаписывать повреждённый/unsupported оригинал.
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    backup = None
    if restore and original is not None:
        backup = path.with_name(f'settings.backup-{uuid.uuid4().hex}.json')
        with backup.open('xb') as stream:
            os.chmod(backup, 0o600)
            stream.write(original)
            stream.flush()
            os.fsync(stream.fileno())
    payload = (json.dumps(asdict(settings), ensure_ascii=False, sort_keys=True,
                          allow_nan=False, indent=2) + '\n').encode('utf-8')
    fd, temporary = tempfile.mkstemp(prefix='.settings-', dir=path.parent)
    try:
        with os.fdopen(fd, 'wb') as stream:
            stream.write(payload)
            stream.flush()
            os.fsync(stream.fileno())
        current = path.read_bytes() if path.exists() else None
        if current != original:
            raise SettingsError('Settings изменились во время сохранения; выполните Reload.')
        os.replace(temporary, path)
        directory = os.open(path.parent, os.O_RDONLY | os.O_DIRECTORY)
        try:
            os.fsync(directory)
        finally:
            os.close(directory)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)
    return backup
