"""Ограниченный A2 adapter. Validation/ownership принадлежат runner, не GUI."""
from dataclasses import dataclass
import hashlib
import json
import os
from pathlib import Path
import subprocess
import stat as file_stat
import uuid

from scripts import dev_runner as runner
from .services import ServiceError


def base_path(settings, directory):
    base = Path(directory).absolute()
    if base.parent != Path(settings.runs_root).resolve() or base.resolve() != base:
        raise ServiceError('Run должен быть прямым каталогом выбранного runs root, без symlinks.')
    runner.safe(base, 'plan.json')
    return base


def read(base, name, limit=1048576):
    with runner.safe(base, name).open('rb') as stream:
        data = stream.read(limit + 1)
    if len(data) > limit:
        raise ServiceError('Record превышает ограничение чтения: ' + name)
    return runner.parse_json(data)


def load_plan(base):
    if runner.safe(base, 'plan.json').stat().st_size > 1048576:
        raise ServiceError('Plan больше 1 MiB; GUI preview недоступен.')
    return runner.load(base)


def state_record(base):
    return runner.validate_state(read(base, 'state.json'))


def tools(settings):
    repo = Path(settings.repository_path).resolve()
    for name in ('dev_runner.py', 'dev_report.py', 'run_core_acceptance.py'):
        local = Path(runner.__file__).parent / name
        if (repo / 'scripts' / name).read_bytes() != local.read_bytes():
            raise ServiceError('Инструменты выбранного checkout отличаются от GUI: ' + name)
    return repo


def cli(settings, args):
    repo = tools(settings)
    return [settings.python_executable, '-B', '-m', 'scripts.dev_runner', *args], repo


def prepare(settings, source=None):
    args = ['prepare', '--root', settings.runs_root]
    args += ['--plan', str(source)] if source else ['--documentation', settings.repository_path]
    argv, repo = cli(settings, args)
    result = subprocess.run(argv, cwd=repo, stdin=subprocess.DEVNULL, capture_output=True,
                            text=True, timeout=30, check=False)
    if result.returncode:
        raise ServiceError(result.stderr[-8192:] or 'Prepare failed')
    return preview(settings, result.stdout.strip())


def preview(settings, directory):
    base = base_path(settings, directory)
    # load повторно использует A2 schema/checksum validator.
    plan = load_plan(base)
    if base.name != plan['run_id']:
        raise ServiceError('Run ID/directory mismatch')
    state = state_record(base)
    mismatches = []
    if Path(plan['snapshot']['repo']).resolve() != Path(settings.repository_path).resolve():
        mismatches.append('repository mismatch: выбран другой repository')
    try:
        runner.provenance(plan)
    except (ValueError, OSError, subprocess.SubprocessError) as exc:
        detail = str(exc)
        try:
            actual = json.loads(detail.split('Checkout mismatch/dirty: ', 1)[1])
            if actual['status']: mismatches.append('dirty checkout: ' + actual['status'])
            if any(actual[k] != plan['snapshot'][k] for k in ('sha', 'tree')): mismatches.append('snapshot mismatch: SHA/tree')
            if actual['repo'] != plan['snapshot']['repo']: mismatches.append('repository mismatch: actual root')
        except (ValueError, KeyError, IndexError):
            mismatches.append('snapshot validation unavailable: ' + detail)
    return {'directory': str(base), 'plan': plan, 'checksum': runner.digest(base / 'plan.json'),
            'state': state, 'mismatches': mismatches}


@dataclass(frozen=True)
class Confirmation:
    directory: str
    checksum: str
    revision: int
    settings: str


def checked(settings, directory, checksum):
    try:
        current = preview(settings, directory)
    except (ValueError, OSError, KeyError) as exc:
        raise ServiceError('invalid plan/state: ' + str(exc)) from exc
    reasons = list(current['mismatches'])
    if current['checksum'] != checksum: reasons.append('checksum changed')
    if current['state']['status'] != 'PREPARED': reasons.append('state is not PREPARED: ' + current['state']['status'])
    if reasons: raise ServiceError('; '.join(reasons) + '; Обновите preview.')
    return current


def confirm(settings, selected, revision):
    current = checked(settings, selected['directory'], selected['checksum'])
    return Confirmation(current['directory'], current['checksum'], revision, repr(settings))


