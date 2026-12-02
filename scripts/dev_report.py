"""Deterministic local A3 reporting over immutable A2 records (no execution)."""
import argparse
import copy
from contextlib import contextmanager
from datetime import datetime, timedelta
import fcntl
import hashlib
import io
import json
import math
import os
from pathlib import Path
import sys
import uuid
import xml.etree.ElementTree as ET

from scripts import dev_runner as runner
from scripts.run_core_acceptance import summarize_junit

SCHEMA = 'anima.dev-validation/1'
NORMALIZATION = '2'
DERIVED = {'reports', 'reporting-errors'}


def canonical(obj):
    return (json.dumps(obj, ensure_ascii=False, sort_keys=True, indent=2, allow_nan=False) + '\n').encode('utf-8')


def sha(data):
    return hashlib.sha256(data).hexdigest()


def path(base, relative):
    p = Path(relative)
    runner.require(not p.is_absolute() and bool(p.parts) and
                   all(x not in ('', '.', '..') for x in relative.split('/')) and '\\' not in relative,
                   'Unsafe relative path')
    return runner.safe(base, relative)


@contextmanager
def locked(base):
    # Do not create/modify primary lock files for old or incomplete runs.
    fd = os.open(path(base, 'run.lock'), os.O_RDONLY | os.O_NOFOLLOW)
    try:
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            raise ValueError('Active/conflicting runner or reporter; retry after terminalization') from None
        yield
    finally:
        os.close(fd)


def inventory(base):
    rows = []
    for parent, dirs, files in os.walk(base, followlinks=False):
        if Path(parent) == base:
            dirs[:] = sorted(d for d in dirs if d not in DERIVED)
        for name in sorted(dirs + files):
            p = Path(parent) / name
            rel = p.relative_to(base).as_posix()
            path(base, rel)
            if p.is_file() and rel != 'run.lock':
                rows.append({'path': rel, 'bytes': p.stat().st_size, 'sha256': runner.digest(p)})
            elif not p.is_dir() and rel != 'run.lock':
                raise ValueError('Nonregular source file')
    return sorted(rows, key=lambda r: r['path'])


class Sources:
    def __init__(self, base):
        self.base = base
        self.manifest = inventory(base)
        self.files = {r['path']: r for r in self.manifest}
        self.issues, self.missing, self.unsupported, self.used = [], [], [], set()

    def issue(self, code, location):
        item = {'code': code, 'source': location}
        if item not in self.issues:
            self.issues.append(item)

    def read(self, name, required=True):
        path(self.base, name)
        self.used.add(name)
        if name not in self.files:
            if required:
                self.missing.append(name)
            return None
        # Structured records are bounded; logs are hashed without loading into memory.
        if self.files[name]['bytes'] > 32 * 1024 * 1024:
            self.unsupported.append({'source': name, 'reason': 'structured file exceeds 32 MiB'})
            return None
        data = path(self.base, name).read_bytes()
        runner.require(sha(data) == self.files[name]['sha256'], 'Sources changing during read')
        return data

    def json(self, name, required=True):
        data = self.read(name, required)
        if data is None:
            return None
        try:
            value = runner.parse_json(data)
            canonical(value)  # rejects non-finite numbers at every nesting level
            runner.require(type(value) is dict, 'Expected JSON object')
            return value
        except (ValueError, UnicodeError):
            self.issue('INVALID_JSON', name)
            return None

    def reference(self, name, recorded=None, required=True):
        path(self.base, name)
        self.used.add(name)
        actual = self.files.get(name)
        if actual is None:
            if required:
                self.missing.append(name)
            return {'path': name, 'availability': 'MISSING', 'bytes': None, 'sha256': None}
        if recorded:
            for key in ('bytes', 'sha256'):
                if recorded.get(key) is not None and actual[key] != recorded[key]:
                    self.issue('REFERENCE_' + key.upper() + '_MISMATCH', name)
        return dict(actual, availability='PRESENT')


def validate_utc(source, value, location):
    try:
        runner.require(type(value) is str, 'Missing/invalid UTC')
        observed = datetime.fromisoformat(value)
        runner.require(observed.utcoffset() == timedelta(0), 'Not UTC')
    except (ValueError, TypeError):
        source.issue('INVALID_OR_MISSING_UTC', location)


