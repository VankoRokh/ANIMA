**07.12.2026 · F1_ACCEPTED_SCOPED.** Владелец принял [фундаментальный этап](../TESTING/ANIMA-F1-Completion-Report-RU.md) в установленной области. [A1.0 — подготовка наблюдения CPU и RAM](../RESEARCH/ANIMA-A1.0-Linux-Readiness-Report-RU.md) передана на рассмотрение. Ниже сохранена история этапов.

**F1.5,06.12.2026: F1.5_2H_READY_FOR_OWNER_REVIEW.** [Регистрация2ч и матрица](ANIMA-F1.5-Endurance-Readiness-Report-RU.md). F15-AC01–09 PASS,240/240commands,0errors/uncertain,24eligiblep95≤100ms,firststatus112,350ms≤200.2чcompleted,не повторять старые launcher commands ниже;они исторические.24ч NOT_GRANTED/NOT_RUN,требует owner decision/observer review. Runtime/criteria unchanged,GAP-11–13 OPEN,F1.6 не начат.

**F1.5, 06.12.2026: F1.5_PILOT60_PASS_AWAITING_OWNER_2H_RUN.** [Протокол v2](../TESTING/ANIMA-F1.5-Endurance-Verification-Plan-RU.md) утверждён владельцем до нового60с пилота;[результаты и одна команда2ч](ANIMA-F1.5-Endurance-Readiness-Report-RU.md). Status109,341ms≤200/report39,399ms≤100;32startup+96service,pending0до30с,readback/reopen PASS,A3CONSISTENT.7200с plan PREPARED/NOT_RUN,24чпослеегоразбора. Предыдущие записи ниже исторические;R2 неизменён,GAP-11–13 OPEN,F1.6 не начат.

[F1.5: подготовка длительной устойчивости](ANIMA-F1.5-Endurance-Readiness-Report-RU.md) — короткий пилот зарегистрирован; длительные прогоны требуют отдельного решения.

