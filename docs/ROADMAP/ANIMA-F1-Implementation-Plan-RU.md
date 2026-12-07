**07.12.2026 · F1_ACCEPTED_SCOPED.** Владелец принял [фундаментальный этап](../TESTING/ANIMA-F1-Completion-Report-RU.md) в установленной области. [A1.0 — подготовка наблюдения CPU и RAM](../RESEARCH/ANIMA-A1.0-Linux-Readiness-Report-RU.md) принята владельцем (A1.0_ACCEPTED). [A1.1 — реализация и короткие проверки](../TESTING/ANIMA-A1.1-Linux-Observation-Report-RU.md) принята владельцем как A1.1_ACCEPTED_SCOPED. Технический FAIL задержки сохраняется. [Подготовка A1.2.0](../RESEARCH/ANIMA-A1.2-Readiness-Report-RU.md) принята владельцем (A1.2.0_ACCEPTED). [A1.2.1](../TESTING/ANIMA-A1.2.1-Process-Self-Observation-Report-RU.md) квалифицирована с техническим статусом A1.2.1_PARTIAL_RESOURCE_GATE_FAILED: три командных latency gate FAIL, readers/R-08/regression PASS. Регистрация готова к решению владельца (A1.2.1_QUALIFICATION_READY_FOR_OWNER_REVIEW); приёмка A1.2.1 не объявлена. Ниже сохранена история этапов.

**F1.5,06.12.2026: F1.5_2H_READY_FOR_OWNER_REVIEW.** [Регистрация2ч и матрица](../RESEARCH/ANIMA-F1.5-Endurance-Readiness-Report-RU.md). F15-AC01–09 PASS,240/240commands,0errors/uncertain,24eligiblep95≤100ms,firststatus112,350ms≤200.2чcompleted,не повторять старые launcher commands ниже;они исторические.24ч NOT_GRANTED/NOT_RUN,требует owner decision/observer review. Runtime/criteria unchanged,GAP-11–13 OPEN,F1.6 не начат.

**F1.5, 06.12.2026: F1.5_PILOT60_PASS_AWAITING_OWNER_2H_RUN.** [Протокол v2](../TESTING/ANIMA-F1.5-Endurance-Verification-Plan-RU.md) утверждён владельцем до нового60с пилота;[результаты и одна команда2ч](../RESEARCH/ANIMA-F1.5-Endurance-Readiness-Report-RU.md). Status109,341ms≤200/report39,399ms≤100;32startup+96service,pending0до30с,readback/reopen PASS,A3CONSISTENT.7200с plan PREPARED/NOT_RUN,24чпослеегоразбора. Предыдущие записи ниже исторические;R2 неизменён,GAP-11–13 OPEN,F1.6 не начат.

**F1.5, 06.12.2026: подготовка выполнена, длительные испытания не разрешены.** [Протокол](../TESTING/ANIMA-F1.5-Endurance-Verification-Plan-RU.md) и [пилот](../RESEARCH/ANIMA-F1.5-Endurance-Readiness-Report-RU.md) представлены владельцу;допуск2ч требует решения по draft latency. Принятая F1.4.1-R2/GAP-11–13 не пересматриваются;F1.6 не начат.