def junit_adapter(source, step, row):
    producer = step['producer']
    name = producer['junit']
    data = source.read(name)
    if data is None:
        return {'status': 'UNKNOWN', 'reason': 'JUnit unavailable', 'counts': None}
    try:
        xml = ET.fromstring(data)
        runner.require(xml.tag in ('testsuite', 'testsuites'), 'Invalid XML root')
        _, legacy = summarize_junit(io.BytesIO(data))
        elements = list(xml.iter('testcase'))
        cases, seen = [], set()
        for node, parsed in zip(elements, legacy, strict=True):
            ident = (parsed['classname'], parsed['name'])
            if ident in seen:
                source.issue('DUPLICATE_TEST_IDENTITY', name)
            seen.add(ident)
            seconds = parsed['seconds'] if 'time' in node.attrib else None
            runner.require(seconds is None or (math.isfinite(seconds) and seconds >= 0), 'Invalid test duration')
            error, failure, skip = (node.find(k) is not None for k in ('error', 'failure', 'skipped'))
            runner.require(sum((error, failure, skip)) <= 1, 'Conflicting test outcomes')
            status = 'ERROR' if error else 'FAIL' if failure else 'SKIP' if skip else 'PASS'
            # Messages and arbitrary XML text stay in the original private artifact.
            cases.append(dict(classname=ident[0], name=ident[1], duration=seconds, status=status))
        counts = dict(total=len(cases), passed=sum(c['status'] == 'PASS' for c in cases),
                      failed=sum(c['status'] == 'FAIL' for c in cases), errors=sum(c['status'] == 'ERROR' for c in cases),
                      skipped=sum(c['status'] == 'SKIP' for c in cases))
        collection_errors = sum(len(s.findall('error')) for s in xml.iter('testsuite'))
        for suite in xml.iter('testsuite'):
            descendants = list(suite.iter('testcase'))
            expected = {'tests': len(descendants), 'failures': sum(c.find('failure') is not None for c in descendants),
                        'errors': sum(c.find('error') is not None for c in descendants) + len(suite.findall('error')),
                        'skipped': sum(c.find('skipped') is not None for c in descendants)}
            for key, count in expected.items():
                if key in suite.attrib and int(suite.attrib[key]) != count:
                    source.issue('JUNIT_COUNTS_MISMATCH', name)
        negative = counts['failed'] + counts['errors'] + collection_errors > 0
        code = row.get('exit_code')
        if row.get('signal') is not None or code not in (0, 1, 2) or (code == 0 and negative) or (code == 1 and not negative) or (code == 2 and not (counts['errors'] or collection_errors)):
            source.issue('JUNIT_PROCESS_MISMATCH', name)
        required = []
        for identity in producer.get('required_tests', []):
            matching = [c for c in cases if c['classname'] == identity['classname'] and c['name'] == identity['name']]
            result = matching[0]['status'] if len(matching) == 1 else 'MISSING'
            required.append(dict(identity, status=result))
            if result != 'PASS':
                source.issue('REQUIRED_TEST_NOT_PASSED', name)
        criterion = 'FAIL' if negative else 'UNKNOWN' if not cases or counts['skipped'] else 'PASS'
        if required and any(c['status'] != 'PASS' for c in required):
            criterion = 'FAIL' if any(c['status'] in ('FAIL', 'ERROR') for c in required) else 'UNKNOWN'
        if negative and row.get('criterion') not in ('FAIL', 'NOT_RUN', 'UNKNOWN'):
            source.issue('JUNIT_CRITERION_MISMATCH', name)
        if not negative and row.get('criterion') == 'FAIL':
            source.issue('JUNIT_CRITERION_MISMATCH', name)
        suites = []
        for suite in xml.iter('testsuite'):
            duration = float(suite.attrib['time']) if 'time' in suite.attrib else None
            runner.require(duration is None or (math.isfinite(duration) and duration >= 0), 'Invalid suite duration')
            suites.append({'name': suite.attrib.get('name'), 'duration': duration})
        return dict(status=criterion, counts=counts, collection_errors=collection_errors,
                    cases=sorted(cases, key=lambda c: (c['classname'], c['name'])), required_tests=required,
                    durations={'sum_cases': sum(c['duration'] for c in cases) if all(c['duration'] is not None for c in cases) else None,
                               'suites': suites}, source=name)
    except (ValueError, TypeError, ET.ParseError, KeyError):
        source.issue('INVALID_JUNIT', name)
        return {'status': 'UNKNOWN', 'counts': None, 'reason': 'Invalid JUnit', 'source': name}


