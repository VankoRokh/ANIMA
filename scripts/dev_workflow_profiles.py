"""A7.1: explicit, access-checked profile resolution into the existing A4 spec.

No execution, approval ledger, report generation or package build is performed here.
"""
import argparse
import copy
import json
from pathlib import Path, PurePosixPath
import re
import sys

from scripts import dev_package as package
from scripts import dev_report as report
from scripts import dev_runner as runner

SCHEMA = 'anima.audit-package-profile/1'
TASK = 'anima.package-profile-inputs/1'
BASE_ROLES = {'execution-plan', 'validation-receipt', 'technical-report', 'report-completion'}
MAX_SELECTORS = 512
TEMPLATE = Path(__file__).resolve().parents[1] / 'config/development/standard-regression-1.json'


class Blocked(ValueError):
    def __init__(self, code, detail):
        self.code = code
        self.detail = str(detail)
        super().__init__(code + ': ' + self.detail)


def need(value, message):
    runner.require(value, message)


def fields(obj, names):
    package.fields(obj, names)


def text(value):
    need(type(value) is str and bool(value.strip()), 'Expected nonempty text')


def array(value):
    need(type(value) is list and len(value) <= MAX_SELECTORS, 'Expected bounded array')


def unique(values):
    need(len(values) == len(set(values)), 'Duplicate IDs/values')


def checksum(value):
    need(type(value) is str and re.fullmatch('[0-9a-f]{64}', value), 'Invalid SHA-256')


def relative(value):
    package.relative(value)
    need(PurePosixPath(value).as_posix() == value, 'Noncanonical relative path')
    return value


def absolute(value):
    runner.absolute(value)
    need('\\' not in value and not value.startswith('//'), 'Unsafe absolute path')
    need(str(PurePosixPath(value)) == value and all(x not in ('.', '..') for x in value.split('/')[1:]),
         'Noncanonical absolute path')
    return value


def role(value):
    need(type(value) is str and re.fullmatch('[a-z][a-z0-9-]{0,79}', value), 'Invalid role')


def validate(profile):
    fields(profile, 'schema profile_id revision purpose scope candidate_binding run_rules report_rules required_roles additional_materials inclusion reproduction missing_policy access_requests')
    need(profile['schema'] == SCHEMA, 'Unsupported profile schema')
    runner.identifier(profile['profile_id'])
    need(type(profile['revision']) is int and profile['revision'] > 0, 'Invalid revision')
    need(profile['purpose'] == 'task.purpose' and profile['scope'] == 'task.scope' and
         profile['candidate_binding'] == 'task.candidate', 'Unsupported task binding rule')
    rules = profile['run_rules']; array(rules)
    need(len(rules) == 1, 'V1 supports exactly one logical run')
    fields(rules[0], 'id producers'); runner.identifier(rules[0]['id'])
    array(rules[0]['producers']); unique(rules[0]['producers'])
    need(bool(rules[0]['producers']) and set(rules[0]['producers']) <= {'generic', 'pytest-junit'}, 'Unsupported producer rule')
    fields(profile['report_rules'], 'selection normalizations')
    need(profile['report_rules']['selection'] == 'task.report', 'Ambiguous report selector')
    versions = profile['report_rules']['normalizations']; array(versions); unique(versions)
    need(bool(versions) and set(versions) <= {'1', '2'}, 'Unsupported normalization policy')
    array(profile['required_roles']); unique(profile['required_roles'])
    for value in profile['required_roles']: role(value)
    need(BASE_ROLES <= set(profile['required_roles']), 'Base required roles must be retained')
    need(profile['inclusion'] == {'default': 'EMBEDDED', 'overrides': 'task.inclusion'}, 'Unsupported inclusion policy')
    need(profile['missing_policy'] == 'record-and-continue-if-A4-valid', 'Unsupported missing policy')
    fields(profile['reproduction'], 'input substitutions')
    runner.identifier(profile['reproduction']['input'])
    need(profile['reproduction']['substitutions'] == 'known-run-refs/1', 'Unsupported substitutions')
    array(profile['additional_materials']); ids = []; requests = set(); primary = 0; reproduction = 0
    for item in profile['additional_materials']:
        fields(item, 'id selector role format format_version producer required dependencies')
        runner.identifier(item['id']); need(len(item['id']) <= 32, 'Material prefix too long'); ids.append(item['id'])
        role(item['role']); text(item['format']); text(item['producer'])
        need(item['format_version'] is None or type(item['format_version']) is str, 'Invalid format version')
        need(type(item['required']) is bool, 'Invalid required flag')
        array(item['dependencies']); unique(item['dependencies'])
        selector = item['selector']; need(type(selector) is dict, 'Invalid selector')
        if selector.get('kind') == 'a3-sources':
            fields(selector, 'kind run'); need(selector['run'] == rules[0]['id'], 'Undefined logical run')
            primary += 1; need(not item['dependencies'], 'Expanded selector dependencies unsupported')
            requests.add('run:' + selector['run'])
        elif selector.get('kind') == 'input':
            fields(selector, 'kind ref'); runner.identifier(selector['ref']); requests.add('input:' + selector['ref'])
            if selector['ref'] == profile['reproduction']['input']: reproduction += 1
        else:
            raise ValueError('Unsupported/ambiguous selector')
    unique(ids); need(primary == 1 and reproduction == 1, 'Exactly one primary and reproduction selector required')
    graph = {item['id']: item['dependencies'] for item in profile['additional_materials']}
    primary_ids = {m['id'] for m in profile['additional_materials'] if m['selector']['kind'] == 'a3-sources'}
    def visit(node, active):
        need(node in graph and node not in active, 'Undefined/cyclic material dependency')
        for dep in graph[node]:
            need(dep not in primary_ids, 'Dependency on expanded selector is ambiguous')
            visit(dep, active | {node})
    for node in graph: visit(node, set())
    array(profile['access_requests']); unique(profile['access_requests'])
    need(set(profile['access_requests']) == requests, 'Access requests must match declared selectors')
    report.canonical(profile)  # Reject nonfinite numbers; no expression evaluation.
    return profile


