"""Linux local developer runner. Execution records with separate local A3 reporting."""
import argparse
from contextlib import contextmanager
from datetime import datetime, timezone
import fcntl
import hashlib
import json
import math
import os
from pathlib import Path
import platform
import re
import shutil
import signal
import subprocess
import sys
import time
import uuid
import xml.etree.ElementTree as ET

VERSION = 'anima.dev-run/1'
ENV_KEYS = {'PATH', 'LANG', 'LC_ALL', 'PYTHONHASHSEED',
            'PYTHONUNBUFFERED', 'PYTHONDONTWRITEBYTECODE'}
TERMINAL = {'COMPLETED', 'FAILED', 'INTERRUPTED', 'BLOCKED'}


def utc():
    return datetime.now(timezone.utc).isoformat()


def digest(path):
    h = hashlib.sha256()
    with open(path, 'rb') as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def keys(obj, names):
    require(type(obj) is dict and set(obj) == set(names.split()),
            'Invalid object fields: ' + names)


def number(value):
    require(type(value) in (float, int) and math.isfinite(value) and value > 0,
            'Expected finite positive duration')


def identifier(value):
    require(type(value) is str and re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_-]{0,79}', value),
            'Invalid ID')


def absolute(value):
    require(type(value) is str and Path(value).is_absolute() and '\0' not in value,
            'Expected absolute path')


def artifact(value):
    require(type(value) is str and value.startswith('artifacts/') and
            all(p not in ('', '.', '..') for p in value.split('/')) and
            '\\' not in value and '\0' not in value, 'Unsafe artifact path')


def validate(plan):
    keys(plan, 'protocol_version plan_version run_id stage snapshot steps inputs environment timeout grace resources')
    require(plan['protocol_version'] == VERSION and type(plan['plan_version']) is int
            and plan['plan_version'] == 1, 'Unsupported version')
    identifier(plan['run_id'])
    require(type(plan['stage']) is str and bool(plan['stage']), 'Invalid stage')
    keys(plan['snapshot'], 'repo sha tree')
    absolute(plan['snapshot']['repo'])
    for field in ('sha', 'tree'):
        require(type(plan['snapshot'][field]) is str and
                re.fullmatch('[0-9a-f]{40}', plan['snapshot'][field]), 'Invalid Git identity')
    number(plan['timeout']); number(plan['grace'])
    require(type(plan['environment']) is dict and set(plan['environment']) <= ENV_KEYS,
            'Environment outside allowlist')
    require(all(type(v) is str and '\0' not in v for v in plan['environment'].values()),
            'Invalid environment value')
    require(type(plan['resources']) is dict and all(
        type(k) is str and type(v) in (float, int) and math.isfinite(v) and v > 0
        for k, v in plan['resources'].items()), 'Invalid resources')
    require(type(plan['inputs']) is list, 'Invalid inputs')
    for item in plan['inputs']:
        keys(item, 'path sha256 bytes'); absolute(item['path'])
        require(type(item['sha256']) is str and re.fullmatch('[0-9a-f]{64}', item['sha256']), 'Invalid hash')
        require(type(item['bytes']) is int and item['bytes'] >= 0, 'Invalid bytes')
    require(type(plan['steps']) is list and bool(plan['steps']), 'Empty steps')
    seen, outputs = set(), set()
    for step in plan['steps']:
        keys(step, 'id argv cwd dependencies timeout producer outcomes expected_artifacts preconditions')
        identifier(step['id']); require(step['id'] not in seen, 'Duplicate step')
        require(type(step['dependencies']) is list and all(type(d) is str and d in seen for d in step['dependencies'])
                and len(set(step['dependencies'])) == len(step['dependencies']), 'Invalid dependencies/order')
        seen.add(step['id']); absolute(step['cwd']); number(step['timeout'])
        require(type(step['argv']) is list and bool(step['argv']) and
                all(type(a) is str and '\0' not in a for a in step['argv']) and step['argv'][0], 'Invalid argv')
        require(type(step['producer']) is dict, 'Invalid producer object')
        keys(step['producer'], 'name version kind junit' + (' required_tests' if 'required_tests' in step['producer'] else ''))
        if 'required_tests' in step['producer']:
            required_tests = step['producer']['required_tests']
            require(step['producer']['kind'] == 'pytest-junit' and type(required_tests) is list, 'Invalid required tests')
            identities = set()
            for item in required_tests:
                keys(item, 'classname name')
                require(all(type(item[k]) is str and item[k] for k in ('classname', 'name')), 'Invalid test identity')
                identity_pair = (item['classname'], item['name'])
                require(identity_pair not in identities, 'Duplicate required test')
                identities.add(identity_pair)
        require(all(type(step['producer'][k]) is str and step['producer'][k]
                    for k in ('name', 'version')), 'Invalid producer')
        require(step['producer']['kind'] in ('generic', 'pytest-junit'), 'Unsupported producer')
        if step['producer']['kind'] == 'pytest-junit':
            artifact(step['producer']['junit'])
        else:
            require(step['producer']['junit'] is None, 'Generic producer has no JUnit')
        require(type(step['outcomes']) is dict and bool(step['outcomes']) and all(
            type(k) is str and re.fullmatch(r'0|[1-9][0-9]{0,2}', k) and int(k) <= 255
            and v in ('UNKNOWN', 'FAIL') for k, v in step['outcomes'].items()), 'Invalid exit semantics')
        require(type(step['expected_artifacts']) is list, 'Invalid artifacts')
        for out in step['expected_artifacts']:
            keys(out, 'path required format sha256'); artifact(out['path'])
            require(out['path'] not in outputs, 'Duplicate artifact'); outputs.add(out['path'])
            require(type(out['required']) is bool and type(out['format']) is str, 'Invalid artifact metadata')
            require(out['sha256'] is None or (type(out['sha256']) is str and re.fullmatch('[0-9a-f]{64}', out['sha256'])), 'Invalid artifact hash')
        if step['producer']['kind'] == 'pytest-junit':
            require(any(a['path'] == step['producer']['junit'] and a['required'] for a in step['expected_artifacts']), 'JUnit must be mandatory')
        require(type(step['preconditions']) is list, 'Invalid preconditions')
        for pre in step['preconditions']:
            keys(pre, 'kind path'); require(pre['kind'] in ('file', 'directory', 'executable'), 'Unknown precondition')
            absolute(pre['path'])
    return plan