def generic_adapter(source, step, row):
    return {'status': row.get('criterion', 'UNKNOWN'), 'reason': 'Only declared generic process semantics; no inferred criteria', 'counts': None}


# Explicit schema dispatch: future JSON adapters must register a formal contract.
ADAPTERS = {'generic': generic_adapter, 'pytest-junit': junit_adapter}


def lifecycle_sources(source, plan):
    """Normalization v2 only: v1 canonical payload rules remain frozen."""
    names=['lifecycle.json','execution.json']
    for step in plan.get('steps',[]):
        if isinstance(step,dict) and isinstance(step.get('id'),str):
            try:runner.identifier(step['id'])
            except ValueError:continue
            names += ['steps/'+step['id']+suffix for suffix in ('.launch.json','.gate.json','.permit.json','.released.json')]
    names += [n for n in source.files if n.startswith('state-') and n.endswith('.tmp')]
    for name in names:
        if name in source.files:source.json(name)
    try:
        runner.lifecycle(source.base,plan)
        runner.read_state(source.base)
        states=runner.journal(source.base)
        if 'execution.json' in source.files:
            execution=source.json('execution.json')
            runner.keys(execution,'schema run_id plan_sha256 runner')
            runner.require(execution['schema']==runner.LIFECYCLE and execution['run_id']==plan['run_id'] and execution['plan_sha256']==runner.digest(source.base/'plan.json'),'Invalid execution record')
            runner.validate_identity(execution['runner'])
        for step in plan['steps']:
            prefix='steps/'+step['id']
            if prefix+'.launch.json' in source.files:
                runner.launch_records(source.base,plan,step)
            elif any(prefix+suffix in source.files for suffix in ('.gate.json','.permit.json','.released.json','.start.json')):
                raise ValueError('Missing launch transaction')
        for name in names:
            if name.startswith('state-') and name.endswith('.tmp') and name in source.files:
                pending=runner.validate_state(source.json(name))
                runner.require(any(runner.same_state(pending,s) for s in states),'Unregistered state staging record')
        if 'terminal.json' in source.files:runner.terminal_record(source.base,plan)
    except (ValueError,OSError,KeyError,TypeError) as exc:
        source.issue('INVALID_LIFECYCLE_V2', 'lifecycle.json')


