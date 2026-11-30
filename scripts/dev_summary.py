"""Deterministic owner view of exact registered records; never executes/verifies sources."""
import argparse
from datetime import datetime
import copy
import math
import json
from pathlib import Path
import sys
import uuid

from scripts import dev_report as a3, dev_runner as r, dev_package as a4
from scripts import dev_workflow_records as store, dev_workflow_profiles as profiles

SCHEMA = 'anima.dev-summary/1'
RENDERER = '1'


def validate_policy(policy, plan):
    a4.fields(policy, 'renderer labels')
    r.require(policy['renderer'] == RENDERER, 'Unsupported summary renderer')
    profiles.array(policy['labels']); identities = []
    for label in policy['labels']:
        a4.fields(label, 'run_id step_id label')
        r.require(label['run_id'] == plan['run_id'] and label['step_id'] in [s['id'] for s in plan['steps']], 'Unknown summary label run/step')
        profiles.text(label['label']); identities.append((label['run_id'], label['step_id']))
    profiles.unique(identities)


def _number(value):
    r.require(value is None or (type(value) in (int, float) and math.isfinite(value) and value >= 0), 'Invalid summary metric')
    return value


def _outcomes(base, state):
    result = {}
    for stage, ref in state['stages'].items():
        raw = store.read_bytes(store.safe(base, ref['record']))
        r.require(a3.sha(raw) == ref['sha256'], 'Changed stage outcome')
        result[stage] = r.parse_json(raw)
    return result


def _receipt(task, outcome, grants):
    """Only bound derived A3 bytes and exact plan are read. No generation/source check."""
    ref = outcome['data']['binding']; run = task['inputs']['run']; version = ref['normalization']
    profiles.check_access(dict(runs=[run['directory']], files=[]), grants)
    r.require(version in ('1', '2') and ref['mode'] == 'exact', 'Unsupported exact report')
    expected = Path(run['directory'])/'reports'/('dev-validation-'+version)/ref['source_sha256']
    r.require(ref['directory'] == str(expected), 'Wrong report directory/source binding')
    if task['inputs']['report']['mode'] == 'exact':
        r.require(ref == task['inputs']['report'], 'Wrong exact task report binding')
    else:r.require(version == task['inputs']['report']['normalization'], 'Wrong normalization policy')
    plan_raw = store.read_bytes(store.safe(Path(run['directory']), 'plan.json'))
    r.require(a3.sha(plan_raw) == run['plan_sha256'] and r.parse_json(plan_raw) == task['plan'], 'Wrong primary plan binding')
    raws = [store.read_bytes(store.safe(expected, name)) for name in ('receipt.json', 'report.md', 'COMPLETE.json')]
    r.require(a3.sha(raws[0]) == ref['receipt_sha256'] and a3.sha(raws[2]) == ref['complete_sha256'], 'Wrong receipt/COMPLETE hash')
    obj, done = a4.report_bytes(*raws)
    r.require(done['source_sha256'] == ref['source_sha256'] and obj['normalization_version'] == version, 'Wrong source fingerprint/normalization')
    r.require(obj['run'] == dict(run_id=run['run_id'], directory=run['directory']) and obj['plan']['sha256'] == run['plan_sha256'] and
              obj['execution_snapshot'] == task['plan']['snapshot'] and obj['stage'] == run['stage'], 'Wrong receipt run/plan/snapshot binding')
    rows = obj['steps']; r.require(type(rows) is list and [s['id'] for s in rows] == [s['id'] for s in task['plan']['steps']], 'Wrong receipt ordered steps')
    criteria = [dict(id=s['id'], original=s['original_criterion'], normalized=s['normalized']['status'], trusted=s['normalized'].get('trusted')) for s in rows]
    r.require(outcome['data']['criteria'] == criteria and outcome['data']['execution'] == obj['execution'] and outcome['data']['validation'] == obj['validation'] and
              outcome['data']['normalization'] == obj['normalization'], 'Contradictory reporting outcome/receipt')
    return obj, copy.deepcopy(ref)


