"""Finite A7.2 coordinator: A2 -> A3 -> A7.1 -> A4. Local only; versioned deterministic summary, no GUI."""
import argparse
from contextlib import contextmanager
import copy
import getpass
import os
from pathlib import Path
import platform
import signal
import subprocess
import sys
import time
import uuid

from scripts import dev_runner as r, dev_report as a3, dev_package as a4
from scripts import dev_workflow_profiles as profiles
from scripts import dev_workflow_records as records
from scripts import run_core_acceptance

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_LIMITS = dict(validation=30,execution=90, reporting=30, resolver=30, prepare=30, build=30, verify=30)
RECOVERY = dict(execution_retry=False, reconciliation='owner-only', report_partial='owner-only', package_partial='preserve', diagnostic_packaging=True)


class Waiting(ValueError):
    pass


class Deadline(BaseException):
    pass


def _boundary(point, base):
    """No-op seam for owned subprocess fault fixtures; no environment fault switches."""


def tool_identity(summary=True):
    modules = (sys.modules[__name__], records, profiles, r, a3, a4, run_core_acceptance)
    if summary:
        from scripts import dev_summary
        modules += (dev_summary,)
    return dict(python=str(Path(sys.executable).absolute()), python_version=platform.python_version(),
        python_sha256=r.digest(Path(sys.executable)),
        sources={Path(m.__file__).name:r.digest(Path(m.__file__)) for m in modules})



def approved_operations(task):
    return (['execute'] if task['mode']=='execute-prepared' else []) + ['report'] + (['summary','delivery'] if task['schema'].endswith('/2') else []) + ['resolve','prepare','build','verify']


def publish_delivery(c):
    from scripts import dev_summary
    try:
        _boundary('before_delivery_publication', c['base'])
        with supervisor_deadline(c['task']['limits']['delivery']):
            result = dev_summary.delivery(c)
        _boundary('after_delivery_publication', c['base'])
        return result
    except (Exception, Deadline) as exc:
        records.new(c['base'], 'summary-errors/'+uuid.uuid4().hex+'.json', dict(type=type(exc).__name__, reason=str(exc), utc=r.utc()))
        return None


def requests(task, profile):
    declared = profiles.selectors(profile, task['inputs'])
    files = set(declared['files']) | {i['path'] for i in task['plan']['inputs']}
    files.update(p['path'] for step in task['plan']['steps'] for p in step['preconditions'])
    return dict(runs=declared['runs'], files=sorted(files), repositories=[task['plan']['snapshot']['repo']])


def validate(task, profile):
    modern = task.get('schema') == 'anima.dev-workflow/2'
    a4.fields(task, 'schema workflow_id title criteria mode profile_binding inputs plan tool outputs access limits recovery'+(' summary' if modern else ''))
    r.require(task['schema'] in (records.SCHEMA, 'anima.dev-workflow/2'), 'Unsupported workflow task')
    r.identifier(task['workflow_id']); profiles.text(task['title'])
    profiles.validate(profile); profiles.check_binding(profile, task['profile_binding']); profiles.validate_task(profile, task['inputs'])
    r.validate(task['plan'])
    run = task['inputs']['run']; plan = task['plan']
    r.require(plan['run_id'] == run['run_id'] and plan['stage'] == run['stage'] and
              a3.sha(a3.canonical(plan)) == run['plan_sha256'], 'Plan preview/checksum/run binding mismatch')
    r.require(task['mode'] in ('execute-prepared','attach-terminal'), 'Unsupported execution mode')
    if task['mode'] == 'execute-prepared': r.require(task['inputs']['report']['mode'] == 'current', 'New execution requires current canonical report policy')
    profiles.array(task['criteria']); r.require(bool(task['criteria']), 'Missing criteria refs')
    for criterion in task['criteria']:
        a4.fields(criterion, 'id input_ref'); r.identifier(criterion['id'])
        r.require(criterion['input_ref'] == 'plan' or criterion['input_ref'] in task['inputs']['inputs'], 'Unknown criterion reference')
    profiles.unique([v['id'] for v in task['criteria']])
    a4.fields(task['tool'], 'python python_version python_sha256 sources')
    profiles.absolute(task['tool']['python']); profiles.text(task['tool']['python_version']); profiles.checksum(task['tool']['python_sha256'])
    r.require(type(task['tool']['sources']) is dict and set(task['tool']['sources']) ==
        {'dev_workflow.py','dev_workflow_records.py','dev_workflow_profiles.py','dev_runner.py','dev_report.py','dev_package.py','run_core_acceptance.py'} | ({'dev_summary.py'} if modern else set()), 'Unsupported tool sources')
    for value in task['tool']['sources'].values(): profiles.checksum(value)
    a4.fields(task['outputs'], 'workflow_root packages_root reservations_root')
    for value in task['outputs'].values(): profiles.absolute(value)
    repo = Path(plan['snapshot']['repo']); base = Path(run['directory'])
    for value in task['outputs'].values():
        p = Path(value)
        r.require(not p.is_relative_to(repo) and not p.is_relative_to(base) and p not in (Path('/'),Path.home(),Path.home()/'ANIMA-Evidence'), 'Unsafe output root')
    wr = Path(task['outputs']['workflow_root']); pk = Path(task['outputs']['packages_root'])
    r.require(not wr.is_relative_to(pk) and not pk.is_relative_to(wr), 'Overlapping workflow/package roots')
    a4.fields(task['limits'], 'validation execution reporting resolver prepare build verify'+(' summary delivery' if modern else ''))
    if modern:
        from scripts import dev_summary
        dev_summary.validate_policy(task['summary'], task['plan'])
    for value in task['limits'].values():
        r.number(value);r.require(.001<=value<=86400,'Unsupported workflow wall limit (allowed .001..86400 seconds)')
    a4.fields(task['recovery'], 'execution_retry reconciliation report_partial package_partial diagnostic_packaging report_generation')
    r.require({k:v for k,v in task['recovery'].items() if k not in ('diagnostic_packaging','report_generation')} ==
              {k:v for k,v in RECOVERY.items() if k != 'diagnostic_packaging'} and
              task['recovery']['execution_retry'] is False, 'Unsupported recovery policy')
    r.require(type(task['recovery']['diagnostic_packaging']) is bool and type(task['recovery']['report_generation']) is bool, 'Invalid recovery flags')
    if task['inputs']['report']['mode'] == 'exact': r.require(not task['recovery']['report_generation'], 'Exact attach cannot generate a different report')
    r.require(task['access'] == requests(task, profile), 'Access declarations differ from selected inputs')
    a3.canonical(task)
    return task


