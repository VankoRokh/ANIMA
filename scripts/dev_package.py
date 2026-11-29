"""Local deterministic documentary packages. No publication or audit verdicts."""
import argparse
from contextlib import contextmanager
import copy
import fcntl
import hashlib
import io
import json
import os
from pathlib import Path
import re
import platform
import stat
import sys
import zipfile

from scripts import dev_report as reporting
from scripts import dev_runner as runner

PLAN = 'anima.dev-package-plan/1'
REGISTRY = 'anima.evidence-registry/1'
VERSION = 'anima.dev-package/1'
MAX_FILE = 32 * 1024 * 1024
MAX_TOTAL = 64 * 1024 * 1024
MAX_MEMBERS = 1000
GENERATED_ROLES = {'readme':'README.md', 'package-plan':'PACKAGE_PLAN.json',
    'snapshot-bindings':'SNAPSHOT_BINDINGS.json', 'evidence-manifest':'EVIDENCE_MANIFEST.json',
    'evidence-index':'EVIDENCE_INDEX.md', 'missing-materials':'MISSING_MATERIALS.md',
    'checksums':'SHA256SUMS', 'reproduction-instructions':'REPRODUCTION.md'}


def canonical(obj):
    return reporting.canonical(obj)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def relative(value):
    runner.require(type(value) is str and value and not value.startswith('/') and
                   '\\' not in value and '\0' not in value and
                   all(p not in ('', '.', '..') for p in value.split('/')), 'Unsafe package path')
    return value


def local(value):
    runner.absolute(value)
    p = Path(value)
    runner.require(p == p.resolve(), 'Symlink/noncanonical source')
    return p


def safe(base, name):
    relative(name)
    return runner.safe(base, name)


def fields(obj, names):
    runner.keys(obj, names)


def git_sha(value):
    runner.require(type(value) is str and re.fullmatch('[0-9a-f]{40}', value), 'Invalid snapshot SHA')