def collect(base, grants):
    """Stable DTO for renderer/A7.4. Caller grants checked before any primary read."""
    from scripts import dev_workflow as w
    base, task, profile, digest = w.load(base)
    w.approval_record(base, task, profile, digest)
    # No run/inputs read before explicit exact access check.
    requested = dict(runs=[task['inputs']['run']['directory']], files=[])
    extras = profiles.check_access(requested, grants)
    r.require(not any(extras.values()), 'Summary accepts exact run grant only')
    state = store.derive(base, digest, task['workflow_id']); rows = store.ledger(base); outcomes = _outcomes(base, state)
    source = dict(workflow=str(base), task_sha256=digest, profile_binding=task['profile_binding'],
                  plan_sha256=task['inputs']['run']['plan_sha256'], ledger_sequence=state['last_sequence'], ledger_sha256=state['last_hash'],
                  stages=copy.deepcopy(state['stages']))
    payload = dict(schema=SCHEMA, renderer=dict(version=RENDERER, source_sha256=r.digest(Path(__file__))), kind='WORKFLOW_NOTICE',
        title=task['title'], purpose=task['inputs']['purpose'], scope=task['inputs']['scope'],
        workflow_id=task['workflow_id'], run_id=task['inputs']['run']['run_id'], execution_snapshot=task['plan']['snapshot'],
        execution=dict(status='UNKNOWN', source='registered workflow outcome'), execution_steps=None, groups=[], testcase_counts=None,
        durations=dict(workflow_through_reporting=None, execution_wall=None), validation=None, report=None,
        problems=[], limitations=['LOCAL_ONLY; передача не разрешена', 'Сводка не является evaluator или независимым аудитом',
        'Первичные источники и ZIP заново не проверялись; verification — сохранённое наблюдение', 'Counts групп не суммируются'],
        source_binding=source, links=dict(workflow=str(base), run=task['inputs']['run']['directory']),
        adoption_decision=None, independent_audit_verdict=None, next_actions=[])
    execution = outcomes.get('execution')
    if execution:
        data = execution['data']; payload['execution'] = dict(status=data.get('saved_state', {}).get('status', 'UNKNOWN'), source='registered workflow outcome')
        r.require(data.get('execution_snapshot', task['plan']['snapshot']) == task['plan']['snapshot'], 'Contradictory execution snapshot')
    registered_execution = copy.deepcopy(payload['execution'])
    reporting = outcomes.get('reporting')
    try:
        r.require(reporting is not None and reporting['status'] == 'DONE', 'A3 unavailable: '+str(reporting['error'] if reporting else 'No reporting outcome'))
        obj, binding = _receipt(task, reporting, grants)
        r.require(not execution or execution['data']['saved_state']['status'] == obj['execution']['status'], 'Contradictory execution outcome/receipt')
        manifest = {v['path']:v for v in obj['sources']}
        if execution and execution['data'].get('terminal_sha256'):
            r.require(manifest.get('terminal.json',{}).get('sha256') == execution['data']['terminal_sha256'], 'Contradictory terminal source binding')
        payload.update(kind='A3_SUMMARY', report=binding, execution=copy.deepcopy(obj['execution']), execution_steps=copy.deepcopy(obj['counts']),
                       validation=copy.deepcopy(obj['validation']), adoption_decision=obj['adoption_decision'], independent_audit_verdict=obj['independent_audit_verdict'])
        payload['durations']['execution_wall'] = _number(obj['execution']['duration'])
        labels = {(v['run_id'], v['step_id']):v['label'] for v in task.get('summary', {}).get('labels', [])}
        seen = set(); overlapping = False
        for step in obj['steps']:
            n = step['normalized']; r.require(type(n.get('trusted')) is bool and n['status'] in ('PASS','FAIL','UNKNOWN','NOT_RUN'), 'Invalid criterion descriptor')
            trusted = n.get('trusted') is True
            counts = copy.deepcopy(n.get('counts'))
            if counts is not None:
                a4.fields(counts, 'total passed failed errors skipped')
                r.require(all(type(v) is int and v >= 0 for v in counts.values()) and counts['total'] == sum(counts[k] for k in ('passed','failed','errors','skipped')), 'Invalid A3 testcase counts')
            cases = n.get('cases', []); r.require(type(cases) is list, 'Invalid cases')
            identities = {(v['classname'], v['name']) for v in cases}
            overlapping |= bool(seen & identities); seen |= identities
            problems = [dict(classname=v['classname'], name=v['name'], status=v['status']) for v in cases if v['status'] != 'PASS']
            required = copy.deepcopy(n.get('required_tests', []))
            group = dict(id=step['id'], label=labels.get((task['plan']['run_id'],step['id']),step['id']), producer=step['producer'],
                criterion=dict(original=step['original_criterion'], normalized=n['status'], trusted=n.get('trusted')),
                testcase_counts=counts if trusted else None, recorded_counts=counts if not trusted else None,
                collection_errors=n.get('collection_errors'), step_duration=_number(step['process'].get('duration')),
                testcase_durations=copy.deepcopy(n.get('durations')), required_tests=required, problems=problems[:100],
                omitted_problem_cases=max(0,len(problems)-100), reason=n.get('reason'), skip_reasons='Не зарегистрированы A3' if any(v['status']=='SKIP' for v in cases) else None,
                source=n.get('source'), logs=step['logs'], artifacts=step['artifacts'])
            if group['collection_errors'] is not None:r.require(type(group['collection_errors']) is int and group['collection_errors'] >= 0, 'Invalid collection errors')
            if group['criterion']['normalized'] != 'PASS' or not trusted or problems or any(v['status']!='PASS' for v in required):
                payload['problems'].append(dict(code='CRITERION_REQUIRES_REVIEW', step=step['id'], criterion=group['criterion'], reason=n.get('reason')))
            payload['groups'].append(group)
        if overlapping:payload['limitations'].append('Пересекающиеся testcase identities между группами; общий count не вычисляется')
        if len(payload['groups']) == 1:payload['testcase_counts'] = payload['groups'][0]['testcase_counts']
        payload['limitations'] += [str(v) for v in obj.get('unknown', [])]
        if not obj['validation']['authoritative_final'] or obj['validation']['status'] != 'CONSISTENT':
            payload['problems'].insert(0, dict(code='A3_DIAGNOSTIC', validation=obj['validation'], missing=obj['missing'], unsupported=obj['unsupported']))
        start = next((e['utc'] for e in rows if e['type']=='state' and e['payload']['stage']=='execution'), None)
        end = next((e['utc'] for e in reversed(rows) if e['type']=='outcome' and e['payload']['stage']=='reporting'), None)
        if start and end:payload['durations']['workflow_through_reporting'] = _number((datetime.fromisoformat(end)-datetime.fromisoformat(start)).total_seconds())
        payload['links']['report'] = binding['directory']
    except (ValueError, OSError, KeyError, TypeError) as exc:
        # Never retain metrics partially collected from inconsistent/unsupported bytes.
        payload.update(kind='WORKFLOW_NOTICE', execution=registered_execution, report=None, groups=[], testcase_counts=None, validation=None, execution_steps=None,
                       durations=dict(workflow_through_reporting=None,execution_wall=None), adoption_decision=None, independent_audit_verdict=None)
        payload['problems'] = [dict(code='A3_SUMMARY_UNAVAILABLE', reason=str(exc))]
        payload['next_actions'].append('Изучить reporting diagnostics и exact A3; recovery только явным решением владельца')
    if payload['execution']['status'] != 'COMPLETED':payload['problems'].insert(0, dict(code='EXECUTION_'+payload['execution']['status']))
    if payload['problems']:payload['next_actions'].append('Изучить проблемные критерии, logs/artifacts; не повторять завершённый run')
    return payload