def make_task(workflow_id, title, inputs, plan, profile, *, mode='execute-prepared', workflow_root=None, packages_root=None, summary=True):
    task = dict(schema='anima.dev-workflow/2' if summary else records.SCHEMA, workflow_id=workflow_id, title=title,
        criteria=[dict(id='planned-criteria',input_ref='plan'), dict(id='reproduction',input_ref=profile['reproduction']['input'])],
        mode=mode, profile_binding=profiles.binding(profile), inputs=copy.deepcopy(inputs), plan=copy.deepcopy(plan), tool=tool_identity(summary),
        outputs=dict(workflow_root=str(Path(workflow_root or Path.home()/'ANIMA-Evidence/workflows').absolute()),
                     packages_root=str(Path(packages_root or Path.home()/'ANIMA-Evidence/packages').absolute()), reservations_root=records.registry_root()),
        limits=dict(DEFAULT_LIMITS), recovery=dict(RECOVERY, report_generation=inputs['report']['mode']=='current'))
    if summary:
        task['summary'] = dict(renderer='1', labels=[])
        task['limits'].update(summary=30, delivery=30)
    task['access'] = requests(task, profile)
    return validate(task, profile)


def prepare(task, profile):
    validate(task, profile)
    root = records.output_root(task['outputs']['workflow_root'],task['plan']['snapshot']['repo'],task['inputs']['run']['directory'],'workflow')
    root.mkdir(parents=True,exist_ok=True,mode=0o700)
    marker = root/'.anima-workflow-root'
    if not marker.exists():
        r.require(not any(root.iterdir()), 'Nonempty unregistered workflow root')
        r.exclusive(marker,(records.SCHEMA+'\n').encode());r.sync_directory(root)
    r.require(not marker.is_symlink() and marker.read_text() in (records.SCHEMA+'\n', 'anima.dev-workflow/2\n'),'Invalid workflow root marker')
    base = root/task['workflow_id'];base.mkdir(mode=0o700)
    task_hash = records.new(base,'task.json',task); profile_hash = records.new(base,'profile.json',profile)
    records.new(base,'bindings.json',dict(task_sha256=task_hash,profile_sha256=profile_hash))
    records.append(base,'prepared',dict(task_sha256=task_hash))
    records.publish(base,records.derive(base,task_hash,task['workflow_id']))
    return base


def load(base):
    base = a4.local(str(Path(base).expanduser().absolute()))
    task = records.read(records.safe(base,'task.json'));profile = records.read(records.safe(base,'profile.json'))
    bindings = records.read(records.safe(base,'bindings.json'));a4.fields(bindings,'task_sha256 profile_sha256')
    r.require(bindings == dict(task_sha256=a3.sha(a3.canonical(task)),profile_sha256=a3.sha(a3.canonical(profile))), 'Changed task/profile bytes')
    r.require(records.read_bytes(base/'task.json') == a3.canonical(task) and records.read_bytes(base/'profile.json') == a3.canonical(profile), 'Noncanonical immutable bytes')
    validate(task,profile)
    r.require(base.name == task['workflow_id'] and base.parent == Path(task['outputs']['workflow_root']), 'Workflow directory/task mismatch')
    return base,task,profile,bindings['task_sha256']


def inspect(base):
    base,task,profile,digest = load(base)
    payload = dict(task=task, profile=profile, task_sha256=digest,
        expected_outputs=dict(run=task['inputs']['run']['directory'],package=str(Path(task['outputs']['packages_root'])/task['inputs']['package_id'])),
        warning='Trusted local argv, not OS sandbox; local approval is not authentication; no publication')
    return dict(preview=payload,preview_sha256=a3.sha(a3.canonical(payload)))


def _check_access(task, profile, grants):
    a4.fields(grants,'runs files repositories')
    profiles.check_access({k:task['access'][k] for k in ('runs','files')},{k:grants[k] for k in ('runs','files')})
    profiles.array(grants['repositories']);profiles.unique(grants['repositories'])
    for value in grants['repositories']: profiles.absolute(value)
    r.require(set(task['access']['repositories']) == set(grants['repositories']), 'Repository grants must match the exact selected repository')


def approval_record(base, task, profile, digest, ledger_required=True):
    approval = records.read(records.safe(base,'approval.json'))
    a4.fields(approval,'schema workflow_id task_sha256 profile_binding plan_sha256 preview_sha256 grants outputs operations owner utc')
    r.require(approval['schema'] == records.version(task, records.APPROVAL) and approval['workflow_id'] == task['workflow_id'] and
              approval['task_sha256'] == digest and approval['profile_binding'] == task['profile_binding'] and
              approval['plan_sha256'] == task['inputs']['run']['plan_sha256'] and
              approval['preview_sha256'] == inspect(base)['preview_sha256'] and approval['outputs'] == task['outputs'], 'Approval binding mismatch')
    r.require(approval['operations'] == approved_operations(task), 'Approval operations mismatch')
    profiles.text(approval['owner']);r.utc_value(approval['utc']);_check_access(task,profile,approval['grants'])
    expected = a3.sha(a3.canonical(approval))
    r.require(records.read(records.safe(base,'approval-binding.json')) == {'sha256':expected}, 'Approval checksum mismatch')
    if ledger_required:
        rows=[row for row in records.ledger(base) if row['type']=='approved']
        r.require(len(rows)==1 and rows[0]['payload']=={'sha256':expected}, 'Approval ledger binding missing/invalid')
    return approval


