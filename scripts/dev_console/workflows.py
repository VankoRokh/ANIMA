"""Bounded workflow service: backend authority, exact preview and read-only result DTOs."""
from dataclasses import dataclass
import os
from pathlib import Path
import subprocess
import uuid

from scripts import dev_workflow as backend, dev_workflow_records as records, dev_summary as summary
from scripts import dev_report as a3, dev_package as a4, dev_runner as runner
from .services import ServiceError

INDEX_LIMIT = 100


def base_path(settings, directory):
    base = a4.local(str(Path(directory).absolute()))
    root = a4.local(settings.workflows_root)
    runner.require(base.parent == root, 'Workflow должен быть прямым каталогом выбранного workflows root')
    return base


def inspect(settings, directory):
    base = base_path(settings, directory)
    value = backend.inspect(base)
    state = records.derive(base, value['preview']['task_sha256'], base.name)
    return dict(directory=str(base), preview=value, state=state)


def summary_state(base, task, state):
    """Presentation availability only. Integrity/metrics delegated to A7.3."""
    if task['schema'] == records.SCHEMA:
        return dict(status='LEGACY_NO_SUMMARY', reason='Workflow v1: summary не предусмотрена; retrospective автоматически не создаётся', payload=None)
    row = state['stages'].get('summary')
    primary = records.safe(base, 'summaries/primary')
    partial = primary.exists() and not records.safe(primary,'COMPLETE.json').is_file()
    if partial:
        return dict(status='PARTIAL', reason='Частичная summary сохранена; автоматического recovery нет',payload=None)
    if row and row['status'] == 'ERROR':
        result = records.read(records.safe(base,row['record']))
        return dict(status='ERROR', reason=str(result['error']),payload=None)
    if row and row['status'] == 'DONE':
        try:
            value = summary.view(base)
            return dict(status='NOTICE' if value['kind']=='WORKFLOW_NOTICE' else 'READY', reason='Сохранённое представление A7.3',payload=value,
                        delivery='AVAILABLE' if 'delivery' in value else 'PENDING')
        except (ValueError,OSError,TypeError,KeyError) as exc:
            return dict(status='CORRUPT',reason=str(exc),payload=None)
    status = 'NOT_STARTED' if state['status'] in ('PREPARED','APPROVED') else 'EXECUTION_PENDING' if 'reporting' not in state['stages'] else 'PENDING'
    return dict(status=status,reason={'NOT_STARTED':'Испытание ещё не запущено', 'EXECUTION_PENDING':'Ожидается завершение исполнения/reporting; сохранённый RUNNING не доказывает живость',
                                    'PENDING':'Summary ещё не опубликована; это ожидаемое промежуточное состояние'}[status],payload=None)


def observe(settings, directory):
    base = base_path(settings,directory)
    try:
        view=inspect(settings,base);task=view['preview']['preview']['task']
        value=backend.status(base)
        package=value['delivery']['package_record'];expected=Path(task['outputs']['packages_root'])/task['inputs']['package_id']
        if package:
            runner.require(package.get('directory')==str(expected) and package.get('zip')==str(expected/'package.zip'), 'Package link outside exact task output identity')
    except (ValueError,OSError,TypeError,KeyError) as exc:
        return dict(directory=str(base),status='UNSUPPORTED' if 'Unsupported' in str(exc) else 'CORRUPT',diagnostic=str(exc),summary=dict(status='UNAVAILABLE',reason=str(exc),payload=None))
    return dict(view,status=value['status'],state=value,summary=summary_state(base,task,value),diagnostic=value['diagnostic'])


def index(settings, query='', status='', page=0, limit=INDEX_LIMIT):
    runner.require(type(page) is int and page >= 0 and type(limit) is int and 1 <= limit <= INDEX_LIMIT,'Invalid workflow page/limit')
    root=a4.local(settings.workflows_root);rows=[];partial=False
    if root.exists():
        with os.scandir(root) as entries:
            for entry in entries:
                if not entry.is_dir(follow_symlinks=False) or entry.name.startswith('.'):continue
                if len(rows)>=limit:partial=True;break
                row=dict(directory=entry.path,id=entry.name,title=entry.name,status='UNREGISTERED',summary='UNKNOWN',report='UNKNOWN',package='UNKNOWN',utc='',diagnostic='Не зарегистрированный workflow directory')
                base=Path(entry.path)
                try:
                    if not records.safe(base,'task.json').is_file():
                        if any(records.safe(base,n).exists() for n in ('profile.json','bindings.json','events.jsonl','state.json')):
                            row.update(status='PARTIAL',diagnostic='Отсутствует immutable task.json')
                    else:
                        _,task,_,digest=backend.load(base);state=records.derive(base,digest,task['workflow_id'])
                        row.update(title=task['title'],status=state['status'],diagnostic=state['diagnostic'],task_sha256=digest,
                            summary=state['stages'].get('summary',{}).get('status','LEGACY_NO_SUMMARY' if task['schema']==records.SCHEMA else 'PENDING'),
                            report=state['stages'].get('reporting',{}).get('status','PENDING'),package=state['stages'].get('build',{}).get('status','PENDING'),
                            utc=records.ledger(base)[-1]['utc'])
                except (ValueError,OSError,TypeError,KeyError) as exc:row.update(status='UNSUPPORTED' if 'Unsupported' in str(exc) else 'CORRUPT',diagnostic=str(exc))
                rows.append(row)
    selected=sorted((r for r in rows if query.casefold() in (r['id']+' '+r['title']).casefold() and (not status or r['status']==status)),key=lambda r:(r['utc'],r['id']),reverse=True)
    start=page*settings.page_limit
    return dict(rows=selected[start:start+settings.page_limit],matched=len(selected),indexed=len(rows),partial=partial,page=page,more=start+settings.page_limit<len(selected),
                scope=f'Первые {limit} непосредственных каталогов workflows root; хронология только внутри этого индекса. Состояния сохранённые, живость не проверена.')


