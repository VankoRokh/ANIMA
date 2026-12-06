**Решение владельца, 06.12.2026: [F1.4.1-R2_ACCEPTED_SCOPED](../TESTING/ANIMA-F1.4-Service-Lifecycle-Report-RU.md#15-решение-владельца).** Принята реализация `d0ff3fae8beb7f1dd7d9004d668fec8b21bdb6f5` в утверждённой синтетической headless-области §6 R2, профили B/T. F14-AC01–12 PASS: 149 планов и восемь дополнительных замеров AC05. Записи ниже сохраняют историю до приёмки. Длительная устойчивость, desktop/Tk, произвольные нагрузки и универсальный предел размера разобранного JSON не приняты; GAP-11–13 OPEN. F1.5 и Sleep 8 МиБ требуют отдельного решения.

**AC05 supplement,06.12.2026:** [F1.4.1-R2_READY_FOR_OWNER_REVIEW](../TESTING/ANIMA-F1.4-Service-Lifecycle-Report-RU.md).8new graph measurements наd0ff3fa закрыли только missing AC05 metric;все12AC PASS в утверждённой области.149series не повторялась, код/observer/критерии неизменны.Исторические PARTIAL/BLOCKED/FAIL сохранены;owner acceptance не объявлена,GAP-11–13 OPEN.

**Регистрация R2,06.12.2026:** [F1.4.1-R2_PARTIAL_EVIDENCE_GAP](../TESTING/ANIMA-F1.4-Service-Lifecycle-Report-RU.md).149/149COMPLETED/A3consistent,3910PASS/0FAIL/0ERROR/38SKIP,R-08PASS; AC05BLOCKED из-за отсутствия отдельного parsed-JSON size measurement. Остальные11AC PASS в заявленной области; приёмка владельца не объявлена. Код/критерии/Evidence неизменны, GAP-11–13 OPEN. Исторические записи ниже сохраняют свои исходные статусы.

**F1.4.1-R2,06.12.2026:** [F1.4.1-R2_PARTIAL_AWAITING_OWNER_RUNS](../TESTING/ANIMA-F1.4-Service-Lifecycle-Report-RU.md). Owner-approved background budget/first-byte→newline AC09; implementationd0ff3fa,149targeted PASS, short preflight positive.149plans checked (10COMPLETED reused/139NOT_RUN). Исторические36e2a7a/4440fe0 verdict и GAP-11–13 OPEN сохранены.

**F1.4.1-R1,06.12.2026:** [F1.4.1-R1_PARTIAL_CPU_LATENCY_CONFLICT](../TESTING/ANIMA-F1.4-Service-Lifecycle-Report-RU.md). CPU/latency admission-only conflict по модели; CPU policy не менялась. Независимое AC09 исправление4440fe0:139targeted PASS, strict5s real-time FAIL. Полная квалификация не подготовлена; исходные AC04/07 FAIL, AC09 BLOCKED и GAP-11–13 OPEN сохранены в истории.

**Регистрация полной серии F1.4.1,06.12.2026:** [Отчёт F1.4.1](../TESTING/ANIMA-F1.4-Service-Lifecycle-Report-RU.md) — **F1.4.1_PARTIAL_ACCEPTANCE_GATES_FAILED**. 145/145 исполнений,3888 PASS /0 FAIL /0 ERROR /38 SKIP, отдельный R-08 PASS; F14-AC04/07 FAIL, F14-AC09 BLOCKED. Приёмка владельца не объявлена. Записи ниже о handoff/NOT_RUN сохраняют исторический момент; текущая матрица — раздел10 отчёта. Runtime, tests, configs и критерии при регистрации не менялись; GAP-11–13 OPEN.

**Актуализация F0, 04.12.2026.** [Концептуальное направление rev2 утверждено](../roadmap.md), окончательная техническая архитектура не утверждена. Ниже описаны существующие исполняемые маршруты; это не реализация целевого требования v1.0. Основа F0 — `4d58e97`, контракты и runtime в F0 не меняются; статические ограничения EventBus/EventLog/Sleep и защиты от недоверенного кода сохраняются в [реестре наследия](../RESEARCH/f0-foundation-sources-2026-12-04.md).

# Архитектура ANIMA

**Срез:** 14 ноября 2026 года; реализация в [`build_core`](../../anima/core/assembly.py) и [`anima.release_v01`](../../anima/release_v01.py). Эта страница описывает, **что подключено и откуда вызывается**, а не назначает статус выпуска. Состояние приёмки — в [карточке v0.1](../versions/v0.1/acceptance.md).

**Дополнительный opt-in маршрут F1.4.1,06.12.2026:** [Service lifecycle](service-lifecycle.md) — один owner Runtime с bounded Core outbox/control/wait, без Sleep/LLM/tools/auto_core. [Короткие результаты и оставшаяся qualification](../TESTING/ANIMA-F1.4-Service-Lifecycle-Report-RU.md), source36e2a7a. Основные профили ниже не включают его автоматически и не меняют принятую F1.3a.

## Принцип и границы

ANIMA сохраняет Identity, State, первичные Events, Memory, Goals/Tasks и проверку отдельно от сменяемых FAST/DEEP. Наличие кода или успешного эксперимента не означает обязательное подключение механизма к базовому профилю.

Важные разграничения: `Event` о полученном сообщении не является проверенным фактом мира; `Memory` и `Knowledge` не выдают разрешений на действие; `ExecutionReceipt` не заменяет независимое доказательство результата.

## Исполняемые маршруты

### 1. Штатный `ANIMA v0.1 Foundation` — без внешних действий

```text
stdin JSONL → release_v01.serve → ReleaseSession.handle("report")
          → Runtime.user_input → EventBus → events.jsonl
          → EventProcessingCoordinator → MemoryStore/LinkStore
              ├─ "search_events": EventRetrieval (raw FTS5, top_k=5)
              └─ "context": RetrievalEngine → ContextBuilder
                               (Memory-only, max_items=4, max_chars=900)
```

`report` создаёт `conversation.user`, **не** `state.property`. Команды `search_events` и `context` отказывают при неполном/изменённом индексе: не превращают отсутствие результата в утверждение об отсутствии событий. `context` использует политику consumer `FAST`, но **не запускает модель**.

### 2. Явный профиль `--sandbox-door`

```text
локальный оператор "ensure_sandbox_door_closed"
  → GoalStore.create_goal → GoalCriterion → CoreGoalDecision.bind
  → bounded CoreAutonomy → CoreDoorExecution / SandboxExecutor
  → VirtualDoorWorld SQLite → новое readback-наблюдение
  → независимая Verification → Goal/Task transition
```

Это другой **неизменяемый профиль capabilities** в отдельной папке данных. Он не подключает Godot и не даёт текстовым `report` права исполнения.

### 3. Типизированный Core и внешняя лаборатория

```text
доверенный адаптер (вне Core) → CoreIngress
 → core_state.db: immutable Core Event + Belief + outbox
 → CoreEventDispatcher → events.jsonl / Memory (совместимая проекция)
 → CoreGoalDecision → Policy → Execution (только с capability)
```

При восстановлении outbox повторно доставляет событие, но не создаёт второе независимое доказательство. Внешний `DoorWorldPort`/VAL подключается **через инъекцию адаптера**, не является обязательным компонентом `release_v01`.

### 4. SLEEP и когнитивные компоненты

`FAST/DEEP`, `CognitiveRouter`, `UnifiedTrace` и обработка `SLEEP WorkItem` имеют собственные контракты и испытания. По умолчанию `build_core` не инъецирует `SleepRuntimeIntegration` или backend модели; в `Runtime` используется `DiagnosticTrace`. `Runtime.sleep()` без `sleep_runtime` означает завершение жизненного цикла, а не автоматическую консолидацию.

## Матрица состава

| Функция | Базовый `release_v01` | `--sandbox-door` | Прочие сборки / лаборатории |
| --- | --- | --- | --- |
| Identity, State, EventLog, Memory, Internal State | Да | Да | Да, согласно конфигурации |
| EventRetrieval, ограниченный Context | Да | Да | Opt-in |
| `CoreIngress` и `CoreGoalDecision` | Созданы с **пустыми** реестрами источников, свойств и действий | С зарегистрированным door-источником и критерием | Только при явной настройке |
| `CoreDoorExecution` / `CoreAutonomy` | Нет | Да, для SQLite-двери | Opt-in через явный world port |
| FAST/DEEP inference | Нет | Нет | Отдельная интеграция Stage 5–6 |
| SLEEP WorkItems | Нет | Нет | Только с `SleepRuntimeIntegration` |
| Godot, Pi, датчики | Не требуются | Не требуются | Отдельные сценарии |

## Разделы по ответственности

| Слой | Что здесь объясняется | Код и профильная проверка |
| --- | --- | --- |
| [Runtime](runtime.md) | Композиция, Identity, State, запуск, storage и жизненный цикл | [assembly.py](../../anima/core/assembly.py), [test_runtime.py](../../tests/test_runtime.py) |
| [Events и полномочия](events-and-authority.md) | Raw Event, typed observation, outbox, Belief, источник истины | [ingress.py](../../anima/core/ingress.py), [test_core_audit_blockers.py](../../tests/test_core_audit_blockers.py) |
| [Memory и Retrieval](memory-and-retrieval.md) | Первичные источники, Memory/Knowledge, два пути чтения | [event_retrieval.py](../../anima/memory/event_retrieval.py), [test_event_retrieval.py](../../tests/test_event_retrieval.py) |
| [Goals и Execution](goals-and-execution.md) | Goal, Task, Policy, допуск, эффект, Verification, recovery | [door_execution.py](../../anima/core/door_execution.py), [test_release_v01.py](../../tests/test_release_v01.py) |
| [Cognition](cognition.md) | Canonical IR, Resolver, FAST/DEEP, Choice и предложения | [routing.py](../../anima/cognition/routing.py), [test_cognitive_routing.py](../../tests/test_cognitive_routing.py) |
| [SLEEP](sleep-and-recovery.md) | WorkItem, checkpoints, bounded processing и границы восстановления | [execution.py](../../anima/sleep/execution.py), [test_stage6_sleep_lifecycle.py](../../tests/test_stage6_sleep_lifecycle.py) |

**Как читать:** сначала [релизный контракт](../versions/v0.1/contract.md), затем профильный маршрут выше, тематическую страницу и ссылку на проверку. Происхождение решений — в [истории](../history/stages.md), выводы лабораторий — в [исследованиях](../RESEARCH/README.md).
