"""Представление DTO, без вычисления критериев испытаний."""
import json
STATES = {'PREPARED':'Подготовлен', 'RUNNING':'Исполняется (живость не проверена)',
          'COMPLETED':'Исполнение завершено', 'FAILED':'Ошибка исполнения',
          'BLOCKED':'Заблокирован', 'INTERRUPTED':'Прерван', 'UNKNOWN':'Неизвестно'}


def run_summary(row):
    return '\n'.join((f"Испытание: {row.get('run_id', '?')}",
        f"Состояние: {STATES.get(row.get('status'), row.get('status', '?'))}",
        f"Отчётность: {row.get('reporting', 'UNKNOWN')}",
        f"Этап: {row.get('stage', '?')}   Snapshot: {row.get('sha', '?')}",
        f"UTC записи: {row.get('utc', '?')}   Duration: {row.get('duration', 'неизвестна')}",
        f"Диагностика: {row.get('diagnostic') or 'нет зарегистрированной'}",
        'COMPLETED не означает test PASS.'))


def plan_summary(value):
    plan = value['plan']
    lines = [f"Задание: {plan['stage']} / {plan['run_id']}",
        f"Snapshot: {plan['snapshot']['sha']}\nTree: {plan['snapshot']['tree']}",
        f"Состояние: {STATES.get(value['state']['status'], value['state']['status'])}",
        f"Шагов: {len(plan['steps'])}; общий timeout: {plan['timeout']} s",
        'Ограничения: ' + ('; '.join(value['mismatches']) or 'несовпадений не обнаружено')]
    for step in plan['steps']:
        lines += [f"\nШаг {step['id']} — timeout {step['timeout']} s", 'Команда (полный argv): ' + json.dumps(step['argv'],ensure_ascii=False),
                  'Рабочий каталог: ' + step['cwd'], 'Artifacts: ' + json.dumps(step['expected_artifacts'],ensure_ascii=False)]
    return '\n'.join(lines)


def report_details(obj):
    snapshot=obj.get('execution_snapshot') or {}
    lines=[f"Schema: {obj.get('schema','UNKNOWN')}; normalization: {obj.get('normalization_version','UNKNOWN')}",
           f"Snapshot SHA: {snapshot.get('sha','UNKNOWN')}",f"Tree: {snapshot.get('tree','UNKNOWN')}"]
    for step in obj.get('steps',[]):
        producer=step.get('producer') or {};process=step.get('process') or {};normalized=step.get('normalized') or {}
        lines += [f"\nШаг: {step.get('id','UNKNOWN')}",
                  f"Producer: {producer.get('name','UNKNOWN')} / {producer.get('version','UNKNOWN')}",
                  f"Критерий: {normalized.get('status','UNKNOWN')}; исходный: {step.get('original_criterion','UNKNOWN')}",
                  f"Process: exit={process.get('exit_code','UNKNOWN')}, signal={process.get('signal','UNKNOWN')}",
                  f"Duration: {process.get('duration','UNKNOWN')}",
                  'Artifacts и logs: вкладка JSON / источники содержит исходные пути, bytes и hashes.']
    lines.append('\nДиагностика validation:')
    for issue in obj.get('validation',{}).get('issues',[]):
        lines.append(str(issue.get('code','UNKNOWN'))+' — '+str(issue.get('source','UNKNOWN')))
    for category in ('missing','unknown','unsupported'):
        lines.append('\n'+category+':')
        lines.extend(str(item) for item in obj.get(category,[]))
    return '\n'.join(lines)
