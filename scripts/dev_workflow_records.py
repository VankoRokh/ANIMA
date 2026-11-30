"""Bounded, durable local A7.2 records. No backend execution semantics."""
from contextlib import contextmanager
import copy
import fcntl
import os
from pathlib import Path
import uuid

from scripts import dev_runner as runner, dev_report as report, dev_package as package
from scripts import dev_workflow_profiles as profiles

SCHEMA = 'anima.dev-workflow/1'
APPROVAL = 'anima.dev-workflow-approval/1'
EVENT = 'anima.dev-workflow-event/1'
STATE = 'anima.dev-workflow-state/1'
STAGE = 'anima.dev-workflow-stage/1'
COMPLETION = 'anima.dev-workflow-completion/1'
STATUSES = {'PREPARED', 'APPROVED', 'RUNNING', 'WAITING', 'BLOCKED', 'COMPLETED'}
STAGES = ('execution', 'reporting', 'resolver', 'prepare', 'build', 'verify')
STAGES_V2 = ('execution', 'reporting', 'summary', 'resolver', 'prepare', 'build', 'verify')


def stages(task):
    return STAGES_V2 if task['schema'] == 'anima.dev-workflow/2' else STAGES


def version(task, schema):
    return schema.rsplit('/', 1)[0] + ('/2' if task['schema'] == 'anima.dev-workflow/2' else '/1')


def task_version(base, schema):
    return version(read(safe(base, 'task.json')), schema)
MAX_RECORD = 4 * 1024 * 1024
MAX_LEDGER = 16 * 1024 * 1024
MAX_EVENTS = 1024


def safe(base, relative):
    return runner.safe(Path(base), profiles.relative(relative))


def read_bytes(path, limit=MAX_RECORD):
    path = package.local(str(Path(path).absolute()))
    with path.open('rb') as stream: value = stream.read(limit + 1)
    runner.require(len(value) <= limit, 'Structured record size limit exceeded')
    return value


def read(path):
    return runner.parse_json(read_bytes(path))


def new(base, name, obj):
    data = report.canonical(obj)
    runner.require(len(data) <= MAX_RECORD, 'Structured record size limit exceeded')
    path = safe(base, name); path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    runner.exclusive(path, data); runner.sync_directory(path.parent)
    return report.sha(data)


def atomic(base, name, obj):
    temp = name + '-' + uuid.uuid4().hex + '.tmp'
    new(base, temp, obj)
    os.replace(safe(base, temp), safe(base, name)); runner.sync_directory(base)


@contextmanager
def locked(base, name='workflow.lock'):
    fd = os.open(safe(base, name), os.O_RDWR | os.O_CREAT | os.O_NOFOLLOW, 0o600)
    try:
        try: fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError: raise ValueError('Workflow/operation busy; no automatic retry') from None
        yield
    finally: os.close(fd)


def registry_root():
    value = os.environ.get('XDG_STATE_HOME', '')
    base = Path(value) if Path(value).is_absolute() else Path.home()/'.local/state'
    return str(base/'anima-development-workflow/reservations')


def output_root(value, repo, run, kind):
    profiles.absolute(value)
    path = package.local(value)
    runner.require(not path.is_relative_to(Path(repo)) and not path.is_relative_to(Path(run)), 'Workflow output inside checkout/run')
    historical = Path.home()/'ANIMA-Evidence'
    if path.is_relative_to(historical):
        allowed = historical/('workflows' if kind == 'workflow' else 'packages')
        runner.require(path.is_relative_to(allowed), 'Workflow output inside historical Evidence')
    ancestor = path
    while not ancestor.exists(): ancestor = ancestor.parent
    try: runner.git(ancestor, 'rev-parse', '--show-toplevel')
    except (OSError, runner.subprocess.SubprocessError): pass
    else: raise ValueError('Workflow output inside Git checkout')
    return path


def reservations(task, base):
    """Persistent names across workflow roots sharing the declared XDG namespace."""
    root = package.local(task['outputs']['reservations_root'])
    runner.require(str(root) == registry_root(), 'Reservation namespace changed')
    repo = Path(task['plan']['snapshot']['repo']); run = Path(task['inputs']['run']['directory'])
    runner.require(not any(root.is_relative_to(p) for p in (repo, run, Path.home()/'ANIMA-Evidence')), 'Unsafe reservation registry')
    root.mkdir(parents=True, exist_ok=True, mode=0o700)
    keys = [('package', str(Path(task['outputs']['packages_root'])/task['inputs']['package_id']))]
    if task['mode'] == 'execute-prepared': keys.append(('execution', str(run)))
    owner = dict(workflow=str(base), task_sha256=report.sha(report.canonical(task)))
    values = [(kind+'-'+report.sha(path.encode())+'.json', dict(owner, kind=kind, target=path)) for kind,path in keys]
    with locked(root, 'registry.lock'):
        for name, obj in values:
            if safe(root, name).exists(): runner.require(read(safe(root, name)) == obj, 'Reservation conflict: '+obj['target'])
        for name, obj in values:
            if not safe(root, name).exists(): new(root, name, obj)