def validate(plan):
    fields(plan, 'schema package_id purpose scope snapshots required_roles materials reports reproduction confidentiality tool')
    runner.require(plan['schema'] == PLAN, 'Unsupported package plan')
    runner.identifier(plan['package_id'])
    for key in ('purpose', 'scope', 'reproduction'):
        runner.require(type(plan[key]) is str and plan[key], 'Explicit scope/instructions required')
    runner.require(plan['confidentiality'] == 'LOCAL_ONLY', 'Only local packages supported')
    fields(plan['snapshots'], 'candidate implementation execution historical preparation')
    git_sha(plan['snapshots']['candidate'])
    for key in ('implementation', 'execution', 'historical', 'preparation'):
        runner.require(type(plan['snapshots'][key]) is list, 'Invalid snapshot list')
        for value in plan['snapshots'][key]: git_sha(value)
    fields(plan['tool'], 'version source_sha256 python zip_profile')
    runner.require(plan['tool']['version'] == VERSION and re.fullmatch('[0-9a-f]{64}', plan['tool']['source_sha256']), 'Unsupported packaging tool')
    runner.require(type(plan['required_roles']) is list and bool(plan['required_roles']), 'Empty required roles')
    runner.require(all(type(x) is str and re.fullmatch('[a-z][a-z0-9-]{0,79}', x) for x in plan['required_roles'])
                   and len(set(plan['required_roles'])) == len(plan['required_roles']), 'Invalid/duplicate roles')
    runner.require(type(plan['materials']) is list and bool(plan['materials']), 'Empty material registry')
    seen = set()
    for item in plan['materials']:
        fields(item, 'id original_name role format format_version producer stage run_id snapshots bytes sha256 dependencies mode required source access confidentiality limitations observed')
        runner.identifier(item['id']); runner.require(item['id'] not in seen, 'Duplicate material ID'); seen.add(item['id'])
        runner.require(item['mode'] in ('EMBEDDED', 'EXTERNAL', 'MISSING') and type(item['required']) is bool, 'Invalid inclusion mode')
        runner.require(item['confidentiality'] == 'LOCAL_ONLY', 'Material publication not authorized')
        for key in ('original_name', 'role', 'format', 'producer', 'access'):
            runner.require(type(item[key]) is str and bool(item[key]), 'Invalid material metadata')
        for key in ('format_version', 'stage', 'run_id'):
            runner.require(item[key] is None or type(item[key]) is str, 'Invalid optional metadata')
        runner.require(type(item['snapshots']) is list and type(item['limitations']) is list and all(type(v) is str for v in item['limitations']), 'Invalid bindings/limitations')
        known_snapshots={plan['snapshots']['candidate']} | {v for k in ('implementation','execution','historical','preparation') for v in plan['snapshots'][k]}
        for binding in item['snapshots']:
            git_sha(binding); runner.require(binding in known_snapshots, 'Unregistered material snapshot')
        runner.require(type(item['dependencies']) is list and all(type(d) is str for d in item['dependencies']) and len(set(item['dependencies'])) == len(item['dependencies']), 'Invalid dependencies')
        if item['source'] is not None: runner.absolute(item['source'])
        runner.require(item['mode'] == 'MISSING' or item['source'] is not None, 'Missing source locator')
        runner.require(item['bytes'] is None or (type(item['bytes']) is int and item['bytes'] >= 0), 'Invalid bytes')
        runner.require(item['sha256'] is None or (type(item['sha256']) is str and re.fullmatch('[0-9a-f]{64}', item['sha256'])), 'Invalid hash')
        runner.require(item['mode'] == 'MISSING' or (item['bytes'] is not None and item['sha256'] is not None), 'Expected bytes/hash required')
        runner.require(item['observed'] in ('MATCHED', 'UNAVAILABLE', 'MISSING'), 'Invalid observation')
    graph = {m['id']: m['dependencies'] for m in plan['materials']}
    def visit(node, active, done):
        runner.require(node in graph and node not in active, 'Undefined/cyclic dependency')
        if node in done: return
        for dep in graph[node]: visit(dep, active | {node}, done)
        done.add(node)
    done = set()
    for node in graph: visit(node, set(), done)
    runner.require(type(plan['reports']) is list, 'Invalid report bindings')
    report_ids = set()
    for report in plan['reports']:
        fields(report, 'id run_id directory run_directory materials execution_snapshot source_manifest_sha256 source_check')
        runner.identifier(report['id']); runner.require(report['id'] not in report_ids, 'Duplicate report ID'); report_ids.add(report['id'])
        runner.absolute(report['directory'])
        if report['run_directory'] is not None: runner.absolute(report['run_directory'])
        fields(report['materials'], 'receipt markdown complete plan')
        runner.require(all(v in seen for v in report['materials'].values()), 'Undefined report material')
        runner.require(type(report['execution_snapshot']) is dict, 'Invalid report execution binding')
        git_sha(report['execution_snapshot']['sha'])
        runner.require(report['execution_snapshot']['sha'] in plan['snapshots']['execution'], 'Execution snapshot not registered')
        runner.require(report['source_check'] in ('MATCHED', 'UNAVAILABLE', 'MISMATCH'), 'Invalid source check')
    return plan


def material(ident, source, role, mode='EMBEDDED', *, snapshots=(), required=True, format='original', format_version=None, producer='owner-selected', stage=None, run_id=None, limitations=(), dependencies=()):
    p = local(str(source)) if source is not None else None
    exists = p is not None and p.is_file()
    return dict(id=ident, original_name=p.name if p else ident, role=role, format=format,
                format_version=format_version, producer=producer, stage=stage, run_id=run_id,
                snapshots=list(snapshots), bytes=p.stat().st_size if exists else None,
                sha256=runner.digest(p) if exists else None, dependencies=list(dependencies),
                mode=mode if exists else 'MISSING', required=required, source=str(p) if p else None,
                access='Owner-controlled local original; auditor access not established', confidentiality='LOCAL_ONLY',
                limitations=list(limitations) + ([] if snapshots else ['Snapshot binding UNKNOWN; applicability to candidate not established']), observed='MATCHED' if exists else 'MISSING')


