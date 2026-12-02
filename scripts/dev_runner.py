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


def sync_directory(directory):
    fd=os.open(directory,os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:os.fsync(fd)
    finally:os.close(fd)


def record(base, name, obj):
    exclusive(safe(base, name), (json.dumps(obj, ensure_ascii=False, sort_keys=True) + '\n').encode())
    sync_directory(safe(base,name).parent)


def event(base, obj):
    obj = dict(obj, utc=utc())
    fd = os.open(safe(base, 'events.jsonl'), os.O_WRONLY | os.O_APPEND | os.O_CREAT | os.O_NOFOLLOW, 0o600)
    with os.fdopen(fd, 'a') as stream:
        stream.write(json.dumps(obj, sort_keys=True) + '\n'); stream.flush(); os.fsync(stream.fileno())


def state(base, status, **fields):
    obj = dict(status=status, utc=utc(), **fields)
    validate_state(obj)
    event(base, dict(type='state', **obj))
    publish_state(base, obj)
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
    except (FileNotFoundError, ProcessLookupError):
        # A /proc entry may disappear after enumeration, including during stat read.
        # Other I/O/permission errors must still fail closed.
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


# Execution sidecar v2 is intentionally separate from immutable plan protocol v1.
LIFECYCLE = 'anima.dev-lifecycle/2'
GATE = '''import json,os,sys
fd=int(sys.argv[1]); argv=json.loads(sys.argv[2])
try:
    allowed=os.read(fd,2)
finally:
    os.close(fd)
if allowed != b"G":
    sys.exit(125)
os.execvpe(argv[0],argv,os.environ)
'''


def utc_value(value):
    require(type(value) is str, 'Invalid UTC type')
    try:
        parsed = datetime.fromisoformat(value)
        require(parsed.utcoffset() is not None and parsed.utcoffset().total_seconds() == 0, 'Timestamp must be UTC')
    except (ValueError, OverflowError):
        raise ValueError('Invalid UTC timestamp') from None


def validate_identity(value):
    if value is None:
        return
    keys(value, 'host machine boot process')
    require(all(type(value[k]) is str and bool(value[k]) for k in ('host', 'machine', 'boot')), 'Invalid host identity')
    process = value['process']
    if process is None:
        return
    keys(process, 'pid pgid session start zombie')
    require(all(type(process[k]) is int and process[k] > 0 for k in ('pid', 'pgid', 'session', 'start')) and
            type(process['zombie']) is bool, 'Invalid process identity')


def validate_state(value):
    require(type(value) is dict and type(value.get('status')) is str, 'Invalid state object')
    status = value['status']
    require(status in TERMINAL | {'PREPARED', 'RUNNING'}, 'Unsupported execution state')
    if status == 'PREPARED':
        keys(value, 'status utc')
    elif status == 'RUNNING':
        keys(value, 'status utc runner step' + (' workload' if 'workload' in value else ''))
        identifier(value['step']); validate_identity(value['runner'])
        if 'workload' in value: validate_identity(value['workload'])
    else:
        keys(value, 'status utc reason')
        require((status=='COMPLETED' and value['reason'] is None) or (status!='COMPLETED' and type(value['reason']) is str and bool(value['reason'])), 'Invalid state reason')
    utc_value(value['utc'])
    return value


def read_json(base, name):
    value = parse_json(safe(base, name).read_bytes())
    require(type(value) is dict, 'Expected record object: ' + name)
    return value


def read_state(base):
    return validate_state(read_json(base, 'state.json'))


def publish_state(base, value):
    validate_state(value)
    temporary = 'state-' + uuid.uuid4().hex + '.tmp'
    record(base, temporary, value)
    os.replace(safe(base, temporary), safe(base, 'state.json'))
    sync_directory(base)


def lifecycle(base, plan):
    value = read_json(base, 'lifecycle.json')
    keys(value, 'schema run_id plan_sha256 launch')
    require(value == {'schema': LIFECYCLE, 'run_id': plan['run_id'],
            'plan_sha256': digest(safe(base, 'plan.json')), 'launch': 'pipe-gate/1'}, 'Invalid lifecycle binding')
    return value


def journal(base):
    events = [parse_json(line) for line in safe(base, 'events.jsonl').read_bytes().splitlines()]
    require(all(type(e) is dict for e in events), 'Invalid event record')
    require(len({json.dumps(e, sort_keys=True, allow_nan=False) for e in events}) == len(events), 'Duplicate event record')
    states = []
    for item in events:
        if item.get('type') != 'state':
            continue
        value = validate_state({k:v for k,v in item.items() if k != 'type'})
        if not states:
            require(value['status'] == 'PREPARED', 'Missing initial PREPARED')
        else:
            previous = states[-1]['status']
            allowed = {'PREPARED': {'RUNNING', 'BLOCKED', 'INTERRUPTED'}, 'RUNNING': TERMINAL | {'RUNNING'}}
            require(value['status'] in allowed.get(previous, set()), 'Conflicting terminal transition')
        states.append(value)
    require(states, 'Empty state journal')
    return states


def same_state(a, b):
    return {k:v for k,v in a.items() if k != 'utc'} == {k:v for k,v in b.items() if k != 'utc'}


def binding(base, plan, step):
    return dict(schema=LIFECYCLE, run_id=plan['run_id'], plan_sha256=digest(safe(base,'plan.json')), step=step['id'])


def launch_records(base, plan, step):
    prefix = 'steps/' + step['id']
    launch = read_json(base, prefix + '.launch.json')
    require({k:launch.get(k) for k in ('schema','run_id','plan_sha256','step')} == binding(base,plan,step), 'Invalid launch binding')
    keys(launch, 'schema run_id plan_sha256 step runner')
    validate_identity(launch['runner'])
    execution = read_json(base,'execution.json')
    keys(execution,'schema run_id plan_sha256 runner')
    require(execution['schema']==LIFECYCLE and execution['run_id']==plan['run_id'] and execution['plan_sha256']==launch['plan_sha256'] and execution['runner']==launch['runner'], 'Invalid execution ownership')
    validate_identity(execution['runner'])
    gate = None
    if safe(base,prefix+'.gate.json').exists():
        gate = read_json(base,prefix+'.gate.json')
        keys(gate,'schema run_id plan_sha256 step identity')
        require({k:gate[k] for k in ('schema','run_id','plan_sha256','step')} == binding(base,plan,step), 'Invalid gate binding')
        validate_identity(gate['identity']); require(gate['identity'] and gate['identity']['process'], 'Unknown gate identity')
        process=gate['identity']['process'];require(process['pid']==process['pgid']==process['session'],'Invalid gate process group')
    permitted = safe(base,prefix+'.permit.json').exists()
    if permitted:
        permit=read_json(base,prefix+'.permit.json')
        keys(permit,'schema run_id plan_sha256 step gate_sha256')
        require(gate is not None and {k:permit[k] for k in ('schema','run_id','plan_sha256','step')}==binding(base,plan,step) and
                permit['gate_sha256']==digest(safe(base,prefix+'.gate.json')), 'Unconfirmed launch permit')
    if safe(base,prefix+'.released.json').exists():
        released=read_json(base,prefix+'.released.json')
        keys(released,'schema run_id plan_sha256 step permit_sha256')
        require(permitted and {k:released[k] for k in ('schema','run_id','plan_sha256','step')}==binding(base,plan,step) and
                released['permit_sha256']==digest(safe(base,prefix+'.permit.json')), 'Invalid release observation')
    return launch, gate, permitted


def workload_state(value):
    validate_identity(value)
    if value is None or value.get('process') is None:
        return 'UNKNOWN'
    result = alive(value)
    current=host()
    if any(current[k]!=value[k] for k in ('host','machine')): return 'UNKNOWN'
    if current['boot']!=value['boot']: return 'LOST'
    if members(value['process']['pgid']): return 'ACTIVE_OR_UNKNOWN'
    return result


def terminal_record(base, plan):
    """Static validation only; never assert liveness or use current checkout HEAD."""
    value=read_json(base,'terminal.json')
    modern=safe(base,'lifecycle.json').exists()
    names='status reason outcomes end_utc duration' + (' schema run_id plan_sha256' if modern else '')
    keys(value,names)
    if modern:
        lifecycle(base,plan)
        require(value['schema']==LIFECYCLE and value['run_id']==plan['run_id'] and value['plan_sha256']==digest(safe(base,'plan.json')), 'Invalid terminal identity')
    require(value['status'] in TERMINAL and (value['reason'] is None or type(value['reason'])is str), 'Invalid terminal outcome/reason')
    require((value['status']=='COMPLETED' and value['reason'] is None) or (value['status']!='COMPLETED' and type(value['reason'])is str and bool(value['reason'])), 'Invalid terminal reason')
    if value['status']!='COMPLETED':
        require(any(value['reason']==row.get(field) for row in value.get('outcomes',[]) if isinstance(row,dict) for field in ('reason','termination_reason','checkout_after_error')), 'Terminal reason/result mismatch')
    utc_value(value['end_utc'])
    require(type(value['duration']) in (int,float) and math.isfinite(value['duration']) and value['duration']>=0, 'Invalid terminal duration')
    require(type(value['outcomes']) is list and [s.get('id') for s in value['outcomes'] if type(s)is dict]==[s['id'] for s in plan['steps']] and len(value['outcomes'])==len(plan['steps']), 'Invalid terminal step order')
    env=read_json(base,'environment.json')
    require(type(env.get('values'))is dict and not (set(env['values'])-ENV_KEYS), 'Invalid environment observation')
    for step,row in zip(plan['steps'],value['outcomes']):
        prefix='steps/'+step['id']
        require(read_json(base,prefix+'.result.json')==row, 'Terminal/result mismatch')
        require(row.get('criterion') in ('UNKNOWN','FAIL','NOT_RUN'), 'Invalid criterion')
        start=read_json(base,prefix+'.start.json') if safe(base,prefix+'.start.json').exists() else None
        if 'end_utc' in row:utc_value(row['end_utc'])
        if 'duration' in row:
            require(type(row['duration']) in (int,float) and math.isfinite(row['duration']) and row['duration']>=0,'Invalid process duration')
        if row.get('identity') is not None or row.get('outcome')=='PROCESS_EXIT':require(start is not None,'Missing process start record')
        if start:
            for field in ('id','argv','cwd','producer','start_utc','identity','checkout_before'):
                require(field in start and start[field]==row.get(field), 'Start/result mismatch')
            validate_identity(start['identity']);utc_value(start['start_utc'])
            require(row['argv']==[a.replace('{run_dir}',str(base)) for a in step['argv']] and row['cwd']==step['cwd'] and row['producer']==step['producer'],'Process/plan mismatch')
            if modern:
                launch,gate,_=launch_records(base,plan,step)
                require(start.get('runner')==launch['runner'],'Start/runner ownership mismatch')
                require(gate is not None and gate['identity']==start['identity'],'Gate/start ownership mismatch')
            require(type(row.get('logs')) is dict,'Invalid process log references')
            for stream in ('stdout','stderr'):
                ref=row['logs'].get(stream)
                require(type(ref)is dict and ref.get('path')==prefix+'.'+stream, 'Missing log reference')
                target=safe(base,ref['path'])
                require(target.is_file() and target.stat().st_size==ref.get('bytes') and digest(target)==ref.get('sha256'), 'Log integrity failure')
            code,sig=row.get('exit_code'),row.get('signal')
            require((code is None or (type(code)is int and 0<=code<=255)) and (sig is None or(type(sig)is int and sig>0)) and not(code is not None and sig is not None),'Invalid process result')
        if value['status']=='COMPLETED':
            require(start is not None and row.get('outcome')=='PROCESS_EXIT' and row.get('signal')is None and str(row.get('exit_code'))in step['outcomes'], 'Incomplete completed outcome')
            try:expected_criterion=criterion(step,base,row['exit_code'])
            except ET.ParseError as exc:raise ValueError('Invalid JUnit artifact') from exc
            require(row['criterion']==expected_criterion, 'Criterion/result mismatch')
            for boundary in ('checkout_before','checkout_after'):
                observed=row.get(boundary,{})
                require(all(observed.get(k)==plan['snapshot'][k] for k in ('repo','sha','tree')) and observed.get('status')=='' and observed.get('cwd')==step['cwd'],'Invalid saved checkout provenance')
        references=row.get('artifacts',[])
        require(type(references)is list and all(type(x)is dict for x in references),'Invalid artifacts')
        mapped={x.get('path'):x for x in references}
        require(len(mapped)==len(references) and set(mapped)<= {a['path'] for a in step['expected_artifacts']},'Invalid artifact listing')
        for artifact_spec in step['expected_artifacts']:
            target=safe(base,artifact_spec['path']);ref=mapped.get(artifact_spec['path'])
            if value['status']=='COMPLETED' and artifact_spec['required']:
                require(ref and target.is_file() and ref.get('availability')=='PRESENT','Missing mandatory artifact')
            if ref and ref.get('availability')=='PRESENT':
                require(target.is_file() and target.stat().st_size==ref.get('bytes') and digest(target)==ref.get('sha256'),'Artifact integrity failure')
                require(artifact_spec['sha256'] is None or ref['sha256']==artifact_spec['sha256'],'Expected artifact hash mismatch')
    return value


def quiescent(base, plan, saved):
    """No signals, no PID-only ownership inference."""
    owner=saved.get('runner')
    if safe(base,'lifecycle.json').exists():
        lifecycle(base,plan)
        execution=read_json(base,'execution.json')
        keys(execution,'schema run_id plan_sha256 runner')
        validate_identity(execution.get('runner'))
        require(execution.get('schema')==LIFECYCLE and execution.get('run_id')==plan['run_id'] and execution.get('plan_sha256')==digest(base/'plan.json'),'Invalid execution binding')
        if owner is None and saved['status']=='PREPARED':owner=execution['runner']
        require(owner==execution['runner'],'Unconfirmed runner ownership')
    require(owner is not None and alive(owner)=='LOST','Runner identity not confirmed lost')
    identities=[]
    if saved.get('workload') is not None:
        prefix='steps/'+saved['step']
        name=prefix+'.gate.json' if safe(base,prefix+'.gate.json').exists() else prefix+'.start.json'
        require(read_json(base,name).get('identity')==saved['workload'],'Unconfirmed saved workload identity')
        identities.append(saved['workload'])
    for step in plan['steps']:
        prefix='steps/'+step['id']
        if safe(base,prefix+'.start.json').exists():identities.append(read_json(base,prefix+'.start.json').get('identity'))
        if safe(base,prefix+'.gate.json').exists():identities.append(read_json(base,prefix+'.gate.json').get('identity'))
    require(all(workload_state(i)=='LOST' for i in identities),'Active or unconfirmed workload')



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
    record(base, 'lifecycle.json', {'schema': LIFECYCLE, 'run_id': plan['run_id'], 'plan_sha256': digest(base/'plan.json'), 'launch': 'pipe-gate/1'})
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
        require(read_state(base)['status'] == 'PREPARED', 'Run already started/terminal')
        require(base.name == plan['run_id'], 'Run directory/ID mismatch')
        require(not safe(base, 'terminal.json').exists() and
                not any(safe(base, 'steps').iterdir()) and
                not any(safe(base, 'artifacts').iterdir()), 'Existing execution outputs')
        output_root(base.parent, plan['snapshot']['repo'])
        lifecycle(base, plan)  # legacy PREPARED runs must be prepared under a new identity
        record(base, 'execution.json', dict(schema=LIFECYCLE, run_id=plan['run_id'], plan_sha256=digest(base/'plan.json'), runner=identity(os.getpid())))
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
                record(base, 'steps/'+step['id']+'.launch.json', dict(binding(base,plan,step), runner=identity(os.getpid())))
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
                            read_fd, write_fd = os.pipe()
                            try:
                                child = subprocess.Popen([sys.executable, '-B', '-c', GATE, str(read_fd), json.dumps(argv)],
                                    cwd=step['cwd'], env=plan['environment'], stdout=stdout, stderr=stderr,
                                    stdin=subprocess.DEVNULL, start_new_session=True, pass_fds=(read_fd,))
                                os.close(read_fd); read_fd = None
                                event(base, {'type':'gated_child_created','step':step['id']})
                                child_identity = identity(child.pid)
                                validate_identity(child_identity)
                                require(child_identity['process'] is not None, 'Gated child identity unavailable')
                                record(base,prefix+'.gate.json',dict(binding(base,plan,step),identity=child_identity))
                                row['identity'] = child_identity
                                record(base, prefix + '.start.json', dict(row, runner=identity(os.getpid())))
                                event(base, {'type':'gate_identity_saved','step':step['id']})
                                record(base,prefix+'.permit.json',dict(binding(base,plan,step),gate_sha256=digest(safe(base,prefix+'.gate.json'))))
                                event(base, {'type':'launch_authorized','step':step['id']})
                                os.write(write_fd,b'G')
                                os.close(write_fd); write_fd = None
                                record(base,prefix+'.released.json',dict(binding(base,plan,step),permit_sha256=digest(safe(base,prefix+'.permit.json'))))
                                event(base, {'type':'launch_released','step':step['id']})
                                state(base, 'RUNNING', runner=identity(os.getpid()), workload=child_identity, step=step['id'])
                            finally:
                                if read_fd is not None: os.close(read_fd)
                                if write_fd is not None: os.close(write_fd)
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
            terminal = dict(schema=LIFECYCLE, run_id=plan['run_id'], plan_sha256=digest(base/'plan.json'), status=status, reason=reason, outcomes=outcomes, end_utc=utc(), duration=time.monotonic() - start)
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
    base=Path(base).absolute()
    with lock(base):
        plan=load(base);require(base.name==plan['run_id'],'Run directory/ID mismatch')
        saved=read_state(base)
        observation={'previous':saved,'observed_utc':utc(),'decision':'UNCHANGED'}
        target=None;existing_transition=False
        try:
            states=journal(base);last=states[-1]
            require(any(same_state(saved,s) for s in states),'State is not registered in journal')
            if safe(base,'terminal.json').exists():
                terminal=terminal_record(base,plan)
                if saved['status'] in ('RUNNING','PREPARED'):quiescent(base,plan,saved)
                if last['status'] in TERMINAL:
                    require(last['status']==terminal['status'] and last['reason']==terminal['reason'],'Terminal/event reason or outcome mismatch')
                    require(same_state(saved,last) or saved['status']=='RUNNING','Conflicting terminal state')
                    target=last;existing_transition=True
                else:
                    require(same_state(saved,last) and saved['status'] in ('RUNNING','PREPARED'),'Invalid terminal recovery journal')
                    target=dict(status=terminal['status'],reason=terminal['reason'])
                if saved['status']==terminal['status'] and saved.get('reason')==terminal['reason']:
                    target=None
                else:
                    observation.update(decision='RECOVERED_TERMINAL',terminal_sha256=digest(base/'terminal.json'),outcome=terminal['status'])
            elif saved['status']=='RUNNING':
                runner_status=alive(saved['runner']) if saved['runner'] else 'UNKNOWN'
                observation['runner']=runner_status
                if runner_status=='ACTIVE':observation['decision']='ACTIVE_RUNNER'
                elif runner_status!='LOST':observation['decision']='UNKNOWN'
                else:
                    modern=safe(base,'lifecycle.json').exists()
                    step=next(s for s in plan['steps'] if s['id']==saved['step'])
                    gate=None;permitted=True
                    if modern:
                        lifecycle(base,plan);launch,gate,permitted=launch_records(base,plan,step)
                        require(launch['runner']==saved['runner'],'Launch/runner identity mismatch')
                    owned=gate['identity'] if gate else saved.get('workload')
                    if modern and not permitted:
                        require(all(host()[k]==launch['runner'][k] for k in ('host','machine','boot')), 'Pre-execution proof requires original host/boot')
                        # Protocol proof, not absence of PID: no byte can be released without a durable permit.
                        if gate and workload_state(owned)!='LOST':
                            observation['decision']='WORKLOAD_ACTIVE_OR_IDENTITY_UNKNOWN'
                        else:observation['decision']='PRE_EXECUTION_INTERRUPTION'
                    elif owned and workload_state(owned)=='LOST':observation['decision']='CONFIRMED_LOSS'
                    elif owned:observation['decision']='WORKLOAD_ACTIVE_OR_IDENTITY_UNKNOWN'
                    else:observation['decision']='UNKNOWN'
                    if observation['decision'] in ('PRE_EXECUTION_INTERRUPTION','CONFIRMED_LOSS'):
                        reason='confirmed pre-execution interruption; gate not released' if observation['decision']=='PRE_EXECUTION_INTERRUPTION' else 'confirmed process loss; exit/end time unknown'
                        if last['status'] in TERMINAL:
                            require(last['status']=='INTERRUPTED' and last['reason']==reason,'Conflicting recovery transition')
                            target=last;existing_transition=True
                        else:
                            require(same_state(saved,last),'State/event mismatch')
                            target=dict(status='INTERRUPTED',reason=reason)
            else:
                require(same_state(saved,last),'State/event mismatch')
        except (ValueError,OSError,KeyError,TypeError,StopIteration) as exc:
            observation.update(decision='UNKNOWN',diagnostic=str(exc));target=None
        record(base,'reconciliation/'+uuid.uuid4().hex+'.json',observation)
        if target is not None:
            if existing_transition:publish_state(base,target)
            else:state(base,target['status'],reason=target['reason'])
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
            print(json.dumps(read_state(Path(args.directory).absolute()), sort_keys=True))
        else:
            print(json.dumps(reconcile(args.directory)))
    except (ValueError, OSError, subprocess.SubprocessError) as exc:
        print(str(exc), file=sys.stderr); return 2
    return 0


if __name__ == '__main__':
    sys.exit(main())