def ledger(base):
    path = safe(base, 'events.jsonl')
    if not path.exists(): return []
    raw = read_bytes(path, MAX_LEDGER)
    runner.require(not raw or raw.endswith(b'\n'), 'Partial ledger; original bytes retained')
    rows = raw.splitlines(); runner.require(len(rows) <= MAX_EVENTS, 'Ledger event limit exceeded')
    result = []; previous = '0'*64
    for i, line in enumerate(rows):
        runner.require(len(line) <= MAX_RECORD, 'Oversized ledger event')
        row = runner.parse_json(line)
        package.fields(row, 'schema sequence previous utc type payload')
        runner.require(row['schema'] == task_version(base, EVENT) and type(row['sequence']) is int and row['sequence'] == i,
                       'Invalid ledger sequence/schema')
        runner.require(row['previous'] == previous, 'Ledger hash-chain mismatch')
        runner.utc_value(row['utc']); runner.require(type(row['payload']) is dict, 'Invalid event payload')
        runner.require(row['type'] in ('prepared','approved','state','intent','outcome','complete'), 'Unsupported ledger event')
        previous = report.sha(report.canonical(row)); result.append(row)
    return result


def append(base, kind, payload):
    rows = ledger(base)
    runner.require(len(rows) < MAX_EVENTS, 'Ledger event limit exceeded')
    obj = dict(schema=task_version(base, EVENT), sequence=len(rows), previous=report.sha(report.canonical(rows[-1])) if rows else '0'*64,
               utc=runner.utc(), type=kind, payload=payload)
    # One-line canonical serialization; hash-chain uses canonical(obj).
    import json
    data = (json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(',', ':'), allow_nan=False)+'\n').encode()
    path = safe(base, 'events.jsonl')
    runner.require(len(data) <= MAX_RECORD and (path.stat().st_size if path.exists() else 0)+len(data) <= MAX_LEDGER, 'Ledger size limit')
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_APPEND | os.O_NOFOLLOW, 0o600)
    try:
        with os.fdopen(fd, 'ab') as stream: stream.write(data); stream.flush(); os.fsync(stream.fileno())
    finally: runner.sync_directory(base)
    return obj


def derive(base, task_hash, workflow_id):
    task = read(safe(base, 'task.json')); selected = stages(task)
    state = dict(schema=version(task, STATE), workflow_id=workflow_id, task_sha256=task_hash, status='PREPARED', stage=None,
                 diagnostic=None, stages={}, completion=None, last_sequence=-1, last_hash='0'*64)
    intents = {}; dispatches = 0; outcomes = set(); approval_sha = None
    for row in ledger(base):
        payload = row['payload']; kind = row['type']
        runner.require(row['sequence'] != 0 or kind == 'prepared', 'Missing prepared ledger prefix')
        if kind == 'prepared':
            package.fields(payload, 'task_sha256'); runner.require(row['sequence'] == 0 and payload['task_sha256'] == task_hash, 'Invalid prepared event')
        elif kind == 'approved':
            package.fields(payload, 'sha256'); profiles.checksum(payload['sha256'])
            runner.require(approval_sha is None and state['status']=='PREPARED','Duplicate/out-of-order approval event')
            approval_sha=payload['sha256'];state['status'] = 'APPROVED'
        elif kind == 'state':
            package.fields(payload, 'status stage diagnostic')
            runner.require(approval_sha is not None and payload['status'] in ('RUNNING','WAITING','BLOCKED') and payload['stage'] in selected, 'Invalid workflow state transition')
            validate_diagnostic(payload['diagnostic'])
            state.update(payload)
        elif kind == 'intent':
            package.fields(payload, 'stage operation kind')
            runner.require(payload['stage'] in selected and payload['kind'] in ('dispatch','observe','mechanical'), 'Invalid stage intent')
            runner.identifier(payload['operation']); runner.require(payload['operation'] not in intents, 'Duplicate operation ID')
            intents[payload['operation']] = payload
            if payload['kind'] == 'dispatch':
                dispatches += 1; runner.require(dispatches == 1 and payload['stage'] == 'execution', 'Repeated execution intent')
        elif kind == 'outcome':
            package.fields(payload, 'stage operation record sha256 status')
            runner.require(payload['operation'] not in outcomes,'Duplicate operation outcome')
            outcomes.add(payload['operation'])
            runner.require(payload['operation'] in intents and intents[payload['operation']]['stage'] == payload['stage'], 'Outcome without intent')
            runner.require(payload['stage'] in selected and payload['status'] in ('DONE','DIAGNOSTIC','WAITING','ERROR'), 'Invalid stage outcome')
            runner.require(payload['record']=='operations/'+payload['operation']+'.result.json','Invalid outcome path identity')
            profiles.checksum(payload['sha256']); path = safe(base, payload['record'])
            runner.require(report.sha(read_bytes(path)) == payload['sha256'], 'Stage outcome checksum mismatch')
            result = read(path); validate_stage(result, task_hash)
            runner.require(result['schema'] == version(task, STAGE), 'Stage protocol mismatch')
            runner.require(result['operation'] == payload['operation'] and result['stage'] == payload['stage'] and result['status'] == payload['status'], 'Stage event/result mismatch')
            state['stages'][payload['stage']] = copy.deepcopy(payload)
        elif kind == 'complete':
            package.fields(payload, 'record sha256'); profiles.checksum(payload['sha256'])
            runner.require(report.sha(read_bytes(safe(base, payload['record']))) == payload['sha256'], 'Completion checksum mismatch')
            runner.require(all(s in state['stages'] for s in selected), 'Incomplete stage delivery')
            done=read(safe(base,payload['record']))
            package.fields(done,'schema task_sha256 approval_sha256 stages summary execution_snapshot package verification next_actions'+(' delivery' if task['schema'].endswith('/2') else ''))
            runner.require(done['schema']==version(task, COMPLETION) and done['task_sha256']==task_hash and done['approval_sha256']==approval_sha and done['stages']==state['stages'],'Completion binding mismatch')
            runner.require(payload['record']=='completions/'+payload['sha256']+'.json','Invalid completion path')
            runner.require(all(state['stages'][s]['status'] in ('DONE','DIAGNOSTIC') for s in selected if s not in ('reporting','summary')) and state['stages']['reporting']['status'] in ('DONE','ERROR'),'Incomplete stage outcomes')
            if 'summary' in selected:
                runner.require(state['stages']['summary']['status'] in ('DONE','ERROR'), 'Unfinished summary stage')
                from scripts import dev_summary
                if done['summary'] is not None: dev_summary.read_bundle(base, done['summary'])
                if done['delivery'] is not None: dev_summary.read_bundle(base, done['delivery'])
            runner.require(type(done['next_actions'])is list and all(type(v)is str for v in done['next_actions']),'Invalid next actions')
            state.update(status='COMPLETED', stage=None, diagnostic=None, completion=payload)
        state['last_sequence'] = row['sequence']; state['last_hash'] = report.sha(report.canonical(row))
    runner.require(state['last_sequence'] >= 0, 'Empty workflow ledger')
    return state