def normalize(source, version=NORMALIZATION):
    plan = source.json('plan.json') or {}
    checksum = source.read('plan.sha256')
    raw_plan = source.read('plan.json')
    if checksum is None or raw_plan is None or checksum.strip() != sha(raw_plan).encode():
        source.issue('PLAN_CHECKSUM_MISMATCH', 'plan.json')
    usable_plan = True
    try:
        runner.validate(plan)
    except (ValueError, TypeError, KeyError):
        source.issue('INVALID_OR_UNSUPPORTED_PLAN', 'plan.json')
        # Unknown adapter kind may still have a structurally valid A2 envelope.
        try:
            structural = copy.deepcopy(plan)
            for step in structural['steps']:
                if step['producer']['kind'] not in ADAPTERS:
                    step['producer']['kind'] = 'generic'
                    step['producer']['junit'] = None
            runner.validate(structural)
        except (ValueError, TypeError, KeyError):
            usable_plan = False
    if plan.get('run_id') != source.base.name:
        source.issue('RUN_ID_MISMATCH', 'plan.json')
    if plan.get('protocol_version') != runner.VERSION:
        source.unsupported.append({'source': 'plan.json', 'reason': 'Unsupported protocol version'})
    if version != '1':
        lifecycle_sources(source, plan)
    state = source.json('state.json') or {}
    terminal = source.json('terminal.json', required=False)
    environment = source.json('environment.json', required=False)
    if environment is None:
        source.missing.append('environment.json')
    elif not isinstance(environment.get('values'), dict) or set(environment['values']) - runner.ENV_KEYS:
        source.issue('ENVIRONMENT_OUTSIDE_ALLOWLIST', 'environment.json')
    if environment is not None:
        environment = {k: v for k, v in environment.items() if k in ('values', 'python', 'platform', 'host', 'machine', 'boot')}
        if isinstance(environment.get('values'), dict):
            environment['values'] = {k: v for k, v in environment['values'].items() if k in runner.ENV_KEYS and isinstance(v, str)}
        else:
            environment['values'] = None
    events = []
    data = source.read('events.jsonl')
    if data is not None:
        try:
            events = [runner.parse_json(line) for line in data.splitlines()]
            runner.require(all(type(e) is dict for e in events), 'Invalid event')
            canonical(events)
        except (ValueError, UnicodeError):
            source.issue('INVALID_EVENTS', 'events.jsonl'); events = []
    if len({canonical(e) for e in events}) != len(events):
        source.issue('DUPLICATE_EVENT_RECORD', 'events.jsonl')
    transitions = [e for e in events if e.get('type') == 'state']
    if not transitions or {k: v for k, v in transitions[-1].items() if k not in ('type', 'utc')} != {k: v for k, v in state.items() if k != 'utc'}:
        source.issue('STATE_EVENT_MISMATCH', 'state.json')
    previous = None
    allowed = {'PREPARED': {'RUNNING', 'BLOCKED', 'INTERRUPTED'}, 'RUNNING': runner.TERMINAL | {'RUNNING'}}
    for transition in transitions:
        current = transition.get('status')
        if (previous is None and current != 'PREPARED') or (previous is not None and current not in allowed.get(previous, set())):
            source.issue('INVALID_STATE_TRANSITION', 'events.jsonl')
        previous = current
    if state.get('status') not in runner.TERMINAL | {'PREPARED', 'RUNNING'}:
        source.issue('UNKNOWN_EXECUTION_STATE', 'state.json')
    if terminal and terminal.get('reason') != state.get('reason'):
        source.issue('TERMINAL_REASON_CONTRADICTION', 'terminal.json')
    if terminal and terminal.get('status') != state.get('status'):
        source.issue('TERMINAL_STATE_CONTRADICTION', 'terminal.json')
    validate_utc(source, state.get('utc'), 'state.json:utc')
    if terminal:
        validate_utc(source, terminal.get('end_utc'), 'terminal.json:end_utc')
        duration = terminal.get('duration')
        if type(duration) not in (int, float) or not math.isfinite(duration) or duration < 0:
            source.issue('INVALID_DURATION', 'terminal.json')
    reconciliation = []
    for name in sorted(n for n in source.files if n.startswith('reconciliation/') and n.endswith('.json')):
        record = source.json(name)
        if record is not None:
            reconciliation.append({'path': name, 'record': record})
    if terminal is None:
        source.missing.append('terminal.json')
        if state.get('status') in runner.TERMINAL and not (
                state.get('status') == 'INTERRUPTED' and any(x['record'].get('decision') in (('CONFIRMED_LOSS','PRE_EXECUTION_INTERRUPTION') if version != '1' else ('CONFIRMED_LOSS',)) for x in reconciliation)):
            source.issue('TERMINAL_RECORD_MISSING', 'terminal.json')
    planned = plan.get('steps', []) if usable_plan else []
    if not isinstance(planned, list) or not all(isinstance(s, dict) and isinstance(s.get('id'), str) for s in planned):
        planned = []; source.issue('INVALID_STEPS', 'plan.json')
    rows = []
    for step in planned:
        ident = step['id']
        try:
            runner.identifier(ident)
        except ValueError:
            source.issue('UNSAFE_STEP_ID', 'plan.json'); continue
        prefix = 'steps/' + ident
        start = source.json(prefix + '.start.json', required=False)
        result = source.json(prefix + '.result.json', required=False)
        row = result or start or {'id': ident, 'criterion': 'UNKNOWN'}
        if result is None:
            source.missing.append(prefix + '.result.json')
        for name, record in ((prefix + '.start.json', start), (prefix + '.result.json', result)):
            if not record:
                continue
            for field in ('start_utc', 'end_utc'):
                if field in record:
                    validate_utc(source, record[field], name + ':' + field)
            if record.get('id') != ident:
                source.issue('STEP_ID_MISMATCH', name)
            for field in ('stdout', 'stderr'):
                if field in record and record[field] != prefix + '.' + field:
                    source.issue('LOG_PATH_MISMATCH', name)
            for field in ('cwd', 'producer', 'argv'):
                expected = step.get(field)
                if field == 'argv' and isinstance(expected, list):
                    expected = [a.replace('{run_dir}', str(source.base)) for a in expected]
                if field in record and record[field] != expected:
                    source.issue('PROCESS_PLAN_MISMATCH', name)
            if record.get('outcome') not in ('SKIPPED', 'PRECONDITION', 'NOT_STARTED') and not all(k in record for k in ('cwd', 'producer', 'argv', 'start_utc')):
                source.issue('PROCESS_FIELDS_MISSING', name)
        if start and result:
            for field in ('id', 'argv', 'cwd', 'producer', 'start_utc', 'identity', 'checkout_before'):
                if field in start and start.get(field) != result.get(field):
                    source.issue('START_RESULT_MISMATCH', prefix)
        for boundary in ('checkout_before', 'checkout_after'):
            observed = row.get(boundary)
            if observed is not None:
                if not isinstance(observed, dict) or any(observed.get(k) != plan.get('snapshot', {}).get(k) for k in ('repo', 'sha', 'tree')) or observed.get('status') != '' or observed.get('cwd') != step.get('cwd'):
                    source.issue('CHECKOUT_PROVENANCE_MISMATCH', prefix)
            elif start and (boundary == 'checkout_before' or result):
                source.missing.append(prefix + ':' + boundary)
        code, sig = row.get('exit_code'), row.get('signal')
        if (code is not None and (type(code) is not int or not 0 <= code <= 255)) or (sig is not None and (type(sig) is not int or sig <= 0)) or (code is not None and sig is not None):
            source.issue('INVALID_PROCESS_OUTCOME', prefix)
        duration = row.get('duration')
        if duration is not None and (type(duration) not in (int, float) or not math.isfinite(duration) or duration < 0):
            source.issue('INVALID_DURATION', prefix)
        original = row.get('criterion', 'UNKNOWN')
        if state.get('status') == 'COMPLETED' and original == 'NOT_RUN':
            source.issue('COMPLETED_WITH_NOT_RUN_CRITERION', prefix)
        if original not in ('UNKNOWN', 'FAIL', 'NOT_RUN'):
            source.issue('INVALID_A2_CRITERION', prefix)
        outcomes = step.get('outcomes', {})
        if isinstance(outcomes, dict) and str(code) in outcomes and row.get('outcome') == 'PROCESS_EXIT' and original not in (outcomes[str(code)], 'NOT_RUN'):
            source.issue('CRITERION_PROCESS_MISMATCH', prefix)
        if state.get('status') == 'COMPLETED' and (not result or row.get('outcome') != 'PROCESS_EXIT' or str(code) not in outcomes or sig is not None):
            source.issue('COMPLETED_WITH_INCOMPLETE_STEP', prefix)
        logs = []
        for stream in ('stdout', 'stderr'):
            ref = row.get('logs', {}).get(stream) if isinstance(row.get('logs', {}), dict) else None
            if start and result and (not isinstance(ref, dict) or not all(k in ref for k in ('path', 'bytes', 'sha256'))):
                source.issue('LOG_INTEGRITY_METADATA_MISSING', prefix)
            if ref is not None and not isinstance(ref, dict):
                source.issue('INVALID_LOG_REFERENCE', prefix)
                ref = None
            if ref and ref.get('path') != prefix + '.' + stream:
                source.issue('LOG_PATH_MISMATCH', prefix)
            logs.append(source.reference(prefix + '.' + stream, ref, required=bool(start)))
        produced = row.get('artifacts', [])
        if not isinstance(produced, list):
            source.issue('INVALID_ARTIFACT_RECORDS', prefix); produced = []
        records = {}
        for item in produced:
            if not isinstance(item, dict) or not isinstance(item.get('path'), str):
                source.issue('INVALID_ARTIFACT_RECORDS', prefix); continue
            if item['path'] in records:
                source.issue('DUPLICATE_ARTIFACT_RECORD', prefix)
            runner.artifact(item['path'])
            records[item['path']] = item
        artifacts = []
        for item in step.get('expected_artifacts', []):
            if not isinstance(item, dict) or not isinstance(item.get('path'), str):
                source.issue('INVALID_EXPECTED_ARTIFACT', prefix); continue
            runner.artifact(item['path'])
            declared = records.pop(item['path'], None)
            if declared:
                if declared.get('availability') == 'PRESENT' and any(declared.get(k) is None for k in ('sha256', 'bytes')):
                    source.issue('ARTIFACT_INTEGRITY_METADATA_MISSING', item['path'])
                for field in ('required', 'format'):
                    if declared.get(field) != item.get(field):
                        source.issue('ARTIFACT_PLAN_MISMATCH', item['path'])
            ref = source.reference(item['path'], declared or item, required=item.get('required', True))
            if item.get('sha256') and ref.get('sha256') != item['sha256']:
                source.issue('EXPECTED_ARTIFACT_CHECKSUM_MISMATCH', item['path'])
            if declared and declared.get('availability') != ref['availability']:
                source.issue('ARTIFACT_AVAILABILITY_MISMATCH', item['path'])
            if result and state.get('status') == 'COMPLETED' and declared is None:
                source.issue('ARTIFACT_RECORD_MISSING', item['path'])
            artifacts.append(dict(ref, format=item.get('format'), required=item.get('required')))
        if records:
            source.issue('UNDECLARED_ARTIFACT_RECORD', prefix)
        producer = step.get('producer', {})
        kind = producer.get('kind') if isinstance(producer, dict) else None
        adapter = ADAPTERS.get(kind) if isinstance(kind, str) else None
        normalized = {'status': 'UNKNOWN', 'counts': None, 'reason': 'No completed process result'}
        if not adapter:
            source.unsupported.append({'source': prefix, 'producer': producer, 'reason': 'No registered adapter'})
        elif result and (code is not None or sig is not None):
            normalized = adapter(source, step, row)
        rows.append(dict(id=ident, producer=producer, process=row, attempted=start is not None,
                         completed=result is not None and (code is not None or sig is not None),
                         original_criterion=original, normalized=normalized, logs=logs, artifacts=artifacts))
    if terminal:
        expected = [s['id'] for s in planned]
        terminal_rows = terminal.get('outcomes', [])
        if not isinstance(terminal_rows, list) or [r.get('id') for r in terminal_rows if isinstance(r, dict)] != expected:
            source.issue('TERMINAL_STEP_ORDER_OR_COUNTS', 'terminal.json')
        else:
            for step, record in zip(planned, terminal_rows):
                actual = source.json('steps/' + step['id'] + '.result.json', required=False)
                if actual != record:
                    source.issue('TERMINAL_STEP_MISMATCH', 'terminal.json')
    counts = dict(planned=len(planned), attempted=sum(r['attempted'] for r in rows), completed=sum(r['completed'] for r in rows))
    for record, location in ((terminal, 'terminal.json'), (state, 'state.json')):
        if record and 'counts' in record and record['counts'] != counts:
            source.issue('EXECUTION_COUNTS_MISMATCH', location)
    launches = [e.get('step') for e in events if e.get('type') == 'launch_intent']
    attempted = [r['id'] for r in rows if r['attempted']]
    if counts['completed'] > counts['attempted'] or counts['attempted'] > counts['planned']:
        source.issue('EXECUTION_COUNTS_MISMATCH', 'steps')
    launch_consistent = launches == attempted
    if version != '1':
        planned_ids = [s['id'] for s in planned]
        launch_consistent = len(launches) == len(set(launches)) and launches == [s for s in planned_ids if s in launches] and all(s in launches for s in attempted)
    if not launch_consistent:
        source.issue('LAUNCH_ORDER_OR_ATTEMPTS_MISMATCH', 'events.jsonl')
    known = {'plan.json', 'plan.sha256', 'state.json', 'events.jsonl', 'environment.json', 'terminal.json'}
    unexpected = sorted(set(source.files) - source.used - known)
    for name in unexpected:
        source.issue('UNDECLARED_SOURCE_FILE', name)
    incomplete = state.get('status') not in runner.TERMINAL or terminal is None or any(r['original_criterion'] in ('UNKNOWN', 'NOT_RUN') and r['normalized']['status'] == 'UNKNOWN' for r in rows)
    authoritative = not source.issues and not source.missing and not source.unsupported and state.get('status') in runner.TERMINAL and terminal is not None
    for row in rows:
        row['normalized']['trusted'] = authoritative and row['completed'] and row['original_criterion'] != 'NOT_RUN'
        if not row['normalized']['trusted'] and row['normalized']['status'] == 'PASS':
            row['normalized']['status'] = 'UNKNOWN'
    return dict(schema=SCHEMA, normalization_version=version, confidentiality='LOCAL_ONLY; publication not authorized',
                run={'run_id': plan.get('run_id'), 'directory': str(source.base)},
                plan={'protocol_version': plan.get('protocol_version'), 'plan_version': plan.get('plan_version'), 'sha256': sha(raw_plan) if raw_plan else None},
                stage=plan.get('stage'), execution_snapshot=plan.get('snapshot'),
                environment=environment, execution={'status': state.get('status', 'UNKNOWN'), 'state': state, 'terminal_status': terminal.get('status') if terminal else None,
                    'end_utc': terminal.get('end_utc') if terminal else None, 'duration': terminal.get('duration') if terminal else None},
                counts=counts, steps=rows, reconciliation=reconciliation,
                validation={'status': 'INCONSISTENT' if source.issues else 'INCOMPLETE' if source.missing else 'CONSISTENT', 'authoritative_final': authoritative,
                            'issues': sorted(source.issues, key=lambda i: (i['source'], i['code']))},
                normalization={'status': 'UNSUPPORTED' if source.unsupported else 'DIAGNOSTIC' if not authoritative else 'NORMALIZED'},
                missing=sorted(set(source.missing)), unknown=[{'scope': 'resources/model/adoption/audit', 'reason': 'Not inferred by A3'},
                    {'scope': 'coverage', 'reason': 'Only declared required_tests checked; no implicit P4 requirements'}] + ([{'scope': 'run', 'reason': 'Partial or criteria unknown'}] if incomplete else []),
                unsupported=source.unsupported, adoption_decision={'value': None, 'reason': 'Owner decision not computed'},
                independent_audit_verdict={'value': None, 'reason': 'Independent verdict not computed'}, sources=source.manifest)