def canonical(profile):
    return report.canonical(validate(profile))


def binding(profile):
    data = canonical(profile)
    return {'profile_id': profile['profile_id'], 'revision': profile['revision'], 'sha256': report.sha(data)}


def check_binding(profile, expected):
    fields(expected, 'profile_id revision sha256'); checksum(expected['sha256'])
    runner.identifier(expected['profile_id'])
    need(type(expected['revision']) is int and expected['revision'] > 0, 'Invalid binding revision')
    need(binding(profile) == expected, 'Profile revision/hash binding mismatch')


def load_profile(path, expected=None):
    data = package.read_small(Path(path))
    need(len(data) <= 1024 * 1024, 'Profile exceeds 1 MiB')
    obj = validate(runner.parse_json(data))
    if expected is not None:
        check_binding(obj, expected)
        need(report.sha(data) == expected['sha256'], 'Registered profile bytes are not canonical/bound')
    return obj


def register_profile(profile, root):
    """Immutable revision registration. Equal bytes are idempotent; changes refuse."""
    data = canonical(profile)
    root = package.local(str(Path(root).expanduser().absolute()))
    need(not root.is_relative_to(Path.home() / 'ANIMA-Evidence'), 'Profile registry belongs outside Evidence')
    folder = root / profile['profile_id']; folder.mkdir(parents=True, exist_ok=True, mode=0o700)
    package.local(str(folder))
    destination = folder / (str(profile['revision']) + '.json')
    if destination.exists():
        need(not destination.is_symlink() and destination.read_bytes() == data, 'Immutable revision already registered with other bytes')
    else:
        runner.exclusive(destination, data)
    return destination, binding(profile)