def publish(base, state):
    path = safe(base, 'state.json')
    if path.exists():
        try: validate_index(read(path))
        except (ValueError, TypeError, KeyError, OSError):
            saved = safe(base, 'index-observations/'+uuid.uuid4().hex+'.raw')
            saved.parent.mkdir(exist_ok=True, mode=0o700)
            runner.exclusive(saved, read_bytes(path)); runner.sync_directory(saved.parent)
    atomic(base, 'state.json', state)


def validate_diagnostic(value):
    if value is not None:
        package.fields(value,'code reason next_action')
        runner.require(all(type(v)is str for v in value.values()),'Invalid diagnostic fields')


def validate_index(value):
    package.fields(value, 'schema workflow_id task_sha256 status stage diagnostic stages completion last_sequence last_hash')
    selected = STAGES_V2 if value['schema'] == 'anima.dev-workflow-state/2' else STAGES
    runner.require(value['schema'] in (STATE, 'anima.dev-workflow-state/2') and value['status'] in STATUSES, 'Invalid state index')
    runner.identifier(value['workflow_id']); profiles.checksum(value['task_sha256']); profiles.checksum(value['last_hash'])
    runner.require(type(value['last_sequence']) is int and value['last_sequence'] >= 0 and type(value['stages']) is dict,
                   'Invalid state index fields')
    runner.require(value['stage'] is None or value['stage'] in selected, 'Invalid index stage')
    validate_diagnostic(value['diagnostic'])
    for stage,entry in value['stages'].items():
        runner.require(stage in selected,'Invalid stage index key');package.fields(entry,'stage operation record sha256 status')
        runner.require(entry['stage']==stage and entry['status'] in ('DONE','DIAGNOSTIC','ERROR','WAITING'),'Invalid stage index entry')
        runner.identifier(entry['operation']);profiles.relative(entry['record']);profiles.checksum(entry['sha256'])
    if value['completion'] is not None:
        package.fields(value['completion'],'record sha256');profiles.relative(value['completion']['record']);profiles.checksum(value['completion']['sha256'])
    runner.require(value['status']!='COMPLETED' or value['completion'] is not None,'Missing completion index')
    return value


def validate_stage(value, task_hash):
    package.fields(value, 'schema task_sha256 operation stage status data error')
    selected = STAGES_V2 if value['schema'] == 'anima.dev-workflow-stage/2' else STAGES
    runner.require(value['schema'] in (STAGE, 'anima.dev-workflow-stage/2') and value['task_sha256'] == task_hash and value['stage'] in selected and
                   value['status'] in ('DONE','DIAGNOSTIC','WAITING','ERROR'), 'Invalid stage record')
    runner.identifier(value['operation']); runner.require(type(value['data']) is dict, 'Invalid stage data')
    runner.require((value['status'] in ('ERROR','WAITING')) == (value['error'] is not None),'Invalid outcome/error relationship')
    if value['error'] is not None:
        package.fields(value['error'], 'type reason'); runner.require(all(type(v) is str for v in value['error'].values()), 'Invalid error record')
    return value