def report_bytes(receipt, markdown, complete):
    obj = runner.parse_json(receipt); done = runner.parse_json(complete)
    runner.require(obj['schema'] == reporting.SCHEMA and done['schema'] == reporting.SCHEMA, 'Unsupported A3 schema')
    runner.require(set(done['files']) == {'receipt.json', 'report.md'}, 'Invalid A3 completion listing')
    for name, data in (('receipt.json', receipt), ('report.md', markdown)):
        runner.require(done['files'][name] == {'bytes': len(data), 'sha256': sha(data)}, 'A3 derived checksum mismatch')
    runner.require(done['normalization_version'] == obj['normalization_version'], 'A3 normalization mismatch')
    runner.require(sha(canonical(obj['sources'])) == done['source_sha256'], 'A3 source manifest binding mismatch')
    return obj, done


def read_small(p):
    runner.require(p.is_file() and p.stat().st_size <= MAX_FILE, 'Missing/oversized documentary source')
    return p.read_bytes()


def check_sources(report):
    run = report['run_directory']
    if run is None or not Path(run).is_dir(): return 'UNAVAILABLE'
    try:
        dest, obj = reporting.generate(run, check=True)
        # A selected older report must not silently be rebound to current records.
        return 'MATCHED' if dest == Path(report['directory']) and obj['run']['run_id'] == report['run_id'] else 'MISMATCH'
    except (ValueError, OSError, KeyError, TypeError):
        return 'MISMATCH'


def add_report(plan, ident, directory, run_directory):
    directory = local(str(directory))
    obj, done = report_bytes(*(read_small(safe(directory, name)) for name in ('receipt.json', 'report.md', 'COMPLETE.json')))
    ids = {}
    for label, filename, role in (('receipt', 'receipt.json', 'validation-receipt'), ('markdown', 'report.md', 'technical-report'), ('complete', 'COMPLETE.json', 'report-completion')):
        mid = ident + '-' + label; ids[label] = mid
        plan['materials'].append(material(mid, directory / filename, role,
            snapshots=[obj['execution_snapshot']['sha']], format='A3', format_version=obj['schema'],
            producer='dev_report/' + obj['normalization_version'], stage=obj['stage'], run_id=obj['run']['run_id'],
            limitations=['Original execution/criterion/decision statuses preserved; diagnostic reports remain diagnostic']))
    ids['plan'] = ident + '-plan'
    p = Path(run_directory) / 'plan.json' if run_directory else None
    item = material(ids['plan'], p, 'execution-plan', snapshots=[obj['execution_snapshot']['sha']], format=runner.VERSION, run_id=obj['run']['run_id'])
    if item['mode'] != 'MISSING': runner.require(item['sha256'] == obj['plan']['sha256'], 'Selected report/run plan mismatch')
    plan['materials'].append(item)
    descriptor = dict(id=ident, run_id=obj['run']['run_id'], directory=str(directory),
        run_directory=str(local(str(run_directory))) if run_directory else None, materials=ids,
        execution_snapshot=obj['execution_snapshot'], source_manifest_sha256=done['source_sha256'], source_check='UNAVAILABLE')
    descriptor['source_check'] = check_sources(descriptor)
    dependencies={ids['receipt']:[ids['plan']], ids['markdown']:[ids['receipt']], ids['complete']:[ids['receipt'],ids['markdown']]}
    for item in plan['materials']:
        if item['id'] in dependencies:item['dependencies']=dependencies[item['id']]
    plan['reports'].append(descriptor)


def package_root(root, plan):
    p = local(str(Path(root).expanduser().absolute()))
    for repo in [Path(__file__).resolve().parents[1]]:
        runner.require(not p.is_relative_to(repo), 'Package output inside checkout')
    historical = Path.home() / 'ANIMA-Evidence'
    if p.is_relative_to(historical): runner.require(p.is_relative_to(historical / 'packages'), 'Output inside historical Evidence')
    ancestor = p
    while not ancestor.exists(): ancestor = ancestor.parent
    try: runner.git(ancestor, 'rev-parse', '--show-toplevel')
    except (OSError, runner.subprocess.SubprocessError): pass
    else: raise ValueError('Package root inside Git checkout')
    return p