def approve(base, task_sha256, grants=None, owner=None):
    base,task,profile,digest=load(base)
    with records.locked(base):
        r.require(digest == task_sha256,'Approval task hash changed')
        grants=copy.deepcopy(task['access'] if grants is None else grants);_check_access(task,profile,grants)
        records.reservations(task,base)
        if records.safe(base,'approval.json').exists():
            approval=approval_record(base,task,profile,digest,ledger_required=False)
            r.require(approval['grants']==grants,'Existing approval is immutable')
            rows=[v for v in records.ledger(base) if v['type']=='approved']
            if not rows:
                records.append(base,'approved',dict(sha256=a3.sha(a3.canonical(approval))))
                records.publish(base,records.derive(base,digest,task['workflow_id']))
            else:r.require(len(rows)==1 and rows[0]['payload']=={'sha256':a3.sha(a3.canonical(approval))},'Approval ledger binding mismatch')
            return approval
        approval=dict(schema=records.version(task, records.APPROVAL),workflow_id=task['workflow_id'],task_sha256=digest,
            profile_binding=task['profile_binding'],plan_sha256=task['inputs']['run']['plan_sha256'],
            preview_sha256=inspect(base)['preview_sha256'],grants=grants,outputs=task['outputs'],
            operations=approved_operations(task),
            owner=owner or getpass.getuser(),utc=r.utc())
        sha=records.new(base,'approval.json',approval);records.new(base,'approval-binding.json',{'sha256':sha})
        records.append(base,'approved',dict(sha256=sha));records.publish(base,records.derive(base,digest,task['workflow_id']))
        return approval


def context(base):
    base,task,profile,digest=load(base)
    approval=approval_record(base,task,profile,digest)
    r.require(task['tool']==tool_identity(task['schema'].endswith('/2')),'Tool/Python identity changed')
    records.reservations(task,base)
    # Use the requested subset, never excess grants, for actual operations.
    scope={k:task['access'][k] for k in ('runs','files')}
    _check_access(task,profile,approval['grants'])
    run=a4.local(task['inputs']['run']['directory'])
    records.read_bytes(records.safe(run,'plan.json'))  # Bound the structured source before existing A2 load.
    plan=r.load(run)
    a4.local(plan['snapshot']['repo'])
    for source in plan['inputs']: a4.local(source['path'])
    for step in plan['steps']:
        for source in step['preconditions']:
            if source['path'] != task['tool']['python']: a4.local(source['path'])
    r.require(plan==task['plan'] and r.digest(run/'plan.json')==task['inputs']['run']['plan_sha256'],'Changed execution plan')
    for item in task['inputs']['inputs'].values():
        if item['path'] is not None:
            p=a4.local(item['path'])
            if p.exists():r.require(p.is_file() and p.stat().st_size==item['bytes'] and r.digest(p)==item['sha256'],'Approved input bytes changed')
    records.output_root(task['outputs']['packages_root'],plan['snapshot']['repo'],str(run),'package')
    return dict(base=base,task=task,profile=profile,digest=digest,approval=approval,scope=scope,run=run)



def backend_observation(run, plan_sha256, run_id):
    records.read_bytes(records.safe(run,'state.json'))
    state=r.read_state(run)
    acceptance=dict(status='UNKNOWN',reason='No lifecycle v2 execution record observed')
    path=records.safe(run,'execution.json')
    if path.exists():
        raw=records.read_bytes(path);value=r.parse_json(raw)
        a4.fields(value,'schema run_id plan_sha256 runner')
        r.require(value['schema']==r.LIFECYCLE and value['run_id']==run_id and value['plan_sha256']==plan_sha256,'A2 acceptance identity mismatch')
        r.validate_identity(value['runner'])
        acceptance=dict(status='RECORDED',record='execution.json',sha256=a3.sha(raw),runner=value['runner'])
    return dict(saved_state=state,acceptance=acceptance,liveness='NOT_CHECKED',observed_utc=r.utc())


def status(base):
    base,task,profile,digest=load(base)
    state=records.derive(base,digest,task['workflow_id'])
    index=records.validate_index(records.read(records.safe(base,'state.json')))
    r.require(index['workflow_id']==task['workflow_id'] and index['task_sha256']==digest,'Invalid index identity')
    rows=records.ledger(base)
    r.require(index['last_sequence'] < len(rows) and index['last_hash']==a3.sha(a3.canonical(rows[index['last_sequence']])),'State index is not a ledger prefix')
    state['index_observation']='MATCHED' if index==state else 'STALE_DERIVED_INDEX; continue can republish from ledger'
    if records.safe(base,'approval.json').exists():
        approval_record(base,task,profile,digest)
        try:
            run=a4.local(task['inputs']['run']['directory'])
            records.read_bytes(records.safe(run,'plan.json'));actual=r.load(run)
            r.require(actual==task['plan'],'Changed plan in status observation')
            state['run_observation']=backend_observation(run,task['inputs']['run']['plan_sha256'],task['inputs']['run']['run_id'])
        except (ValueError,OSError,TypeError,KeyError) as exc:
            state['run_observation']=dict(status='ERROR',reason=str(exc),liveness='UNKNOWN')
    else:state['run_observation']=dict(status='NOT_AUTHORIZED',liveness='NOT_CHECKED')
    state['coordinator_liveness']='NOT_CHECKED'
    state['observations_are_current_verification']=False
    def outcome(stage):
        entry=state['stages'].get(stage)
        if entry is None:return None
        raw=records.read_bytes(records.safe(base,entry['record']))
        r.require(a3.sha(raw)==entry['sha256'],'Changed outcome while reading status')
        return r.parse_json(raw)
    execution=outcome('execution');reporting_result=outcome('reporting');resolution=outcome('resolver');built=outcome('build');verified=outcome('verify')
    # Technical DTO only. A7.3 will render a separate owner summary; no counts inferred here.
    state['delivery']=dict(execution=execution['data'] if execution else None,
        exact_report=reporting_result['data'].get('binding') if reporting_result else None,
        criterion_outcomes=reporting_result['data'].get('criteria') if reporting_result else None,
        reporting_error=reporting_result['error'] if reporting_result else None,
        resolver_status=resolution['data'].get('status') if resolution else None,
        canonical_spec='specs/'+resolution['data']['spec_sha256']+'.json' if resolution and 'spec_sha256' in resolution['data'] else None,
        package_record=built['data'] if built else None,verification_observation=verified['data'] if verified else None,
        summary=outcome('summary') if task['schema'].endswith('/2') else 'NOT_IMPLEMENTED; A7.3')
    return state


