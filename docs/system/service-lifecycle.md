**Решение владельца, 06.12.2026: [F1.4.1-R2_ACCEPTED_SCOPED](../TESTING/ANIMA-F1.4-Service-Lifecycle-Report-RU.md#15-решение-владельца).** Принята реализация `d0ff3fae8beb7f1dd7d9004d668fec8b21bdb6f5` в утверждённой синтетической headless-области §6 R2, профили B/T. F14-AC01–12 PASS: 149 планов и восемь дополнительных замеров AC05. Записи ниже сохраняют историю до приёмки. Длительная устойчивость, desktop/Tk, произвольные нагрузки и универсальный предел размера разобранного JSON не приняты; GAP-11–13 OPEN. F1.5 и Sleep 8 МиБ требуют отдельного решения.

**AC05 supplement,06.12.2026:** [F1.4.1-R2_READY_FOR_OWNER_REVIEW](../TESTING/ANIMA-F1.4-Service-Lifecycle-Report-RU.md).8new graph measurements наd0ff3fa закрыли только missing AC05 metric;все12AC PASS в утверждённой области.149series не повторялась, код/observer/критерии неизменны.Исторические PARTIAL/BLOCKED/FAIL сохранены;owner acceptance не объявлена,GAP-11–13 OPEN.

**Регистрация R2,06.12.2026:** [F1.4.1-R2_PARTIAL_EVIDENCE_GAP](../TESTING/ANIMA-F1.4-Service-Lifecycle-Report-RU.md).149/149COMPLETED/A3consistent,3910PASS/0FAIL/0ERROR/38SKIP,R-08PASS; AC05BLOCKED из-за отсутствия отдельного parsed-JSON size measurement. Остальные11AC PASS в заявленной области; приёмка владельца не объявлена. Код/критерии/Evidence неизменны, GAP-11–13 OPEN. Исторические записи ниже сохраняют свои исходные статусы.

**F1.4.1-R2,06.12.2026:** [F1.4.1-R2_PARTIAL_AWAITING_OWNER_RUNS](../TESTING/ANIMA-F1.4-Service-Lifecycle-Report-RU.md). Owner-approved background budget/first-byte→newline AC09; implementationd0ff3fa,149targeted PASS, short preflight positive.149plans checked (10COMPLETED reused/139NOT_RUN). Исторические36e2a7a/4440fe0 verdict и GAP-11–13 OPEN сохранены.

**F1.4.1-R1,06.12.2026:** [F1.4.1-R1_PARTIAL_CPU_LATENCY_CONFLICT](../TESTING/ANIMA-F1.4-Service-Lifecycle-Report-RU.md). CPU/latency admission-only conflict по модели; CPU policy не менялась. Независимое AC09 исправление4440fe0:139targeted PASS, strict5s real-time FAIL. Полная квалификация не подготовлена; исходные AC04/07 FAIL, AC09 BLOCKED и GAP-11–13 OPEN сохранены в истории.

**Регистрация полной серии F1.4.1,06.12.2026:** [Отчёт F1.4.1](../TESTING/ANIMA-F1.4-Service-Lifecycle-Report-RU.md) — **F1.4.1_PARTIAL_ACCEPTANCE_GATES_FAILED**. 145/145 исполнений,3888 PASS /0 FAIL /0 ERROR /38 SKIP, отдельный R-08 PASS; F14-AC04/07 FAIL, F14-AC09 BLOCKED. Приёмка владельца не объявлена. Записи ниже о handoff/NOT_RUN сохраняют исторический момент; текущая матрица — раздел10 отчёта. Runtime, tests, configs и критерии при регистрации не менялись; GAP-11–13 OPEN.

# Минимальное непрерывное обслуживание F1.4

Реализовано как **явный opt-in**, implementation `36e2a7aea390d2cd9677b1b2574256787a725f7f`. Техническая квалификация не завершена: [отчёт F1.4.1](../TESTING/ANIMA-F1.4-Service-Lifecycle-Report-RU.md). Обычные `main`/CLI/`anima.release_v01` сохраняют прежний путь. Это не Standby, не Sleep consolidation и не автономный исполнитель целей.

## Профиль наблюдений Linux

Для локального Linux-хоста доступен явный флаг `--linux-observation`. Запускать на выделенном экземпляре с обычными правилами service lock:

```bash
.venv/bin/python -B -m anima.service --data-dir /home/vanko/ANIMA-Service-Instances/example-a11 --linux-observation
```

Сервис опрашивает CPU и доступную RAM каждые пять секунд. В ответах status и stopped поле linux_observation содержит исходы опросов и стоимость чтения, регистрации и доставки. Значения свойств и свежесть доступны через CoreIngress.read_belief. Правила публикации, ограничения ресурса и область подтверждения приведены в [отчёте A1.1](../TESTING/ANIMA-A1.1-Linux-Observation-Report-RU.md).

## Запуск и control

Из корня репозитория, на отдельном совместимом приватном экземпляре:

```bash
.venv/bin/python -B -m anima.service --data-dir /home/vanko/ANIMA-Service-Instances/example-f14
```

Новый каталог получает обычный no-tools release profile. Несовместимый существующий sandbox profile отвергается, а не переписывается. Сохраняется прежний cooperative `.anima-v01.lock`; это не защита от доверенного локального кода, обходящего lock. Нужны Linux/POSIX и реальные stdin/stdout file descriptors. Никакого сетевого authentication API не добавлено.

Протокол — UTF-8 JSONL, schema `anima.service/1`, один frame/команда в работе:

```json
{"op":"status"}
{"op":"report","text":"Короткое наблюдение оператора"}
{"op":"search_events","query":"наблюдение"}
{"op":"context","query":"наблюдение"}
{"op":"stop"}
```

Report/search/context переиспользуют существующий ReleaseSession; источник Core, Goal или Tool нельзя объявить control-командой. Status/ready содержат компактные service metadata, не вызывают Runtime.snapshot, Raw scan или index sync. Явные foreground search/context сохраняют свой прежний indexing/provenance маршрут. Default release имеет пустые source registries: service доставляет только уже admitted outbox, новых наблюдений не выдумывает. При отсутствии dispatcher metadata/turn сообщает `NOT_CONFIGURED`.

Frame до JSON decode ограничен64KiB, незавершённый frame один, срок сборки5s с первого byte. Чтение конечными квантами не вызывает blocking readline и не забирает следующую команду заранее. Blank lines игнорируются. Повреждённые UTF-8/JSON дают `INVALID_FRAME`; JSON null/не-объект/нестроковый op — `INVALID_CONTROL`. Oversized, truncated EOF и timeout имеют отдельные terminal причины. Неизвестная команда/неверные поля дают `PROTOCOL_ERROR` без admission события. Ничего не обрезается в допустимом тексте report; его прежний лимит4096chars, query256 сохраняется.

## Lifecycle и unit

Один startup/recovery/wake → RUNNING ↔ WAITING → STOPPING → STOPPED. WAITING остаётся живой awake-сессией; нового persisted статуса AnimaState нет. Worker однопоточный. Ready control/stop проверяется до очередного due service turn. EOF, SIGINT и SIGTERM запрашивают остановку; handler не выполняет storage операции.

`Runtime.service_turn` требует успешного awake startup/recovery и тот же owner thread. Reentrant service/writer вызовы во время unit отвергаются. Каждая unit вызывает существующий dispatch override с `max_events=1` и прежним reconciliation. Политики stop/deadline/CPU проверяются между units; `_ensure_recovered` не используется как polling primitive. Квота turn8, wall deadline100ms — cooperative: уже начатая операция завершается согласованно.

Startup и normal shutdown сохраняют существующие lifecycle drains до32 и учитываются отдельно от service units. Foreground Runtime entries также могут дренировать outbox; их нельзя скрывать в счётчике background. Семантика Memory/Raw/provenance, acknowledgement и processor interfaces не менялась.

## Бюджеты и наблюдаемость

| Параметр | Реализация |
| --- | --- |
| Idle poll | Не чаще1Hz; между empty/NOT_CONFIGURED turns —1s |
| Busy turns | Интервал не менее100ms после turn |
| Control/stop wait | Не более250ms за ожидание |
| SELF CPU allowance |100ms/1s monotonic window; foreground/control CPU учитываются; запрещается новая service unit после исчерпания |
| Overshoot | Wall/CPU максимумы наблюдаемы; текущая unit/команда не прерывается. CPU spanning operation консервативно заряжается в заканчивающееся окно |
| Resource admission | Проверки MemAvailable≥2GiB, свободного диска≥max(2GiB,20%), peak SELF RSS≤256MiB; кеш проверки не дольше1s |
| Output | Конечный nonblocking write/wait, до5s; broken/blocked consumer не запускает новые storage попытки |

Это не hard CPU/RAM cap и не общий Resource Governor. Длительность одной unit зависит от истории Raw; GAP-13 остаётся OPEN. Budget exhaustion останавливает admission с наблюдаемой причиной, данные не удаляются. У controller нет автоматического restart/retry loop.

Runtime metadata `dispatch` считает все попытки/возвраты/ошибки helper, включая startup, foreground, service и shutdown. `returned` означает возврат dispatcher, а `failed` может включать последующую ошибку reconciliation; поля не являются непересекающимися исходами. Metadata `service` учитывает попытки turns/units, в том числе ошибочные; empty unit — тоже вызов. Controller counters/max_turn относятся к завершённым turns, failed attempts остаются в Runtime counters и failure markers. Возвращаемые metadata — независимые копии.

CPU counters относятся к текущему process/service epoch, не сохраняются между перезапусками. Прежние DiagnosticMetrics success-only timings, retention512, coverage и clear не переопределялись; их retained-window percentiles не объявляются статистикой всех операций. Count cap не byte/RSS cap.

## Stop и failure outcomes

Stop request → safe point → один normal Runtime.sleep/save → lock released → `stopped`/STOPPED и exit0. Ответ stop не выдаёт освобождение lock до его фактического завершения. SIGINT/SIGTERM оставляют текущую непрерываемую операцию на safe boundary. Существующие foreground/lifecycle вызовы могут блокировать до своего завершения; конкретные latency гарантии проверяются в квалифицированном профиле, не обещаются для произвольного Raw.

При известной unit/foreground/recovery ошибке cleanup **не вызывает sleep/recovery повторно**. Pending/uncertain и receipts сохраняются, lock освобождается, выдаются FAILED/BUDGET_EXHAUSTED и exit1. Следующее восстановление — только при новом ручном запуске. Ошибка normal sleep/save — STOP_FAILED, не STOPPED, без второй попытки. Durable awake после ошибки не означает живой процесс; service phase и exit code имеют приоритет над Runtime ready metadata. Общей транзакции всех файлов/БД и power-loss гарантии не добавлено.

Sleep modules/jobs, auto_core, execution capabilities отвергаются этой сборкой. Нет LLM, новых источников, целей, persistent Standby, C0/R1 или продолжения F1.3b. [Решение F1.3b](../ROADMAP/ANIMA-F1.3b-Research-Conclusion-RU.md), GAP-11–13 и ограничения прежних owner acceptances сохраняются.

Код: [service.py](../../anima/service.py), [Runtime](../../anima/runtime.py), [release composition](../../anima/release_v01.py). Проверки: [Runtime boundary](../../tests/test_service_runtime.py), [control/budgets](../../tests/test_service_control.py), [lifecycle/fault/signals](../../tests/test_service_lifecycle.py).

## Зарегистрированные ограничения полной серии

На36e2a7a foreground CPU учитывается, но новые foreground commands продолжают приниматься при исчерпанном allowance. Только service admission блокируется; overshoot на серии превысил CPU одной операции (F14-AC04 FAIL). Burst/B/history128 также не прошёл p95 gate (F14-AC07 FAIL). Для точного real-time frame age нет first-byte marker (F14-AC09 BLOCKED). Это регистрация фактов, без изменения протокола/порогов или runtime; детали и все повторы в отчёте.

## R1: точные отметки кадра и граница применимости

Implementation4440fe0 добавляет `FDControl.frame_status()` — независимую копию отметок **последнего** кадра: first_byte_at/deadline_at/completed_at/accepted_at/expired_at/rejected_at/outcome/reason. Все внутренние времена — один monotonic clock. Первый byte измеряется сразу после os.read; newline/любой byte проверяется до acceptance даже внутри текущего read quantum. На deadline (>=5s) — FRAME_TIMEOUT, без нового допуска. completed_at относится к newline, accepted_at — к окончанию JSON decode. Логический expiry и фактическая регистрация отказа различаются.

Ни ServiceLoop, ни CpuWindow в R1 не изменены: модель из старой измеренной серии показывает неприемлемый рост очереди при одном admission-only CPU throttling. Real-FD timeout registration5,000102–5,000282s не проходит строгий5s wall gate; late newline acceptance исправлено. Полный профиль на4440fe0 ещё не квалифицирован. Details/матрица в разделе11 отчёта; исторические результаты36e2a7a не переносятся на R1.

## R2: раздельный бюджет по решению владельца

Наd0ff3fa служебный loop использует BackgroundCpuWindow: charge только полного scope каждой service unit, в том числе empty/failed; processor/dispatcher interfaces не меняются. Optional Runtime.service_turn(unit_context=...) оборачивает dispatcher/reconciliation/result checks; default nullcontext сохраняет прежних callers. После исчерпания100ms/1s новая unit ждёт, начатая завершается. Spanning unit целиком заряжается в ending window, overshoot ограничен её стоимостью. Предыдущий CpuWindow SELF API сохранён для совместимости, но не используется для service admission R2.

В status cpu_window_seconds/cpu_max_overshoot_seconds теперь явно относятся к background_units (scope указан в cpu_accounting); это одобренная R2 смена budget scope, не скрытая прежняя SELF статистика. Публикуются background_seconds/commands_seconds/epoch_self_seconds/process_self_seconds/other_epoch_seconds. Commands scopes охватывают handler/response/error/stop, framing и controller work относятся кother; epoch послеstartup включает shutdown, whole processSELF публикуется отдельно observer. In-progress command ещё не завершил scope. Ни command CPU, ни other не объявляются нулевыми и не включаются в enforcement background allowance. Это не общий CPU Governor/hard cap.

R2 AC09 измеряет first-byte→newline: наdeadline5s и позже frame отвергается. FRAME_TIMEOUT для incomplete остаётся явным, deadline expiry и actual rejection delay публикуются раздельно; delay не выдаётся за ранний refusal. Partial кадр во времяRuntime обслуживания проверен,42pending сохранены. Старый strictR1 wall FAIL не пересчитывается. Квоты, idle/stop/RSS/backlog limits, command FIFO, lock, failure/recovery/provenance и noLLM/default session сохранены. Полная квалификация R2 ожидает owner runs; детали/команда в разделе12 отчёта.
