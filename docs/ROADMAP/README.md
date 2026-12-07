**07.12.2026 · F1_ACCEPTED_SCOPED.** Владелец принял [фундаментальный этап](../TESTING/ANIMA-F1-Completion-Report-RU.md) в установленной области. [A1.0 — подготовка наблюдения CPU и RAM](../RESEARCH/ANIMA-A1.0-Linux-Readiness-Report-RU.md) принята владельцем (A1.0_ACCEPTED). [A1.1 — реализация и короткие проверки](../TESTING/ANIMA-A1.1-Linux-Observation-Report-RU.md) принята владельцем как A1.1_ACCEPTED_SCOPED. Технический FAIL задержки сохраняется. [Подготовка A1.2.0](../RESEARCH/ANIMA-A1.2-Readiness-Report-RU.md) принята владельцем (A1.2.0_ACCEPTED). [A1.2.1](../TESTING/ANIMA-A1.2.1-Process-Self-Observation-Report-RU.md) квалифицирована с техническим статусом A1.2.1_PARTIAL_RESOURCE_GATE_FAILED: три командных latency gate FAIL, readers/R-08/regression PASS. Регистрация готова к решению владельца (A1.2.1_QUALIFICATION_READY_FOR_OWNER_REVIEW); приёмка A1.2.1 не объявлена. Ниже сохранена история этапов.