def _text(value):
    if isinstance(value, (dict, list)): value = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':'))
    return str(value).replace('\n',' ').replace('\r',' ').replace('|','\\|').replace('`','\\`')


def compact(payload):
    lines = [payload['title'], f"Workflow: {payload['workflow_id']} · Run: {payload['run_id']}"]
    if payload['problems']:
        lines.append('ТРЕБУЕТ ВНИМАНИЯ: '+', '.join(p['code'] for p in payload['problems']))
        for problem in payload['problems'][:5]:
            reason=problem.get('reason')
            if reason:lines.append('Причина: '+_text(reason)[:240]+' (полностью — в подробностях)')
    lines += [f"Назначение: {payload['purpose']}", f"Область: {payload['scope']}",
              f"Исполнение: {payload['execution']['status']} · snapshot {payload['execution_snapshot']['sha'][:12]}"]
    if payload['kind'] == 'WORKFLOW_NOTICE':lines.append('A3-сводка недоступна; метрики неизвестны. Workflow notice.')
    for group in payload['groups']:
        c=group['criterion']; counts=group['testcase_counts']
        metrics='метрики не подтверждены' if counts is None else ', '.join(f'{key}: {counts[key]}' for key in ('passed','failed','errors','skipped'))
        lines.append(f"{group['label']}: {c['normalized']} (trusted={c['trusted']}); {metrics}")
        if group['collection_errors']:lines.append(f"Ошибки collection (отдельно от testcase counts): {group['collection_errors']}")
        for case in group['problems'][:3]:lines.append(f"{case['status']}: {case['classname']}::{case['name']}")
        if group['skip_reasons']:lines.append('Причины пропуска: '+group['skip_reasons'])
    duration=payload['durations']['execution_wall']
    if duration is not None:lines.append(f'Execution wall: {duration:.3f} с')
    if payload['validation']:lines.append('Технический отчёт A3: зарегистрирован · validation '+payload['validation']['status'])
    delivery=payload.get('delivery')
    if delivery:
        lines.append('Доставка: '+delivery['workflow_state']+' · упаковка '+delivery['packaging_state'])
        for key,val in sorted(delivery['dimensions'].items()):lines.append(f'{key}: {val}')
        if delivery['zip']:lines.append('Локальный ZIP: '+delivery['zip'])
        lines.append('Verification — сохранённое наблюдение, не текущая проверка.')
    lines.extend(payload['next_actions'])
    return '\n'.join(lines)