def validate_task(profile, task):
    fields(task, 'schema package_id purpose scope snapshots run report inputs inclusion fallback_files')
    need(task['schema'] == TASK, 'Unsupported task inputs schema')
    runner.identifier(task['package_id']); text(task['purpose']); text(task['scope'])
    fields(task['snapshots'], 'candidate implementation preparation historical')
    for kind, values in task['snapshots'].items():
        if kind == 'candidate': values = [values]
        else: array(values)
        shas = []
        for value in values:
            fields(value, 'sha basis'); package.git_sha(value['sha']); text(value['basis']); shas.append(value['sha'])
        unique(shas)
    run = task['run']; fields(run, 'id run_id directory plan_sha256 stage')
    need(run['id'] == profile['run_rules'][0]['id'], 'Undefined logical run')
    runner.identifier(run['run_id']); absolute(run['directory']); checksum(run['plan_sha256']); text(run['stage'])
    need(Path(run['directory']).name == run['run_id'], 'Run directory/ID mismatch')
    chosen = task['report']; need(type(chosen) is dict, 'Invalid report rule')
    if chosen.get('mode') == 'current':
        fields(chosen, 'mode normalization')
    elif chosen.get('mode') == 'exact':
        fields(chosen, 'mode normalization directory source_sha256 receipt_sha256 complete_sha256')
        absolute(chosen['directory'])
        for key in ('source_sha256', 'receipt_sha256', 'complete_sha256'): checksum(chosen[key])
        expected = Path(run['directory']) / 'reports' / ('dev-validation-' + str(chosen['normalization'])) / chosen['source_sha256']
        need(str(expected) == chosen['directory'], 'Exact report directory/fingerprint mismatch; recovery destinations unsupported by A4')
    else: raise ValueError('Unsupported report selection mode')
    need(chosen['normalization'] in profile['report_rules']['normalizations'], 'Unsupported normalization selection')
    need(type(task['inputs']) is dict, 'Invalid input mapping')
    declared = {m['selector']['ref'] for m in profile['additional_materials'] if m['selector']['kind'] == 'input'}
    need(set(task['inputs']) == declared, 'Undefined/extra input refs')
    known = {v['sha'] for kind, value in task['snapshots'].items() for v in ([value] if kind == 'candidate' else value)}
    for ident, item in task['inputs'].items():
        runner.identifier(ident); fields(item, 'path bytes sha256 snapshots')
        if item['path'] is not None: absolute(item['path'])
        need(item['bytes'] is None or type(item['bytes']) is int and item['bytes'] >= 0, 'Invalid input bytes')
        if item['sha256'] is not None: checksum(item['sha256'])
        need((item['bytes'] is None) == (item['sha256'] is None), 'Incomplete input checksum binding')
        need(item['path'] is None or item['sha256'] is not None, 'Input requires approved expected bytes/hash')
        array(item['snapshots']); unique(item['snapshots'])
        need(set(item['snapshots']) <= known, 'Unconfirmed input snapshot binding')
    need(type(task['inclusion']) is dict, 'Invalid inclusion overrides')
    for ref, mode in task['inclusion'].items():
        text(ref); need(mode in ('EMBEDDED', 'EXTERNAL'), 'Unsupported inclusion mode')
        if ref.startswith('primary:'): relative(ref[len('primary:'):])
        else: need(ref.startswith('input:') and ref[6:] in declared, 'Unknown inclusion ref')
    array(task['fallback_files']); unique(task['fallback_files'])
    for value in task['fallback_files']: relative(value)
    need({'plan.json', 'state.json'} <= set(task['fallback_files']), 'Diagnostic fallback must declare plan/state')
    return task


def selectors(profile, task):
    """Pure declarations: does not stat, resolve symlinks, open or hash inputs."""
    validate(profile); validate_task(profile, task)
    files = {item['path'] for item in task['inputs'].values() if item['path'] is not None}
    files.update(str(PurePosixPath(task['run']['directory']) / ref[8:])
                 for ref, mode in task['inclusion'].items() if ref.startswith('primary:') and mode == 'EXTERNAL')
    return {'runs': [task['run']['directory']], 'files': sorted(files)}


def check_access(requested, grants):
    fields(grants, 'runs files')
    for kind in ('runs', 'files'):
        array(grants[kind]); unique(grants[kind])
        for value in grants[kind]:
            absolute(value)
            need(value not in ('/', str(Path.home()), str(Path.home() / 'ANIMA-Evidence'),
                               str(Path.home() / 'ANIMA-Evidence/runs')), 'Broad Evidence/root grant forbidden')
    missing = {k: sorted(set(requested[k]) - set(grants[k])) for k in ('runs', 'files')}
    if any(missing.values()): raise Blocked('ACCESS_REQUIRED', json.dumps(missing, sort_keys=True))
    return {k: sorted(set(grants[k]) - set(requested[k])) for k in ('runs', 'files')}