def set_state(c, state, stage=None, diagnostic=None):
    records.append(c['base'],'state',dict(status=state,stage=stage,diagnostic=diagnostic))
    records.publish(c['base'],records.derive(c['base'],c['digest'],c['task']['workflow_id']))


def result_record(c, stage, operation, status, data=None, error=None):
    value=dict(schema=records.version(c['task'], records.STAGE),task_sha256=c['digest'],operation=operation,stage=stage,status=status,data=data or {},error=error)
    records.validate_stage(value,c['digest'])
    name='operations/'+operation+'.result.json'
    records.new(c['base'],name,value)
    return value


def save_outcome(c, value):
    records.validate_stage(value,c['digest'])
    rows=records.ledger(c['base'])
    if any(row['type']=='outcome' and row['payload']['operation']==value['operation'] for row in rows):return
    name='operations/'+value['operation']+'.result.json'
    records.append(c['base'],'outcome',dict(stage=value['stage'],operation=value['operation'],record=name,
        sha256=a3.sha(records.read_bytes(records.safe(c['base'],name))),status=value['status']))
    records.publish(c['base'],records.derive(c['base'],c['digest'],c['task']['workflow_id']))


def latest(c, stage):
    state=records.derive(c['base'],c['digest'],c['task']['workflow_id'])
    row=state['stages'].get(stage)
    return records.read(records.safe(c['base'],row['record'])) if row else None


def observe_execution(c, cli_exit=None):
    observation=backend_observation(c['run'],c['task']['inputs']['run']['plan_sha256'],c['task']['inputs']['run']['run_id'])
    state=observation['saved_state']
    if state['status'] not in r.TERMINAL:
        if state['status']=='PREPARED':raise Waiting('UNCERTAIN_DISPATCH: PREPARED does not prove no dispatch; never retry A2')
        raise Waiting('A2_RUNNING_OR_UNKNOWN: saved RUNNING is not liveness; use explicit A2 status/reconcile')
    record={'saved_state':state,'acceptance':observation['acceptance'],'execution_snapshot':c['task']['plan']['snapshot'],'runner_cli_exit':cli_exit,
            'runner_cli_exit_reason':None if cli_exit is not None else 'Not observed by this attempt; existing exit records, if any, remain unchanged',
            'terminal_sha256':r.digest(c['run']/'terminal.json') if (c['run']/'terminal.json').exists() else None,
            'criterion':'See exact A3 receipt; not inferred from exit code'}
    operation='observe-'+uuid.uuid4().hex
    records.append(c['base'],'intent',dict(stage='execution',operation=operation,kind='observe'))
    value=result_record(c,'execution',operation,'DONE',record);save_outcome(c,value)
    return value


def launch_execution(c):
    base=c['base'];run=c['run'];task=c['task']
    with supervisor_deadline(task['limits']['validation']):
        r.require(not records.safe(base,'dispatch.json').exists(),'Execution approval already consumed; use continue')
        r.require(r.read_state(run)['status']=='PREPARED','Execution run not PREPARED; no retry')
        # Existing A2 preflight owns executable/inputs/resources/checkout semantics.
        r.output_root(run.parent,task['plan']['snapshot']['repo'])
        with r.lock(run):r.preflight(task['plan'],task['plan']['steps'][0],run)
        target=Path(task['outputs']['packages_root'])/task['inputs']['package_id']
        r.require(not target.exists(),'Package identity already exists before workflow dispatch')
        _boundary('before_execution_intent',base)
        operation='dispatch-'+uuid.uuid4().hex
        records.new(base,'dispatch.json',dict(task_sha256=c['digest'],plan_sha256=task['inputs']['run']['plan_sha256'],operation=operation))
        records.append(base,'intent',dict(stage='execution',operation=operation,kind='dispatch'))
        _boundary('after_execution_intent',base)
        path=records.safe(base,'operations/'+operation+'.log');path.parent.mkdir(exist_ok=True,mode=0o700)
        with path.open('xb') as stream:
            child=subprocess.Popen([task['tool']['python'],'-B','-m','scripts.dev_runner','run',str(run)],cwd=ROOT,
                stdin=subprocess.DEVNULL,stdout=stream,stderr=subprocess.STDOUT,start_new_session=True,close_fds=True)
        _boundary('after_dispatch',base)
        records.new(base,'operations/'+operation+'.launch.json',dict(identity=r.identity(child.pid),utc=r.utc()))
    try:code=child.wait(timeout=task['limits']['execution'])
    except subprocess.TimeoutExpired:raise Waiting('EXECUTION_WAIT_TIMEOUT: A2 not cancelled; inspect records then continue') from None
    records.new(base,'operations/'+operation+'.exit.json',dict(exit_code=code,utc=r.utc()))
    _boundary('after_execution_terminal',base)
    value=observe_execution(c,code)
    _boundary('after_automatic_reporting',base)
    return value


def reporting(c):
    selection=c['task']['inputs']['report'];run=c['run'];version=selection['normalization']
    default='2' if r.safe(run,'lifecycle.json').exists() else '1'
    r.require(version==default,'A4_NORMALIZATION_INCOMPATIBLE: selected '+version+', A4 requires '+default)
    if selection['mode']=='exact':
        actual=profiles.bind_report(str(run),selection['directory'],version,c['scope'])
        r.require(actual==selection,'Exact report hash selection mismatch')
        directory,obj=a3.generate(run,check=True,version=version)
    else:
        # Existing A3 chooses/verifies canonical bytes; no recovery or version substitution.
        try:directory,obj=a3.generate(run,check=True,version=version)
        except ValueError as exc:
            if 'Active/conflicting' in str(exc) or 'Sources changing' in str(exc):raise Waiting(str(exc)) from exc
            if not c['task']['recovery']['report_generation']:raise
            with a3.locked(run):
                fingerprint=a3.sha(a3.canonical(a3.inventory(run)))
                destination=r.safe(run,'reports/dev-validation-'+version+'/'+fingerprint)
                r.require(not destination.exists(),'Partial/corrupt report preserved; explicit owner recovery required: '+str(exc))
            directory,obj=a3.generate(run,version=version)
    binding=profiles.bind_report(str(run),str(directory),version,c['scope'])
    return dict(binding=binding,validation=obj['validation'],normalization=obj['normalization'],execution=obj['execution'],
        criteria=[dict(id=v['id'],original=v['original_criterion'],normalized=v['normalized']['status'],trusted=v['normalized'].get('trusted')) for v in obj['steps']])