def markdown(obj):
    lines = ['# ANIMA — технический отчёт запуска', '',
             f"Run ID: `{obj['run']['run_id']}`", f"Execution snapshot: `{(obj.get('execution_snapshot') or {}).get('sha')}`", '',
             f"Execution: **{obj['execution']['status']}**", f"Validation: **{obj['validation']['status']}**",
             f"Authoritative final: **{obj['validation']['authoritative_final']}**", '',
             '| Step | Criterion | Total | Passed | Failed | Errors | Skipped |',
             '| --- | --- | --- | --- | --- | --- | --- |']
    for step in obj['steps']:
        counts = step['normalized'].get('counts') or {}
        values = [step['id'], step['normalized']['status']] + [counts.get(k, 'unknown') for k in ('total', 'passed', 'failed', 'errors', 'skipped')]
        lines.append('| ' + ' | '.join(str(v).replace('|', '\\|').replace('\n', ' ') for v in values) + ' |')
    fence = '`' * max(3, max((len(part) for part in canonical(obj).decode().split() if set(part) == {'`'}), default=0) + 1)
    lines += ['', 'Adoption decision и independent audit verdict не вычисляются.',
              'Локальные технические данные не разрешены к внешней публикации.', '',
              '## Полный нормализованный объект', '', fence + 'json', canonical(obj).decode().rstrip(), fence, '']
    return '\n'.join(lines).encode('utf-8')