def owner_text(payload):
    """CLI presentation only; immutable renderer/1 bundle bytes stay unchanged."""
    lines = [compact(payload)]
    delivery = payload.get('delivery')
    if delivery:
        labels = dict(execution='Испытания', reporting='Отчёт A3', summary='Сводка',
                      resolver='Профиль пакета', prepare='Подготовка пакета',
                      build='Сборка пакета', verify='Проверка пакета')
        lines.append('Этапы: '+ '; '.join(label+' — '+delivery['stages'].get(stage, {}).get('status', 'NOT_RUN')
                                         for stage, label in labels.items()))
    if any(g['criterion']['normalized'] == 'UNKNOWN' and g['producer']['kind'] == 'generic'
           for g in payload['groups']):
        lines.append('Проблема: A3 не устанавливает научный verdict для generic process; '
                     'UNKNOWN требует чтения специализированного научного отчёта.')
    if not payload['problems']:
        lines.append('Проблемы: не зарегистрированы. Действия: повторный запуск не требуется; '
                     'следующий этап — по решению владельца.')
    lines.append('Подробные журналы: '+payload['links']['workflow']+'/operations/')
    return '\n'.join(lines)


def unavailable_text(base, state, row):
    """Explain saved state without polling, recovery or primary artifact reads."""
    partial = store.safe(base, 'summaries/primary').exists()
    status = row['status'] if row else ('PARTIAL' if partial else 'PENDING')
    if not row and not partial and state['status'] in ('PREPARED', 'APPROVED'):
        status = 'NOT_STARTED'
    action = ('Дождаться завершения локального процесса и повторить summary; не запускать start повторно.'
              if status == 'PENDING' and state['status'] == 'RUNNING' else
              'Изучить сохранённые status и operations/*.result.json; не повторять завершённый run.')
    reason = row.get('error') if row else state.get('diagnostic')
    return (f"Этап: сводка — {status}. Workflow: {state['status']}; "
            f"текущий этап: {state['stage'] or 'нет'}. Итоговая сводка пока недоступна. "
            f"Проблема: {_text(reason) if reason else 'нет записи завершённой публикации'}. "
            f"Действия: {action} Подробные журналы: {base}/operations/")