def resolved(c):
    result=profiles.resolve(c['profile'],c['task']['inputs'],c['scope'],expected_profile=c['task']['profile_binding'])
    r.require(result['status']!='BLOCKED','Resolver BLOCKED: '+str(result['diagnostics']))
    previous=latest(c,'reporting')
    if previous and previous['status']=='DONE':
        r.require(result['report'] is not None and dict(result['report'],mode='exact')==previous['data']['binding'], 'Report changed after reporting stage')
    return result


def checked_resolution(c):
    saved=latest(c,'resolver')
    r.require(saved and saved['status'] in ('DONE','DIAGNOSTIC'),'No usable resolver outcome')
    result=resolved(c)
    r.require(a3.canonical(result)==a3.canonical(saved['data']),'Source/report/spec bindings changed after resolver')
    r.require(records.read_bytes(records.safe(c['base'],'specs/'+result['spec_sha256']+'.json'))==a3.canonical(saved['data']['spec']),'Changed canonical spec bytes')
    profiles.check_spec_access(result['spec'],c['scope'])
    return result


def package_plan(c, resolution):
    base=Path(c['task']['outputs']['packages_root'])/c['task']['inputs']['package_id']
    base=a4.local(str(base));data=records.read_bytes(records.safe(base,'plan.json'))
    r.require(records.safe(base,'plan.sha256').read_text().strip()==a3.sha(data),'Changed package plan checksum')
    actual=a4.validate(r.parse_json(data))
    r.require(actual['package_id']==base.name,'Package output identity mismatch')
    expected=copy.deepcopy(resolution['spec']);selections=expected.pop('report_selections')
    for selection in selections:a4.add_report(expected,selection['id'],selection['directory'],selection['run_directory'])
    expected['tool']=dict(version=a4.VERSION,source_sha256=c['task']['tool']['sources']['dev_package.py'],
        python=c['task']['tool']['python_version'],zip_profile='STORED-1980-0600-v1')
    a4.validate(expected)
    r.require(a3.canonical(actual)==a3.canonical(expected),'A4 prepared plan differs from approved spec expansion; build blocked')
    return base,dict(directory=str(base),plan_sha256=a3.sha(data),spec_sha256=resolution['spec_sha256'])


def prepare_package(c):
    result=checked_resolution(c)
    base=Path(c['task']['outputs']['packages_root'])/c['task']['inputs']['package_id']
    if not base.exists():a4.prepare(result['spec'],c['task']['outputs']['packages_root'])
    # If a previous prepare lost its response, exact expansion equality is mandatory.
    _,binding=package_plan(c,result)
    return binding


def build_package(c):
    result=checked_resolution(c);base,binding=package_plan(c,result)
    old=latest(c,'prepare');r.require(old and old['data']==binding,'A4 plan identity changed after prepare')
    archive=a4.build(base)
    done=records.read(base/'BUILD_COMPLETE.json');a4.fields(done,'schema plan_sha256 zip_sha256 zip_bytes')
    r.require(done['schema']==a4.VERSION and done['plan_sha256']==binding['plan_sha256'] and
              archive.stat().st_size==done['zip_bytes'] and r.digest(archive)==done['zip_sha256'],'Invalid BUILD_COMPLETE/ZIP binding')
    return dict(binding,zip=str(archive),zip_sha256=done['zip_sha256'],zip_bytes=done['zip_bytes'],build_complete_sha256=r.digest(base/'BUILD_COMPLETE.json'),ready=True)


def verify_package(c, operation):
    result=checked_resolution(c);base,binding=package_plan(c,result)
    built=latest(c,'build');r.require(built and built['status']=='DONE','No completed package build')
    target=base/'package.zip';target_hash=r.digest(target)
    requested=result['a4_verify_requests'];profiles.check_access(requested,c['scope'])
    argv=[c['task']['tool']['python'],'-B','-m','scripts.dev_package','verify',str(target)]
    for source in requested['files']:argv+=['--allow-source',source]
    for run in requested['runs']:argv+=['--allow-run',run]
    stdout=records.safe(c['base'],'operations/'+operation+'.verify.stdout')
    stderr=records.safe(c['base'],'operations/'+operation+'.verify.stderr')
    with stdout.open('xb') as out,stderr.open('xb') as err:
        completed=subprocess.run(argv,cwd=ROOT,stdin=subprocess.DEVNULL,stdout=out,stderr=err,check=False)
    value=records.read(stdout)
    r.require(value.get('schema')=='anima.package-verification/1' and completed.returncode in (0,3),'A4 verify CLI failed; see operation logs')
    final_hash=r.digest(target)
    completion=base/'BUILD_COMPLETE.json'
    completion_matched=completion.is_file() and not completion.is_symlink() and r.digest(completion)==built['data']['build_complete_sha256']
    identity='MATCHED' if final_hash==target_hash==built['data']['zip_sha256'] and completion_matched else 'MISMATCH'
    return dict(target=str(target),zip_sha256=target_hash,zip_bytes=target.stat().st_size,task_sha256=c['digest'],
        build_completion_matched=completion_matched,permissions=requested,cli_exit=completed.returncode,raw=value,observed_utc=r.utc(),target_binding=identity,
        readiness=identity=='MATCHED',limitation='Stored observation only; not current verification or authenticity')