@dataclass(frozen=True)
class Confirmation:
    directory: str
    task_sha256: str
    preview_sha256: str
    settings: str
    revision: int
    operation: str


def confirmation(settings, item, revision, operation='start'):
    runner.require(operation in ('start','continue'),'Unsupported workflow operation')
    current=inspect(settings,item['directory']);expected=item['preview']
    runner.require(current['preview']==expected,'Task/preview changed; обновите задание')
    runner.require(len(a3.canonical(current['preview']))<=settings.log_limit_bytes, 'Preview превышает GUI limit; увеличьте лимит или используйте CLI до approval')
    task=current['preview']['preview']['task'];state=current['state']
    runner.require(task['schema']=='anima.dev-workflow/2','Workflow v1 доступен только для чтения')
    runner.require(task['tool']==backend.tool_identity() and settings.python_executable==task['tool']['python'],'Tool/Python identity mismatch; старое approval не продолжает новые tools')
    if operation=='start':
        runner.require(state['status'] in ('PREPARED','APPROVED') and not records.safe(Path(current['directory']),'dispatch-launch.json').exists() and
                       not records.safe(Path(current['directory']),'dispatch.json').exists() and 'execution' not in state['stages'],'Запуск уже отправлен/состоялся; automatic retry запрещён')
    else:
        runner.require(state['status'] not in ('PREPARED','APPROVED'),'Continue не запускает A2; сначала подтвердите start')
        backend.approval_record(Path(current['directory']),task,current['preview']['preview']['profile'],current['preview']['preview']['task_sha256'])
    return Confirmation(current['directory'],expected['preview']['task_sha256'],expected['preview_sha256'],repr(settings),revision,operation)


def operation_root():
    env=os.environ.get('XDG_STATE_HOME','');root=Path(env) if Path(env).is_absolute() else Path.home()/'.local/state'
    return a4.local(str(root/'anima-development-console/workflow-operations'))


def dispatch(settings, token, revision):
    runner.require(token.settings==repr(settings) and token.revision==revision,'Settings revision changed; подтверждение недействительно')
    item=inspect(settings,token.directory)
    actual=confirmation(settings,item,revision,token.operation)
    runner.require(actual==token,'Task/preview changed; подтверждение недействительно')
    root=operation_root();root.mkdir(parents=True,exist_ok=True,mode=0o700)
    log=root/(uuid.uuid4().hex+'.log')
    argv=[settings.python_executable,'-B','-m','scripts.dev_workflow',token.operation,token.directory]
    if token.operation=='start':argv+=['--approve',token.task_sha256,'--detach']
    # Foreground continue also detached from Tk: no worker waits for mechanical stages.
    with log.open('xb') as stream:
        child=subprocess.Popen(argv,cwd=backend.ROOT,stdin=subprocess.DEVNULL,stdout=stream,stderr=subprocess.STDOUT,start_new_session=True,close_fds=True)
    if token.operation=='start':
        try:code=child.wait(timeout=5)  # Detached coordinator submission only, never A2 completion.
        except subprocess.TimeoutExpired:code=None  # Not cancelled or retried; inspect backend and operation log.
        if code not in (None,0):raise ServiceError('Backend отказал в запуске: '+operation_log(log)['text'])
    return dict(submission='DISPATCHED_NOT_ACCEPTED',operation=token.operation,directory=token.directory,operation_log=str(log))


def operation_log(path, limit=16384):
    p=a4.local(str(Path(path).absolute()));runner.require(p.parent==operation_root(),'Operation log outside GUI state root')
    with p.open('rb') as stream:
        stream.seek(0,2);size=stream.tell();stream.seek(max(0,size-limit));data=stream.read(limit)
    return dict(text=data.decode('utf-8',errors='replace'),truncated=size>limit)