**Решение владельца, 06.12.2026: [F1.4.1-R2_ACCEPTED_SCOPED](../TESTING/ANIMA-F1.4-Service-Lifecycle-Report-RU.md#15-решение-владельца).** Принята реализация `d0ff3fae8beb7f1dd7d9004d668fec8b21bdb6f5` в утверждённой синтетической headless-области §6 R2, профили B/T. F14-AC01–12 PASS: 149 планов и восемь дополнительных замеров AC05. Записи ниже сохраняют историю до приёмки. Длительная устойчивость, desktop/Tk, произвольные нагрузки и универсальный предел размера разобранного JSON не приняты; GAP-11–13 OPEN. F1.5 и Sleep 8 МиБ требуют отдельного решения.

**AC05 supplement,06.12.2026:** [F1.4.1-R2_READY_FOR_OWNER_REVIEW](../TESTING/ANIMA-F1.4-Service-Lifecycle-Report-RU.md).8new graph measurements наd0ff3fa закрыли только missing AC05 metric;все12AC PASS в утверждённой области.149series не повторялась, код/observer/критерии неизменны.Исторические PARTIAL/BLOCKED/FAIL сохранены;owner acceptance не объявлена,GAP-11–13 OPEN.

**Регистрация R2,06.12.2026:** [F1.4.1-R2_PARTIAL_EVIDENCE_GAP](../TESTING/ANIMA-F1.4-Service-Lifecycle-Report-RU.md).149/149COMPLETED/A3consistent,3910PASS/0FAIL/0ERROR/38SKIP,R-08PASS; AC05BLOCKED из-за отсутствия отдельного parsed-JSON size measurement. Остальные11AC PASS в заявленной области; приёмка владельца не объявлена. Код/критерии/Evidence неизменны, GAP-11–13 OPEN. Исторические записи ниже сохраняют свои исходные статусы.

**F1.4.1-R2,06.12.2026:** [F1.4.1-R2_PARTIAL_AWAITING_OWNER_RUNS](../TESTING/ANIMA-F1.4-Service-Lifecycle-Report-RU.md). Owner-approved background budget/first-byte→newline AC09; implementationd0ff3fa,149targeted PASS, short preflight positive.149plans checked (10COMPLETED reused/139NOT_RUN). Исторические36e2a7a/4440fe0 verdict и GAP-11–13 OPEN сохранены.

**F1.4.1-R1,06.12.2026:** [F1.4.1-R1_PARTIAL_CPU_LATENCY_CONFLICT](../TESTING/ANIMA-F1.4-Service-Lifecycle-Report-RU.md). CPU/latency admission-only conflict по модели; CPU policy не менялась. Независимое AC09 исправление4440fe0:139targeted PASS, strict5s real-time FAIL. Полная квалификация не подготовлена; исходные AC04/07 FAIL, AC09 BLOCKED и GAP-11–13 OPEN сохранены в истории.

**Регистрация полной серии F1.4.1,06.12.2026:** [Отчёт F1.4.1](../TESTING/ANIMA-F1.4-Service-Lifecycle-Report-RU.md) — **F1.4.1_PARTIAL_ACCEPTANCE_GATES_FAILED**. 145/145 исполнений,3888 PASS /0 FAIL /0 ERROR /38 SKIP, отдельный R-08 PASS; F14-AC04/07 FAIL, F14-AC09 BLOCKED. Приёмка владельца не объявлена. Записи ниже о handoff/NOT_RUN сохраняют исторический момент; текущая матрица — раздел10 отчёта. Runtime, tests, configs и критерии при регистрации не менялись; GAP-11–13 OPEN.

**06.12.2026 — [F1.4.1_PARTIAL_AWAITING_OWNER_RUNS](../TESTING/ANIMA-F1.4-Service-Lifecycle-Report-RU.md).** Явный [service lifecycle](../system/service-lifecycle.md) реализован на36e2a7a;127targeted PASS,3869baselineIDs+57new сохранены.145планов owner series проверены, но NOT_RUN; technical PASS/owner acceptance не объявлены. F1.3b_RESEARCH_COMPLETED_IMPLEMENTATION_DEFERRED и GAP-11–13 OPEN сохраняются; C0/R1 не интегрированы.

**Историческая запись подготовки05.12.2026:** [F1.3b_RESEARCH_COMPLETED_IMPLEMENTATION_DEFERRED](ANIMA-F1.3b-Research-Conclusion-RU.md); C0/R1 заморожены без интеграции. Принятая основа — F1.3a. [Подготовка F1.4.0](../RESEARCH/ANIMA-F1.4-Readiness-Report-RU.md) имеет статус **F1.4.0_READY_FOR_OWNER_REVIEW**; реализация не начата, GAP-12 OPEN, M1 не начат.

**F1.3a принят владельцем: F1.3a_ACCEPTED_SCOPED на6d5b433.** [Каноническое состояние](../roadmap.md) · [Решение/отчёт/ограничения](../TESTING/ANIMA-F1.3a-Diagnostic-Retention-Report-RU.md#11-решение-владельца-по-f13a-05122026) · [Принятый F1.2](../TESTING/ANIMA-F1.2-Raw-Optimization-Report-RU.md#15-решение-владельца-по-f12-04122026). Все AC PASS в проверенной области,3831 PASS / 0 FAIL/ERROR / 38 SKIP. GAP-11 OPEN / частично адресован; рост длительности регрессии сохранён для дальнейшего анализа Sleep, причина не установлена. F1.3b завершён как исследование с отложенной реализацией; нижние v0.1 якоря исторические.

# Дорожная карта ANIMA — совместимый адрес

Актуальные требования и открытые действия находятся в [дорожной карте v0.1](../roadmap.md). Релизный статус определяется [карточкой приёмки](../versions/v0.1/acceptance.md), а не историческим `current_stage`. Эта страница сохраняет прежние якоря, на которые ссылаются неизменяемые отчёты TV.

## Текущая цель — ANIMA v0.1

[Актуальный Roadmap](../roadmap.md) · [Контракт версии](../RELEASES/ANIMA_v0_1_Release_Contract.md).

## Что уже сделано

[Полная хронология D0–11](../history/stages.md) · [Исходные TV](../TESTING/Results/README.md).

## Что отложено и где хранится

[Исследования и экспериментальные ветви](../RESEARCH/README.md) · [История разработки](../history/stages.md).

## Исторический реестр этапов

Статусы `Complete`, `Stopped`, `Planned` сохранены в [реестре](../history/stages.md#реестр-стадий).

## Подробные исторические этапы и постоянные ссылки

## D0

[История D0](../history/stages.md#d0).

## Stage 0

[История Stage 0](../history/stages.md#stage-0).

## D1

[История D1](../history/stages.md#d1).

## Stage 1

[История Stage 1](../history/stages.md#stage-1).

## Stage 2

[История Stage 2](../history/stages.md#stage-2).

## Stage 3

[История Stage 3](../history/stages.md#stage-3).

## Stage 4

[История Stage 4](../history/stages.md#stage-4).

## Stage 5

[История Stage 5](../history/stages.md#stage-5).

## Stage 6

[История Stage 6](../history/stages.md#stage-6).

## Stage 7

[История Stage 7](../history/stages.md#stage-7).

## Stage 8

[История Stage 8](../history/stages.md#stage-8).

## Stage 9

[История Stage 9](../history/stages.md#stage-9).

## Stage 10

[История Stage 10](../history/stages.md#stage-10).

## Stage 11

[История Stage 11](../history/stages.md#stage-11).

## Правило обновления плана

Изменения текущего выпуска — в [дорожной карте](../roadmap.md), исторические свидетельства — в [истории](../history/stages.md), неизменяемые TV — в [реестре](../TESTING/Results/README.md).