def worker(base, operation):
    base=Path(base).absolute()
    with records.locked(base,'operation.lock'):
        base,task,profile,digest=load(base)
        invocation=records.read(records.safe(base,'operations/'+operation+'.json'))
        a4.fields(invocation,'schema task_sha256 operation stage')
        r.require(invocation['schema']==records.version(task, records.STAGE) and invocation['task_sha256']==digest and invocation['operation']==operation and invocation['stage'] in records.stages(task)[1:],'Invalid worker invocation')
        r.require(any(e['type']=='intent' and e['payload']==dict(stage=invocation['stage'],operation=operation,kind='mechanical') for e in records.ledger(base)),'Worker without durable intent')
        records.new(base,'operations/'+operation+'.claim.json',dict(task_sha256=digest,operation=operation,identity=r.identity(os.getpid()),utc=r.utc()))
        stage=invocation['stage'];c=dict(base=base,digest=digest,task=task)
        def expired(sig, frame):raise Deadline()
        previous=signal.signal(signal.SIGALRM,expired);signal.setitimer(signal.ITIMER_REAL,task['limits'][stage])
        try:
            # Initialization material reads share the stage deadline and durable error channel.
            c=context(base)
            if stage=='reporting':data=reporting(c)
            elif stage=='summary':
                from scripts import dev_summary
                data=dev_summary.primary(c)
            elif stage=='resolver':
                data=resolved(c);name='specs/'+data['spec_sha256']+'.json'
                if records.safe(base,name).exists():r.require(records.read_bytes(records.safe(base,name))==a3.canonical(data['spec']),'Existing spec bytes changed')
                else:records.new(base,name,data['spec'])
            elif stage=='prepare':data=prepare_package(c)
            elif stage=='build':data=build_package(c)
            else:data=verify_package(c,operation)
            outcome='DIAGNOSTIC' if stage=='resolver' and data['status']=='DIAGNOSTIC' else 'DONE'
            result_record(c,stage,operation,outcome,data)
        except (Exception,Deadline) as exc:
            result_record(c,stage,operation,'WAITING' if isinstance(exc,Waiting) else 'ERROR',
                error=dict(type=type(exc).__name__,reason='STAGE_TIMEOUT' if isinstance(exc,Deadline) else str(exc)))
        finally:signal.setitimer(signal.ITIMER_REAL,0);signal.signal(signal.SIGALRM,previous)


def _pending(c, stage):
    rows=records.ledger(c['base']);outcomes={r['payload']['operation'] for r in rows if r['type']=='outcome'}
    pending=[r['payload'] for r in rows if r['type']=='intent' and r['payload']['stage']==stage and
             r['payload']['kind']=='mechanical' and r['payload']['operation'] not in outcomes]
    if not pending:return None
    entry=pending[-1];operation=entry['operation'];base=c['base']
    result=records.safe(base,'operations/'+operation+'.result.json')
    if result.exists():
        value=records.read(result);records.validate_stage(value,c['digest'])
        r.require(value['operation']==operation and value['stage']==stage,'Worker result identity mismatch')
        save_outcome(c,value);return value
    claim=records.safe(base,'operations/'+operation+'.claim.json')
    launch=records.safe(base,'operations/'+operation+'.launch.json')
    if claim.exists():
        saved=records.read(claim);a4.fields(saved,'task_sha256 operation identity utc')
        r.require(saved['task_sha256']==c['digest'] and saved['operation']==operation,'Worker claim mismatch')
        r.utc_value(saved['utc']);r.validate_identity(saved['identity']);identity=saved['identity']
    elif launch.exists():identity=records.read(launch)['identity']
    else:raise Waiting('UNCERTAIN_STAGE_DISPATCH: no confirmed worker identity; original intent retained')
    r.validate_identity(identity)
    if r.workload_state(identity)!='LOST':raise Waiting('MECHANICAL_WORKER_ACTIVE_OR_UNKNOWN; no retry')
    # Confirmed lost mechanical worker, no output. Preserve a distinct negative observation.
    value=result_record(c,stage,operation,'ERROR',error=dict(type='ConfirmedWorkerLoss',reason='Worker/group lost; result/end time unknown'))
    save_outcome(c,value);return value


def operation(c, stage, force=False):
    r.require(stage in records.stages(c['task'])[1:], 'Stage not approved for task version')
    pending=_pending(c,stage)
    saved=latest(c,stage)
    if not force and saved and saved['status'] in ('DONE','DIAGNOSTIC'):return saved
    if pending and pending['status']=='WAITING':raise Waiting(str(pending['error']))
    with records.locked(c['base'],'operation.lock'):pass
    operation=stage+'-'+uuid.uuid4().hex
    records.new(c['base'],'operations/'+operation+'.json',dict(schema=records.version(c['task'], records.STAGE),task_sha256=c['digest'],operation=operation,stage=stage))
    records.append(c['base'],'intent',dict(stage=stage,operation=operation,kind='mechanical'))
    _boundary('before_'+stage,c['base'])
    log=records.safe(c['base'],'operations/'+operation+'.log')
    with log.open('xb') as stream:
        child=subprocess.Popen([c['task']['tool']['python'],'-B','-m','scripts.dev_workflow','_worker',str(c['base']),operation],
            cwd=ROOT,stdin=subprocess.DEVNULL,stdout=stream,stderr=subprocess.STDOUT,start_new_session=True,close_fds=True)
    identity=r.identity(child.pid)
    records.new(c['base'],'operations/'+operation+'.launch.json',dict(identity=identity,utc=r.utc()))
    try:code=child.wait(timeout=c['task']['limits'][stage]+3)
    except subprocess.TimeoutExpired:
        # Only a just-created child/group, ownership revalidated by the existing A2 helper.
        if child.poll() is None:
            r.signal_group(identity,signal.SIGTERM)
            try:child.wait(timeout=2)
            except subprocess.TimeoutExpired:
                r.signal_group(identity,signal.SIGKILL);child.wait(timeout=2)
        raise Waiting('MECHANICAL_TIMEOUT: partial outputs retained; inspect before continue') from None
    records.new(c['base'],'operations/'+operation+'.exit.json',dict(exit_code=code,utc=r.utc()))
    _boundary('after_'+stage,c['base'])
    result=records.safe(c['base'],'operations/'+operation+'.result.json')
    if result.exists():
        value=records.read(result);records.validate_stage(value,c['digest'])
        r.require(value['operation']==operation and value['stage']==stage,'Worker result identity mismatch')
        save_outcome(c,value);return value
    return _pending(c,stage)