def launch(settings, token, revision, operation_root=None):
    if token.revision != revision or token.settings != repr(settings):
        raise ServiceError('settings revision changed; обновите preview.')
    current = checked(settings, token.directory, token.checksum)
    argv, repo = cli(settings, ['run', token.directory])
    # Только local diagnostics, не primary run. Каждый startup имеет уникальную identity.
    xdg = os.environ.get('XDG_STATE_HOME', '')
    root = Path(operation_root or (Path(xdg) if Path(xdg).is_absolute() else Path.home() / '.local/state') / 'anima-development-console/operations')
    resolved = root.resolve()
    if resolved.is_relative_to(repo) or resolved.is_relative_to(Path(settings.runs_root).resolve()) or resolved.is_relative_to(Path(settings.evidence_root).resolve()):
        raise ServiceError('Operation logs должны находиться вне checkout/Evidence.')
    root.mkdir(parents=True, exist_ok=True, mode=0o700)
    log = root / (uuid.uuid4().hex + '.log')
    with log.open('xb') as stream:
        os.chmod(log, 0o600)
        child = subprocess.Popen(argv, cwd=repo, stdin=subprocess.DEVNULL, stdout=stream,
                                 stderr=subprocess.STDOUT, start_new_session=True, close_fds=True)
    # Не ждём runner: Popen success не является backend acceptance.
    return {'submission': 'DISPATCHED_NOT_ACCEPTED', 'operation_log': str(log), 'pid': child.pid}


def reconcile(settings, directory):
    base = base_path(settings, directory)
    return runner.reconcile(base)  # тот же exclusive lock; busy не retry


def reporting(base):
    """Только bounded derived-file checks. Это не source provenance verification."""
    errors = runner.safe(base, 'reporting-errors')
    if errors.exists() and next(errors.iterdir(), None):
        return 'REPORTING_ERROR'
    reports = runner.safe(base, 'reports')
    if not reports.exists():
        return 'ABSENT'
    found = False
    visited = 0
    for version in ('1', '2'):
        parent = runner.safe(base, 'reports/dev-validation-' + version)
        if not parent.exists():
            continue
        for directory in parent.iterdir():
            visited += 1
            if visited > 32:
                return 'UNKNOWN_LIMIT'
            found = True
            relative = str(directory.relative_to(base))
            try:
                complete = read(base, relative + '/COMPLETE.json')
                for name in ('receipt.json', 'report.md'):
                    path = runner.safe(base, relative + '/' + name)
                    expected = complete['files'][name]
                    if path.stat().st_size > 16777216:
                        return 'UNKNOWN_DERIVED_SIZE_LIMIT'
                    if path.stat().st_size != expected['bytes'] or runner.digest(path) != expected['sha256']:
                        return 'DIAGNOSTIC_DERIVED_MISMATCH'
                receipt = read(base, relative + '/receipt.json')
                if receipt.get('schema') != 'anima.dev-validation/1' or receipt.get('normalization_version') not in ('1', '2'):
                    return 'UNSUPPORTED_REPORT'
                if receipt['plan']['sha256'] != runner.digest(base / 'plan.json'):
                    return 'DIAGNOSTIC_PLAN_MISMATCH'
                if receipt['run']['run_id'] != base.name:
                    return 'DIAGNOSTIC_RUN_MISMATCH'
                if not receipt['validation']['authoritative_final']:
                    return 'DIAGNOSTIC_REPORT'
            except (OSError, ValueError, KeyError, TypeError):
                return 'PARTIAL_OR_UNKNOWN'
    return 'READY_DERIVED_ONLY; SOURCES_UNCHECKED' if found else 'ABSENT'


