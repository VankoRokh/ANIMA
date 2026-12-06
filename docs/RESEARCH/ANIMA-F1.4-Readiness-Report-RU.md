**Решение владельца, 06.12.2026: [F1.4.1-R2_ACCEPTED_SCOPED](../TESTING/ANIMA-F1.4-Service-Lifecycle-Report-RU.md#15-решение-владельца).** Принята реализация `d0ff3fae8beb7f1dd7d9004d668fec8b21bdb6f5` в утверждённой синтетической headless-области §6 R2, профили B/T. F14-AC01–12 PASS: 149 планов и восемь дополнительных замеров AC05. Записи ниже сохраняют историю до приёмки. Длительная устойчивость, desktop/Tk, произвольные нагрузки и универсальный предел размера разобранного JSON не приняты; GAP-11–13 OPEN. F1.5 и Sleep 8 МиБ требуют отдельного решения.

**AC05 supplement,06.12.2026:** [F1.4.1-R2_READY_FOR_OWNER_REVIEW](../TESTING/ANIMA-F1.4-Service-Lifecycle-Report-RU.md).8new graph measurements наd0ff3fa закрыли только missing AC05 metric;все12AC PASS в утверждённой области.149series не повторялась, код/observer/критерии неизменны.Исторические PARTIAL/BLOCKED/FAIL сохранены;owner acceptance не объявлена,GAP-11–13 OPEN.

**Регистрация R2,06.12.2026:** [F1.4.1-R2_PARTIAL_EVIDENCE_GAP](../TESTING/ANIMA-F1.4-Service-Lifecycle-Report-RU.md).149/149COMPLETED/A3consistent,3910PASS/0FAIL/0ERROR/38SKIP,R-08PASS; AC05BLOCKED из-за отсутствия отдельного parsed-JSON size measurement. Остальные11AC PASS в заявленной области; приёмка владельца не объявлена. Код/критерии/Evidence неизменны, GAP-11–13 OPEN. Исторические записи ниже сохраняют свои исходные статусы.

**F1.4.1-R2,06.12.2026:** [F1.4.1-R2_PARTIAL_AWAITING_OWNER_RUNS](../TESTING/ANIMA-F1.4-Service-Lifecycle-Report-RU.md). Owner-approved background budget/first-byte→newline AC09; implementationd0ff3fa,149targeted PASS, short preflight positive.149plans checked (10COMPLETED reused/139NOT_RUN). Исторические36e2a7a/4440fe0 verdict и GAP-11–13 OPEN сохранены.

**F1.4.1-R1,06.12.2026:** [F1.4.1-R1_PARTIAL_CPU_LATENCY_CONFLICT](../TESTING/ANIMA-F1.4-Service-Lifecycle-Report-RU.md). CPU/latency admission-only conflict по модели; CPU policy не менялась. Независимое AC09 исправление4440fe0:139targeted PASS, strict5s real-time FAIL. Полная квалификация не подготовлена; исходные AC04/07 FAIL, AC09 BLOCKED и GAP-11–13 OPEN сохранены в истории.

**Регистрация полной серии F1.4.1,06.12.2026:** [Отчёт F1.4.1](../TESTING/ANIMA-F1.4-Service-Lifecycle-Report-RU.md) — **F1.4.1_PARTIAL_ACCEPTANCE_GATES_FAILED**. 145/145 исполнений,3888 PASS /0 FAIL /0 ERROR /38 SKIP, отдельный R-08 PASS; F14-AC04/07 FAIL, F14-AC09 BLOCKED. Приёмка владельца не объявлена. Записи ниже о handoff/NOT_RUN сохраняют исторический момент; текущая матрица — раздел10 отчёта. Runtime, tests, configs и критерии при регистрации не менялись; GAP-11–13 OPEN.

**Последующая работа06.12.2026:** владелец разрешил реализацию F1.4.1. [Текущий implementation36e2a7a и отчёт](../TESTING/ANIMA-F1.4-Service-Lifecycle-Report-RU.md) имеют статус F1.4.1_PARTIAL_AWAITING_OWNER_RUNS; прежняя readiness ниже сохраняет исходный snapshot/наблюдения, не текущие результаты qualification.

# ANIMA — F1.4.0: подготовка непрерывного обслуживания

Дата: **05.12.2026**. Статус подготовки: **F1.4.0_READY_FOR_OWNER_REVIEW**. Продуктовая реализация F1.4 не начата. Проект предлагаемого профиля требует отдельного утверждения владельцем.

## 1. Основа и объём работы

Ветка `codex/anima-f1-4-readiness` создана непосредственно от `7b36cacb4715e4a275c9efd9aea31ebab45c4e85`, принятой F1.3a с implementation `6d5b433473ea1ec52bf864bb551a27d719c0e412`. Входное дерево чистое; `anima/config/tests/scripts/labs` совпадают с принятой implementation. C0/R1-A не переносились, их branches/snapshots сохранены. [Решение F1.3b](../ROADMAP/ANIMA-F1.3b-Research-Conclusion-RU.md) фиксирует F1.3b_RESEARCH_COMPLETED_IMPLEMENTATION_DEFERRED, отрицательные результаты и передачу требований M1.

Изучены код на этой основе, [F1 readiness](ANIMA-F1-Readiness-Report-RU.md), [пакет обслуживания F1](../ROADMAP/ANIMA-F1-Implementation-Plan-RU.md), [концепция](../ARCHITECTURE/ANIMA-Concept-2026-12-03-RU-rev2.md) и [исходный утверждённый roadmap](../ROADMAP/ANIMA-Roadmap-and-Working-Plan-2026-12-04-RU.md). Название F1.4 теперь относится к этому подготовительному пакету; отдельная ранее утверждённая реализация F1.4 в репозитории не обнаружена. Прежние предложения F1.0 не считаются уже утверждённым service contract.

## 2. Фактическая карта lifecycle и служб

| Компонент | Что есть фактически | Возможность / ограничение для обслуживания |
| --- | --- | --- |
| [AnimaState](../../anima/core/state.py) | created/awake/sleeping; wake увеличивает session, sleep сохраняет status; atomic temp+fsync+replace JSON | Нет Standby. Повторять wake/sleep на каждом tick нельзя: это новые lifecycle events/session, не idle polling |
| [Runtime](../../anima/runtime.py) | Синхронные wake/user_input/sleep; recovery на входе; legacy EventBus дренируется до пустоты | Постоянного service loop нет. `_process_events` не bounded по очереди; один request способен блокировать stop |
| [Core dispatcher](../../anima/core/dispatch.py) | Durable outbox, `drain(max_events=32)`, idempotent downstream/ack, no tools/LLM | Пригоден для конечной единицы обслуживания. Count bound не ограничивает стоимость Raw/history на событие; runtime counter reconcile должен сохраняться |
| [CoreAssembly](../../anima/core/assembly.py) | `build_core` не вызывает wake, caller владеет lifecycle; Core ingress optional | Обычный build_core без registries не имеет core_events. Нельзя обещать полезную outbox-службу там, где её нет |
| [Release session](../../anima/release_v01.py) | Уже живой один interpreter: lock/open/wake → stdin commands → sleep в finally; default core registries пусты, auto_core=False, retrieval=True | Имеется постоянная сессия, но блокирующий `for line in stdin` не обслуживает backlog по времени. Default outbox может быть пустым; источники не придумываются |
| [EventBus](../../anima/core/event_bus.py) | RAM list, append/pop(0), без cap | Нельзя включить независимых бесконтрольных producers и обещать bounded RAM. Минимальный профиль — один последовательный владелец |
| [Sleep integration](../../anima/sleep/runtime_integration.py) | Явный active job, max_new_chunks, pause/wake/recovery, terminal statuses | Не включён в build_core. Active job ID в RAM; полная реактивация/selection не автономный scheduler |
| [Sleep budgets](../../anima/sleep/observability.py) | Chunks/cost/elapsed limits на safe points, progress/resource snapshots | Не hard CPU/RAM cap; один chunk/finalize может превышать wall budget; snapshots могут читать всю историю |
| [CoreAutonomy](../../anima/core/autonomy.py) | Opt-in bounded synchronous scheduler целей и зарегистрированных действий | Это другой механизм: обслуживание не должно включать auto_core, tools или создание целей |
| [InternalStateRuntime](../../anima/internal_state/runtime_integration.py) | Явные time evaluation/goal/recovery calls | Наличие метода не разрешает периодически создавать сигналы/цели. Не включать в service round без самостоятельного требования |
| [Diagnostics](../../anima/diagnostics/metrics.py) | Retention F1.3a по 512; counters/evictions/coverage/clear; timings успешных operations | Count cap не byte/RSS cap. Ошибки не включены в прежние timings. Runtime.snapshot читает Memory/internal state, это не заведомо постоянная стоимость heartbeat |

**Зависимость от живого Runtime:** только владелец сессии может безопасно обслуживать in-memory EventBus/текущую session и reconciled state. Durable Core outbox переживает закрытие процесса, но сам не работает. Storage и recovery не нуждаются в постоянно открытом Python объекте для сохранности committed данных; для выполнения им нужны явные вызовы. Нет общего background daemon или доказанного автоматического restart.

## 3. Остановка, восстановление и ошибки

- `Runtime._ensure_recovered` выполняет event recovery, сверяет finalized ledger/state и при подключённом Sleep вызывает его recovery. После ошибок `_recovery_checked` сбрасывается. Вызов recovery каждый tick не является bounded service unit и не нужен для нормального тёплого обслуживания.
- Dispatcher acknowledgement идёт после legacy write/projection. При ошибке запись остаётся pending; повтор допустим только через прежнюю idempotency/identity проверку. Конфликт нельзя автоматически acknowledge/drop ради прогресса.
- Runtime.sleep включает `_ensure_recovered`, Core drain по умолчанию до32 и обработку RAM queue, затем state save. Это не мгновенное завершение. Если poison outbox ломает этот вход, sleeping не гарантирован.
- `open_release` безусловно пытается sleep в finally. При проектировании error-aware service нельзя получить бесконтрольный retry известной poison-записи через этот finally: нужен отдельный ограниченный failure path. Сохранить действующий default session path совместимым.
- Существующий `_single_writer` — cooperative flock; не защита от привилегированного обхода, не новая trust boundary. Переиспользовать механизм в совместимой композиции, не придумывать второй lock с иным именем.
- `state.json`, Raw, Core/Memory и receipts не образуют общей транзакции. При штатном stop сохраняется state по прежнему контракту; при crash нужен обычный ledger recovery. Не обещать power-loss/нулевой recovery cost или запись нового общего snapshot всех БД.

## 4. Минимальный F1.4 и зависимость от GAP-12

**Предложение:** одна явно включаемая, однопоточная композиция текущей сессии: один startup/recovery/wake, ожидание команды/срока/stop, ограниченное обслуживание уже admitted Core outbox, затем снова ожидание. Новых источников и полномочий нет. Пользовательские команды обслуживаются последовательно, а не параллельно с Memory writes. Сохранение identity/counters, bounded diagnostics и durable backlog остаются обязательными.

Sleep consolidation **не входит** в этот предложенный минимальный профиль: в принятом build_core она и раньше отсутствовала. Это явная отсрочка обязанности после решения владельца F1.3b, а не скрытое отключение работающей службы. `Runtime.sleep()` для штатного закрытия сохраняется. Результат не называется круглосуточным обслуживанием всей памяти, полноценным Standby или завершением F1.

**Вывод:** GAP-12 не является обязательным архитектурным блокером именно outbox/lifecycle-профиля. Если владелец требует обязательную фоновую консолидацию, bounded Sleep или непрерывную готовность с произвольным ростом истории, этот минимум недостаточен: GAP-12 становится конкретным блокером через legacy accumulated checkpoint/state/finalize costs. Тогда до кода пересмотреть вариант D из закреплённой архитектурной оценки: ownership/lifecycle, доверие к сохранённым prefix и cold reopen. Latest digest/cache не заменяет прежнее обнаружение порчи; C0/R1 не интегрировать без нового решения.

Другие кандидаты на службы — подбор/обслуживание Sleep jobs, periodic full index sync, full Memory snapshot, Internal State time evaluation — **не выбраны**: их границы/затраты или смысловые эффекты не входят в минимальный контракт. Не маскировать отсутствие Memory consolidation обслуживанием outbox.

## 5. Актуальная матрица GAP

Это сводка сохранённых находок, а не новый полный аудит. Исходник — D-Gap-and-Findings-Register-RU.md архитектурного ZIP, SHA-256 `285e077c95b28032e76ef558330de2b784887ddc4742c1e5aa2c99b340de2881`; перечень сверён непосредственно. Основания поздних изменений — [реестр F0](f0-foundation-sources-2026-12-04.md), принятые [F1.2](../TESTING/ANIMA-F1.2-Raw-Optimization-Report-RU.md) / [F1.3a](../TESTING/ANIMA-F1.3a-Diagnostic-Retention-Report-RU.md), [заключение F1.3b](../ROADMAP/ANIMA-F1.3b-Research-Conclusion-RU.md). OPEN ниже означает отсутствие решения о закрытии в рассмотренных материалах; техническая повторная проверка каждого GAP не проводилась.

| GAP | Предмет | Текущее состояние / отношение к F1.4 |
| --- | --- | --- |
| GAP-01 | Полезный workload/компетенция | OPEN; предложен только технический service workload, не прикладная автономность |
| GAP-02 | Независимая обратная связь опыта | OPEN; M1/M2/A, не реализуется |
| GAP-03 | Полезность малых специализированных моделей | OPEN; C, не зависимость no-LLM |
| GAP-04 | Обязательность нейросетей / выбор техники | Концепция уточнена rev2, технический выбор OPEN; не новый закрытый runtime дефект |
| GAP-05 | Semantic version/migration/invalidation learned representations | OPEN; M1, текущую schema не менять |
| GAP-06 | Формирование понятий с переносом | OPEN; M/C, не критерий F1.4 |
| GAP-07 | Изоляция произвольного host-кода | OPEN; F1.4 не запускает tools/генерированный код |
| GAP-08 | Конфликты obligations/needs/отзыв | OPEN; новый policy engine не нужен для outbox |
| GAP-09 | Источник самостоятельных целей | OPEN; не запускать goal scheduler автоматически |
| GAP-10 | Различение покоя/сбоя/перегрузки/starvation | OPEN; предлагаются явные состояния service и причины остановки, проверка будущая |
| GAP-11 | Сквозная boundedness/ресурсы | OPEN / частично адресован retention F1.3a; RAM queue, размеры записей, total CPU/disk и потоковый admission остаются. Блокирует обещание произвольной нагрузки, но не ограниченный профиль |
| GAP-12 | Накопление Sleep fragments/state | OPEN; исследование завершено, реализация отложена; условный блокер обязательной консолидации, не outbox-only |
| GAP-13 | Полная материализация Raw/IDs | OPEN / частично адресован F1.2, AC-03 FAIL сохранён. Dispatcher `_ensure_legacy_written`, admission guard/recovery по-прежнему зависят от истории; необходима конечная квалификация profile |
| GAP-14 | Candidate learning/old-new-drift | OPEN; M/C, вне scope |
| GAP-15 | Полный rollback производных знаний/skills/effects | OPEN; существующие keyed recovery не закрывают общий пробел |
| GAP-16 | Обратимый языковой converter открытого смысла | OPEN; не вводить LLM-зависимость |
| GAP-17 | Fork/worker freshness/reconnect/authority | OPEN; один host/владелец, без распределения |
| GAP-18 | Runtime измерение терминов осознания | OPEN; service status не доказательство сознания |
| GAP-19 | Learned self-model | OPEN; counters/heartbeat не самомодель |
| GAP-20 | C-min E exposure и смешение факторов | OPEN / freeze preserved; отрицательные результаты не пересматривать |
| GAP-21 | Pi/mixed/энергия/24×7 | OPEN; F1.4.0 не запускает duration/hardware trials |
| GAP-22 | Независимый train/eval корпус | OPEN; synthetic maintenance corpus не учебный корпус M1 |
| GAP-23 | Преемственность ADR | RECONCILED_DOCUMENTATION в F0; runtime ограничения открыты, не отменяются |
| GAP-24 | Перенос опыта после restart | OPEN; no-LLM reopen не подтверждает научную гипотезу |
| GAP-25 | Противоречивые operational/research статусы | UPDATED_CANONICAL в F0; в этой ветке явно разделены accepted line и frozen experiments |
| GAP-26 | C-min attempts=0 abstention verification | OPEN / frozen experimental path; не активировать |
| GAP-27 | C-min read зависит от model budget | OPEN / frozen experimental path; не активировать |

## 6. Ресурсные требования и готовность

Нужны count quota и cooperative wall deadline на turn, реальное ожидание, ограничение input buffer и количества admitted commands в обработке, мониторинг SELF CPU/RSS/диска, terminal error/budget status. A2 resources={} не hard limit. Ни count quota, ни timeout не могут безопасно прервать SQL/effect посередине. Cold recovery и shutdown должны измеряться отдельно и входить в заявленный профиль; их не скрывать за средним tick.

[План реализации](../ROADMAP/ANIMA-F1.4-Implementation-Plan-RU.md) и [протокол](../TESTING/ANIMA-F1.4-Verification-Plan-RU.md) определяют **предложения** критериев до candidate. Основной открытый выбор владельца — достаточен ли этот service minimum без Sleep и без отдельного persistent Standby. Существенного безусловного архитектурного блокера минимального проекта не установлено; готовность ограничена данным определением профиля. Это не утверждение его реализации или длительной устойчивости.

## 7. Выполненные проверки и ограничения

A2 run `f14-readiness-mechanisms-20261205T170829Z`, clean snapshot **7b36cac**, **8 PASS / 0 FAIL / 0 ERROR / 0 SKIP**, pytest 0,663 s; A3 CONSISTENT, authoritative_final=true. Существующие tests: Runtime headless lifecycle/identity snapshot; bounded Core drain и сохранение pending; recovery pending на wake; identity conflict fail-closed; default Core opt-in; обычный sleep без job; запрет Sleep processing в awake. Это подтверждение существующих механизмов, не candidate F1.4, не busy-loop/stop deadline измерение.

Новое Evidence: `~/ANIMA-Evidence/development-sources/F1.4.0-20261205T170829Z/`; scratch `~/ANIMA-Test-Scratch/F1.4.0-20261205T170829Z/`, вне Evidence. `preflight.json` хранит source subtrees, refs и Observer V3 hash. Full regression и R-08 не повторялись: implementation неизменна, прежние результаты сохраняют свои SHA. Не запускались 8 MiB, F1.5 2h/24h, нагрузки с LLM/новыми источниками или пользовательские экземпляры.

Итоговый документационный SHA, проверки и равенство subtrees фиксируются отдельно в `finalization.json` после commit/push. Окончательный допуск к реализации F1.4 и критерии требует решения владельца.

Короткие документационные тесты до коммита: **27 PASS / 0 FAIL / 0 ERROR / 0 SKIP**, 7,07 s; JUnit сохранён в новом Evidence. Финальные статические проверки повторяются после commit на чистом точном SHA. Это documentation-only регистрация, не повтор полной runtime regression.