def prepare(spec, root):
    plan = copy.deepcopy(spec)
    selections = plan.pop('report_selections', [])
    plan['schema'] = PLAN
    plan['tool'] = {'version': VERSION, 'source_sha256': runner.digest(Path(__file__).resolve()), 'python': platform.python_version(), 'zip_profile': 'STORED-1980-0600-v1'}
    runner.require(plan.get('reports') == [], 'Report descriptors must be prepared from explicit selections')
    for selection in selections:
        fields(selection, 'id directory run_directory')
        add_report(plan, selection['id'], selection['directory'], selection['run_directory'])
    validate(plan)
    for item in plan['materials']:
        if item['mode'] == 'MISSING': continue
        p = local(item['source'])
        if not p.is_file() or p.stat().st_size > 1024*1024*1024:
            runner.require(item['mode'] != 'EMBEDDED', 'Embedded source unavailable')
            item['observed'] = 'UNAVAILABLE'
        else:
            runner.require(p.stat().st_size == item['bytes'] and runner.digest(p) == item['sha256'], 'Material bytes/hash mismatch at prepare')
            item['observed'] = 'MATCHED'
    root = package_root(root, plan); root.mkdir(parents=True, exist_ok=True)
    marker = root / '.anima-package-root'
    if not marker.exists():
        runner.require(not any(root.iterdir()), 'Nonempty unregistered package root')
        runner.exclusive(marker, (VERSION + '\n').encode())
    runner.require(not marker.is_symlink() and marker.read_text() == VERSION + '\n', 'Invalid package root marker')
    base = root / plan['package_id']; base.mkdir(mode=0o700)
    data = canonical(plan)
    runner.exclusive(base / 'plan.json', data)
    runner.exclusive(base / 'plan.sha256', (sha(data) + '\n').encode())
    return base


@contextmanager
def locked(base):
    fd = os.open(safe(base, 'build.lock'), os.O_RDWR | os.O_CREAT | os.O_NOFOLLOW, 0o600)
    try:
        try: fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError: raise ValueError('Package build locked') from None
        yield
    finally: os.close(fd)


def payload(plan, plan_data):
    rows, content = [], {}
    for item in plan['materials']:
        row = copy.deepcopy(item); row['destination'] = None
        if item['mode'] == 'EMBEDDED':
            p = local(item['source']); data = read_small(p)
            runner.require(len(data) == item['bytes'] and sha(data) == item['sha256'], 'Source changed since plan')
            row['destination'] = 'materials/' + item['id']
            content[row['destination']] = data
        rows.append(row)
    manifest = {'schema': REGISTRY, 'package_id': plan['package_id'], 'materials': rows, 'reports': plan['reports']}
    roles = {m['role'] for m in rows if m['mode'] != 'MISSING'} | set(GENERATED_ROLES)
    missing_roles = sorted(set(plan['required_roles']) - roles)
    limitations = ['Historical applicability to candidate is not established unless explicitly supported; no automatic SHA transfer.',
                   'External references are local locators; auditor availability/authenticity not established.']
    bindings = {'snapshots': plan['snapshots'], 'reports': [{k: r[k] for k in ('id', 'execution_snapshot', 'source_check')} for r in plan['reports']], 'tool': plan['tool'], 'limitations': limitations}
    counts = {mode: sum(m['mode'] == mode for m in rows) for mode in ('EMBEDDED','EXTERNAL','MISSING')}
    projection = {'schema': 'anima.package-public-metadata/1', 'package_plan_sha256': sha(plan_data),
                  'material_counts': counts, 'publication_authorized': False, 'contextual_privacy_review': 'NOT_PERFORMED'}
    content.update({'PACKAGE_PLAN.json': plan_data, 'SNAPSHOT_BINDINGS.json': canonical(bindings),
        'EVIDENCE_MANIFEST.json': canonical(manifest), 'PUBLIC_METADATA.json': canonical(projection),
        'README.md': ('# Локальный documentary package\n\n' + plan['purpose'] + '\n\nScope: ' + plan['scope'] +
                      '\n\nНе является независимым аудитом или полным пакетом ANIMA. Передача и публикация требуют отдельного решения владельца.\n').encode(),
        'REPRODUCTION.md': ('# Существующие инструкции и ограничения\n\n' + plan['reproduction'] + '\n').encode(),
        'MISSING_MATERIALS.md': ('# Отсутствующие материалы\n\n' + '\n'.join(['Отсутствующие обязательные роли: '+(', '.join(missing_roles) or 'нет')] +
            [m['id']+': MISSING; '+m['access'] for m in rows if m['mode']=='MISSING'])+'\n').encode(),
        'EVIDENCE_INDEX.md': ('# Evidence index\n\n| ID | Role | Mode | Original |\n| --- | --- | --- | --- |\n' + '\n'.join('| '+' | '.join(str(m[k]).replace('|','\\|').replace('\n',' ') for k in ('id','role','mode','original_name'))+' |' for m in rows)+'\n').encode()})
    content['PACKAGE_LISTING.json'] = canonical({name: {'bytes': len(data), 'sha256': sha(data)} for name,data in sorted(content.items())})
    content['SHA256SUMS'] = ''.join(sha(data)+'  '+name+'\n' for name,data in sorted(content.items())).encode()
    content['COMPLETE.json'] = canonical({'schema': VERSION, 'plan_sha256': sha(plan_data),
        'files': {name: {'bytes': len(data), 'sha256': sha(data)} for name,data in sorted(content.items())}})
    runner.require(len(content) <= MAX_MEMBERS and all(len(b)<=MAX_FILE for b in content.values()) and sum(map(len,content.values()))<=MAX_TOTAL, 'Compact package limit exceeded')
    return content


