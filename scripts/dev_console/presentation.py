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