**Решение владельца, 06.12.2026: [F1.4.1-R2_ACCEPTED_SCOPED](../TESTING/ANIMA-F1.4-Service-Lifecycle-Report-RU.md#15-решение-владельца).** Принята реализация `d0ff3fae8beb7f1dd7d9004d668fec8b21bdb6f5` в утверждённой синтетической headless-области §6 R2, профили B/T. F14-AC01–12 PASS: 149 планов и восемь дополнительных замеров AC05. Записи ниже сохраняют историю до приёмки. Длительная устойчивость, desktop/Tk, произвольные нагрузки и универсальный предел размера разобранного JSON не приняты; GAP-11–13 OPEN. F1.5 и Sleep 8 МиБ требуют отдельного решения.

**AC05 supplement,06.12.2026:** [F1.4.1-R2_READY_FOR_OWNER_REVIEW](../TESTING/ANIMA-F1.4-Service-Lifecycle-Report-RU.md).8new graph measurements наd0ff3fa закрыли только missing AC05 metric;все12AC PASS в утверждённой области.149series не повторялась, код/observer/критерии неизменны.Исторические PARTIAL/BLOCKED/FAIL сохранены;owner acceptance не объявлена,GAP-11–13 OPEN.

**Регистрация R2,06.12.2026:** [F1.4.1-R2_PARTIAL_EVIDENCE_GAP](../TESTING/ANIMA-F1.4-Service-Lifecycle-Report-RU.md).149/149COMPLETED/A3consistent,3910PASS/0FAIL/0ERROR/38SKIP,R-08PASS; AC05BLOCKED из-за отсутствия отдельного parsed-JSON size measurement. Остальные11AC PASS в заявленной области; приёмка владельца не объявлена. Код/критерии/Evidence неизменны, GAP-11–13 OPEN. Исторические записи ниже сохраняют свои исходные статусы.

**F1.4.1-R2,06.12.2026:** [F1.4.1-R2_PARTIAL_AWAITING_OWNER_RUNS](../TESTING/ANIMA-F1.4-Service-Lifecycle-Report-RU.md). Owner-approved background budget/first-byte→newline AC09; implementationd0ff3fa,149targeted PASS, short preflight positive.149plans checked (10COMPLETED reused/139NOT_RUN). Исторические36e2a7a/4440fe0 verdict и GAP-11–13 OPEN сохранены.

**F1.4.1-R1,06.12.2026:** [F1.4.1-R1_PARTIAL_CPU_LATENCY_CONFLICT](../TESTING/ANIMA-F1.4-Service-Lifecycle-Report-RU.md). CPU/latency admission-only conflict по модели; CPU policy не менялась. Независимое AC09 исправление4440fe0:139targeted PASS, strict5s real-time FAIL. Полная квалификация не подготовлена; исходные AC04/07 FAIL, AC09 BLOCKED и GAP-11–13 OPEN сохранены в истории.

**Регистрация полной серии F1.4.1,06.12.2026:** [Отчёт F1.4.1](../TESTING/ANIMA-F1.4-Service-Lifecycle-Report-RU.md) — **F1.4.1_PARTIAL_ACCEPTANCE_GATES_FAILED**. 145/145 исполнений,3888 PASS /0 FAIL /0 ERROR /38 SKIP, отдельный R-08 PASS; F14-AC04/07 FAIL, F14-AC09 BLOCKED. Приёмка владельца не объявлена. Записи ниже о handoff/NOT_RUN сохраняют исторический момент; текущая матрица — раздел10 отчёта. Runtime, tests, configs и критерии при регистрации не менялись; GAP-11–13 OPEN.

**06.12.2026 — [F1.4.1_PARTIAL_AWAITING_OWNER_RUNS](../TESTING/ANIMA-F1.4-Service-Lifecycle-Report-RU.md).** Явный [service lifecycle](../system/service-lifecycle.md) реализован на36e2a7a;127targeted PASS,3869baselineIDs+57new сохранены.145планов owner series проверены, но NOT_RUN; technical PASS/owner acceptance не объявлены. F1.3b_RESEARCH_COMPLETED_IMPLEMENTATION_DEFERRED и GAP-11–13 OPEN сохраняются; C0/R1 не интегрированы.

**Историческая запись подготовки05.12.2026:** [F1.3b_RESEARCH_COMPLETED_IMPLEMENTATION_DEFERRED](../ROADMAP/ANIMA-F1.3b-Research-Conclusion-RU.md); C0/R1 заморожены без интеграции. Принятая основа — F1.3a. [Подготовка F1.4.0](ANIMA-F1.4-Readiness-Report-RU.md) имеет статус **F1.4.0_READY_FOR_OWNER_REVIEW**; реализация не начата, GAP-12 OPEN, M1 не начат.

**Состояние на05.12.2026:** [F1.3a](../TESTING/ANIMA-F1.3a-Diagnostic-Retention-Report-RU.md#11-решение-владельца-по-f13a-05122026) принят владельцем как **F1.3a_ACCEPTED_SCOPED** на6d5b433: все AC PASS в проверенной области,3831 PASS / 0 FAIL / 0 ERROR / 38 SKIP. GAP-11 OPEN / частично адресован; count cap не bytes/RSS cap, desktop/Tk/concurrency/endurance не подтверждены. Причина роста времени регрессии не установлена; наблюдение сохранено для последующего анализа, особенно при Sleep. F1.2_ACCEPTED_SCOPED/AC-03 FAIL/GAP-13 OPEN и исторические результаты сохранены. Результат F1.3b зафиксирован в заключении исследования, R9.5/Console заморожены.

# Исследования ANIMA

**Назначение:** карта гипотез, экспериментов, принятых отдельных механизмов и ограничений. Здесь **нет** обязательного рабочего плана выпуска. Актуальные требования к `ANIMA v0.1 Foundation` — [контракт](../versions/v0.1/contract.md), фактическая сборка — [архитектура](../system/README.md), оставшиеся релизные действия — [Roadmap](../roadmap.md).


**Диагностика v0.1 R-08:** [разнородные события, источники и Context](v01-r08-diversity-probe.md) — эксперимент, который помог выявить и исправить ложное объединение Memory. [Принятая ресурсная граница и остаточные ограничения](../versions/v0.1/resources.md) зафиксированы отдельно; сама лаборатория не расширяет универсальные гарантии v0.1.

## Правила доказательств

- **Research / Proposed** — гипотеза или дизайн, без подтверждённого результата.
- **Validated Lab** — успех конкретного теста на конкретном корпусе, SHA и окружении. Не означает production integration.
- **Implemented / Integrated** — механизм присутствует в коде или в названной сборке; это не статус релизной приёмки.
- **Release Accepted** — требуется отдельный gate на конкретном чистом Git tree и решение по требованиям версии.
- **Failed / Inconclusive / NO-GO** — не удалять; отрицательные наблюдения определяют границы безопасности и следующий эксперимент.

Используем оригинальные технические имена и ID, но объяснения на русском. Внутри каждого обзора — цель, метод, первичные материалы, результат, граница вывода и решение о применении. **Исторические документы и TV не редактируются задним числом.**

## Каталог

[C1.1 — подготовка исследования интерпретации намерений](ANIMA-C1.1-Intent-Readiness-Report-RU.md). Подготовка принята владельцем (C1.1_PREPARATION_ACCEPTED). [Первый пилот](ANIMA-C1.1.1-Intent-Pilot-Report-RU.md) остановился до генерации. [Повторный пилот R1](ANIMA-C1.1.1-R1-Intent-Pilot-Report-RU.md) прошёл проверку достижимости. Валидность 3/3, семантическое совпадение 1/3. Основная серия ожидает запуска владельцем.

Таблица сохраняет снимки отдельных исторических этапов; последующие приёмки читаются по следующим строкам и окончательным reports, текущее состояние R9.5 — в записи от 04.12.2026 выше.

| Направление | Состояние и главное решение | Читать |
| --- | --- | --- |
| O / Runtime Observability | **PROPOSED / NOT_IMPLEMENTED**, O0–O6 не начаты; отдельный Runtime Monitor | [Концепция наблюдения](observability-concept.md) |
| EXP-009 / Event Retrieval v1 | Контролируемый A/B/C/D; выбран отдельный индекс исходных Events, встроен в базовый релизный read path | [Поиск и происхождение данных](retrieval.md) |
| Memory Encoding E1–E4 | E1 shadow PASS; E2/E3 — отдельные лабораторные границы; E4 authority/crash/scale только в изолированной лаборатории, production **NO-GO** | [Кодирование и отзыв](memory-encoding.md) |
| Stage 7 / Semantic Boundary | Frozen read-only `classify_relation/0.1`; deterministic baseline PASS, model residual Inconclusive | [Семантика](semantics.md) |
| VAL / Godot, P5/P6, M0–M6-B2 | Изолированные и live проверки; M6-B2 10/10 CI и 10/10 отдельный ноутбучный JSON; не весь Stage 8 или релиз | [Виртуальная среда и интеграции](virtual-world.md) |
| ANIMA v0.2 / Continuous Lifecycle | **Research / Active:** E0 выявил пробелы, E1.2–E1.4 проверены в лаборатории; E1-min и E2 не приняты, это не функции релиза | [Исторический план эксперимента](continuous-lifecycle-v02.md) |
| E1.1 / World DTOs | **Validated Lab / в составе E1.2–E1.4**: типизированные world contracts, отрицательные unit и real-Godot наблюдения/действия, без доказательства аутентификации | [Граница контрактов E1.1](e1-world-contracts-v02.md) |
| E1.2 / LifecycleWorld | **Validated Lab / E1.2 PASS**: observe-only по умолчанию; реальный Godot 4.7.2, P5/P6, M2; действия включаются только в E1.3/E1.4 opt-in режимах | [Первый мир и доказательства E1.2](e1-lifecycle-world-v02.md) |
| E1.3 / Virtual effects & readback | **Validated Lab / E1.3 PASS:** opt-in `world.move/pick/drop`, свежий sensor proof; журнал операций добавляется отдельно в E1.4 | [Действия мира E1.3](e1-world-effects-v02.md) |
| E1.4 / Operation Ledger | **Validated Lab / E1.4 PASS:** opt-in 256-record journal, replay/status/conflict, fail-closed `UNKNOWN`; **E1-min и E2 ещё не приняты** | [Журнал и доказательства E1.4](e1-operation-ledger-v02.md) |
| E1-min / Independent Acceptance | **PASS_LAB_RESTRICTED:** 5/5 CI, 4 black-box маршрута, 256 операций; доверенный operator порт и persistency **не доказаны**. Только lab, не release/E2 approval | [Вердикт и доказательства](e1-min-acceptance-report-v02.md) · [ТЗ](e1-min-acceptance-brief-v02.md) |
| E2.1 / Core-owned guarded gateway | **PASS_LAB_APP_BOUNDARY:** Core-bound read-only observation, guarded bearer roles, pinning и raw TCP spoof denial; **не** OS sandbox / Raw / Stage6 execution | [Вердикт и доказательства](e2-1-acceptance-report-v02.md) · [Контракт](e2-core-world-boundary-v02.md) |
| E2.2 / Raw capture and provenance | **PASS_LAB_RAW_POINTER:** atomic complete WorldObservation + Core digest event, crash replay; **не** self-contained Core Raw / Context / FAST / Knowledge | [Вердикт и доказательства](e2-2-acceptance-report-v02.md) · [Контракт](e2-raw-provenance-v02.md) |
| E2.3 / Directed sensor and cognitive proposal schema | **PASS_LAB_SENSOR_ONLY:** real Godot relative 90° view + opaque IDs + turn/step replay, only lab proposal validator; **не** карта, Memory, Core action или FAST | [Приёмка, evidence и риски](e2-3-perception-acceptance-v02.md) · [Направление E2.3–E3](e2-cognitive-initiative-v02.md) |
| E2.4a / Core-backed associative working memory | **PASS_LAB_ASSOCIATIVE_MEMORY:** 3 Raw+Core events/seed, visual recall vs memory-off, observed changes and same-view associations; **не** топологическая карта, CognitiveCoordinator или FAST | [Результаты, ограничения, дальнейший план](e2-4-working-memory-acceptance-v02.md) |
| E2.4b / Verified relative viewpoint | **PASS_LAB_RELATIVE_POSE:** readback Godot operation_status + next Core Raw verifies turn/step and relative pose; **не** full topo map, Core Stage6/FAST | [Приёмка, ограничения, доказательства](e2-4b-relative-pose-acceptance-v02.md) |
| E2.5a / Read-only cognitive initiative | **PASS_LAB_READ_ONLY_INITIATION:** stub предлагает следующий bounded Retrieval после результата первого, Core-backed Raw proof и DecisionRecord; **не** настоящая FAST, нативный Core Admission или Goal/Action | [Результаты, негативные тесты, будущая FAST](e2-5a-cognitive-initiative-acceptance-v02.md) |
| E2.5b / Visual deterministic decision loop | **PASS_LAB_DETERMINISTIC_CLOSED_LOOP:** реальный Godot STEP/RUN, выбранные по сенсору turn/step, Core-backed Raw, verified readback + durable lab decision; **не** FAST или Core-native Stage6 | [Отчёт, риски, запуск](e2-5b-visual-decision-lab-acceptance-v02.md) |
| E2.5c / Stage2 Goal/Task + Stage6 spatial action | **PASS_LAB_STAGE2_STAGE6_SPATIAL:** agent-selected turn/step through canonical Goal/Task, ExecutionStore, SandboxExecutor, readback + next Core Raw; **не** generic CoreGoalDecision или FAST | [Приёмка, лимиты и команды](e2-5c-stage6-spatial-acceptance-v02.md) |
| E2.5c-M / Paired memory and stale location | **PASS_LAB_PAIRED_MEMORY_CONFLICT:** Godot 7/8, FAMILIAR 2 vs 4 actions (с/без памяти), RELOCATED 4 vs 2 с доказательным пересмотром гипотезы; **не** real FAST / native Stage6 | [Приёмка и границы эксперимента](e2-5c-memory-conflict-acceptance-v02.md) |
| E2.6 / R9 remediation | **Research / R9.4.1a observable state**: offline measurements/harness; R9.4.2 policy unchanged; independent audit pending | [Реестр R9](e2-6-r9-remediation-v02.md) · [Characterization и протокол](e2-6-r940-characterization-v02.md) · [Observable state / R9.4.1a](e2-6-r941a-observable-v02.md) |
| Core P0–P6 и аудит B1–B4 | Исправления и независимые ограничения; исторический путь реализации | [История Core](../history/core-v0.1.md) |
| Pi, FAST/DEEP/SLEEP, perception, метапамять | Отдельные пробы и будущие варианты; не навязаны Foundation | [Аппаратные и дальнейшие направления](future-directions.md) |

## Где находятся первичные данные

**Канонические тематические обзоры** — в `docs/RESEARCH/`. Ранее созданные файлы `docs/ROADMAP/`, исторические перечни из [legacy-index](legacy-index.md), `docs/TESTING/` и отчёты `TV-*.md` **сохраняют исходные адреса**. Это deliberate compatibility, а не свидетельство, что их названия «Roadmap» делают их актуальным планом.

[Исторический реестр исследовательских вопросов](../ROADMAP/Research.md) объединяет идеи разных дат; отдельные пометки `OPEN` внутри него означают состояние **того исторического текста**, а не автоматически состояние нынешнего релиза. [Архив исходных лабораторий](../TESTING/Laboratory_Integrations.md) хранит команды и ограничения сценариев. [Реестр TV](../TESTING/Results/README.md) — исходные metadata, версии и результаты.

## От исследования к продукту

`Гипотеза → frozen критерии и данные → отрицательные проверки → воспроизводимый lab → явное решение → production code → release gate`. Успех в одном звене не подменяет соседнее. Нельзя выдавать метку `source="user"` за аутентификацию или переносить выполнение Godot по уже существовавшему разрешению другой среды.

## Совместимость со старым индексом

Прежние якоря сохранены для существующих ссылок. Сами исторические перечни находятся в [неизменённом по смыслу индексе](legacy-index.md); он фиксирует прежнюю группировку, но не новый статус релиза.

## Отдельные направления

[B1 / R95-02: совместимость исторического replay](e2-6-r95-b1-historical-replay-v02.md):
version-aware comparator и завершённая owner validation на `4a465720fda3`:
Original 28/28, Recovery 28/28, Scientific PASS; R95-02 закрыт в области B1.
Все семь этапов workflow DONE; независимый аудит не выполнялся.

[B2 / R95-03: достоверность оценки](e2-6-r95-b2-evaluation-validation-v02.md):
ACCEPTED_SCOPED на `82f3fa8`: 3735 passed, 0 failed/errors, 38 обоснованных
desktop skips; R95-03 CLOSED_OWNER_VALIDATED. Исторические C1–C6 впоследствии завершены; новое направление C roadmap не начато.

[Историческая таблица направлений](legacy-index.md#отдельные-направления).

## Иерархия

[Историческая классификация](legacy-index.md#иерархия); актуальные правила доказательств — [выше](#правила-доказательств).

## Карта прежних исследовательских документов

[Прежняя карта Roadmap и исследовательских файлов](legacy-index.md#карта-прежних-исследовательских-документов).

R9.4.1b: [Baseline Model Experiments — Q/I/H/T-recorded](e2-6-r941b-baseline-model-experiments-v02.md), real-model baseline на неизменённой policy; 2640 received, controlled ID sensitivity и limitations зафиксированы.

R9.4.2: [Cognitive Control Policy](e2-6-r942-cognitive-control-v02.md), opt-in versioned read-only laboratory control; baseline replay preserved.

R9.4.3: [Retrieval Efficiency и R942 targeted hardening](e2-6-r943-retrieval-efficiency-v02.md), versioned lexical profiles и separate held-out offline metrics.

R9.4.4: [Controlled Evaluation](e2-6-r944-controlled-evaluation-v02.md), 560 paired T-fresh comparisons; benefit gate INCONCLUSIVE, отрицательный completeness finding сохранён.

R9.4.5a: [Targeted Root Cause Analysis](e2-6-r945a-targeted-root-cause-v02.md), offline F01/F02 analysis и варианты R9.4.5b; без runtime changes или fresh inference.

R9.4.5b: [Targeted Remediation](e2-6-r945b-targeted-remediation-v02.md), separate diagnostic и opt-in A/B/D; full fresh validation отложена R9.4.5c.

[C1/C2 — модель, runtime и реестр Evidence](e2-6-r95-c-characterization-v02.md).

[C3/C4 — способности, prefixes, ошибки и вопросы C5](e2-6-r95-c3-capabilities-v02.md).

[C5 — протокол малого controlled pilot и owner-команда](e2-6-r95-c5-pilot-v02.md).

[C5 — итоговый анализ24 ответов и рекомендации для будущего C6](e2-6-r95-c5-final-analysis-v02.md).

[C6 — архитектурный синтез, варианты A/B/C и минимальный гибрид](e2-6-r95-c6-architecture-v02.md).
[Исторический план D и критерии E](e2-6-r95-d-plan-v02.md); итог: D ACCEPTED_SCOPED, E FAIL_REGRESSION; Stage F завершён по переданным отчётам.

[D — C-min: реализация, контракты и owner validation](e2-6-r95-d-cmin-v02.md).
[Исторический проект E](e2-6-r95-e-protocol-draft-v02.md); итоговый результат — E3 ниже.

[Историческая подготовка E](e2-6-r95-e-preparation-v02.md); E исполнен на `c4f0560`, итог — E3 ниже.

[E3 — окончательный анализ E: FAIL_REGRESSION](e2-6-r95-e3-results-v02.md),
[28 пар](e2-6-r95-e3-pairs-v02.md), [56 семантических разборов](e2-6-r95-e3-semantic-register-v02.md).

[Историческая подготовка R9.5 F](../AUDITS/E2.6/R9.5/F/README.md); переданные результаты Stage F — в реестре источников F0.

[C1.1.2 — последовательное проведение основного эксперимента](ANIMA-C1.1.2-Staged-Experiment-Report-RU.md). Первый повтор зарегистрирован как FAIL качества; последующие два NOT_RUN. [Результаты и варианты C1.1.3](ANIMA-C1.1.2-Intent-Experiment-Report-RU.md) готовы к рассмотрению владельцем.