def generate(directory, check=False, version=None, recover_partial=False):
    base = Path(directory).expanduser().absolute()
    if version is None:
        version = '2' if path(base, 'lifecycle.json').exists() else '1'
    runner.require(version in ('1','2'), 'Unsupported normalization version')
    with locked(base):
        source = Sources(base)
        obj = normalize(source, version)
        runner.require(inventory(base) == source.manifest, 'Sources changing; no authoritative report written')
        fingerprint = sha(canonical(source.manifest))
        relative = 'reports/dev-validation-' + version + '/' + fingerprint
        destination = path(base, relative)
        files = {'receipt.json': canonical(obj), 'report.md': markdown(obj)}
        completion = canonical({'schema': SCHEMA, 'normalization_version': version, 'source_sha256': fingerprint,
                                'files': {name: {'sha256': sha(data), 'bytes': len(data)} for name, data in sorted(files.items())}})
        if destination.exists() and not path(base, relative + '/COMPLETE.json').is_file():
            runner.require(recover_partial, 'Partial report detected; use --recover-partial; original preserved')
            suffix = 1
            original_relative = relative
            while destination.exists() and not path(base, relative + '/COMPLETE.json').is_file():
                relative = original_relative + '-recovery-' + str(suffix)
                destination = path(base, relative)
                suffix += 1
        if destination.exists():
            runner.require({p.name for p in destination.iterdir()} == set(files) | {'COMPLETE.json'}, 'Unexpected derived files')
            for name, data in dict(files, **{'COMPLETE.json': completion}).items():
                runner.require(path(base, relative + '/' + name).read_bytes() == data, 'Refusing different existing report bytes')
        else:
            runner.require(not check, 'Report for current source/version does not exist')
            destination.mkdir(parents=True)
            for name, data in files.items():
                runner.exclusive(path(base, relative + '/' + name), data)
            runner.exclusive(path(base, relative + '/COMPLETE.json'), completion)
        return destination, obj