def git(repo, *args):
    return subprocess.check_output(['git', '-C', str(repo), *args], text=True, stderr=subprocess.PIPE, timeout=10).strip()


def provenance(plan, cwd=None):
    repo = plan['snapshot']['repo']
    actual = {'repo': git(repo, 'rev-parse', '--show-toplevel'),
              'sha': git(repo, 'rev-parse', 'HEAD'), 'tree': git(repo, 'rev-parse', 'HEAD^{tree}'),
              'status': git(repo, 'status', '--porcelain=v1', '--untracked-files=all')}
    if cwd:
        actual['cwd'] = str(Path(cwd).resolve())
        require(git(cwd, 'rev-parse', '--show-toplevel') == actual['repo'], 'cwd belongs to another repo')
    require(all(actual[k] == plan['snapshot'][k] for k in ('repo', 'sha', 'tree')) and not actual['status'],
            'Checkout mismatch/dirty: ' + json.dumps(actual))
    return actual


def safe(base, relative):
    base = Path(base)
    require(base.is_absolute() and base.resolve() == base, 'Symlink run directory')
    path = base / relative
    require(path.is_relative_to(base), 'Path escape')
    for part in [path, *path.parents]:
        require(not part.is_symlink(), 'Symlink destination')
        if part == base:
            break
    return path


def exclusive(path, data):
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
    with os.fdopen(fd, 'wb') as stream:
        stream.write(data); stream.flush(); os.fsync(stream.fileno())


def record(base, name, obj):
    exclusive(safe(base, name), (json.dumps(obj, ensure_ascii=False, sort_keys=True) + '\n').encode())