def zip_bytes(content):
    stream = io.BytesIO()
    with zipfile.ZipFile(stream, 'w', compression=zipfile.ZIP_STORED, allowZip64=False) as archive:
        for name,data in sorted(content.items()):
            info=zipfile.ZipInfo(name,date_time=(1980,1,1,0,0,0)); info.create_system=3
            info.external_attr=(stat.S_IFREG | 0o600)<<16; info.compress_type=zipfile.ZIP_STORED
            archive.writestr(info,data)
    return stream.getvalue()


def build(directory):
    base=local(str(Path(directory).expanduser().absolute()))
    with locked(base):
        data=read_small(safe(base,'plan.json'))
        runner.require(sha(data)==safe(base,'plan.sha256').read_text().strip(), 'Changed package plan')
        plan=validate(runner.parse_json(data))
        runner.require(base.name==plan['package_id'], 'Package ID mismatch')
        package_root(base.parent,plan)
        runner.require(plan['tool']['python']==platform.python_version() and plan['tool']['zip_profile']=='STORED-1980-0600-v1', 'Packaging runtime/profile changed')
        runner.require(plan['tool']['source_sha256']==runner.digest(Path(__file__).resolve()), 'Packaging tool version/bytes changed; prepare a new plan')
        for report in plan['reports']:
            obj,_=report_bytes(*(read_small(local(report['directory'])/n) for n in ('receipt.json','report.md','COMPLETE.json')))
            runner.require(obj['execution_snapshot']==report['execution_snapshot'], 'Changed A3 binding')
            runner.require(check_sources(report)==report['source_check'], 'A3 primary source relationship changed since prepare')
        content=payload(plan,data); archive=zip_bytes(content)
        completion=canonical({'schema':VERSION,'plan_sha256':sha(data),'zip_sha256':sha(archive),'zip_bytes':len(archive)})
        if safe(base,'BUILD_COMPLETE.json').exists():
            runner.require(safe(base,'BUILD_COMPLETE.json').read_bytes()==completion, 'Refuse overwrite of different package')
            runner.require(read_payload(safe(base,'documentary'))==content and read_small_zip(safe(base,'package.zip'))==archive, 'Existing package bytes changed')
        else:
            runner.require(not safe(base,'documentary').exists() and not safe(base,'package.zip').exists(), 'Partial package preserved; use new package identity')
            target=safe(base,'documentary'); target.mkdir()
            try:
                ordered=sorted(n for n in content if n!='COMPLETE.json')+['COMPLETE.json']
                for name in ordered:
                    value=content[name]
                    p=safe(target,name);p.parent.mkdir(parents=True,exist_ok=True);runner.exclusive(p,value)
                runner.exclusive(safe(base,'package.zip'),archive)
                runner.exclusive(safe(base,'BUILD_COMPLETE.json'),completion)
            except Exception as exc:
                error=safe(base,'BUILD_ERROR.json')
                if not error.exists(): runner.exclusive(error,canonical({'error_type':type(exc).__name__,'reason':str(exc)}))
                raise
    return base/'package.zip'