**Решение владельца, 06.12.2026: [F1.4.1-R2_ACCEPTED_SCOPED](../TESTING/ANIMA-F1.4-Service-Lifecycle-Report-RU.md#15-решение-владельца).** Принята реализация `d0ff3fae8beb7f1dd7d9004d668fec8b21bdb6f5` в утверждённой синтетической headless-области §6 R2, профили B/T. F14-AC01–12 PASS: 149 планов и восемь дополнительных замеров AC05. Записи ниже сохраняют историю до приёмки. Длительная устойчивость, desktop/Tk, произвольные нагрузки и универсальный предел размера разобранного JSON не приняты; GAP-11–13 OPEN. F1.5 и Sleep 8 МиБ требуют отдельного решения.

**AC05 supplement,06.12.2026:** [F1.4.1-R2_READY_FOR_OWNER_REVIEW](../TESTING/ANIMA-F1.4-Service-Lifecycle-Report-RU.md).8new graph measurements наd0ff3fa закрыли только missing AC05 metric;все12AC PASS в утверждённой области.149series не повторялась, код/observer/критерии неизменны.Исторические PARTIAL/BLOCKED/FAIL сохранены;owner acceptance не объявлена,GAP-11–13 OPEN.

**Регистрация R2,06.12.2026:** [F1.4.1-R2_PARTIAL_EVIDENCE_GAP](../TESTING/ANIMA-F1.4-Service-Lifecycle-Report-RU.md).149/149COMPLETED/A3consistent,3910PASS/0FAIL/0ERROR/38SKIP,R-08PASS; AC05BLOCKED из-за отсутствия отдельного parsed-JSON size measurement. Остальные11AC PASS в заявленной области; приёмка владельца не объявлена. Код/критерии/Evidence неизменны, GAP-11–13 OPEN. Исторические записи ниже сохраняют свои исходные статусы.

**F1.4.1-R2,06.12.2026:** [F1.4.1-R2_PARTIAL_AWAITING_OWNER_RUNS](../TESTING/ANIMA-F1.4-Service-Lifecycle-Report-RU.md). Owner-approved background budget/first-byte→newline AC09; implementationd0ff3fa,149targeted PASS, short preflight positive.149plans checked (10COMPLETED reused/139NOT_RUN). Исторические36e2a7a/4440fe0 verdict и GAP-11–13 OPEN сохранены.

**F1.4.1-R1,06.12.2026:** [F1.4.1-R1_PARTIAL_CPU_LATENCY_CONFLICT](../TESTING/ANIMA-F1.4-Service-Lifecycle-Report-RU.md). CPU/latency admission-only conflict по модели; CPU policy не менялась. Независимое AC09 исправление4440fe0:139targeted PASS, strict5s real-time FAIL. Полная квалификация не подготовлена; исходные AC04/07 FAIL, AC09 BLOCKED и GAP-11–13 OPEN сохранены в истории.

**Регистрация полной серии F1.4.1,06.12.2026:** [Отчёт F1.4.1](../TESTING/ANIMA-F1.4-Service-Lifecycle-Report-RU.md) — **F1.4.1_PARTIAL_ACCEPTANCE_GATES_FAILED**. 145/145 исполнений,3888 PASS /0 FAIL /0 ERROR /38 SKIP, отдельный R-08 PASS; F14-AC04/07 FAIL, F14-AC09 BLOCKED. Приёмка владельца не объявлена. Записи ниже о handoff/NOT_RUN сохраняют исторический момент; текущая матрица — раздел10 отчёта. Runtime, tests, configs и критерии при регистрации не менялись; GAP-11–13 OPEN.

**06.12.2026 — актуальная работа:** [F1.4.1 service lifecycle](../TESTING/ANIMA-F1.4-Service-Lifecycle-Report-RU.md) реализован по отдельному заданию; partial awaiting owner runs. Утверждены только минимальный профиль и его критерии, не остальные предложения F1 ниже.

**Текущее состояние 05.12.2026:** [F1.3b завершён как исследование, реализация отложена](ANIMA-F1.3b-Research-Conclusion-RU.md). Принятая линия восстановлена от F1.3a без C0/R1. [Новый проект F1.4](ANIMA-F1.4-Implementation-Plan-RU.md) требует решения владельца; подготовка F1.4.0_READY_FOR_OWNER_REVIEW не разрешает код. Текст ниже сохраняет предложения F1.0 и исторические статусы их момента.

# ANIMA — F1: предлагаемый план реализации

**Дата:** 04.12.2026. **Статус:** PROPOSED, для рассмотрения владельцем. Подготовка F1.0 завершена на исходном `a9057af371a2174685ae337817ca863951f37c3e`; runtime, tests, configs и контракты не менялись. Это не утверждённая архитектура и не разрешение реализации F1.1–F1.6. Имена пакетов ниже — предложения внутри F1, не объявление выполненных подэтапов.

Основания: [диагностический отчёт](../RESEARCH/ANIMA-F1-Readiness-Report-RU.md), [предлагаемый протокол](../TESTING/ANIMA-F1-Verification-Plan-RU.md), [канонический roadmap](../roadmap.md), [принятый F0](../TESTING/ANIMA-F0-Completion-Report-RU.md). Утверждённая концепция и выбранный baseline не пересматриваются. Конкретные исправления допускаются только отдельным заданием после рассмотрения этих документов.

**Последующее отдельное решение04.12.2026:** F1.1 принят; разрешён только [F1.2 Raw association candidate](../TESTING/ANIMA-F1.2-Raw-Optimization-Report-RU.md), с call-local byte verification/legacy fallback и неизменными contracts. Это не утверждение всего предложенного ниже F1 плана; full matrix/regression F1.2 NOT_RUN, F1.3 не начат.

## 1. Порядок и основания приоритетов

| Приоритет | Пакет предложения | Основание / ожидаемое решение |
| --- | --- | --- |
| P0 | Идентифицируемый исполняемый профиль и измерения | Сейчас B не является автономным service loop, S не подключён к B. До оптимизации надо определить обязательные функции, ack границу и observer; короткие базовые измерения уже доступны |
| P1 | Устранение горячих полных чтений Raw с сохранением guards | GAP-13: статические callers и median2 full loads/event в tiny profiler. Сначала сравнение cold/warm и размеров, затем минимальный путь через существующие locator/index APIs |
| P1 | Ограничение промежуточных Sleep данных | GAP-12: полный fragment prefix в checkpoints и история всех prefixes при постоянном output. Подтверждено4/16/64 chunks; нужна совместимость checkpoint/resume, а не новая семантическая память |
| P1 | Ограничение диагностической истории | GAP-11: trace/timings списки, рост51→195 и17→65 при16→64 reports. Минимальное retention/snapshot решение после определения нужных наблюдений |
| P2 | Кооперативное обслуживание и наблюдаемая перегрузка | GAP-11/H01/H13: нет Standby/service schedule/общего budget. Выбрать минимальную композицию и per-boundary quotas по измерениям; универсальный Resource Governor пока не обоснован |
| P2 | Восстановление и staged duration gates | Существующие guards/recovery сохранить; проверить acknowledged invariants, process crash, затем2h и24h. Новых аварий в короткой выборке не найдено; не обещать power-loss/worker transfer |

Численный выигрыш/целевой capacity не обещаются. P1 пакеты не требуют немедленного массового рефакторинга: сначала достаточный baseline из протокола, затем один ограниченный diff с сравнением на тех же данных. Параллельные изменения затруднят причинную оценку. Полное закрытие GAP не заявляется малым probe.

## 2. Пакет: профиль и минимальная измерительная подготовка

**Проблема и доказательство.** Release B вызывает wake, последовательно обслуживает stdin и sleep при завершении; build_core не подключает SleepRuntimeIntegration или обязательный LLM. A2 поддерживает process lifecycle и generic/JUnit, но не timed open-loop workload и aggregate caps. SELF RSS не покрывает совокупные процессы. Поэтому нельзя сразу назвать существующий endpoint непрерывно функционирующей системой и запустить достоверный суточный mixed gate.

**Компоненты.** Существующие release/session fixture, Sleep integration fixture, `scripts.run_core_endurance_gate`, Memory/Sleep benchmarks, A2/A3, внешние `/proc`/time инструменты. Runtime на первом измерительном шаге не менять.

**Минимальное предложение.** Утвердить раздельные B/S/T profiles, обязательный минимум, моменты ack/stop/recovery; добавить только недостающие workload/measurement options к пригодному существующему исполнителю или небольшой адаптер его API. Нужны versioned fixed schedule, seed/corpus hash, offered/acked ledger, monotonic times и owned PID/PGID observer. До кода инфраструктуры представить его ограниченный diff/scope владельцу. Не превращать конечный T gate в скрытый универсальный workflow engine.

**Альтернативы.** Сначала только имеющиеся конечные diagnostics — достаточно для Raw/Sleep baseline, недостаточно для2h/24h. Наблюдение ручным ps не даёт полноты ledger и воспроизводимости. Новый scheduler/daemon/test framework избыточен.

**Риски и зависимости.** Observer overhead/coordinated omission, неправильная attribution дочерних процессов, источник нагрузки сам становится bottleneck; unsupported CPU/RAM ceilings нельзя маскировать. Нужны frozen profile/пороги и short safety preflight. Изолированные data/scratch вне Evidence, один writer, никакого рабочего пользовательского root.

**Проверка.** Точное расписание/счётчики совпадают с external oracle; stop/timeout сохраняют частичные результаты; foreign PID не затрагивается; A2 SHA binding и A3 source inventory CONSISTENT, generic UNKNOWN сохранён. Повтор3 short runs одинакового corpus; затем отдельное разрешение длинного gate. Этот пакет не реализован в F1.0.

## 3. Пакет: Raw hot path и холодное восстановление

**Проблема и доказательство.** GAP-13: EventLog.load_events создаёт полный список+seen IDs; coordinator `_require_raw_event`/recover, MemoryProcessor._best_candidate, dispatcher guard и TextSourceReader обращаются к полной истории. Candidate limits не ограничивают материализацию Raw. Наблюдались64/256 loader calls при32/128 events. EventRetrieval уже имеет locators/digests/incremental sync, но prefix hash при append/reopen также имеет растущую цену.

**Компоненты.** EventLog, EventProcessingCoordinator, MemoryProcessor, CoreDispatcher, EventRetrieval/ProvenanceResolver; позднее TextSourceReader. Менять callers по одному, начиная с измеренного per-event пути.

**Минимальное предложение.** Измерить bytes/callers на128/512/2048 history, разделить cold initial validation и повторные point reads. Переиспользовать существующие index/locator API для bounded evidence lookup там, где обеспечивается прежняя source identity и актуальность. Полную recovery validation при необходимости читать streaming/batches; исключить ненужные повторные полные dict только при доказанной эквивалентности. Не считать cache без invalidation или одной проверки размера достаточным guard.

**Альтернативы.** Сохранить полную проверку, уменьшив частоту только с явным контрактом; streaming full scan уменьшает RAM, не total time. Новое второе canonical хранилище Raw/массовая миграция не требуются. Отключить conflict/digest guards недопустимо.

**Риски и зависимости.** Torn tail, replacement/truncate, ID conflict, stale index, concurrent source change и integrity checks после restart. Если оптимизация меняет контракт доверия/ownership/index format, требуется отдельный ADR/миграционный план и решение до кода. Raw остаётся источником evidence; не превращать индекс в источник истинности без основания.

**Проверка.** Existing event processing/retrieval/provenance/Core negative tests + тот же readback после rollback/restart; отказ на source_changed/torn tail/finalized owner mismatch; output/Memory/provenance совпадают baseline. Counts full loads/bytes, peak RSS и cold/warm latency сравнить paired repeats. Снижение одного счётчика без integrity parity не PASS; целевой процент оптимизации пока не определён из-за малого baseline.

## 4. Пакет: ограниченные промежуточные Sleep данные

**Проблема и доказательство.** GAP-12: `_process_chunk` копирует/накапливает все fragments; `_finalize` только потом dedup/sort/caps. SleepStore сохраняет каждый полный checkpoint. Probe при output256 chars/2 items: latest JSON816→12390 B, сумма checkpoint chars2127→404286,4→64 chunks. Ограничен итог, не рабочее состояние; большое OOM/реальная disk exhaustion не воспроизводились.

**Компоненты.** TextConsolidationProcessor, checkpoint payload/store, executor/recovery и observability. Это техническая реализация действующей консолидации, не новая политика смысла, забывания или acquisition M1.

**Минимальное предложение.** После размерного baseline подготовить bounded representation intermediate state с прежним deterministic output/order/dedup/provenance. Сначала доказать, какая часть state нужна для эквивалентного finalize; затем выбрать вариант. Возможны ссылка на incremental staging в существующей SQLite с bounded processing или доказанно эквивалентный streaming selection. Историю checkpoints сокращать/компактировать только после определения recovery/audit обязательств, versioned format и миграционного решения владельца. Raw и первичные Evidence не удалять.

**Альтернативы.** Более мелкие chunks ограничивают один вызов, но не весь prefix/history; это самостоятельное решение GAP-12 не даёт. Наивный truncate/top-K может изменить dedup/order/provenance — без доказательства эквивалентности отклонить. Хранить всё в RAM при большем лимите не решает неограниченный рост. Новый semantic compressor/архивный движок вне scope.

**Риски и зависимости.** Воспроизводимость resume, старые checkpoint payloads, orphan staging, atomic commit/result/effect binding, key identity, interrupted migration, semantic drift. Любое изменение формата/контракта сначала ADR/migration/approval. Выбор архитектуры не сделан этим планом.

**Проверка.** Чанки4/16/64/256 с физическим Raw, разные chunk sizes, duplicates/order/caps, interrupted/resumed==uninterrupted output+provenance; source hashes неизменны, keyed effect однократен. Показать размер рабочего state/checkpoint/history и cumulative writes по измерению. Окончательный slope/retention bound задавать после выбора и доказательства структуры; нынешние small probes недостаточны для порога. Resume не должен повторять committed chunks.

## 5. Пакет: диагностическая история

**Проблема и доказательство.** GAP-11: DiagnosticTrace._entries и DiagnosticMetrics._timings без автоматического retention bound (явный clear() есть, B его автоматически не вызывает); snapshots копируют всё; в B рост пропорционален числу calls. Это подтверждённый механизм удержания записей, ещё не воспроизведённый OOM/memory leak.

**Компоненты.** DiagnosticTrace, DiagnosticMetrics, их snapshot consumers и tests. Постоянные Raw/Memory/ledger и Evidence не затрагивать.

**Минимальное предложение.** Согласовать хранение total counters плюс ограниченную последнюю diagnostic window; выдавать retention limit/evicted count/coverage в snapshot. Подбирать размер окна после observer baseline, без скрытой смены defaults. При необходимости внешний экспорт закрытых snapshots через существующий runner. Разделить bounded оперативные diagnostics и первичные результаты gate.

**Альтернативы.** Отключение всей диагностики уменьшает память ценой ненаблюдаемости; безусловная запись каждого record в новый журнал переносит проблему на диск. Универсальная logging subsystem пока не нужна.

**Риски и зависимости.** Потребители ожидают полный список/порядок, точность quantiles и trace причинности; изменение observable contract требует согласования и tests. Summary успешных calls не должен скрывать failures. Определить, какие счётчики монотонны и что означает eviction.

**Проверка.** Long operation count при fixed window не увеличивает resident diagnostic count; totals/evictions/coverage корректны, потребители не ломаются. Контрактные negative cases и paired RSS/time measurements; никаких ретроспективных удалений Evidence. Доказательство bounded diagnostics не означает bounded всего Runtime.

## 6. Пакет: обслуживание, состояния и перегрузка

**Проблема и доказательство.** GAP-11/H01/H13: нет Standby как runtime state и обязательного periodic service loop; Sleep opt-in/job activation явная, durable Core outbox обслуживается при entries. EventBus без cap, Runtime дренирует до пустоты; Sleep budgets действуют на safe points, не hard resource limits. Реальная starvation под mixed load пока не подтверждена.

**Компоненты.** Сборка Runtime/Core/Sleep, lifecycle entry points, dispatcher/producer admission, existing per-call/per-job budgets. Полномочия, источники и семантические контракты памяти не расширять.

**Минимальное предложение.** После исходных измерений определить meaning Active/Standby/Sleep, обязательные функции и переходы; предпочесть кооперативную композицию существующих entry points с ограниченным объёмом за turn. Явно определить выбор/реактивацию Sleep jobs и recovery priority. Если burst показывает накопление, предложить bound/admission response на существующей границе producer/queue с наблюдаемыми offered/accepted/rejected/pending; не вводить silent drop. Нужен отдельный контракт/решение владельца до изменения Runtime, поэтому сейчас только предложение.

**Альтернативы.** Оставить B как синхронный endpoint и определить его ограниченный service profile; не выдавать это за автономный Active/Standby. Несколько процессов/threads и единый Resource Governor возможны только при новых измерениях/обосновании: сейчас они добавляют ownership/race риски. Транспортный pipe backpressure сам по себе не global resource policy.

**Риски и зависимости.** Reentrancy/races, порядок событий, starvation, новая семантика stop/wake, compatibility sessions, busy-loop, cooperative chunk дольше deadline. Сначала P0/Raw/Sleep measurements и approved lifecycle contracts. OS ceilings — отдельная проверка delegated ownership, не изменение desktop cgroup и не ложная возможность A2.

**Проверка.** Fixed mixed workload из протокола, deterministic transition tests, bounded backlog на заявленном profile и безопасный measurable отказ сверх admission bound; минимальные функции/no-LLM сохраняются. Safe-point≤500ms и другие пороги пока предложения. Не закрывать GAP-11 одним cap коллекции без aggregate измерений.

## 7. Пакет: восстановление и допуск к длительности

**Проблема и доказательство.** Существуют atomic Memory claims/rollback, state reconciliation, finalized guards, checkpoint recovery и cooperative flock. F0 SIGKILL и F1 short reopen дают узкие положительные результаты. Нет доказанной общей JSONL/SQLite/state atomicity/power-loss устойчивости/автоматического restart scheduler. Нового функционального дефекта в выполненных14 tests не найдено.

**Компоненты.** Существующие release/recovery/Sleep fault tests, snapshot utility, A2/A3, readback. Без обнаруженного дефекта preventive переписывание Identity/store не обосновано.

**Минимальное предложение.** Дополнить измерительную матрицу точными ack/fault boundaries, end-to-end readback и duration gates. Если выявится нарушение, локализовать его отдельным minimal reproduction и представить исправление в новом scope; не включать заранее произвольные изменения durability. Использовать остановленные snapshot copies/manifest verification.

**Альтернативы.** SIGKILL достаточно для process crash, не для power-loss; destructive disk tests здесь не нужны. Общая транзакционная миграция всех хранилищ без дефекта/обоснования чрезмерна. Reconnect/distribution не вводить в F1 вместо local recovery.

**Риски и зависимости.** Unacked request неопределён, client retry может создать новое событие; fake failure injection отличается от настоящего kill. Требуются P0 observer и согласованные invariants; raw partial/error не превращать в PASS. Сначала short baseline/candidate, затем2h, затем24h самостоятельными процессами с новыми IDs.

**Проверка.** Exact ack IDs/identity/ledger/effect keys, readback/source integrity, recovery latency и corruption fail-closed; все skips обоснованы, полный отрицательный результат сохранён. Финальное F1 решение по заявленному profile и фактическим измерениям, не только количеству тестов. H01/H13 остаются ограничены проверенной областью, H12/transfer/сознание не доказываются.

## 8. Решения до следующего задания

Владельцу предлагается рассмотреть профиль обязательных функций и предварительные пороги протокола, затем разрешить ограниченную измерительную подготовку P0 и размерные baseline. Выбор способа bounded checkpoints/retention, lifecycle contract и Raw guard оптимизаций сделать после этих данных и до соответствующего кода. Никакая предложенная подсистема, формат, количественный SLO или новый default не считается уже принятым.

Оценка готовности: **готово к рассмотрению F1.0 и исходным коротким измерениям**, полная timed mixed верификация требует обозначенной подготовки. F0 принят владельцем в headless scope, отрицательные R945c/E и desktop/Tk ограничения сохранены. Development Console, Pi, обучение весов, самостоятельные инструменты, A/M/C направления и реализация F1.1–F1.6 не начаты. После фиксации/передачи этой документации работа останавливается.