def owner_summary(receipt):
    """Read-only terminal explanation of registered A3 data, including missing counts."""
    execution = receipt['execution']
    validation = receipt['validation']
    lines = ['Этап: испытания — '+execution['status']+
             '; проверка отчёта — '+validation['status']+'.']
    reason = (execution.get('state') or {}).get('reason')
    if reason:
        lines.append('Причина исполнения: '+str(reason))
    for step in receipt['steps']:
        normalized = step['normalized']
        counts = normalized.get('counts')
        confirmed = (validation['authoritative_final'] and validation['status'] == 'CONSISTENT'
                     and normalized.get('trusted') is True)
        if counts is None:
            lines.append(step['id']+': число тестов недоступно; '+str(normalized.get('reason') or 'нет подтверждённых данных')+'.')
        else:
            prefix = 'Подтверждённые' if confirmed else 'Зарегистрированные, не подтверждённые итоговым отчётом'
            lines.append(prefix+' результаты '+step['id']+': '+', '.join(
                key+'='+str(counts[key]) for key in ('passed','failed','errors','skipped'))+'.')
    if receipt.get('missing'):
        lines.append('Отсутствуют обязательные материалы: '+', '.join(receipt['missing']))
    if receipt.get('issues') or validation.get('issues'):
        lines.append('Проблемы согласованности: '+str(receipt.get('issues') or validation['issues']))
    return '\n'.join(lines)


def automatic(base):
    """Called after A2 lock release; reporting failure must not change execution."""
    try:
        generate(base)
    except Exception as exc:
        try:
            relative = 'reporting-errors/' + uuid.uuid4().hex + '.json'
            path(Path(base), 'reporting-errors').mkdir(exist_ok=True)
            runner.record(Path(base), relative, {'schema': SCHEMA, 'error_type': type(exc).__name__, 'reason': str(exc), 'utc': runner.utc()})
        except Exception:
            print('A3 reporting error could not be recorded; execution outcome unchanged', file=sys.stderr)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory'); parser.add_argument('--check', action='store_true')
    parser.add_argument('--recover-partial', action='store_true')
    args = parser.parse_args()
    try:
        destination, obj = generate(args.directory, check=args.check, recover_partial=args.recover_partial)
        print(destination)
        return 0 if obj['validation']['authoritative_final'] else 3
    except (OSError, ValueError, TypeError, KeyError) as exc:
        print(str(exc), file=sys.stderr); return 2


if __name__ == '__main__':
    sys.exit(main())
