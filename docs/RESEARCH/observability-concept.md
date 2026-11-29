# O — Runtime Observability

**PROPOSED / NOT_IMPLEMENTED.** Направление согласовано владельцем как отдельная
концепция при A6.2. O0–O6 не начаты; это не release requirement и не существующая
функциональность ANIMA. Release roadmap не изменяется.

## Независимые интерфейсы

- Development Console: разработка, испытания, reporting и audit packages через A2–A4.
- Runtime Monitor: read-only наблюдение за работающей ANIMA; отдельное приложение.
- User Interface: взаимодействие пользователя с ANIMA через её разрешённые интерфейсы.

Закрытие или отказ Monitor не должно останавливать runtime. Наблюдение не влияет
на когнитивные решения, не подменяет verification/adoption и не создаёт скрытый
канал управляющих команд. Development Console не становится Runtime Monitor.

## Предлагаемые этапы

| Этап | Граница будущей работы |
| --- | --- |
| O0 Observability Inventory | Изучить существующие traces, метрики и ограничения; не предполагать наличие нужных данных |
| O1 Telemetry Contract | Versioned schema, identities/time, bounded buffers, freshness и явные gaps/drops |
| O2 Runtime Instrumentation | Отдельно согласованная реализация минимальных producers после O0/O1 |
| O3 Runtime Monitor | Независимый локальный read-only monitor поверх согласованных данных |
| O4 Cognitive Trace Explorer | Связи когнитивных операций и результатов, с явной неизвестностью |
| O5 Observability Acceptance | Проверка overhead, отказов/потерь, confidentiality и независимости runtime |
| O6 Remote Monitoring | Отдельное решение о transport/auth/access/privacy; remote API пока отсутствует |

Области будущей инвентаризации: Core/lifecycle; Goals/Tasks/Verification;
LLM requests/responses и **фактически доступные** метрики; когнитивные операции и
проверки; Raw Events, Memory, Knowledge, Entities, Retrieval; аппаратные ресурсы;
ошибки и восстановление. Наличие этих объектов не доказывает наличия telemetry API.

## Ограничения концепции

Переиспользование traces выбирается после O0. Нужны ограниченные CPU/RAM/disk и
объём передачи, учёт потерь, truncation, устаревания и неизвестных времён/метрик.
Отсутствие записи не является доказательством отсутствия события. Не вычислять
вымышленные показатели качества мышления. Первичные Evidence сохраняются.

LLM bodies, prompts, evaluator labels, пользовательские пути и приватная память
могут быть чувствительными; нужны явные правила доступа/retention/redaction и
contextual privacy review. Локальное сохранение не разрешает публикацию.
A6.2 не реализует telemetry, instrumentation, monitor, trace explorer или remote API.