def markdown(payload):
    lines=['# ANIMA — краткий результат', '', *[_text(x)+'  ' for x in compact(payload).splitlines()], '', '## Подробности', '',
           f"Тип: `{payload['kind']}`; renderer `{payload['renderer']['version']}`", '',
           f"Execution snapshot: `{payload['execution_snapshot']['sha']}`", '']
    for g in payload['groups']:
        lines += [f"### {_text(g['label'])}", '', f"Criterion original: `{g['criterion']['original']}`; normalized: `{g['criterion']['normalized']}`; trusted: `{g['criterion']['trusted']}`", '',
                  f"Step duration: `{g['step_duration']}` с; collection errors: `{g['collection_errors']}`; testcase durations: `{_text(g['testcase_durations'])}`", '']
        for problem in g['problems']:lines.append('- '+_text(problem))
        if g['skip_reasons']:lines.append('Причины SKIPPED: '+g['skip_reasons'])
        lines += ['', 'JUnit/source: '+_text(g['source']), 'Logs/artifacts: '+_text(dict(logs=g['logs'],artifacts=g['artifacts'])), '']
    lines += ['## Проблемы и ограничения', ''] + ['- '+_text(v) for v in payload['problems']+payload['limitations']]
    lines += ['', '## Источники', '']+['- '+_text(k)+': '+_text(v) for k,v in sorted(payload['links'].items())]
    lines += ['', 'Adoption decision: '+_text(payload['adoption_decision']), 'Independent audit verdict: '+_text(payload['independent_audit_verdict']),
              '', 'Полные bindings и descriptors: summary.json / sources.json.', '']
    return '\n'.join(lines).encode('utf-8')



def validate_payload(payload):
    fields = 'schema renderer kind title purpose scope workflow_id run_id execution_snapshot execution execution_steps groups testcase_counts durations validation report problems limitations source_binding links adoption_decision independent_audit_verdict next_actions'
    a4.fields(payload, fields + (' delivery' if 'delivery' in payload else ''))
    r.require(payload['schema']==SCHEMA and payload['kind'] in ('A3_SUMMARY','WORKFLOW_NOTICE'), 'Unsupported summary schema/kind')
    a4.fields(payload['renderer'],'version source_sha256')
    r.require(payload['renderer']['version']==RENDERER, 'Unsupported renderer version')
    profiles.checksum(payload['renderer']['source_sha256'])
    for field in ('title','purpose','scope'):profiles.text(payload[field])
    for field in ('workflow_id','run_id'):r.identifier(payload[field])
    for field in ('groups','problems','limitations','next_actions'):profiles.array(payload[field])
    r.require(type(payload['source_binding']) is dict and type(payload['links']) is dict,'Invalid source bindings')
    a4.fields(payload['durations'],'workflow_through_reporting execution_wall')
    for value in payload['durations'].values():_number(value)
    if payload['kind']=='WORKFLOW_NOTICE':r.require(payload['testcase_counts'] is None and not payload['groups'], 'Notice cannot claim test metrics')
    return payload


def write_bundle(base, directory, payload):
    """Crash leaves a partial directory; never overwrite or clean it."""
    validate_payload(payload)
    files={'summary.json':a3.canonical(payload), 'summary.md':markdown(payload), 'sources.json':a3.canonical(payload['source_binding'])}
    done=dict(schema=SCHEMA, renderer=payload['renderer'], files={n:dict(bytes=len(b),sha256=a3.sha(b)) for n,b in sorted(files.items())})
    ref=dict(directory=directory,complete_sha256=a3.sha(a3.canonical(done)))
    destination=store.safe(base,directory)
    if destination.exists():
        read_bundle(base,ref)
        r.require(all(store.read_bytes(store.safe(destination,n))==b for n,b in files.items()), 'Immutable summary already contains other bytes')
        return ref
    destination.mkdir(parents=True,mode=0o700)
    for name,data in files.items():
        r.require(len(data)<=store.MAX_RECORD,'Summary size limit');r.exclusive(store.safe(destination,name),data)
    store.new(destination,'COMPLETE.json',done)
    return ref