def list_runs(settings, offset=0):
    root = Path(settings.runs_root)
    if not root.exists():
        return [], False
    rows = []
    # Одна страница; scandir без рекурсивного обхода/сортировки всего root.
    with os.scandir(root) as entries:
        index = 0
        more = False
        for entry in entries:
            if not entry.is_dir(follow_symlinks=False):
                continue
            if index < offset:
                index += 1
                continue
            if len(rows) >= settings.page_limit:
                more = True
                break
            base = Path(entry.path).absolute()
            aggregate = not any((base / n).exists() for n in ('plan.json', 'plan.sha256', 'state.json', 'lifecycle.json')) and all((base / n).is_file() for n in ('method.json', 'method.sha256', 'results.json'))
            row = {'directory': str(base), 'run_id': entry.name, 'status': 'UNKNOWN', 'stage': '?',
                   'sha': '?', 'reporting': 'UNKNOWN', 'observation': 'Живость не проверена', 'utc': '?', 'duration': None, 'diagnostic': ''}
            try:
                if aggregate:
                    row.update(status='NON_RUN_AGGREGATE', diagnostic='Acceptance aggregate: method/checksum/results, без A2 records')
                    rows.append(row)
                    continue
                base_path(settings, base)
                plan = load_plan(base)
                state = state_record(base)
                if plan['run_id'] != base.name:
                    raise ServiceError('Run ID mismatch')
                row.update(stage=plan['stage'], sha=plan['snapshot']['sha'], status=state['status'], utc=state['utc'])
                row['reporting'] = reporting(base)
                observations = runner.safe(base, 'reconciliation')
                latest = None
                if observations.exists():
                    for n, path in enumerate(observations.iterdir()):
                        if n >= 128:
                            row['diagnostic'] = 'Observation scan limit; последний observation UNKNOWN'
                            latest = None
                            break
                        observation = read(base, 'reconciliation/' + path.name)
                        if latest is None or observation.get('observed_utc', '') > latest.get('observed_utc', ''):
                            latest = observation
                if latest:
                    row['observation'] = json.dumps(latest, ensure_ascii=False)
                terminal = runner.safe(base, 'terminal.json')
                if terminal.exists():
                    row['duration'] = read(base, 'terminal.json').get('duration')
            except (ValueError, OSError, KeyError, TypeError) as exc:
                row['diagnostic'] = str(exc)
            rows.append(row)
    return rows, more


def log_chunk(settings, directory, step_id, stream, cursor=None):
    base = base_path(settings, directory)
    plan = load_plan(base)
    if step_id not in [step['id'] for step in plan['steps']] or stream not in ('stdout', 'stderr'):
        raise ServiceError('Недопустимый step/stream')
    path = runner.safe(base, f'steps/{step_id}.{stream}')
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    with os.fdopen(fd, 'rb') as file:
        stat = os.fstat(file.fileno())
        if not file_stat.S_ISREG(stat.st_mode):
            raise ServiceError('Лог не является regular file.')
        identity = (stat.st_dev, stat.st_ino)
        reset = cursor is None or cursor['identity'] != identity or stat.st_size < cursor['offset'] or stat.st_mtime_ns != cursor['mtime']
        start = max(0, stat.st_size - settings.log_initial_bytes) if reset else cursor['offset']
        file.seek(start)
        data = file.read(min(settings.log_initial_bytes, settings.log_limit_bytes))
        end = start + len(data)
    return {'data': data, 'reset': reset, 'truncated': start > 0 or end < stat.st_size,
            'cursor': {'identity': identity, 'offset': end, 'mtime': stat.st_mtime_ns}}


def observe(settings, directory):
    base = base_path(settings, directory)
    plan = load_plan(base)
    saved = state_record(base)
    value = {'directory': str(base), 'run_id': plan['run_id'], 'stage': plan['stage'],
             'sha': plan['snapshot']['sha'], 'status': saved['status'], 'utc': saved['utc'],
             'reporting': reporting(base), 'observation': 'Живость не проверена', 'diagnostic': ''}
    folder = runner.safe(base, 'reconciliation')
    latest = None
    for index, path in enumerate(folder.iterdir()):
        if index >= 128:
            value['observation'] = 'UNKNOWN: observation limit'; break
        record = read(base, 'reconciliation/' + path.name)
        if latest is None or record.get('observed_utc', '') > latest.get('observed_utc', ''): latest = record
    else:
        if latest: value['observation'] = latest
    terminal = runner.safe(base, 'terminal.json')
    value['duration'] = read(base, 'terminal.json').get('duration') if terminal.exists() else None
    return value


def operation_log(path):
    # Path выдаётся только собственным launch DTO, не из manifest/пользовательского поля.
    with Path(path).open('rb') as stream:
        stream.seek(0, 2); size = stream.tell(); stream.seek(max(0, size - 8192))
        return stream.read(8192).decode('utf-8', errors='replace')
