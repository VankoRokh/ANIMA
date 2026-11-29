"""Ограниченный A4 adapter. Registry/verification принадлежат dev_package."""
from dataclasses import dataclass
from pathlib import Path
import copy
import json
import os
import uuid
from scripts import dev_package as backend
from . import execution


def read(path):
    path=backend.local(str(Path(path).absolute()))
    with path.open('rb') as stream:data=stream.read(1048577)
    if len(data)>1048576:raise ValueError('GUI JSON limit 1 MiB; используйте CLI')
    return backend.runner.parse_json(data)


def draft(candidate='',purpose='',scope='',roles=(),reproduction=''):
    return dict(schema=backend.PLAN,package_id='',purpose=purpose,scope=scope,
        snapshots=dict(candidate=candidate,implementation=[],execution=[],historical=[],preparation=[]),
        required_roles=list(roles),materials=[],reports=[],report_selections=[],reproduction=reproduction,confidentiality='LOCAL_ONLY')


def add_report(spec,ident,directory,run_directory):
    result=copy.deepcopy(spec)
    report=backend.local(str(directory));base=backend.local(str(run_directory))
    obj,_=backend.report_bytes(*(backend.read_small(backend.safe(report,name)) for name in ('receipt.json','report.md','COMPLETE.json')))
    result['report_selections'].append(dict(id=ident,directory=str(report),run_directory=str(base)))
    sha=obj['execution_snapshot']['sha']
    if sha not in result['snapshots']['execution']:result['snapshots']['execution'].append(sha)
    return result


def tools(settings):
    execution.tools(settings)
    source=Path(backend.__file__)
    if (Path(settings.repository_path)/'scripts/dev_package.py').read_bytes()!=source.read_bytes():raise ValueError('A4 checkout/tool mismatch')


def open_plan(settings,directory):
    base=backend.local(str(Path(directory).absolute()))
    if base.parent!=Path(settings.packages_root).resolve():raise ValueError('Выберите соответствующий packages root в Настройках')
    path=backend.safe(base,'plan.json');plan=backend.validate(read(path))
    checksum=backend.sha(backend.read_small(path))
    if checksum!=backend.safe(base,'plan.sha256').read_text().strip() or plan['package_id']!=base.name:raise ValueError('Package plan identity/checksum mismatch')
    state='PREPARED'
    if backend.safe(base,'BUILD_COMPLETE.json').exists():state='COMPLETE_RECORDED_UNVERIFIED'
    elif backend.safe(base,'documentary').exists() or backend.safe(base,'package.zip').exists():state='PARTIAL'
    zip_path=backend.safe(base,'package.zip')
    try:previous=last_verification(str(zip_path)) if zip_path.is_file() else None
    except (ValueError,OSError,KeyError,TypeError):previous={'utc':None,'result':{'overall':'CORRUPT_LOCAL_OBSERVATION; package not classified from this record'}}
    return dict(last_verification={'utc':previous.get('utc'),'overall':previous.get('result',{}).get('overall')} if previous else None, zip_sha256=backend.runner.digest(zip_path) if zip_path.is_file() and zip_path.stat().st_size<=backend.MAX_TOTAL+1048576 else None, directory=str(base),plan=plan,checksum=checksum,state=state,zip=str(zip_path) if zip_path.is_file() else None,
                bytes=zip_path.stat().st_size if zip_path.is_file() else None,
                counts={mode:sum(m['mode']==mode for m in plan['materials']) for mode in ('EMBEDDED','EXTERNAL','MISSING')},
                verification='NOT_CHECKED; recorded completion/ZIP presence is not integrity')


def index(settings,offset=0):
    root=Path(settings.packages_root);rows=[];more=False
    if not root.exists():return rows,more
    with os.scandir(root) as entries:
        seen=0
        for entry in entries:
            if not entry.is_dir(follow_symlinks=False):continue
            if seen<offset:seen+=1;continue
            if len(rows)>=settings.page_limit:more=True;break
            try:
                item=open_plan(settings,entry.path)
                row=dict(id=item['plan']['package_id'],directory=item['directory'],purpose=item['plan']['purpose'],candidate=item['plan']['snapshots']['candidate'],state=item['state'],zip=item['zip'],bytes=item['bytes'],counts=item['counts'],verification=item.get('last_verification') or 'NOT_CHECKED')
            except (ValueError,OSError,KeyError,TypeError) as exc:
                row=dict(id=entry.name,directory=entry.path,state='UNSUPPORTED' if 'Unsupported' in str(exc) else 'MALFORMED',diagnostic=str(exc))
            rows.append(row)
    return rows,more


def prepare(settings,spec):
    tools(settings)
    return open_plan(settings,backend.prepare(copy.deepcopy(spec),settings.packages_root))


@dataclass(frozen=True)
class BuildToken:
    directory:str
    checksum:str
    revision:int
    settings:str


def confirm(settings,item,revision):
    current=open_plan(settings,item['directory'])
    if current['checksum']!=item['checksum']:raise ValueError('Changed package plan')
    return BuildToken(current['directory'],current['checksum'],revision,repr(settings))


def build(settings,token,revision):
    tools(settings)
    if token.revision!=revision or token.settings!=repr(settings):raise ValueError('Stale settings confirmation')
    item=open_plan(settings,token.directory)
    if item['checksum']!=token.checksum:raise ValueError('Changed package plan')
    path=backend.build(token.directory)
    return dict(item=open_plan(settings,token.directory),zip=str(path),bytes=path.stat().st_size,sha256=backend.runner.digest(path))


def state_root():
    xdg=os.environ.get('XDG_STATE_HOME','')
    return (Path(xdg) if Path(xdg).is_absolute() else Path.home()/'.local/state')/'anima-development-console/package-verification'


def verify(settings,target,allowed_sources=(),allowed_runs=(),record=True):
    tools(settings)
    # No derived allowlist from manifest: only explicit owner selection.
    value=backend.verify(target,allowed_sources=tuple(allowed_sources),allowed_runs=tuple(allowed_runs))
    result=dict(target=str(target),utc=backend.runner.utc(),allowed_sources=list(allowed_sources),allowed_runs=list(allowed_runs),result=value,limitation='Observation only; not a continuing verification or publication permission')
    if record:
        location=state_root().resolve()
        if any(location.is_relative_to(Path(path).resolve()) for path in (settings.repository_path,settings.evidence_root,settings.runs_root,settings.packages_root)):
            result['record_error']='XDG state path inside checkout/Evidence; result not persisted';return result
        folder=state_root()/backend.sha(str(Path(target).absolute()).encode());folder.mkdir(parents=True,exist_ok=True,mode=0o700)
        backend.runner.exclusive(folder/(uuid.uuid4().hex+'.json'),backend.canonical(result))
    return result


def last_verification(target):
    folder=state_root()/backend.sha(str(Path(target).absolute()).encode())
    latest=None
    if folder.exists():
        for index,path in enumerate(folder.iterdir()):
            if index>=100:return {'limitation':'UNKNOWN: local verification observation limit'}
            value=read(path)
            if latest is None or value['utc']>latest['utc']:latest=value
    return latest


def open_directory(directory):
    # Only selected local directory, argv without shell or a remote URL.
    import subprocess
    path=backend.local(str(Path(directory).absolute()))
    if not path.is_dir():raise ValueError('Not a directory')
    subprocess.Popen(['xdg-open',str(path)],stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,close_fds=True)