def event(base, obj):
    obj = dict(obj, utc=utc())
    fd = os.open(safe(base, 'events.jsonl'), os.O_WRONLY | os.O_APPEND | os.O_CREAT | os.O_NOFOLLOW, 0o600)
    with os.fdopen(fd, 'a') as stream:
        stream.write(json.dumps(obj, sort_keys=True) + '\n'); stream.flush(); os.fsync(stream.fileno())


def state(base, status, **fields):
    obj = dict(status=status, utc=utc(), **fields)
    event(base, dict(type='state', **obj))
    temporary = 'state-' + uuid.uuid4().hex + '.tmp'
    record(base, temporary, obj)
    os.replace(safe(base, temporary), safe(base, 'state.json'))
    return obj


def parse_json(data):
    def pairs(items):
        obj = {}
        for key, value in items:
            require(key not in obj, 'Duplicate JSON key')
            obj[key] = value
        return obj
    return json.loads(data, object_pairs_hook=pairs)


def load(base):
    data = safe(base, 'plan.json').read_bytes()
    require(hashlib.sha256(data).hexdigest() == safe(base, 'plan.sha256').read_text().strip(), 'Changed plan')
    return validate(parse_json(data))


@contextmanager
def lock(base):
    fd = os.open(safe(base, 'run.lock'), os.O_RDWR | os.O_CREAT | os.O_NOFOLLOW, 0o600)
    try:
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            raise ValueError('Run is locked by another operation') from None
        yield
    finally:
        os.close(fd)


def host():
    return {'host': platform.node(), 'machine': Path('/etc/machine-id').read_text().strip(),
            'boot': Path('/proc/sys/kernel/random/boot_id').read_text().strip()}


def proc(pid):
    try:
        fields = Path(f'/proc/{pid}/stat').read_text().rsplit(')', 1)[1].split()
        return {'pid': int(pid), 'pgid': int(fields[2]), 'session': int(fields[3]),
                'start': int(fields[19]), 'zombie': fields[0] == 'Z'}
    except FileNotFoundError:
        return None


def identity(pid):
    return dict(host(), process=proc(pid))


def alive(identity_record):
    current = host()
    if any(current[k] != identity_record.get(k) for k in ('host', 'machine')):
        return 'UNKNOWN'
    if current['boot'] != identity_record.get('boot'):
        return 'LOST'
    saved = identity_record.get('process')
    if not saved or not all(k in saved for k in ('pid', 'start', 'pgid', 'session')):
        return 'UNKNOWN'
    actual = proc(saved['pid'])
    if actual is None or actual['zombie']:
        return 'LOST'
    return 'ACTIVE' if all(actual[k] == saved[k] for k in ('pid', 'start', 'pgid', 'session')) else 'UNKNOWN'


def members(pgid):
    return [p for entry in Path('/proc').iterdir() if entry.name.isdigit()
            and (p := proc(entry.name)) and p['pgid'] == pgid and not p['zombie']]


def signal_group(saved, sig):
    """Signal only the session created by this run; fail closed on PID reuse."""
    require(saved and saved.get('process'), 'Unknown workload identity')
    require(all(host()[k] == saved.get(k) for k in ('host', 'machine', 'boot')), 'Changed host identity')
    original = saved['process']
    leader = proc(original['pid'])
    require(leader is None or all(leader[k] == original[k] for k in ('pid', 'start', 'pgid', 'session')), 'Unconfirmed group leader')
    group = members(original['pgid'])
    require(original['pgid'] == original['pid'] == original['session'] and
            original['pgid'] != os.getpgrp() and all(
                p['session'] == original['session'] and p['start'] >= original['start'] for p in group), 'Unconfirmed process group')
    if group:
        try:
            os.killpg(original['pgid'], sig)
        except ProcessLookupError:
            pass


def output_root(root, repo):
    root = Path(root).expanduser().absolute()
    require(root.resolve() == root, 'Symlink output root')
    require(not root.is_relative_to(Path(repo).resolve()), 'Output inside checkout')
    # Existing Evidence is immutable: only dedicated run roots are admissible.
    historical = Path('~/ANIMA-Evidence').expanduser().resolve()
    if root.is_relative_to(historical):
        require(root.is_relative_to(historical / 'runs'), 'Output inside historical Evidence')
    ancestor = root
    while not ancestor.exists():
        ancestor = ancestor.parent
    try:
        git(ancestor, 'rev-parse', '--show-toplevel')
    except (subprocess.SubprocessError, OSError):
        pass
    else:
        raise ValueError('Output inside Git checkout')
    return root


