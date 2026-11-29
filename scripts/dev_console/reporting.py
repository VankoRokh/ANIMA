"""History/report service: bounded views; source verification делегирована A3."""
from dataclasses import replace
from datetime import date, datetime, timezone
from pathlib import Path
from scripts import dev_report
from . import execution as e

INDEX_LIMIT = 500


def history(settings, filters=None, page=0, limit=INDEX_LIMIT):
    filters = filters or {}
    for key in ('from', 'to'):
        if filters.get(key): date.fromisoformat(filters[key])
    rows, more = e.list_runs(replace(settings, page_limit=limit), 0)
    for row in rows:
        diagnostic = row.get('diagnostic', '')
        row['kind'] = ('NON_RUN_AGGREGATE' if row['status']=='NON_RUN_AGGREGATE' else
                       'UNSUPPORTED' if 'Unsupported' in diagnostic else 'MALFORMED' if diagnostic else 'REGISTERED')
    def matches(row):
        if filters.get('any','').lower() not in ' '.join(str(row.get(k,'')) for k in ('run_id','stage','status','sha','utc','kind')).lower():return False
        for field, key in (('run_id','id'),('stage','stage'),('status','state'),('sha','snapshot')):
            if filters.get(key,'').lower() not in str(row.get(field,'')).lower(): return False
        try: day=datetime.fromisoformat(row['utc']).astimezone(timezone.utc).date().isoformat()
        except (ValueError,KeyError): day='?'
        if filters.get('from') and day < filters['from']: return False
        if filters.get('to') and (day=='?' or day > filters['to']): return False
        return True
    def chronological(row):
        try: moment=datetime.fromisoformat(row['utc']).astimezone(timezone.utc).timestamp()
        except (ValueError, KeyError): moment=float('-inf')
        return moment,row['run_id']
    selected = sorted((row for row in rows if matches(row)), key=chronological, reverse=True)
    start=page*settings.page_limit
    return {'rows':selected[start:start+settings.page_limit], 'matched':len(selected), 'indexed':len(rows),
            'partial':more, 'more':start+settings.page_limit<len(selected), 'page':page,
            'scope':f'Первые {limit} каталогов выбранного runs root; сортировка по UTC state внутри индекса, не по времени смерти/старта.'}


def reports(settings, directory):
    base=e.base_path(settings,directory)
    result=[]
    for version in ('1','2'):
        parent=e.runner.safe(base,'reports/dev-validation-'+version)
        if not parent.exists(): continue
        for item in parent.iterdir():
            if len(result)>=32: raise e.ServiceError('Более 32 reports: explorer limit; используйте CLI')
            e.runner.safe(base,str(item.relative_to(base)))
            result.append({'relative':str(item.relative_to(base)), 'version':version,
                           'complete':e.runner.safe(base,str(item.relative_to(base))+'/COMPLETE.json').is_file()})
    return result


def report_view(settings, directory, relative):
    base=e.base_path(settings,directory)
    choices=reports(settings,directory)
    if relative not in [item['relative'] for item in choices]: raise e.ServiceError('Unknown selected report')
    receipt=e.read(base,relative+'/receipt.json')
    if receipt.get('schema')!='anima.dev-validation/1' or receipt.get('normalization_version') not in ('1','2'):
        raise e.ServiceError('Unsupported receipt schema/normalization')
    for key in ('run','plan','execution','validation','counts','execution_snapshot'):
        if not isinstance(receipt.get(key),dict): raise e.ServiceError('Malformed receipt: '+key)
    if receipt['run'].get('run_id') != base.name: raise e.ServiceError('Receipt run binding mismatch')
    path=e.runner.safe(base,relative+'/report.md')
    with path.open('rb') as stream: raw=stream.read(1048577)
    return {'receipt':receipt,'markdown':raw[:1048576].decode('utf-8',errors='replace'), 'truncated':len(raw)>1048576,
            'directory':str(base),'relative':relative,'verification':'NOT_CHECKED; наличие COMPLETE не доказывает source bindings'}


def report_operation(settings, directory, operation, version, relative=None):
    base=e.base_path(settings,directory)
    e.tools(settings)
    if operation not in ('generate','check','recover'): raise e.ServiceError('Unsupported operation')
    if operation=='recover' and relative: raise e.ServiceError('Recovery target identity cannot be guaranteed for selected report; action disabled')
    destination,obj=dev_report.generate(base,check=operation=='check',version=version,recover_partial=operation=='recover')
    if operation=='check' and str(destination.relative_to(base))!=relative:
        raise e.ServiceError('Source bindings mismatch: проверенный current-source report отличается от выбранного report')
    return {'operation':operation,'directory':str(destination), 'validation':obj['validation'],
            'normalization':obj['normalization'], 'execution':obj['execution']['status'],
            'source_check':'CHECKED_CANONICAL_CURRENT_SOURCES' if operation=='check' else 'NOT_CHECKED_BY_VIEW'}