def read_bundle(base, ref):
    a4.fields(ref,'directory complete_sha256');profiles.checksum(ref['complete_sha256'])
    directory=store.safe(base,ref['directory']);raw=store.read_bytes(store.safe(directory,'COMPLETE.json'))
    r.require(a3.sha(raw)==ref['complete_sha256'],'Summary completion mismatch')
    done=r.parse_json(raw);a4.fields(done,'schema renderer files')
    r.require(done['schema']==SCHEMA and set(done['files'])=={'summary.json','summary.md','sources.json'},'Invalid summary completion listing')
    for name, binding in done['files'].items():
        data=store.read_bytes(store.safe(directory,name))
        r.require(binding==dict(bytes=len(data),sha256=a3.sha(data)),'Summary checksum mismatch')
    r.require({p.name for p in directory.iterdir()} == set(done['files']) | {'COMPLETE.json'}, 'Unexpected/partial summary files')
    payload=store.read(store.safe(directory,'summary.json'))
    validate_payload(payload)
    r.require(payload['schema']==SCHEMA and payload['renderer']==done['renderer'] and payload['source_binding']==store.read(store.safe(directory,'sources.json')),'Invalid summary identity')
    return payload


def _modern(c):
    from scripts import dev_workflow as w
    r.require(c['task']['schema']=='anima.dev-workflow/2', 'Summary operations require task/approval v2')
    w.approval_record(c['base'],c['task'],c['profile'],c['digest'])


def primary(c):
    _modern(c)
    # Persist the input snapshot before publication. A crash reuses identical input bytes.
    frozen=store.safe(c['base'],'summaries/primary-input.json')
    if frozen.exists():
        raw=store.read_bytes(frozen)
        r.require(store.read(store.safe(c['base'],'summaries/primary-input-binding.json'))==dict(sha256=a3.sha(raw)), 'Frozen summary checksum mismatch/partial input')
        payload=r.parse_json(raw)
    else:
        payload=collect(c['base'],dict(runs=[str(c['run'])],files=[]))
        checksum=store.new(c['base'],'summaries/primary-input.json',payload)
        store.new(c['base'],'summaries/primary-input-binding.json',dict(sha256=checksum))
    r.require(payload['source_binding']['task_sha256']==c['digest'] and payload['renderer']['version']==RENDERER,'Frozen summary binding mismatch')
    ref=write_bundle(c['base'],'summaries/primary',payload)
    return dict(reference=ref,kind=payload['kind'])


def delivery(c):
    _modern(c)
    state=store.derive(c['base'],c['digest'],c['task']['workflow_id']);outcomes=_outcomes(c['base'],state)
    summary=outcomes.get('summary');ref=summary['data'].get('reference') if summary else None
    if ref:payload=copy.deepcopy(read_bundle(c['base'],ref))
    else:
        # Notice still available when the summary worker itself failed.
        payload=collect(c['base'],dict(runs=[str(c['run'])],files=[]))
        payload['problems'].insert(0,dict(code='SUMMARY_GENERATION_FAILED',reason=summary['error'] if summary else 'No summary outcome'))
    payload = delivery_payload(payload,state,outcomes,ref,c['digest'])
    name='summaries/delivery/'+a3.sha(a3.canonical(payload))
    reference=write_bundle(c['base'],name,payload)
    store.atomic(c['base'],'summaries/delivery-index.json',reference)
    store.new(c['base'],'summary-observations/'+uuid.uuid4().hex+'.json',dict(reference=reference,utc=r.utc()))
    return reference



def delivery_payload(payload,state,outcomes,ref,digest):
    built=outcomes.get('build');verify=outcomes.get('verify');resolver=outcomes.get('resolver')
    raw=verify['data'].get('raw',{}) if verify else {}
    dimensions={key:raw.get('checks',{}).get(key,{}).get('status','UNVERIFIED') for key in ('Integrity','Completeness','Provenance')}
    dimensions['Authenticity']=raw.get('Authenticity',{}).get('status','UNVERIFIED')
    if verify and (verify['data'].get('cli_exit')!=0 or not verify['data'].get('readiness')):payload['problems'].insert(0,dict(code='VERIFICATION_REQUIRES_REVIEW'))
    if built and built['status']!='DONE':payload['problems'].insert(0,dict(code='PACKAGING_FAILED',reason=built['error']))
    payload['delivery']=dict(workflow_state=state['status'],diagnostic=state['diagnostic'],stages=state['stages'],
        resolver=resolver['data'].get('status') if resolver else None,packaging_state=built['status'] if built else 'NOT_BUILT',
        zip=built['data'].get('zip') if built and built['status']=='DONE' else None,package=built['data'] if built else None,
        dimensions=dimensions,verification_observation=verify['data'] if verify else None,summary_available=bool(ref))
    payload['source_binding']=dict(primary=ref,base_source_binding=payload['source_binding'],task_sha256=digest,ledger_sequence=state['last_sequence'],ledger_sha256=state['last_hash'])
    if state['diagnostic']:
        payload['problems'].insert(0,dict(code='WORKFLOW_'+state['status'],reason=state['diagnostic']))
        payload['next_actions'].append(state['diagnostic']['next_action'])
    if verify and (verify['data'].get('cli_exit')!=0 or not verify['data'].get('readiness')):
        payload['next_actions'].append('Изучить findings сохранённой verification; новая проверка требует отдельного действия')
    return payload