def _exact_report(base, selection):
    """A3 remains the validator; never generate or replace the selected report."""
    default = '2' if runner.safe(base, 'lifecycle.json').exists() else '1'
    if selection['normalization'] != default:
        raise Blocked('A4_NORMALIZATION_INCOMPATIBLE', 'A4 check_sources uses normalization ' + default)
    if selection['mode'] == 'exact':
        directory = package.local(selection['directory'])
        raw = [package.read_small(package.safe(directory, n)) for n in ('receipt.json', 'report.md', 'COMPLETE.json')]
        obj, done = package.report_bytes(*raw)
        if report.sha(raw[0]) != selection['receipt_sha256'] or report.sha(raw[2]) != selection['complete_sha256'] or done['source_sha256'] != selection['source_sha256']:
            raise Blocked('REPORT_BINDING_MISMATCH', 'Exact receipt/COMPLETE/source hash mismatch')
    else: directory = None
    actual, obj = report.generate(base, check=True, version=selection['normalization'])
    if directory is not None and actual != directory:
        raise Blocked('A4_SOURCE_INCOMPATIBLE', 'Selected fingerprint differs from current stable sources')
    directory = actual
    raw = [package.read_small(package.safe(directory, n)) for n in ('receipt.json', 'report.md', 'COMPLETE.json')]
    obj, done = package.report_bytes(*raw)
    need(obj['normalization_version'] == selection['normalization'], 'Normalization binding mismatch')
    return directory, obj, done, {'directory': str(directory), 'normalization': obj['normalization_version'],
        'source_sha256': done['source_sha256'], 'receipt_sha256': report.sha(raw[0]), 'complete_sha256': report.sha(raw[2])}



def bind_report(run_directory, directory, normalization, grants):
    """Bind a caller-selected report after exact run permission; never choose latest."""
    absolute(run_directory); absolute(directory)
    need(normalization in ('1', '2'), 'Unsupported normalization')
    check_access({'runs': [run_directory], 'files': []}, grants)
    base = package.local(run_directory)
    expected = base / 'reports' / ('dev-validation-' + normalization)
    need(Path(directory).parent == expected, 'Report outside exact permitted run/version')
    checksum(Path(directory).name)
    raw = [package.read_small(runner.safe(base, str((Path(directory) / n).relative_to(base))))
           for n in ('receipt.json', 'report.md', 'COMPLETE.json')]
    obj, done = package.report_bytes(*raw)
    selection = dict(mode='exact', directory=directory, normalization=normalization,
        source_sha256=done['source_sha256'], receipt_sha256=report.sha(raw[0]), complete_sha256=report.sha(raw[2]))
    _exact_report(base, selection)
    return selection


def check_spec_access(spec, scope):
    """Pure pre-A4 guard. scope is caller-approved exact access, not manifest grants."""
    check_access(scope, scope)
    runs = [PurePosixPath(p) for p in scope['runs']]
    def permitted(p):
        absolute(p)
        return p in scope['files'] or any(PurePosixPath(p).is_relative_to(base) for base in runs)
    for item in spec['materials']:
        if item['source'] is not None:
            need(permitted(item['source']), 'Material outside exact access scope')
            if item['mode'] == 'EXTERNAL':
                need(item['source'] in scope['files'], 'External source requires explicit exact file grant')
    for selected in spec['report_selections']:
        need(selected['run_directory'] in scope['runs'] and permitted(selected['directory']), 'Report outside exact access scope')
    return True


