**Решение владельца, 06.12.2026: [F1.4.1-R2_ACCEPTED_SCOPED](../TESTING/ANIMA-F1.4-Service-Lifecycle-Report-RU.md#15-решение-владельца).** Принята реализация `d0ff3fae8beb7f1dd7d9004d668fec8b21bdb6f5` в утверждённой синтетической headless-области §6 R2, профили B/T. F14-AC01–12 PASS: 149 планов и восемь дополнительных замеров AC05. Записи ниже сохраняют историю до приёмки. Длительная устойчивость, desktop/Tk, произвольные нагрузки и универсальный предел размера разобранного JSON не приняты; GAP-11–13 OPEN. F1.5 и Sleep 8 МиБ требуют отдельного решения.

**AC05 supplement,06.12.2026:** [F1.4.1-R2_READY_FOR_OWNER_REVIEW](../TESTING/ANIMA-F1.4-Service-Lifecycle-Report-RU.md).8new graph measurements наd0ff3fa закрыли только missing AC05 metric;все12AC PASS в утверждённой области.149series не повторялась, код/observer/критерии неизменны.Исторические PARTIAL/BLOCKED/FAIL сохранены;owner acceptance не объявлена,GAP-11–13 OPEN.

**Регистрация R2,06.12.2026:** [F1.4.1-R2_PARTIAL_EVIDENCE_GAP](../TESTING/ANIMA-F1.4-Service-Lifecycle-Report-RU.md).149/149COMPLETED/A3consistent,3910PASS/0FAIL/0ERROR/38SKIP,R-08PASS; AC05BLOCKED из-за отсутствия отдельного parsed-JSON size measurement. Остальные11AC PASS в заявленной области; приёмка владельца не объявлена. Код/критерии/Evidence неизменны, GAP-11–13 OPEN. Исторические записи ниже сохраняют свои исходные статусы.

**F1.4.1-R2,06.12.2026:** [F1.4.1-R2_PARTIAL_AWAITING_OWNER_RUNS](../TESTING/ANIMA-F1.4-Service-Lifecycle-Report-RU.md). Owner-approved background budget/first-byte→newline AC09; implementationd0ff3fa,149targeted PASS, short preflight positive.149plans checked (10COMPLETED reused/139NOT_RUN). Исторические36e2a7a/4440fe0 verdict и GAP-11–13 OPEN сохранены.

**F1.4.1-R1,06.12.2026:** [F1.4.1-R1_PARTIAL_CPU_LATENCY_CONFLICT](../TESTING/ANIMA-F1.4-Service-Lifecycle-Report-RU.md). CPU/latency admission-only conflict по модели; CPU policy не менялась. Независимое AC09 исправление4440fe0:139targeted PASS, strict5s real-time FAIL. Полная квалификация не подготовлена; исходные AC04/07 FAIL, AC09 BLOCKED и GAP-11–13 OPEN сохранены в истории.

**Регистрация полной серии F1.4.1,06.12.2026:** [Отчёт F1.4.1](../TESTING/ANIMA-F1.4-Service-Lifecycle-Report-RU.md) — **F1.4.1_PARTIAL_ACCEPTANCE_GATES_FAILED**. 145/145 исполнений,3888 PASS /0 FAIL /0 ERROR /38 SKIP, отдельный R-08 PASS; F14-AC04/07 FAIL, F14-AC09 BLOCKED. Приёмка владельца не объявлена. Записи ниже о handoff/NOT_RUN сохраняют исторический момент; текущая матрица — раздел10 отчёта. Runtime, tests, configs и критерии при регистрации не менялись; GAP-11–13 OPEN.

**Последующее решение владельца в задании F1.4.1, запись06.12.2026:** I-01–I-05, профиль и точные F14-AC01–12 утверждены. [Реализация36e2a7a и короткие результаты](../TESTING/ANIMA-F1.4-Service-Lifecycle-Report-RU.md) имеют статус **F1.4.1_PARTIAL_AWAITING_OWNER_RUNS**; full series/R-08/full regression NOT_RUN. Пороговые значения ниже не менялись. Исходный PROPOSED/NOT_STARTED текст сохраняет момент подготовки d0679af; актуальная матрица результатов находится в отчёте, приёмки реализации пока нет.

# ANIMA — предлагаемый план реализации F1.4

Дата: **05.12.2026**. **PROPOSED / OWNER_DECISION_REQUIRED.** Реализация NOT_STARTED. Основа — принятая F1.3a `7b36cacb4715e4a275c9efd9aea31ebab45c4e85`, без C0/R1. [Readiness](../RESEARCH/ANIMA-F1.4-Readiness-Report-RU.md), [протокол](../TESTING/ANIMA-F1.4-Verification-Plan-RU.md), [решение F1.3b и требования M1](ANIMA-F1.3b-Research-Conclusion-RU.md).

## 1. Предлагаемый функциональный минимум

Один явно включаемый headless service-владелец текущей Runtime session: startup/recovery/wake один раз; последовательные штатные команды; между ними конечные units доставки уже admitted Core outbox; blocking wait вместо busy-loop; stop/error/budget outcomes с корректным сохранением данных. No LLM, no tools/auto_core, no новых источников, no Sleep consolidation. Default CLI/session/build_core не меняются молча. Несовместимый capability profile, например существующий sandbox/auto_core, должен дать явный отказ для минимальной сборки, а не скрытую смену persisted configuration.

При отсутствии Core dispatcher service сообщает `NOT_CONFIGURED` для outbox и обслуживает только lifecycle/control; не создаёт фиктивные события. Default release имеет Core с пустыми source registries: практический admission новых наблюдений требует отдельно разрешённого источника. Existing typed fixtures пригодны для теста backlog, но не предоставляют новые полномочия рабочему экземпляру.

Отсутствие Sleep — явная граница предложенного профиля, требующая утверждения. Обычное `Runtime.sleep()` при нормальном закрытии остаётся. Полноценное обслуживание семантической памяти и длительная эксплуатация F1 не объявляются выполненными.

## 2. Lifecycle и единица работы

Предлагаемые **оперативные фазы владельца**, не новая persisted AnimaState schema:

| Фаза | Поведение / переход |
| --- | --- |
| STARTING | Cooperative instance lock, проверка совместимого профиля/данных, существующие recovery/wake, затем RUNNING; ошибка → FAILED |
| RUNNING | Не более одной foreground команды или одного service turn за раз; stop имеет приоритет перед новой unit |
| WAITING | Реально ждать control/deadline/stop; Runtime остаётся awake, session не увеличивается; по готовности → RUNNING |
| STOPPING | Запретить новую работу; завершить текущую atomic unit, выполнить один штатный shutdown при безопасном состоянии |
| STOPPED | Успешный sleep/save и освобождённый lock; только после этого подтверждать завершение |
| FAILED / BUDGET_EXHAUSTED | Диагностика и конечный failure path, без автоматического restart/retry loop; pending сохраняется |

ACTIVE концепции приблизительно соответствует awake+RUNNING. WAITING — технический покой, **не уже реализованный persistent Standby**. Состояние sleeping остаётся прежним lifecycle состоянием, а не сигналом запуска SleepJob. Если нужен отдельный пользовательский Standby с новым persisted контрактом, это дополнительное решение до кода.

Предлагаемое совместимое расширение Runtime — явный `service_turn` (имя/точная сигнатура пока проект): допуск только после успешного startup, awake и без reentrancy. Оно переиспользует dispatcher и counter reconciliation, не вызывает wake, user_input, autonomy или полное recovery как способ polling. Одна unit — `drain(max_events=1)` с прежним write/projection/ack и reconciliation. Turn состоит максимум из8 units; deadline/stop/CPU budget проверяются **между** units. Нельзя прервать SQL/effect посередине ради deadline.

Не использовать `_ensure_recovered` как публичный service primitive: у него есть дополнительный drain32. Все реальные dispatcher invocations считаются инструментированным oracle, включая скрытые calls. Startup/штатный shutdown сохраняют свои существующие drain32 и измеряются отдельно, не выдаются за bounded turn8. Поведение специализированных dispatcher/processors и overrides не обходить; новые обязательные аргументы старым потребителям не добавлять.

## 3. Минимальные предлагаемые изменения

| Пакет | Подтверждённая проблема / компоненты | Минимальное решение | Альтернатива, риски, проверка |
| --- | --- | --- | --- |
| I-01. Явная service boundary | Runtime не имеет публичного ограниченного фонового entry; `_ensure_recovered` включает drain | Новое opt-in service entry с прежними CoreEventDispatcher/reconcile и явными quota/status | Прямой private вызов из runner проще, но скрывает lifecycle policy; не выбирать. Тестировать max count/deadline/overrides/reentrancy и сохранность idempotency |
| I-02. Кооперативный владелец | `release_v01.serve` ждёт полную строку и не запускает обслуживание в паузе | Отдельный opt-in путь существующего runner/session: один event loop, конечное чтение control, monotonic deadlines, bounded unit, wait | Потоки/универсальный scheduler избыточны. Не менять legacy blocking API по умолчанию; не передавать raw caller names как authentication |
| I-03. Совместимый lifecycle/error path | Existing open_release finally может повторно попасть в poison drain | Переиспользовать assembly/profile и тот же cooperative lock; минимально выделить совместимую lifecycle композицию для opt-in пути с одним штатным shutdown и отдельным terminal failure | Не оборачивать blindly open_release с повторным sleep после ошибки. Default session semantics сохранить. На fatal failure не повторять известную ошибочную unit через cleanup; допустим durable awake/uncertain state с exit nonzero и явным recovery на следующем ручном запуске |
| I-04. Конечные input/resource budgets | Unbounded RAM input line; count quota не wall/CPU/RSS/disk bound | Ограниченный буфер opt-in JSONL control, один frame в работе, межunit CPU/wall/read-only resource checks, конечное ожидание и причины budget exhaustion | OS timeout не cooperative stop и не гарантия hard RAM bound. Не создавать Resource Governor; не удалять данные при достижении бюджета |
| I-05. Проверки совместимости и измерения | Существующие тесты не доказывают background wait/stop fairness | Targeted lifecycle/fault/protocol tests с fake clock/waiter; короткие fresh baseline/candidate probes; затем owner full regression | Не строить universal timed workload adapter. Изолировать источник control и тестовый registered ingress; не выдавать sequential ack producer за independent arrival load |

Никакой код этого плана сейчас не реализован. Зависимости: решение владельца о профиле и критериях → I-01/I-03 → I-02/I-04 → I-05. Изменения Runtime/input/lifecycle реализуются только отдельным заданием. Новые форматы хранения не требуются предложенным минимумом; если реализация выявит необходимость schema, migration или изменения trust/source authority, остановиться до отдельного решения.

## 4. Предлагаемые бюджеты и ошибки

Начальные значения **для утверждения**, не новые SLO: до8 units/turn,100ms cooperative wall deadline; idle outbox poll не чаще1Hz, минимальный интервал busy turns100ms; control/stop wait не более250ms; SELF CPU budget100ms на1s monotonic window, дальнейшие units ждут следующего окна. SELF window учитывает также foreground commands; они уменьшают доступный фоновой работе остаток. Непрерываемая команда или unit может превысить бюджет: записать overshoot и остановить следующую работу, не отменять committed данные. R-08 остаётся отдельным прежним gate.

Для нового opt-in control: максимум64KiB UTF-8 frame bytes до JSON decode, один незавершённый frame, сборка не дольше5s с первого byte. Это покрывает штатные report≤4096 chars/query≤256 при обычном JSON overhead; oversized/некорректный/оборванный frame имеет явный отказ. Полный oversized frame не материализовать и не пытаться неограниченно дочитывать до newline. Частичная строка не должна блокировать stop/maintenance. Legacy protocol limits/поведение обычной сессии не переписываются этим предложением.

Один pending failure → terminal failure в этом запуске, без автоматического acknowledge/drop/skip/retry. Счётчики attempted/completed/failed/budget_overrun относятся к service epoch с запуска; их не подмешивать в прежние success-only timings. Не хранить unbounded error history. Не выполнять full Runtime.snapshot, index sync или перепроверку всей памяти как heartbeat. Публиковать компактный status с coverage/phase/stop reason, не сырые пользовательские payload в diagnostics.

Resource checks прекращают допуск новой работы, не предоставляют hard cap на одну unit. Контрольный профиль сначала ограничен историей/размерами §протокола; ресурсы произвольного роста не обещаются. Отдельный supervisor может ограничивать только принадлежащие испытанию процессы; A2 resources={} не является лимитом. При stop-save ошибке — STOP_FAILED/exit nonzero, не ложное sleeping или silent retry. Recovery после crash остаётся явным и измеряется отдельно.

## 5. Риски и границы

GAP-11: один владелец/ограниченный frame/turn помогают заданному профилю, но не ограничивают все public EventBus producers или bytes существующих diagnostics. GAP-13: цена одной unit и cold recovery растёт с Raw; ограничить размер и измерять, не возобновлять оптимизацию Raw. GAP-12: Sleep отложен; если он обязателен — этот план недостаточен и нужен отдельный storage/trust проект D. Global admission для новых источников, автономное выполнение целей, Sleep scheduling и persistent Standby в минимум не входят.

Все acknowledged/pending/uncertain outcomes различаются. Не обещать потерю нуля любых unacknowledged requests при kill. Не вводить общую транзакцию Raw/Core/Memory/state. Удержание lock относится к cooperative владельцам, не к malicious writer. Новые тесты должны проверять свойства, а не менять старые ожидания ради PASS.

## 6. Что рассматривает владелец

Утвердить или изменить функциональный минимум без Sleep/нового Standby, opt-in entry, failure path и предложенные критерии. До этого все implementation/measurement/full regression планы F1.4 — **NOT_PREPARED/NOT_RUN**. Численные пороги после утверждения фиксируются до candidate, не ослабляются после отрицательного результата. F1.5 endurance и M/A/C не начинаются.