def view(base):
    from scripts import dev_workflow as w
    base,task,profile,digest=w.load(base)
    state=store.derive(base,digest,task['workflow_id'])
    r.require(task['schema'].endswith('/2'),'Legacy workflow: explicitly create retrospective summary in a separate output directory')
    path=store.safe(base,'summaries/delivery-index.json')
    if path.exists():payload=read_bundle(base,store.read(path))
    else:
        row=w.latest(dict(base=base,task=task,digest=digest),'summary')
        if row is None or row['status'] != 'DONE':
            raise ValueError(unavailable_text(base,state,row))
        payload=read_bundle(base,row['data']['reference'])
    r.require(payload['workflow_id']==task['workflow_id'] and payload['run_id']==task['inputs']['run']['run_id'] and
              payload['source_binding']['task_sha256']==digest,'Summary/task identity mismatch')
    return payload


def retrospective(base, output, grants):
    payload=collect(base,grants)
    from scripts import dev_workflow as w
    _,task,_,digest=w.load(base)
    output=store.output_root(str(Path(output).absolute()),task['plan']['snapshot']['repo'],task['inputs']['run']['directory'],'workflow')
    for protected in (Path(base),Path(task['outputs']['packages_root'])):
        r.require(not output.is_relative_to(protected) and not protected.is_relative_to(output),'Retrospective output overlaps registered workflow/package')
    r.require(output not in (Path('/'),Path.home(),Path.home()/'ANIMA-Evidence'), 'Broad retrospective output forbidden')
    output.mkdir(parents=True,exist_ok=True,mode=0o700)
    marker=output/'.anima-summary-root'
    if marker.exists():r.require(store.read_bytes(marker)==(SCHEMA+'\n').encode(), 'Invalid summary root')
    else:
        r.require(not any(output.iterdir()), 'Nonempty unregistered summary root')
        r.exclusive(marker,(SCHEMA+'\n').encode())
    # Exact historical delivery observations, no access to ZIP or external paths.
    state=store.derive(Path(base),digest,task['workflow_id']);outcomes=_outcomes(Path(base),state)
    payload=delivery_payload(payload,state,outcomes,None,digest)
    payload['delivery']['summary_available']=True
    payload['limitations'].append('Ретроспективное представление исторического workflow; оригиналы не изменены')
    return output,write_bundle(output,'summary-'+a3.sha(a3.canonical(payload)),payload)


def main():
    parser=argparse.ArgumentParser(description=__doc__);sub=parser.add_subparsers(dest='operation',required=True)
    retro=sub.add_parser('retrospective');retro.add_argument('workflow');retro.add_argument('--output',required=True);retro.add_argument('--allow-run',required=True)
    show=sub.add_parser('show');show.add_argument('directory');show.add_argument('--json',action='store_true')
    args=parser.parse_args()
    try:
        if args.operation=='retrospective':
            base,ref=retrospective(args.workflow,args.output,dict(runs=[args.allow_run],files=[]));print(a3.canonical(dict(root=str(base),reference=ref)).decode(),end='')
        else:
            path=Path(args.directory).absolute();payload=read_bundle(path.parent,dict(directory=path.name,complete_sha256=a3.sha(store.read_bytes(path/'COMPLETE.json'))))
            print(a3.canonical(payload).decode(),end='') if args.json else print(compact(payload))
        return 0
    except (ValueError,OSError,KeyError,TypeError) as exc:print(str(exc),file=sys.stderr);return 2


if __name__=='__main__':sys.exit(main())