def diagnostic_spec(profile, task, grants, expected_profile):
    check_binding(profile, expected_profile)
    requested = selectors(profile, task)
    excess = check_access(requested, grants)  # Before any material filesystem access.
    base = package.local(task['run']['directory'])
    with report.locked(base):
        plan = runner.load(base); state = runner.read_state(base)
        need(plan['run_id'] == task['run']['run_id'] and plan['stage'] == task['run']['stage'], 'Run/stage binding mismatch')
        need(runner.digest(base / 'plan.json') == task['run']['plan_sha256'], 'Execution plan hash mismatch')
        need(state['status'] in runner.TERMINAL, 'Run not terminal; no stable final selection')
        allowed = profile['run_rules'][0]['producers']
        need(all(s['producer']['kind'] in allowed for s in plan['steps']), 'Producer outside profile rule')
        before = report.inventory(base)
    snapshot = plan['snapshot']['sha']; package.git_sha(snapshot)
    notes = []; chosen = None; obj = None; report_binding = None
    try:
        chosen, obj, done, report_binding = _exact_report(base, task['report'])
    except Blocked: raise
    except (ValueError, OSError, KeyError, TypeError) as exc:
        # An explicit attach cannot silently degrade into a different selection.
        if task['report']['mode'] == 'exact': raise Blocked('A4_SOURCE_INCOMPATIBLE', str(exc)) from exc
        notes.append({'code': 'REPORT_UNAVAILABLE', 'detail': str(exc)})
    if obj is not None:
        need(obj['run']['run_id'] == plan['run_id'] and obj['plan']['sha256'] == task['run']['plan_sha256'] and
             obj['execution_snapshot'] == plan['snapshot'], 'A2/A3 execution snapshot binding mismatch')
        manifest = obj['sources']
    else:
        manifest = [{'path': name} for name in sorted(task['fallback_files'])]
    snapshots = {'candidate': task['snapshots']['candidate']['sha'], 'execution': [snapshot]}
    snapshots.update({key: [v['sha'] for v in task['snapshots'][key]] for key in ('implementation', 'preparation', 'historical')})
    spec = dict(schema=package.PLAN, package_id=task['package_id'], purpose=task['purpose'], scope=task['scope'],
        snapshots=snapshots, required_roles=list(profile['required_roles']), materials=[], reports=[], report_selections=[],
        reproduction='', confidentiality='LOCAL_ONLY')
    primary_paths = sorted({m['path'] for m in manifest} | {a['path'] for s in plan['steps'] for a in s['expected_artifacts'] if a['required']})
    need(len(primary_paths) <= MAX_SELECTORS, 'Primary selector expansion limit exceeded')
    if chosen is not None:
        primary_paths = [n for n in primary_paths if n != 'plan.json']  # A4 add_report supplies it.
        spec['report_selections'] = [dict(id='test', directory=str(chosen), run_directory=str(base))]
    known_modes = {'primary:' + n for n in primary_paths} | {'input:' + n for n in task['inputs']}
    need(set(task['inclusion']) <= known_modes, 'Unused/unknown inclusion override')
    refs = []; reproduction = None
    for entry in profile['additional_materials']:
        selector = entry['selector']
        if selector['kind'] == 'a3-sources':
            sources = [('primary:' + n, runner.safe(base, relative(n)), [snapshot],
                        entry['id'] + '-' + report.sha(n.encode())[:24], []) for n in primary_paths]
        else:
            item = task['inputs'][selector['ref']]
            p = package.local(item['path']) if item['path'] else None
            sources = [('input:' + selector['ref'], p, item['snapshots'], entry['id'], entry['dependencies'])]
        for ref, source, bindings, ident, deps in sources:
            mode = task['inclusion'].get(ref, profile['inclusion']['default'])
            missing = source is None or not source.is_file()
            if not missing and source.stat().st_size > (package.MAX_FILE if mode == 'EMBEDDED' else 1024**3):
                missing = True; notes.append({'code': 'MATERIAL_TOO_LARGE', 'detail': ref + '; explicit EXTERNAL selection or missing material required'})
            item = package.material(ident, None if missing else source, entry['role'], mode,
                snapshots=bindings, required=entry['required'], format=entry['format'], format_version=entry['format_version'],
                producer=entry['producer'], stage=plan['stage'] if ref.startswith('primary:') else None,
                run_id=plan['run_id'] if ref.startswith('primary:') else None, dependencies=deps)
            if ref == 'primary:plan.json': item['role'] = 'execution-plan'
            if source is not None and missing: item.update(original_name=source.name, source=str(source))
            if ref.startswith('input:') and not missing:
                expected = task['inputs'][ref[6:]]
                need(item['bytes'] == expected['bytes'] and item['sha256'] == expected['sha256'], 'Input bytes/hash mismatch: ' + ref)
            if missing: notes.append({'code': 'MISSING_MATERIAL', 'detail': ref})
            spec['materials'].append(item); refs.append({'ref': ref, 'id': ident, 'mode': item['mode'], 'source': item['source']})
            if ref == 'input:' + profile['reproduction']['input'] and not missing:
                need(source.stat().st_size <= 1024 * 1024, 'Reproduction text limit 1 MiB')
                raw = package.read_small(source)
                need(report.sha(raw) == item['sha256'], 'Reproduction changed during read')
                reproduction = (raw.decode('utf-8'), item['sha256'])
    if chosen is None:
        # Retain all base roles and explicitly register their absence, not fake A3 files.
        for name in ('validation-receipt', 'technical-report', 'report-completion'):
            spec['materials'].append(package.material('missing-' + name, None, name))
    if reproduction:
        values = {'run_dir': str(base), 'run_id': plan['run_id'], 'repository': plan['snapshot']['repo'], 'candidate': snapshots['candidate'],
                  'execution_sha': snapshot, 'plan_sha256': task['run']['plan_sha256']}
        body, digest = reproduction
        tokens = re.findall(r'\{([^{}]*)\}', body)
        remaining = re.sub(r'\{[^{}]*\}', '', body)
        need(set(tokens) <= set(values) and '{' not in remaining and '}' not in remaining, 'Unsupported reproduction substitution')
        # Single replacement pass; substituted paths cannot introduce new expressions.
        body = re.sub(r'\{([^{}]*)\}', lambda m: values[m[1]], body)
        spec['reproduction'] = 'Source reproduction SHA-256: ' + digest + '\n\n' + body
    else:
        spec['reproduction'] = 'Reproduction instructions unavailable; see missing materials. No execution commands inferred.'
    # Validate the ordinary A4 plan shape and dependencies with A4 itself, without registering/building.
    preview = copy.deepcopy(spec); preview.pop('report_selections')
    check_spec_access(spec, requested)
    if chosen is not None:
        package.add_report(preview, 'test', chosen, base)
        need(preview['reports'][0]['source_check'] == 'MATCHED', 'A4 selected report source check mismatch')
        for name, key in (('receipt.json', 'receipt_sha256'), ('COMPLETE.json', 'complete_sha256')):
            need(runner.digest(chosen / name) == report_binding[key], 'Report changed during resolution')
    preview['tool'] = {'version': package.VERSION, 'source_sha256': runner.digest(Path(package.__file__)),
                       'python': 'validation-only', 'zip_profile': 'STORED-1980-0600-v1'}
    package.validate(preview)
    present = set(package.GENERATED_ROLES) | {m['role'] for m in preview['materials'] if m['mode'] != 'MISSING'}
    notes.extend({'code': 'MISSING_ROLE', 'detail': r} for r in sorted(set(spec['required_roles']) - present))
    for material in spec['materials']:
        if material['mode'] != 'MISSING':
            p = package.local(material['source'])
            need(p.stat().st_size == material['bytes'] and runner.digest(p) == material['sha256'], 'Resolved input changed')
    need(report.inventory(base) == before, 'Primary sources changed during profile resolution')
    # A4 will reread these sources; the coordinator must recheck this scope before each call.
    used = {m['source'] for m in preview['materials'] if m['source'] is not None}
    need(all(str(p).startswith(str(base) + '/') or str(p) in requested['files'] for p in used), 'Resolved input outside grants')
    status = 'DIAGNOSTIC' if notes or obj is not None and not obj['validation']['authoritative_final'] else 'READY'
    return {'status': status, 'spec': spec, 'spec_sha256': report.sha(report.canonical(spec)), 'diagnostics': notes,
        'profile': binding(profile), 'task_sha256': report.sha(report.canonical(task)),
        'report': report_binding, 'report_validation': copy.deepcopy(obj['validation']) if obj else None,
        'access': requested, 'excess_grants': excess,
        'a4_verify_requests': {'runs': [str(base)] if chosen else [],
            'files': sorted(m['source'] for m in spec['materials'] if m['mode'] == 'EXTERNAL')},
        'materials': refs, 'snapshot_bases': copy.deepcopy(task['snapshots']),
        'limitation': 'Local technical package only; EXTERNAL originals and primary run access remain separate; not an OS sandbox'}