def prepare(plan, root):
    validate(plan)
    root = output_root(root, plan['snapshot']['repo'])
    root.mkdir(parents=True, exist_ok=True)
    marker = root / '.anima-run-root'
    if not marker.exists():
        require(not any(root.iterdir()), 'Nonempty unregistered run root')
        exclusive(marker, (VERSION + '\n').encode())
    require(not marker.is_symlink() and marker.read_text() == VERSION + '\n', 'Invalid run root marker')
    base = root / plan['run_id']; base.mkdir(mode=0o700)
    data = (json.dumps(plan, sort_keys=True, ensure_ascii=False, indent=2) + '\n').encode()
    exclusive(base / 'plan.json', data)
    exclusive(base / 'plan.sha256', (hashlib.sha256(data).hexdigest() + '\n').encode())
    for name in ('steps', 'artifacts', 'reconciliation'):
        (base / name).mkdir()
    state(base, 'PREPARED')
    return base


def preflight(plan, step, base):
    checkout_before = provenance(plan, step['cwd'])
    require(not plan['resources'], 'Unsupported mandatory resources: CPU/RAM/disk ceilings')
    for item in plan['inputs']:
        p = Path(item['path'])
        require(p.is_file() and p.stat().st_size == item['bytes'] and digest(p) == item['sha256'], 'Input unavailable/checksum mismatch')
    for item in step['preconditions']:
        p = Path(item['path'])
        ok = {'file': p.is_file, 'directory': p.is_dir,
              'executable': lambda: p.is_file() and os.access(p, os.X_OK)}[item['kind']]()
        require(ok, 'Precondition unavailable: ' + item['path'])
    argv = [a.replace('{run_dir}', str(base)) for a in step['argv']]
    executable = argv[0]
    if '/' in executable:
        p = Path(executable)
        if not p.is_absolute():
            p = Path(step['cwd']) / p
        executable = str(p)
    else:
        executable = shutil.which(executable, path=plan['environment'].get('PATH', ''))
    require(executable and os.path.isfile(executable) and os.access(executable, os.X_OK), 'Missing executable')
    for item in step['expected_artifacts']:
        p = safe(base, item['path']); require(not p.exists(), 'Existing artifact')
        p.parent.mkdir(parents=True, exist_ok=True)
    return argv, checkout_before


def artifacts(plan_step, base, partial=False):
    rows = []
    for item in plan_step['expected_artifacts']:
        path = safe(base, item['path'])
        if not path.is_file():
            require(partial or not item['required'], 'Missing mandatory artifact: ' + item['path'])
            rows.append(dict(item, availability='MISSING')); continue
        actual = digest(path)
        require(item['sha256'] is None or actual == item['sha256'], 'Corrupt artifact')
        rows.append(dict(item, sha256=actual, bytes=path.stat().st_size, availability='PRESENT'))
    return rows


def criterion(step, base, code):
    require(str(code) in step['outcomes'], 'Unexpected process outcome')
    result = step['outcomes'][str(code)]
    if step['producer']['kind'] == 'pytest-junit':
        root = ET.parse(safe(base, step['producer']['junit'])).getroot()
        require(root.tag in ('testsuites', 'testsuite'), 'Invalid JUnit root')
        cases = list(root.iter('testcase'))
        require(bool(cases), 'JUnit has no test cases')
        failed = any(c.find('failure') is not None or c.find('error') is not None for c in cases)
        collection_errors = any(s.find('error') is not None for s in root.iter('testsuite'))
        require(not collection_errors and ((code == 1 and failed) or (code == 0 and not failed)), 'JUnit/process disagreement')
        result = 'FAIL' if failed else 'UNKNOWN'
    return result