def complete(c):
    state=records.derive(c['base'],c['digest'],c['task']['workflow_id'])
    package_data=copy.deepcopy(latest(c,'build')['data']);verification=latest(c,'verify')['data']
    package_data['ready']=package_data['ready'] and verification['readiness']
    next_actions=[]
    if verification['cli_exit']!=0 or not verification['readiness']:next_actions.append('Review verification findings and target binding; not a fully verified package')
    if latest(c,'reporting')['status']=='ERROR':next_actions.append('Diagnostic package only; reporting requires owner review, no automatic partial recovery')
    payload=dict(schema=records.version(c['task'], records.COMPLETION),task_sha256=c['digest'],approval_sha256=a3.sha(a3.canonical(c['approval'])),
        stages=state['stages'],summary='NOT_IMPLEMENTED; A7.3',execution_snapshot=c['task']['plan']['snapshot'],
        package=package_data,verification=verification,next_actions=next_actions)
    if c['task']['schema'].endswith('/2'):
        summary = latest(c,'summary')
        payload['summary'] = summary['data'].get('reference') if summary else None
        payload['delivery'] = publish_delivery(c)
        if not summary or summary['status']!='DONE': payload['next_actions'].append('Summary unavailable; review preserved summary error')
    data=a3.canonical(payload);name='completions/'+a3.sha(data)+'.json'
    if not records.safe(c['base'],name).exists():records.new(c['base'],name,payload)
    _boundary('before_completion',c['base'])
    records.append(c['base'],'complete',dict(record=name,sha256=a3.sha(data)))
    records.publish(c['base'],records.derive(c['base'],c['digest'],c['task']['workflow_id']))


@contextmanager
def supervisor_deadline(seconds):
    previous_handler=signal.getsignal(signal.SIGALRM)
    previous_timer=signal.getitimer(signal.ITIMER_REAL);begun=time.monotonic()
    def expired(sig,frame):raise Deadline()
    signal.signal(signal.SIGALRM,expired)
    effective=min(seconds,previous_timer[0]) if previous_timer[0]>0 else seconds
    signal.setitimer(signal.ITIMER_REAL,effective)
    try:yield
    finally:
        signal.setitimer(signal.ITIMER_REAL,0);signal.signal(signal.SIGALRM,previous_handler)
        if previous_timer[0]>0:
            signal.setitimer(signal.ITIMER_REAL,max(.000001,previous_timer[0]-(time.monotonic()-begun)),previous_timer[1])


def refusal(base, exc):
    # Only a validated workflow directory, never an arbitrary CLI path.
    base,task,profile,digest=load(base)
    records.new(base,'refusals/'+uuid.uuid4().hex+'.json',dict(schema='anima.dev-workflow-refusal/1',task_sha256=digest,utc=r.utc(),type=type(exc).__name__,reason=str(exc)))


def guarded_context(base):
    base,task,profile,digest=load(base)
    try:
        with supervisor_deadline(task['limits']['validation']):return context(base)
    except Deadline:
        exc=ValueError('VALIDATION_TIMEOUT; no dispatch by this attempt; existing workload not cancelled')
        refusal(base,exc);raise exc from None
    except (ValueError,OSError,TypeError,KeyError,subprocess.SubprocessError) as exc:
        refusal(base,exc);raise


def run(base, continuing=False):
    base=Path(base).absolute()
    with records.locked(base):
        c=guarded_context(base)
        if not continuing:
            r.require(not records.safe(base,'dispatch.json').exists() and latest(c,'execution') is None, 'Start already consumed; use explicit continue')
        # A malformed ledger is never truncated/repaired. Only its derived index is replaceable.
        records.publish(base,records.derive(base,c['digest'],c['task']['workflow_id']))
        stage='execution'
        try:
            with supervisor_deadline(c['task']['limits']['validation']+c['task']['limits']['execution']+3):
                set_state(c,'RUNNING','execution')
                if c['task']['mode']=='execute-prepared':
                    if continuing:
                        if not records.safe(base,'dispatch.json').exists():raise Waiting('EXECUTION_NOT_DISPATCHED: continue never starts A2; explicit start required')
                        dispatched=records.read(records.safe(base,'dispatch.json'));a4.fields(dispatched,'task_sha256 plan_sha256 operation')
                        r.require(dispatched['task_sha256']==c['digest'] and dispatched['plan_sha256']==c['task']['inputs']['run']['plan_sha256'],'Dispatch binding mismatch')
                        r.identifier(dispatched['operation'])
                        observe_execution(c)
                    else:launch_execution(c)
                else:observe_execution(c)
            for stage in records.stages(c['task'])[1:]:
                # Worker wall deadline plus a fixed 3s supervisor startup/teardown allowance.
                with supervisor_deadline(c['task']['limits'][stage]+3):
                    c=guarded_context(base)
                    if stage=='resolver' and latest(c,'reporting')['status']=='ERROR':
                        r.require(c['task']['recovery']['diagnostic_packaging'] and c['task']['inputs']['report']['mode']=='current', 'Reporting failed; diagnostic packaging not approved')
                    set_state(c,'RUNNING',stage)
                    outcome=operation(c,stage,force=continuing and stage=='verify')
                    if outcome['status'] not in ('DONE','DIAGNOSTIC'):
                        if stage=='summary' and outcome['status']=='ERROR':continue
                        if stage=='reporting' and outcome['status']=='ERROR' and (c['task']['schema'].endswith('/2') or (c['task']['recovery']['diagnostic_packaging'] and c['task']['inputs']['report']['mode']=='current')):continue
                        if outcome['status']=='WAITING':raise Waiting(str(outcome['error']))
                        raise ValueError(str(outcome['error']))
            complete(c)
        except Deadline:set_state(c,'WAITING',stage,dict(code='COORDINATOR_STAGE_TIMEOUT',reason='Child completion unknown; A2 not cancelled',next_action='Inspect records; explicitly continue after owned work is finished'))
        except Waiting as exc:set_state(c,'WAITING',stage,dict(code='WAITING',reason=str(exc),next_action='Inspect records; explicit continue or A2 reconciliation by owner'))
        except (ValueError,OSError,KeyError,TypeError,subprocess.SubprocessError) as exc:set_state(c,'BLOCKED',stage,dict(code=type(exc).__name__,reason=str(exc),next_action='Inspect preserved evidence; no automatic retry or new package ID'))
        if c['task']['schema'].endswith('/2'):
            publish_delivery(c)
        return status(base)