def read_small_zip(p):
    runner.require(p.stat().st_size<=MAX_TOTAL+1024*1024,'Oversized ZIP')
    return p.read_bytes()


def read_payload(p):
    content={};total=0
    if p.is_dir():
        runner.require(p==p.resolve(),'Symlink package directory')
        for parent,dirs,files in os.walk(p,followlinks=False):
            for name in dirs+files:
                q=Path(parent)/name; rel=q.relative_to(p).as_posix();safe(p,rel)
                if q.is_file():
                    runner.require(q.stat().st_size<=MAX_FILE,'Oversized package file')
                    total+=q.stat().st_size;runner.require(total<=MAX_TOTAL and len(content)<MAX_MEMBERS,'Package limits exceeded')
                    content[rel]=q.read_bytes()
                else: runner.require(q.is_dir(),'Nonregular package member')
    else:
        runner.require(not p.is_symlink(),'Symlink ZIP')
        runner.require(p.stat().st_size <= MAX_TOTAL + 1024*1024, 'Oversized ZIP container')
        with zipfile.ZipFile(p) as archive:
            entries=archive.infolist();runner.require(len(entries)<=MAX_MEMBERS,'Too many ZIP members')
            for info in entries:
                relative(info.filename)
                runner.require(info.filename not in content,'Duplicate ZIP member')
                runner.require(stat.S_IFMT(info.external_attr>>16) in (0,stat.S_IFREG) and not info.is_dir(),'Symlink/nonregular ZIP member')
                runner.require(info.file_size<=MAX_FILE,'Oversized ZIP member')
                total+=info.file_size;runner.require(total<=MAX_TOTAL,'ZIP expansion limit exceeded')
                with archive.open(info) as stream:
                    data=stream.read(MAX_FILE+1)
                runner.require(len(data)==info.file_size and len(data)<=MAX_FILE,'ZIP size mismatch')
                content[info.filename]=data
    return content