def _execute(base):
    base = Path(base).absolute()
    with lock(base):
        plan = load(base)
        require(json.loads(safe(base, 'state.json').read_text())['status'] == 'PREPARED', 'Run already started/terminal')
        require(base.name == plan['run_id'], 'Run directory/ID mismatch')
        require(not safe(base, 'terminal.json').exists() and
                not any(safe(base, 'steps').iterdir()) and
                not any(safe(base, 'artifacts').iterdir()), 'Existing execution outputs')
        output_root(base.parent, plan['snapshot']['repo'])
        cancel = []
        previous = {}
        def handler(sig, frame):
            cancel.append(sig)
        try:
            for sig in (signal.SIGTERM, signal.SIGINT):
                previous[sig] = signal.signal(sig, handler)
            start = time.monotonic()
            status, reason, outcomes = 'COMPLETED', None, []
            for step in plan['steps']:
                row = {'id': step['id'], 'criterion': 'NOT_RUN', 'exit_code': None, 'signal': None}
                try:
                    argv, row['checkout_before'] = preflight(plan, step, base)
                except (ValueError, OSError, subprocess.SubprocessError) as exc:
                    status, reason = 'BLOCKED', str(exc)
                    row.update(outcome='PRECONDITION', reason=reason)
                    outcomes.append(row); break
                if cancel or time.monotonic() - start >= plan['timeout']:
                    status, reason = 'INTERRUPTED', 'cancelled' if cancel else 'overall timeout'
                    row.update(outcome='NOT_STARTED', reason=reason); outcomes.append(row); break
                state(base, 'RUNNING', runner=identity(os.getpid()), step=step['id'])
                event(base, {'type': 'launch_intent', 'step': step['id']})
                prefix = 'steps/' + step['id']
                begun = time.monotonic()
                row.update(argv=argv, cwd=step['cwd'], start_utc=utc(), producer=step['producer'],
                           stdout=prefix + '.stdout', stderr=prefix + '.stderr')
                child = None
                child_identity = None
                try:
                    outfd = os.open(safe(base, prefix + '.stdout'), os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
                    with os.fdopen(outfd, 'wb') as stdout:
                        errfd = os.open(safe(base, prefix + '.stderr'), os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
                        with os.fdopen(errfd, 'wb') as stderr:
                            child = subprocess.Popen(argv, cwd=step['cwd'], env=plan['environment'],
                                                     stdout=stdout, stderr=stderr, stdin=subprocess.DEVNULL, start_new_session=True)
                            child_identity = identity(child.pid)
                            row['identity'] = child_identity
                            record(base, prefix + '.start.json', dict(row, runner=identity(os.getpid())))
                            state(base, 'RUNNING', runner=identity(os.getpid()), workload=child_identity, step=step['id'])
                            stop_reason = None
                            while True:
                                code = child.poll()
                                active = members(child.pid)
                                elapsed = time.monotonic() - begun
                                if cancel or elapsed >= step['timeout'] or time.monotonic() - start >= plan['timeout']:
                                    stop_reason = 'signal:' + str(cancel[0]) if cancel else 'timeout'
                                elif code is not None and active:
                                    stop_reason = 'remaining process group'
                                if stop_reason:
                                    event(base, {'type': 'termination', 'step': step['id'], 'reason': stop_reason})
                                    for sig, wait in ((signal.SIGTERM, plan['grace']), (signal.SIGKILL, plan['grace'])):
                                        # Revalidate the original session identity before every signal.
                                        if members(child.pid):
                                            signal_group(child_identity, sig)
                                        deadline = time.monotonic() + wait
                                        while members(child.pid) and time.monotonic() < deadline:
                                            time.sleep(.02)
                                    child.wait(timeout=plan['grace'])
                                    require(not members(child.pid), 'Process group still active')
                                    status = 'FAILED' if stop_reason == 'remaining process group' else 'INTERRUPTED'
                                    reason = stop_reason
                                    break
                                if code is not None:
                                    break
                                time.sleep(.02)
                            row.update(exit_code=child.returncode if child.returncode >= 0 else None,
                                       signal=-child.returncode if child.returncode < 0 else None,
                                       end_utc=utc(), duration=time.monotonic() - begun,
                                       outcome='PROCESS_EXIT', termination_reason=stop_reason)
                            stdout.flush(); stderr.flush(); os.fsync(stdout.fileno()); os.fsync(stderr.fileno())
                    row['artifacts'] = artifacts(step, base, partial=status == 'INTERRUPTED')
                    if status == 'COMPLETED':
                        if str(child.returncode) not in step['outcomes']:
                            row['outcome'] = 'UNEXPECTED_PROCESS_OUTCOME'
                            row['error_kind'] = 'EXECUTOR_ERROR'
                        row['criterion'] = criterion(step, base, child.returncode)
                except (ValueError, OSError, subprocess.SubprocessError, ET.ParseError) as exc:
                    status, reason = 'FAILED', str(exc)
                    row.setdefault('error_kind', 'INFRASTRUCTURE_OR_PROTOCOL_ERROR')
                    row.update(outcome=row.get('outcome', 'INFRASTRUCTURE_ERROR'), reason=reason,
                               end_utc=utc(), duration=time.monotonic() - begun)
                    if child and members(child.pid):
                        signal_group(child_identity, signal.SIGTERM)
                        try:
                            child.wait(timeout=plan['grace'])
                        except subprocess.TimeoutExpired:
                            signal_group(child_identity, signal.SIGKILL)
                            child.wait(timeout=plan['grace'])
                        if members(child.pid):
                            signal_group(child_identity, signal.SIGKILL)
                            # Leave RUNNING if ownership/termination cannot be confirmed.
                            require(not members(child.pid), 'Group remains active; reconcile required')
                try:
                    row['checkout_after'] = provenance(plan, step['cwd'])
                except (ValueError, OSError, subprocess.SubprocessError) as exc:
                    row['checkout_after_error'] = str(exc)
                    status, reason = 'FAILED', str(exc)
                row['logs'] = {name: dict(path=prefix + '.' + name, bytes=safe(base, prefix + '.' + name).stat().st_size, sha256=digest(safe(base, prefix + '.' + name)))
                               for name in ('stdout', 'stderr') if safe(base, prefix + '.' + name).is_file()}
                record(base, prefix + '.result.json', row)
                outcomes.append(row)
                if status != 'COMPLETED':
                    break
            completed_ids = {row['id'] for row in outcomes}
            for step in plan['steps']:
                if step['id'] not in completed_ids:
                    row = dict(id=step['id'], outcome='SKIPPED', criterion='NOT_RUN',
                               reason=reason, dependencies=step['dependencies'])
                    record(base, 'steps/' + step['id'] + '.result.json', row)
                    outcomes.append(row)
                elif not safe(base, 'steps/' + step['id'] + '.result.json').exists():
                    record(base, 'steps/' + step['id'] + '.result.json', next(r for r in outcomes if r['id'] == step['id']))
            record(base, 'environment.json', dict(values=plan['environment'], python=sys.version, platform=platform.platform(), **host()))
            terminal = dict(status=status, reason=reason, outcomes=outcomes, end_utc=utc(), duration=time.monotonic() - start)
            record(base, 'terminal.json', terminal)
            state(base, status, reason=reason)
            return terminal
        finally:
            for sig, old in previous.items():
                signal.signal(sig, old)


def execute(base):
    terminal = _execute(base)
    # Execution lock has been released. A3 takes the same lock independently.
    try:
        from scripts.dev_report import automatic
        automatic(Path(base).absolute())
    except Exception as exc:
        # Also isolate import/initialization failure of optional reporting code.
        try:
            directory = safe(Path(base).absolute(), 'reporting-errors')
            directory.mkdir(exist_ok=True)
            record(Path(base).absolute(), 'reporting-errors/' + uuid.uuid4().hex + '.json',
                   {'error_type': type(exc).__name__, 'reason': str(exc), 'utc': utc()})
        except Exception:
            print('A3 reporting unavailable; execution outcome unchanged', file=sys.stderr)
    return terminal


def reconcile(base):
    base = Path(base).absolute()
    with lock(base):
        load(base)
        saved = json.loads(safe(base, 'state.json').read_text())
        observation = {'previous': saved, 'observed_utc': utc(), 'decision': 'UNCHANGED'}
        if saved['status'] == 'RUNNING':
            try:
                runner = alive(saved.get('runner', {}))
                workload = saved.get('workload')
                active = []
                if workload and workload.get('process') and host()['boot'] == workload.get('boot'):
                    active = members(workload['process']['pgid'])
                observation.update(runner=runner, group_members=active)
                if runner == 'ACTIVE':
                    observation['decision'] = 'ACTIVE_RUNNER'
                elif active:
                    observation['decision'] = 'WORKLOAD_ACTIVE_OR_IDENTITY_UNKNOWN'
                elif runner == 'LOST' and workload and alive(workload) == 'LOST':
                    observation['decision'] = 'CONFIRMED_LOSS'
                else:
                    observation['decision'] = 'UNKNOWN'
            except (OSError, ValueError, KeyError):
                observation['decision'] = 'UNKNOWN'
        record(base, 'reconciliation/' + uuid.uuid4().hex + '.json', observation)
        if observation['decision'] == 'CONFIRMED_LOSS':
            state(base, 'INTERRUPTED', reason='confirmed process loss; exit/end time unknown')
        return observation


def documentation_plan(repo, run_id):
    repo = str(Path(repo).resolve())
    return dict(protocol_version=VERSION, plan_version=1, run_id=run_id, stage='A2-documentation',
                snapshot=dict(repo=repo, sha=git(repo, 'rev-parse', 'HEAD'), tree=git(repo, 'rev-parse', 'HEAD^{tree}')),
                inputs=[], environment={'PATH': '/usr/bin:/bin', 'PYTHONDONTWRITEBYTECODE': '1', 'PYTHONUNBUFFERED': '1'},
                timeout=60, grace=2, resources={}, steps=[dict(id='documentation',
                    argv=[repo + '/.venv/bin/python', '-B', '-m', 'pytest', '-q', '-p', 'no:cacheprovider',
                          'tests/test_documentation.py', '--junitxml={run_dir}/artifacts/documentation.xml'],
                    cwd=repo, dependencies=[], timeout=55,
                    producer=dict(name='pytest', version='installed-in-venv', kind='pytest-junit', junit='artifacts/documentation.xml'),
                    outcomes={'0': 'UNKNOWN', '1': 'FAIL'}, preconditions=[],
                    expected_artifacts=[dict(path='artifacts/documentation.xml', required=True, format='JUnit XML', sha256=None)])])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='op', required=True)
    prep = sub.add_parser('prepare')
    prep.add_argument('--root', default='~/ANIMA-Evidence/runs')
    group = prep.add_mutually_exclusive_group(required=True)
    group.add_argument('--plan'); group.add_argument('--documentation', metavar='REPO')
    prep.add_argument('--run-id')
    for op in ('run', 'status', 'reconcile'):
        sub.add_parser(op).add_argument('directory')
    args = parser.parse_args()
    try:
        require(sys.platform == 'linux', 'Linux required')
        if args.op == 'prepare':
            plan = parse_json(Path(args.plan).read_text()) if args.plan else documentation_plan(args.documentation, args.run_id or 'docs-' + uuid.uuid4().hex)
            if args.documentation:
                provenance(plan)
                plan['steps'][0]['producer']['version'] = subprocess.check_output(
                    [str(Path(args.documentation).resolve() / '.venv/bin/python'), '-B', '-m', 'pytest', '--version'], text=True, timeout=10).strip()
                p = Path(args.documentation).resolve() / 'tests/test_documentation.py'
                plan['inputs'] = [dict(path=str(p), bytes=p.stat().st_size, sha256=digest(p))]
            print(prepare(plan, args.root))
        elif args.op == 'run':
            result = execute(args.directory); print(json.dumps({'status': result['status'], 'reason': result['reason']}))
            return 0 if result['status'] == 'COMPLETED' else 2
        elif args.op == 'status':
            load(Path(args.directory).absolute())
            print(safe(Path(args.directory).absolute(), 'state.json').read_text(), end='')
        else:
            print(json.dumps(reconcile(args.directory)))
    except (ValueError, OSError, subprocess.SubprocessError) as exc:
        print(str(exc), file=sys.stderr); return 2
    return 0


if __name__ == '__main__':
    sys.exit(main())