def dispatch(base):
    base,task,profile,digest=load(base)
    gate_read,gate_write=os.pipe()
    try:
        with records.locked(base):
            guarded_context(base)
            r.require(not records.safe(base,'dispatch-launch.json').exists(),'Coordinator dispatch already attempted; inspect then explicit start/continue')
            records.new(base,'dispatch-launch.json',dict(task_sha256=digest,utc=r.utc(),mode='detached-coordinator'))
            log=records.safe(base,'coordinator.log')
            with log.open('xb') as stream:
                child=subprocess.Popen([task['tool']['python'],'-B','-m','scripts.dev_workflow','_coordinate',str(base),str(gate_read)],cwd=ROOT,
                    stdin=subprocess.DEVNULL,stdout=stream,stderr=subprocess.STDOUT,start_new_session=True,close_fds=True,pass_fds=(gate_read,))
            os.close(gate_read);gate_read=None
            records.new(base,'coordinator-launch.json',dict(identity=r.identity(child.pid),utc=r.utc(),log=str(log)))
        # Release the workflow lock before granting entry to the child. EOF fails closed.
        os.write(gate_write,b'G')
        return dict(submission='DISPATCHED_NOT_ACCEPTED',workflow=str(base),log=str(log))
    finally:
        if gate_read is not None:os.close(gate_read)
        os.close(gate_write)


def documentation_task(repo, candidate, workflow_id, workflow_root=None, packages_root=None):
    """Preparation convenience only. Explicit candidate; no approval or execution."""
    a4.git_sha(candidate);repo=a4.local(str(Path(repo).absolute()))
    r.identifier(workflow_id);r.identifier(workflow_id+'-package')
    run_id='wf-'+workflow_id;r.identifier(run_id)
    response=subprocess.run([sys.executable,'-B','-m','scripts.dev_runner','prepare','--documentation',str(repo),'--run-id',run_id],
        cwd=ROOT,capture_output=True,text=True,check=True,timeout=30)
    run=Path(response.stdout.strip());plan=r.load(run);profile=profiles.load_profile(profiles.TEMPLATE)
    reproduction=ROOT/'docs/TESTING/Documentation_Profile_Reproduction.md'
    inputs=dict(schema=profiles.TASK,package_id=workflow_id+'-package',purpose='Самостоятельная documentation regression',
        scope='One prepared documentation run, exact A3 primary manifest, reproduction original and technical package; no independent audit',
        snapshots=dict(candidate=dict(sha=candidate,basis='Explicit preparation argument'),implementation=[],preparation=[],historical=[]),
        run=dict(id='test',run_id=run_id,directory=str(run),plan_sha256=r.digest(run/'plan.json'),stage=plan['stage']),
        report=dict(mode='current',normalization='2'),inputs={'reproduction':dict(path=str(reproduction),bytes=reproduction.stat().st_size,
        sha256=r.digest(reproduction),snapshots=[])},inclusion={},fallback_files=['plan.json','state.json','terminal.json'])
    return make_task(workflow_id,'Documentation regression',inputs,plan,profile,workflow_root=workflow_root,packages_root=packages_root),profile


def main():
    parser=argparse.ArgumentParser(description=__doc__);sub=parser.add_subparsers(dest='operation',required=True)
    prep=sub.add_parser('prepare');group=prep.add_mutually_exclusive_group(required=True);group.add_argument('--task');group.add_argument('--documentation')
    prep.add_argument('--profile');prep.add_argument('--candidate');prep.add_argument('--workflow-id');prep.add_argument('--root');prep.add_argument('--packages-root')
    for name in ('inspect','status','continue','summary'):sub.add_parser(name).add_argument('directory')
    sub.choices['summary'].add_argument('--json', action='store_true')
    approve_parser=sub.add_parser('approve');approve_parser.add_argument('directory');approve_parser.add_argument('--task-sha256',required=True);approve_parser.add_argument('--grants');approve_parser.add_argument('--owner')
    start=sub.add_parser('start');start.add_argument('directory');start.add_argument('--approve');start.add_argument('--detach',action='store_true')
    coordinate=sub.add_parser('_coordinate');coordinate.add_argument('directory');coordinate.add_argument('gate',type=int)
    internal=sub.add_parser('_worker');internal.add_argument('directory');internal.add_argument('operation_id')
    args=parser.parse_args()
    try:
        if args.operation=='prepare':
            if args.documentation:
                r.require(args.candidate and args.workflow_id and args.profile is None,'Explicit --candidate/--workflow-id required; --profile is for --task only')
                task,profile=documentation_task(args.documentation,args.candidate,args.workflow_id,args.root,args.packages_root)
            else:
                r.require(args.profile and all(v is None for v in (args.candidate,args.workflow_id,args.root,args.packages_root)),'--task requires --profile and fixed roots/identity from task, no ignored overrides');task=records.read(Path(args.task));profile=profiles.load_profile(args.profile)
            value={'workflow':str(prepare(task,profile))}
        elif args.operation=='inspect':value=inspect(args.directory)
        elif args.operation=='approve':value=approve(args.directory,args.task_sha256,records.read(Path(args.grants)) if args.grants else None,args.owner)
        elif args.operation=='status':value=status(args.directory)
        elif args.operation=='summary':
            from scripts import dev_summary
            value=dev_summary.view(args.directory)
            print(a3.canonical(value).decode(),end='') if args.json else print(dev_summary.owner_text(value))
            return 0
        elif args.operation=='continue':value=run(args.directory,continuing=True)
        elif args.operation=='_worker':worker(args.directory,args.operation_id);return 0
        elif args.operation=='_coordinate':
            try:permit=os.read(args.gate,1)
            finally:os.close(args.gate)
            r.require(permit==b'G','Detached coordinator not permitted; no execution')
            value=run(args.directory)
        else:
            if args.approve:approve(args.directory,args.approve)
            value=dispatch(args.directory) if args.detach else run(args.directory)
        print(a3.canonical(value).decode(),end='')
        return 3 if value.get('status') in ('WAITING','BLOCKED') else 0
    except (ValueError,OSError,TypeError,KeyError,subprocess.SubprocessError) as exc:
        print(str(exc),file=sys.stderr);return 2


if __name__=='__main__':sys.exit(main())
