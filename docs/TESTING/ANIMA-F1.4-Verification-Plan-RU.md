**Решение владельца, 06.12.2026: [F1.4.1-R2_ACCEPTED_SCOPED](ANIMA-F1.4-Service-Lifecycle-Report-RU.md#15-решение-владельца).** Принята реализация `d0ff3fae8beb7f1dd7d9004d668fec8b21bdb6f5` в утверждённой синтетической headless-области §6 R2, профили B/T. F14-AC01–12 PASS: 149 планов и восемь дополнительных замеров AC05. Записи ниже сохраняют историю до приёмки. Длительная устойчивость, desktop/Tk, произвольные нагрузки и универсальный предел размера разобранного JSON не приняты; GAP-11–13 OPEN. F1.5 и Sleep 8 МиБ требуют отдельного решения.

**AC05 supplement,06.12.2026:** [F1.4.1-R2_READY_FOR_OWNER_REVIEW](ANIMA-F1.4-Service-Lifecycle-Report-RU.md).8new graph measurements наd0ff3fa закрыли только missing AC05 metric;все12AC PASS в утверждённой области.149series не повторялась, код/observer/критерии неизменны.Исторические PARTIAL/BLOCKED/FAIL сохранены;owner acceptance не объявлена,GAP-11–13 OPEN.

**Регистрация R2,06.12.2026:** [F1.4.1-R2_PARTIAL_EVIDENCE_GAP](ANIMA-F1.4-Service-Lifecycle-Report-RU.md).149/149COMPLETED/A3consistent,3910PASS/0FAIL/0ERROR/38SKIP,R-08PASS; AC05BLOCKED из-за отсутствия отдельного parsed-JSON size measurement. Остальные11AC PASS в заявленной области; приёмка владельца не объявлена. Код/критерии/Evidence неизменны, GAP-11–13 OPEN. Исторические записи ниже сохраняют свои исходные статусы.

**F1.4.1-R2,06.12.2026:** [F1.4.1-R2_PARTIAL_AWAITING_OWNER_RUNS](ANIMA-F1.4-Service-Lifecycle-Report-RU.md). Owner-approved background budget/first-byte→newline AC09; implementationd0ff3fa,149targeted PASS, short preflight positive.149plans checked (10COMPLETED reused/139NOT_RUN). Исторические36e2a7a/4440fe0 verdict и GAP-11–13 OPEN сохранены.

**F1.4.1-R1,06.12.2026:** [F1.4.1-R1_PARTIAL_CPU_LATENCY_CONFLICT](ANIMA-F1.4-Service-Lifecycle-Report-RU.md). CPU/latency admission-only conflict по модели; CPU policy не менялась. Независимое AC09 исправление4440fe0:139targeted PASS, strict5s real-time FAIL. Полная квалификация не подготовлена; исходные AC04/07 FAIL, AC09 BLOCKED и GAP-11–13 OPEN сохранены в истории.

**Регистрация полной серии F1.4.1,06.12.2026:** [Отчёт F1.4.1](ANIMA-F1.4-Service-Lifecycle-Report-RU.md) — **F1.4.1_PARTIAL_ACCEPTANCE_GATES_FAILED**. 145/145 исполнений,3888 PASS /0 FAIL /0 ERROR /38 SKIP, отдельный R-08 PASS; F14-AC04/07 FAIL, F14-AC09 BLOCKED. Приёмка владельца не объявлена. Записи ниже о handoff/NOT_RUN сохраняют исторический момент; текущая матрица — раздел10 отчёта. Runtime, tests, configs и критерии при регистрации не менялись; GAP-11–13 OPEN.

**Последующее решение владельца в задании F1.4.1, запись06.12.2026:** I-01–I-05, профиль и точные F14-AC01–12 утверждены. [Реализация36e2a7a и короткие результаты](ANIMA-F1.4-Service-Lifecycle-Report-RU.md) имеют статус **F1.4.1_PARTIAL_AWAITING_OWNER_RUNS**; full series/R-08/full regression NOT_RUN. Пороговые значения ниже не менялись. Исходный PROPOSED/NOT_STARTED текст сохраняет момент подготовки d0679af; актуальная матрица результатов находится в отчёте, приёмки реализации пока нет.

# ANIMA — предлагаемый протокол проверки F1.4

Дата: **05.12.2026**. **PROPOSED / OWNER_DECISION_REQUIRED.** Это методика для рассмотрения, не исполняемый план и не разрешение запуска. Implementation F1.4 отсутствует; candidate SHA и frozen run plans пока нет. [Readiness](../RESEARCH/ANIMA-F1.4-Readiness-Report-RU.md), [план](../ROADMAP/ANIMA-F1.4-Implementation-Plan-RU.md), [решение F1.3b](../ROADMAP/ANIMA-F1.3b-Research-Conclusion-RU.md).

## 1. Профили и идентичность

Baseline B — принятая F1.3a `7b36cacb4715e4a275c9efd9aea31ebab45c4e85`, implementation `6d5b433473ea1ec52bf864bb551a27d719c0e412`. C0/R1 **не baseline F1.4**. Future candidate — отдельный чистый SHA после утверждения/реализации. Фиксировать whole tree и anima/config/tests/scripts/labs, Python/OS/host/UID, source registries/capability profile, corpus hash, seed131, observer hash и timing boundaries. Documentation SHA не получает результаты implementation автоматически.

Профиль **B**: обычная no-LLM release session, без Sleep, внешних действий и auto_core. Профиль **T**: существующий явно зарегистрированный typed Core fixture, durable outbox без auto_core/tools; только синтетические данные. B по умолчанию имеет пустые source registries: idle B не доказывает service backlog. Не переносить T evidence на новые реальные источники. Никакого C0/R1 кодека на новой линии.

Fresh independent instance на каждый repeat. Предлагаемые начальные истории:128 и512 событий,1 stream; report≤4096 chars, контрольный frame≤64KiB. Backlog points0/1/8/32/128 заранее admitted IDs через текущий trusted fixture; считать все extra lifecycle события отдельно. Это короткая квалификация, не обещание произвольного роста. По3 повтора ресурсных случаев; deterministic fault/clock cases — полное перечисление boundaries. Полную Raw matrix F1.2 не повторять без выявленной зависимости.

## 2. Сценарии, oracle и границы

| Сценарий | Нагрузка / исходное состояние | Объективная проверка / метрики |
| --- | --- | --- |
| Startup/reopen | Fresh и persisted128/512; отдельный процесс, pending IDs записаны заранее | Один wake/session increment на успешный startup; identity/ack/source IDs, finalized ledger/state, recovery duration/bytes/CPU/RSS; startup drain32 учесть отдельно |
| Idle B/T | После startup30s без команд, pending0;3 fresh repeats | Wait intervals/empty polls, SELF ΔCPU/wall, RSS, Raw/DB/state file changes, trace retention. Нет новых system.wake/sleep каждый tick |
| Pending без новых команд | T backlog0/1/8/32/128, producer завершён до измерения | Первичный SQL IDs/dispositions и Raw/ledger readback; pending убывает, max units/turn и wall overshoot, ack только после обработки; это **не independent arrivals** |
| Foreground и fairness |128 последовательных reports и между ними service opportunity; отдельный scripted burst до128 control frames | Offered/accepted/rejected/completed/uncertain IDs, frame buffer, stop priority, latency p50/p95/p99/max и throughput; ack producer не выдавать за open-loop |
| Частичный/плохой control | Разбиение UTF-8/JSON frame по bytes, нет newline/EOF, oversized64KiB+1, invalid JSON и invalid op | Bounded buffer до decode, явный отказ, frame deadline5s, stop/maintenance не ждут readline; без бесконечного discard/retry |
| Stop | EOF/control/SIGINT/SIGTERM на wait, до unit, между units, во время unit | t_request/t_observed/t_safe/t_saved/t_lock_released/t_exit. Stop flag не равен shutdown; после stop нет новой unit, текущая завершается согласованно |
| Ошибка/poison | Existing identity collision, fault после append/projection/ack; ошибки save/recovery | Durable pending/uncertain и receipts, no silent ack; в failed run нет повторной ошибочной unit через finally; следующий ручной reopen восстанавливает по прежним guards |
| Budget exhaustion | Fake clock/CPU/memory/disk probes, затем реальный Linux observer на owned instance | Допуск прекращается на границе, причина наблюдаема; overshoot последней unit измерен; нет удаления данных/самовольного global kill |
| Совместимость | Default session без opt-in, specialised overrides, sleep без job, existing negative recovery/provenance/agent tests | Прежние APIs/события/outputs/identity, source guards, accepted F1.2/F1.3a; отдельный R-08 и full available regression на будущем candidate |

CPU/timing обычного процесса и instrumented count/fault cases разделять. Все dispatcher calls и дополнительные lifecycle drains включать в account; измерять startup/service/shutdown отдельно и total. Для idle ограничиться read-only/compact observer, не вызывать full Runtime.snapshot/index sync/Raw scans ради измерения самого loop. Размер RAM queue/состояние фиксировать доступными текущими APIs/тестовыми spies, не менять тесты ради результатов.

## 3. Предлагаемые критерии до candidate

Статус **всех F14-AC ниже сейчас NOT_RUN**. Они предлагаются для утверждения, не меняют F1.3b AC-01–AC-11, C0 AC-06 FAIL или R1 AC-06 NOT_RUN. После утверждения сохранить criteria hash **до** implementation measurements. Отрицательный preflight — основание остановиться, не менять порог ради PASS.

| ID | Предлагаемый критерий | Обоснование / предел |
| --- | --- | --- |
| F14-AC01 | Один владелец, один startup wake; ordered lifecycle, normal stop сохраняет state и освобождает lock; no reentrancy | Прежняя session/identity semantics; STOP_FAILED не PASS |
| F14-AC02 | Unit≤1 outbox event; turn≤8 units; не начинать unit после stop/deadline100ms/CPU allowance | Меньше существующего drain32, есть safe boundary между events. Не hard timeout текущей unit; cold/stop drain32 учитываются отдельно |
| F14-AC03 | Idle poll≤1Hz; wait/control wake interval≤250ms; за30s idle нет новых Raw events/state saves после startup до stop; idle SELF CPU≤1% одного ядра | Прямой oracle отсутствия busy-loop и периодического wake. CPU fraction=ΔSELF CPU/Δmonotonic wall, не сумма system CPU. 30s — короткая диагностика, не endurance |
| F14-AC04 | Реализован cooperative SELF CPU budget100ms на1s window; исчерпание запрещает новую unit до нового окна; overshoot≤CPU последней непрерываемой операции (command или unit) и измерен | Для одного процесса/без дочерних workers, без Resource Governor. Не обещание hard CPU limit; mock windows проверяют policy независимо от скорости host |
| F14-AC05 | При квалификации128/512 SELF peak RSS≤256MiB; buffer≤64KiB+фиксированный framing overhead, максимум1 незавершённый frame/команда; retained trace/timings≤512 | RSS ориентир прежнего R-08, новая область требует утверждения/измерения. Объём materialized parsed JSON измерить отдельно; count cap не bytes cap |
| F14-AC06 | В заданном профиле p95 request→safe stop≤500ms; каждый normal startup/reopen и normal shutdown≤5s; failed shutdown отдельный FAIL |500ms из прежнего предложения F1 safe point,5s — проект инженерного бюджета, не измеренный SLO. Считать min/max; если unit медленнее — FAIL, не unsafe abort |
| F14-AC07 | Pending128 исчерпывается≤30s без новых requests; на mixed коротком corpus command p95 не хуже1,20× matched B при B≥5ms, иначе добавка≤1ms |30s согласовано с коротким диагностическим окном/CPU quota, не гарантированная скорость произвольной истории. B не имеет background route: сравнивать только общие commands, не приписывать ему service latency |
| F14-AC08 | Ни один accepted ID не потерян/не дублирован; source/Memory/provenance/effect/readback совпадают; failed unit не ack; ровно0 автоматических повторов известной failing unit после terminal failure | Event/ledger/receipt independent readback, error cleanup не запускает poison заново. Не заявлять exactly-once unacknowledged process-kill requests |
| F14-AC09 | Oversized/partial/invalid control ограничен/классифицирован; frame assembly≤5s; error/budget stop конечен; ledger/Raw не удаляются | Предлагаемый opt-in протокол сохраняет default CLI и input limits; неконтролируемых retries нет |
| F14-AC10 | Без LLM, Sleep module/jobs и auto_core; прежний default session и specialised consumers проходят; R-08 PASS отдельно | Контроль capability profile, monkeypatch/fail-if-called checks и штатный release gate, без activation новых возможностей |
| F14-AC11 | Full available regression:0 FAIL/ERROR, все SKIP и new/missing IDs объяснены относительно принятой F1.3a | Исторический baseline3831PASS/38SKIP,3869IDs. Отсутствие экспериментальных C0/R1 tests в принятой основе объясняется возвратом линии, не удалением её прежних tests |
| F14-AC12 | Exact SHA/corpus/observer/параметры/ошибки и A2/A3; предыдущие Evidence и freezes сохранены | Полные результаты всех repeats, ordinary vs instrumentation раздельно; A3 consistent не заменяет semantic/performance gate |

Численные критерии F14-AC03/05/06/07 — инженерные **предложения**, а не выводы о уже измеренной F1.4. Их основания: отсутствующий loop, текущие count/safe-point границы, прежний provisional R-08 и диагностический горизонт. Новых baseline CPU/stop данных для service loop нет; B/C0/R1 Sleep timings не используются для их доказательства. Владелец утверждает значения до candidate. Если другой эксплуатационный профиль требует иных границ, согласовать его отдельно заранее. R-08 не заменяется новым RSS/latency критерием.

## 4. Safety и условия остановки

Fresh isolated data/scratch вне Evidence; UID/owned PID и start identity зарегистрированы. До запуска≥2GiB MemAvailable и≥max(2GiB,20%) свободного диска. При недостатке прекратить допуск новых units с явным BUDGET_EXHAUSTED; сохранение state в условиях исчерпания памяти/диска не гарантировать, ошибку зарегистрировать. Мониторить журналы/Raw/SQLite и связанные файлы, SELF и всех принадлежащих пробе потомков. Предлагаемый OS safety RLIMIT_AS1GiB только для отдельного test child при подтверждённой совместимости; A2 resources={} ничего не ограничивает.

Короткие deterministic/functional steps — timeout≤60s; normal service diagnostic window30s плюс startup/shutdown, предварительный total timeout60s/case. Grace3s для остановки только owned child; forced termination не PASS graceful stop. Нагрузка/корпус не уменьшаются молча. Preflight при невозможном бюджете останавливает серию до candidate/full plans. Долгие серии/полная регрессия — самостоятельное исполнение владельцем по штатному регламенту после реализации и успешного preflight. 2h/24h — F1.5, сейчас не готовить и не запускать.

Физические8MiB F1.3b не входят ни в этот профиль, ни в разрешённые запуски. NoLLM, desktop/Tk/headless, concurrency и process crash/power-loss различать; SKIP не PASS. User data/working instance не использовать; destructive tests и новые источники не включать.

## 5. Evidence и порядок будущей проверки

Сначала утвердить проект → реализовать ограниченный candidate → зафиксировать clean SHA и до measurement frozen protocol/accounting → targeted/fault RED-GREEN и короткий matched preflight → только затем immutable A2 plans с exact B/C binding. Corpus и источники одинаковы,3 fresh repeats, чередование порядка B/C; ошибки и прерывания сохраняются. Native JUnit/stdout/artifacts/receipts и derived summary имеют отдельные hashes; тестовая scratch не входит в постоянный inventory.

Observer V3 Sleep сохраняется с прежней идентичностью и не становится observer service loop без отдельного адаптационного решения. Для F1.4 нужны monotonic process lifecycle/control/dispatch markers, /proc или resource SELF deltas, output IDs и independent SQL readback. Переиспользовать штатные APIs и короткий stage-specific probe, не строить новый universal framework. Конкретный observer и его overhead заморозить до measurements, counters не считать доказательством performance.

До реализации нельзя предоставить проверенную команду запуска отсутствующего candidate: **F1.4 full run plans NOT_PREPARED/NOT_RUN**. Нынешняя работа выполняет только короткую проверку существующих механизмов и документации, указанную в readiness. После неё остановиться до решения владельца.

## 6. Утверждённая редакция R2 — 06.12.2026

**Явное решение владельца: F1.4.1-R2_PROTOCOL_APPROVED.** Основание — задание «Раздельные бюджеты и повторная квалификация». Это изменение требований до implementation/измерений, не переоценка исторических verdict и не приёмка будущей реализации. Исходная редакция section3/hash и результаты36e2a7a/4440fe0 сохраняются; модель R1 остаётся MODEL_NOT_MEASUREMENT.

Применяется следующая effective матрица R2; заменены только AC04 и определение измерения AC09.

| ID | Критерий R2 | Граница / доказательство |
| --- | --- | --- |
| F14-AC01 | Один владелец, один startup wake; ordered lifecycle, normal stop сохраняет state и освобождает lock; no reentrancy | Прежняя session/identity semantics; STOP_FAILED не PASS |
| F14-AC02 | Unit≤1 outbox event; turn≤8 units; не начинать unit после stop/deadline100ms/CPU allowance | Меньше существующего drain32, есть safe boundary между events. Не hard timeout текущей unit; cold/stop drain32 учитываются отдельно |
| F14-AC03 | Idle poll≤1Hz; wait/control wake interval≤250ms; за30s idle нет новых Raw events/state saves после startup до stop; idle SELF CPU≤1% одного ядра | Прямой oracle отсутствия busy-loop и периодического wake. CPU fraction=ΔSELF CPU/Δmonotonic wall, не сумма system CPU. 30s — короткая диагностика, не endurance |
| F14-AC04 | Background unit CPU budget100ms/1s: запрещён допуск следующей unit после исчерпания; начатая unit заканчивается; overshoot≤CPU последней unit, включая переход окна | Foreground/control/startup/shutdown CPU не заряжаются в этот budget; они измеряются отдельно, общий SELF CPU также публикуется. Полная стоимость unit включает dispatcher/reconciliation/проверки результата; новая единица не маскируется переименованием. |
| F14-AC05 | При квалификации128/512 SELF peak RSS≤256MiB; buffer≤64KiB+фиксированный framing overhead, максимум1 незавершённый frame/команда; retained trace/timings≤512 | RSS ориентир прежнего R-08, новая область требует утверждения/измерения. Объём materialized parsed JSON измерить отдельно; count cap не bytes cap |
| F14-AC06 | В заданном профиле p95 request→safe stop≤500ms; каждый normal startup/reopen и normal shutdown≤5s; failed shutdown отдельный FAIL |500ms из прежнего предложения F1 safe point,5s — проект инженерного бюджета, не измеренный SLO. Считать min/max; если unit медленнее — FAIL, не unsafe abort |
| F14-AC07 | Pending128 исчерпывается≤30s без новых requests; на mixed коротком corpus command p95 не хуже1,20× matched B при B≥5ms, иначе добавка≤1ms |30s согласовано с коротким диагностическим окном/CPU quota, не гарантированная скорость произвольной истории. B не имеет background route: сравнивать только общие commands, не приписывать ему service latency |
| F14-AC08 | Ни один accepted ID не потерян/не дублирован; source/Memory/provenance/effect/readback совпадают; failed unit не ack; ровно0 автоматических повторов известной failing unit после terminal failure | Event/ledger/receipt independent readback, error cleanup не запускает poison заново. Не заявлять exactly-once unacknowledged process-kill requests |
| F14-AC09 | Assembly от первого прочитанного byte до чтения newline: завершённый на deadline5s или позже frame отвергается; incomplete frame даёт явный FRAME_TIMEOUT | First/deadline/newline/accepted/rejected — один monotonic clock. Expiry=deadline не равен фактическому reject; delay после deadline публикуется без округления/скрытия. Partial frame во время Runtime service проверяется отдельно; остальные size/UTF8/JSON/finiteness/data guards сохраняются. |
| F14-AC10 | Без LLM, Sleep module/jobs и auto_core; прежний default session и specialised consumers проходят; R-08 PASS отдельно | Контроль capability profile, monkeypatch/fail-if-called checks и штатный release gate, без activation новых возможностей |
| F14-AC11 | Full available regression:0 FAIL/ERROR, все SKIP и new/missing IDs объяснены относительно принятой F1.3a | Исторический baseline3831PASS/38SKIP,3869IDs. Отсутствие экспериментальных C0/R1 tests в принятой основе объясняется возвратом линии, не удалением её прежних tests |
| F14-AC12 | Exact SHA/corpus/observer/параметры/ошибки и A2/A3; предыдущие Evidence и freezes сохранены | Полные результаты всех repeats, ordinary vs instrumentation раздельно; A3 consistent не заменяет semantic/performance gate |

Aggregation/latency: nearest-rank ceil(q*n)-1, median трёх отдельных p95; burst/B/history128 включает все128report commands и ожидание в очереди. B/R2 fresh pairs, один versioned observer, чередование порядка. Предел1,20×B приB≥5ms, иначе+1ms; backlog128≤30s, idle CPU≤1%, RSS≤256MiB, stop p95≤500ms/startup-shutdown≤5s, прочие пределы не меняются. Нельзя вычитать очередь, отказывать от валидных команд или выбирать удачный repeat.

CPU accounting R2: charge только фактических unit scopes, полная стоимость каждой начатой unit, в том числе empty/failed. На завершении spanning unit полная стоимость консервативно относится к ending window; эта стоимость допускает только одну завершаемую unit сверх100ms. До следующей unit обязательна проверка. Command CPU — свой scope, control/политика/другая работа показываются как other epoch CPU, startup/shutdown по отдельным markers, process SELF — независимый полный показатель. Не hard CPU/RAM cap, не Resource Governor.

Сначала targeted/RED-GREEN и short exact-SHA preflight. Отрицательный preflight сохраняется, дальнейшая квалификация не готовится. Только положительный позволяет immutable owner plans затронутых групп, отдельного R-08 и full regression. Старая145series не повторяется. Новые run IDs, scratch вне Evidence, A2/A3, corpus/observer/criteria hashes до measurement. F1.5/Sleep8MiB/M/A/C исключены; GAP-11–13 OPEN.

Frozen R2 revision SHA-256 (section6 до этой строки): `0c64f9fd909a94c1eb2c78194db5cfb7f857a967a98e8dfa6885e92726827113`.