def verify(target, allowed_sources=(), allowed_runs=()):
    """Verify package-contained data only unless exact local sources are authorized."""
    findings={'Integrity':[], 'Completeness':[], 'Provenance':[]}
    external=[];source_checks=[]
    def fail(category,code): findings[category].append(code)
    try:
        p=local(str(Path(target).expanduser().absolute()))
        content=read_payload(p)
        def obj(name):
            runner.require(name in content,'Missing '+name)
            value=runner.parse_json(content[name]);runner.require(type(value)is dict,'Invalid '+name);return value
        completion=obj('COMPLETE.json');manifest=obj('EVIDENCE_MANIFEST.json');plan=validate(obj('PACKAGE_PLAN.json'))
        runner.require(completion['schema']==VERSION and manifest['schema']==REGISTRY,'Unsupported package schema')
        if completion.get('plan_sha256')!=sha(content['PACKAGE_PLAN.json']): fail('Provenance','PLAN_CHECKSUM_MISMATCH')
        listing=completion['files'];runner.require(type(listing)is dict and bool(listing),'Empty completion listing')
        if set(listing)|{'COMPLETE.json'}!=set(content):fail('Completeness','MISSING_OR_UNDECLARED_FILE')
        for name,info in listing.items():
            relative(name)
            if name not in content: fail('Completeness','MISSING_FILE:'+name);continue
            if info!={'bytes':len(content[name]),'sha256':sha(content[name])}:fail('Integrity','BYTES_OR_HASH_MISMATCH:'+name)
        checks=content.get('SHA256SUMS',b'').decode().splitlines();runner.require(bool(checks),'Empty checksum listing')
        checks_seen=set()
        for line in checks:
            expected,name=line.split('  ',1);relative(name)
            runner.require(re.fullmatch('[0-9a-f]{64}',expected) and name not in checks_seen,'Invalid/duplicate checksum entry');checks_seen.add(name)
            if name not in content:fail('Completeness','CHECKSUM_FILE_MISSING:'+name)
            elif sha(content[name])!=expected:fail('Integrity','CHECKSUM_MISMATCH:'+name)
        if checks_seen!=set(content)-{'SHA256SUMS','COMPLETE.json'}:fail('Completeness','CHECKSUM_LISTING_SCOPE_MISMATCH')
        file_listing=obj('PACKAGE_LISTING.json')
        expected_listing={name:{'bytes':len(data),'sha256':sha(data)} for name,data in content.items() if name not in ('PACKAGE_LISTING.json','SHA256SUMS','COMPLETE.json')}
        if file_listing!=expected_listing:fail('Integrity','PACKAGE_LISTING_MISMATCH')
        if manifest.get('package_id')!=plan['package_id']:fail('Provenance','PACKAGE_ID_MISMATCH')
        rows=manifest['materials'];runner.require(type(rows)is list,'Invalid registry')
        ids=[m['id'] for m in rows];runner.require(len(ids)==len(set(ids)),'Duplicate registry ID')
        expected=copy.deepcopy(plan['materials'])
        for item in expected:item['destination']='materials/'+item['id'] if item['mode']=='EMBEDDED' else None
        if rows!=expected or manifest.get('reports')!=plan['reports']:fail('Provenance','REGISTRY_PLAN_MISMATCH')
        bindings=obj('SNAPSHOT_BINDINGS.json')
        if bindings.get('tool')!=plan['tool'] or bindings.get('reports')!=[{k:r[k] for k in ('id','execution_snapshot','source_check')} for r in plan['reports']]:fail('Provenance','TOOL_OR_REPORT_BINDINGS_MISMATCH')
        if bindings['snapshots']!=plan['snapshots']:fail('Provenance','SNAPSHOT_BINDINGS_MISMATCH')
        declared_files={'README.md','PACKAGE_PLAN.json','SNAPSHOT_BINDINGS.json','EVIDENCE_MANIFEST.json','EVIDENCE_INDEX.md','PUBLIC_METADATA.json','REPRODUCTION.md','MISSING_MATERIALS.md','PACKAGE_LISTING.json','SHA256SUMS','COMPLETE.json'} | {m['destination'] for m in rows if m['mode']=='EMBEDDED'}
        if set(content)!=declared_files:fail('Completeness','UNDECLARED_OR_MISSING_DOCUMENTARY_MEMBER')
        roles={m['role'] for m in rows if m['mode']!='MISSING'} | {role for role,name in GENERATED_ROLES.items() if name in content}
        for role in set(plan['required_roles'])-roles:fail('Completeness','MISSING_ROLE:'+role)
        authorized={str(local(str(Path(s).expanduser().absolute()))) for s in allowed_sources}
        for item in rows:
            if item['mode']=='EMBEDDED':
                dest=relative(item['destination'])
                if dest not in content:fail('Completeness','EMBEDDED_MISSING:'+item['id'])
                elif len(content[dest])!=item['bytes'] or sha(content[dest])!=item['sha256']:fail('Integrity','MATERIAL_MISMATCH:'+item['id'])
            elif item['mode']=='MISSING':
                if item['required']:fail('Completeness','MISSING_MATERIAL:'+item['id'])
            else:
                status='UNVERIFIED'
                if item['source'] in authorized:
                    try:
                        src=local(item['source'])
                        if not src.is_file():status='UNAVAILABLE'
                        elif src.stat().st_size>1024*1024*1024:status='UNSUPPORTED_SIZE'
                        else:status='MATCHED' if src.stat().st_size==item['bytes'] and runner.digest(src)==item['sha256'] else 'MISMATCH'
                    except OSError:status='UNAVAILABLE'
                external.append({'id':item['id'],'status':status,'auditor_access':'NOT_ESTABLISHED'})
                if item['required'] and status!='MATCHED':fail('Completeness','REQUIRED_EXTERNAL_UNVERIFIED:'+item['id'])
                if status=='MISMATCH':fail('Integrity','EXTERNAL_MISMATCH:'+item['id'])
        by_id={m['id']:m for m in rows}
        authorized_runs={str(local(str(Path(s).expanduser().absolute()))) for s in allowed_runs}
        for descriptor in plan['reports']:
            try:
                mids=descriptor['materials']
                doc={k:content[by_id[mid]['destination']] for k,mid in mids.items() if by_id[mid]['destination'] in content}
                receipt,done=report_bytes(doc['receipt'],doc['markdown'],doc['complete'])
                if receipt['run']['run_id']!=descriptor['run_id'] or receipt['execution_snapshot']!=descriptor['execution_snapshot'] or done['source_sha256']!=descriptor['source_manifest_sha256']:fail('Provenance','A3_BINDING_MISMATCH')
                if 'plan' not in doc:fail('Provenance','A3_EXECUTION_PLAN_UNAVAILABLE')
                elif sha(doc['plan'])!=receipt['plan']['sha256']:fail('Provenance','A3_EXECUTION_PLAN_MISMATCH')
                relationship='UNVERIFIED'
                if descriptor['run_directory'] in authorized_runs:relationship=check_sources(descriptor)
                source_checks.append({'id':descriptor['id'],'derived_files':'MATCHED','primary_sources':relationship,'recorded_at_prepare':descriptor['source_check']})
                if relationship=='MISMATCH':fail('Provenance','A3_PRIMARY_SOURCE_MISMATCH')
            except (KeyError,ValueError,TypeError):fail('Provenance','A3_INCOMPLETE_OR_CORRUPT_REPORT')
        projection=obj('PUBLIC_METADATA.json')
        expected_projection={'schema':'anima.package-public-metadata/1','package_plan_sha256':sha(content['PACKAGE_PLAN.json']),
            'material_counts':{mode:sum(m['mode']==mode for m in rows) for mode in ('EMBEDDED','EXTERNAL','MISSING')},
            'publication_authorized':False,'contextual_privacy_review':'NOT_PERFORMED'}
        if projection!=expected_projection:fail('Completeness','PUBLIC_PROJECTION_NOT_ALLOWLISTED')
    except (ValueError,OSError,KeyError,TypeError,UnicodeError,zipfile.BadZipFile,RuntimeError) as exc:
        fail('Integrity','INVALID_OR_PARTIAL_PACKAGE:'+str(exc));fail('Completeness','NOT_ESTABLISHED');fail('Provenance','NOT_ESTABLISHED')
    statuses={k:('FAILED' if v else 'MATCHED' if k=='Integrity' else 'COMPLETE' if k=='Completeness' else 'CONSISTENT') for k,v in findings.items()}
    if not findings['Provenance'] and any(r['primary_sources']!='MATCHED' for r in source_checks):statuses['Provenance']='PARTIAL'
    return {'schema':'anima.package-verification/1','checks':{k:{'status':statuses[k],'findings':sorted(set(v))} for k,v in findings.items()},
            'Authenticity':{'status':'UNVERIFIED','reason':'Hashes do not authenticate origin; no independent verdict computed'},
            'internal_integrity':{'status':'FAILED' if any(not f.startswith('EXTERNAL_MISMATCH:') for f in findings['Integrity']) else 'MATCHED'},
            'external':external,'report_source_checks':source_checks,
            'overall':'TECHNICAL_CHECKS_ONLY' if all(not v for v in findings.values()) and statuses['Provenance']=='CONSISTENT' else 'INCOMPLETE_OR_INCONSISTENT',
            'publication_authorized':False}


def main():
    parser=argparse.ArgumentParser(description=__doc__);sub=parser.add_subparsers(dest='op',required=True)
    prep=sub.add_parser('prepare');prep.add_argument('--spec',required=True);prep.add_argument('--root',default='~/ANIMA-Evidence/packages')
    sub.add_parser('build').add_argument('directory')
    check=sub.add_parser('verify');check.add_argument('target');check.add_argument('--allow-source',action='append',default=[]);check.add_argument('--allow-run',action='append',default=[])
    args=parser.parse_args()
    try:
        if args.op=='prepare':print(prepare(runner.parse_json(Path(args.spec).read_bytes()),args.root))
        elif args.op=='build':print(build(args.directory))
        else:
            result=verify(args.target,args.allow_source,args.allow_run);print(canonical(result).decode(),end='')
            return 0 if result['overall']=='TECHNICAL_CHECKS_ONLY' else 3
    except (ValueError,OSError,KeyError,TypeError,zipfile.BadZipFile) as exc:
        print(str(exc),file=sys.stderr);return 2
    return 0


if __name__=='__main__':sys.exit(main())