def resolve(profile, task, grants, *, expected_profile):
    """Return READY/DIAGNOSTIC with a spec, or BLOCKED; never execute A2/A4."""
    try:
        return diagnostic_spec(profile, task, grants, expected_profile)
    except (ValueError, OSError, KeyError, TypeError, UnicodeError) as exc:
        return {'status': 'BLOCKED', 'spec': None, 'diagnostics': [
            {'code': getattr(exc, 'code', 'INVALID_OR_UNAVAILABLE_INPUT'), 'detail': str(exc)}]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='operation', required=True)
    sub.add_parser('template')
    reg = sub.add_parser('register'); reg.add_argument('--profile', required=True); reg.add_argument('--root', required=True)
    res = sub.add_parser('resolve'); res.add_argument('--profile', required=True); res.add_argument('--task', required=True)
    res.add_argument('--grants', required=True); res.add_argument('--profile-sha256', required=True)
    args = parser.parse_args()
    try:
        if args.operation == 'template': result = load_profile(TEMPLATE)
        else:
            profile = load_profile(args.profile)
            if args.operation == 'register':
                path, bound = register_profile(profile, args.root); result = dict(path=str(path), binding=bound)
            else:
                result = resolve(profile, runner.parse_json(package.read_small(Path(args.task))),
                    runner.parse_json(package.read_small(Path(args.grants))), expected_profile=dict(binding(profile), sha256=args.profile_sha256))
        print(report.canonical(result).decode(), end='')
        return 2 if result.get('status') == 'BLOCKED' else 0
    except (ValueError, OSError, TypeError, KeyError) as exc:
        print(str(exc), file=sys.stderr); return 2


if __name__ == '__main__':
    sys.exit(main())
