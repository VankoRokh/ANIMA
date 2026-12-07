**07.12.2026 · F1_ACCEPTED_SCOPED.** Владелец принял [фундаментальный этап](TESTING/ANIMA-F1-Completion-Report-RU.md) в установленной области. [A1.0 — подготовка наблюдения CPU и RAM](RESEARCH/ANIMA-A1.0-Linux-Readiness-Report-RU.md) принята владельцем (A1.0_ACCEPTED). [A1.1 — реализация и короткие проверки](TESTING/ANIMA-A1.1-Linux-Observation-Report-RU.md) принята владельцем как A1.1_ACCEPTED_SCOPED. Технический FAIL задержки сохраняется. [Подготовка A1.2.0](RESEARCH/ANIMA-A1.2-Readiness-Report-RU.md) принята владельцем (A1.2.0_ACCEPTED). [A1.2.1](TESTING/ANIMA-A1.2.1-Process-Self-Observation-Report-RU.md) квалифицирована с техническим статусом A1.2.1_PARTIAL_RESOURCE_GATE_FAILED: три командных latency gate FAIL, readers/R-08/regression PASS. Регистрация готова к решению владельца (A1.2.1_QUALIFICATION_READY_FOR_OWNER_REVIEW); приёмка A1.2.1 не объявлена. Ниже сохранена история этапов.

**F1.5,06.12.2026: F1.5_2H_READY_FOR_OWNER_REVIEW.** [Регистрация2ч и матрица](RESEARCH/ANIMA-F1.5-Endurance-Readiness-Report-RU.md). F15-AC01–09 PASS,240/240commands,0errors/uncertain,24eligiblep95≤100ms,firststatus112,350ms≤200.2чcompleted,не повторять старые launcher commands ниже;они исторические.24ч NOT_GRANTED/NOT_RUN,требует owner decision/observer review. Runtime/criteria unchanged,GAP-11–13 OPEN,F1.6 не начат.

**F1.5, 06.12.2026: F1.5_PILOT60_PASS_AWAITING_OWNER_2H_RUN.** [Протокол v2](TESTING/ANIMA-F1.5-Endurance-Verification-Plan-RU.md) утверждён владельцем до нового60с пилота;[результаты и одна команда2ч](RESEARCH/ANIMA-F1.5-Endurance-Readiness-Report-RU.md). Status109,341ms≤200/report39,399ms≤100;32startup+96service,pending0до30с,readback/reopen PASS,A3CONSISTENT.7200с plan PREPARED/NOT_RUN,24чпослеегоразбора. Предыдущие записи ниже исторические;R2 неизменён,GAP-11–13 OPEN,F1.6 не начат.

**F1.5: подготовка к рассмотрению.** [Пилот и ограничения](RESEARCH/ANIMA-F1.5-Endurance-Readiness-Report-RU.md), [проект протокола](TESTING/ANIMA-F1.5-Endurance-Verification-Plan-RU.md).2ч/24ч NOT_RUN;110,454ms против draft100ms требует решения. Runtime R2 принят и неизменен.

**Решение владельца, 06.12.2026: [F1.4.1-R2_ACCEPTED_SCOPED](TESTING/ANIMA-F1.4-Service-Lifecycle-Report-RU.md#15-решение-владельца).** Принята реализация `d0ff3fae8beb7f1dd7d9004d668fec8b21bdb6f5` в утверждённой синтетической headless-области §6 R2, профили B/T. F14-AC01–12 PASS: 149 планов и восемь дополнительных замеров AC05. Записи ниже сохраняют историю до приёмки. Длительная устойчивость, desktop/Tk, произвольные нагрузки и универсальный предел размера разобранного JSON не приняты; GAP-11–13 OPEN. F1.5 и Sleep 8 МиБ требуют отдельного решения.

**AC05 supplement,06.12.2026:** [F1.4.1-R2_READY_FOR_OWNER_REVIEW](TESTING/ANIMA-F1.4-Service-Lifecycle-Report-RU.md).8new graph measurements наd0ff3fa закрыли только missing AC05 metric;все12AC PASS в утверждённой области.149series не повторялась, код/observer/критерии неизменны.Исторические PARTIAL/BLOCKED/FAIL сохранены;owner acceptance не объявлена,GAP-11–13 OPEN.

**Регистрация R2,06.12.2026:** [F1.4.1-R2_PARTIAL_EVIDENCE_GAP](TESTING/ANIMA-F1.4-Service-Lifecycle-Report-RU.md).149/149COMPLETED/A3consistent,3910PASS/0FAIL/0ERROR/38SKIP,R-08PASS; AC05BLOCKED из-за отсутствия отдельного parsed-JSON size measurement. Остальные11AC PASS в заявленной области; приёмка владельца не объявлена. Код/критерии/Evidence неизменны, GAP-11–13 OPEN. Исторические записи ниже сохраняют свои исходные статусы.

**F1.4.1-R2,06.12.2026:** [F1.4.1-R2_PARTIAL_AWAITING_OWNER_RUNS](TESTING/ANIMA-F1.4-Service-Lifecycle-Report-RU.md). Owner-approved background budget/first-byte→newline AC09; implementationd0ff3fa,149targeted PASS, short preflight positive.149plans checked (10COMPLETED reused/139NOT_RUN). Исторические36e2a7a/4440fe0 verdict и GAP-11–13 OPEN сохранены.

**F1.4.1-R1,06.12.2026:** [F1.4.1-R1_PARTIAL_CPU_LATENCY_CONFLICT](TESTING/ANIMA-F1.4-Service-Lifecycle-Report-RU.md). CPU/latency admission-only conflict по модели; CPU policy не менялась. Независимое AC09 исправление4440fe0:139targeted PASS, strict5s real-time FAIL. Полная квалификация не подготовлена; исходные AC04/07 FAIL, AC09 BLOCKED и GAP-11–13 OPEN сохранены в истории.

**Регистрация полной серии F1.4.1,06.12.2026:** [Отчёт F1.4.1](TESTING/ANIMA-F1.4-Service-Lifecycle-Report-RU.md) — **F1.4.1_PARTIAL_ACCEPTANCE_GATES_FAILED**. 145/145 исполнений,3888 PASS /0 FAIL /0 ERROR /38 SKIP, отдельный R-08 PASS; F14-AC04/07 FAIL, F14-AC09 BLOCKED. Приёмка владельца не объявлена. Записи ниже о handoff/NOT_RUN сохраняют исторический момент; текущая матрица — раздел10 отчёта. Runtime, tests, configs и критерии при регистрации не менялись; GAP-11–13 OPEN.

**06.12.2026 — [F1.4.1_PARTIAL_AWAITING_OWNER_RUNS](TESTING/ANIMA-F1.4-Service-Lifecycle-Report-RU.md).** Явный [service lifecycle](system/service-lifecycle.md) реализован на36e2a7a;127targeted PASS,3869baselineIDs+57new сохранены.145планов owner series проверены, но NOT_RUN; technical PASS/owner acceptance не объявлены. F1.3b_RESEARCH_COMPLETED_IMPLEMENTATION_DEFERRED и GAP-11–13 OPEN сохраняются; C0/R1 не интегрированы.

**Историческая запись подготовки05.12.2026:** [F1.3b_RESEARCH_COMPLETED_IMPLEMENTATION_DEFERRED](ROADMAP/ANIMA-F1.3b-Research-Conclusion-RU.md); C0/R1 заморожены без интеграции. Принятая основа — F1.3a. [Подготовка F1.4.0](RESEARCH/ANIMA-F1.4-Readiness-Report-RU.md) имеет статус **F1.4.0_READY_FOR_OWNER_REVIEW**; реализация не начата, GAP-12 OPEN, M1 не начат.

**Текущее состояние на05.12.2026:** [F1.3a](TESTING/ANIMA-F1.3a-Diagnostic-Retention-Report-RU.md#11-решение-владельца-по-f13a-05122026) — **F1.3a_ACCEPTED_SCOPED** владельцем на6d5b433. AC-01…AC-11 PASS,3831 PASS / 0 FAIL / 0 ERROR / 38 SKIP; прежние test IDs/исходы сохранены. GAP-11 OPEN / частично адресован, count cap не absolute bytes/RSS cap; desktop/Tk, concurrency и длительная устойчивость не подтверждены. Наблюдение о росте длительности suite сохранено для дальнейшего анализа, в частности Sleep; причина неизвестна. F1.2 scoped/AC-03 FAIL/GAP-13 OPEN сохранены; [roadmap](roadmap.md). F1.3b завершён как исследование, его реализация отложена; Console заморожена.

# Документация ANIMA

**Здесь начинается работа с проектом.** Все объяснения написаны на русском языке. Стабильные идентификаторы кода, Stage, FAST/DEEP, JSON-поля и названия протоколов сохраняются как технические имена.

## Куда идти

[Регламент разработки и инфраструктуры](development.md) — организация работ, роли, автономные испытания CLI A2–A4, scoped acceptance A5 и Development Console A6; краткие правила агентов — в корневом `AGENTS.md`. [Архитектурная основа A7.0](development.md#a7--автоматизированный-workflow-проект-a70) и [resolver A7.1](development.md#a71--audit-package-profiles) и [coordinator A7.2](development.md#a72--autonomous-workflow-coordinator) описывают автоматизацию; [deterministic summary A7.3](development.md#a73--deterministic-result-summary) реализована; [GUI integration A7.4](development.md#a74--automated-workflow-gui-integration) реализована; A7.5 пока не реализован.

Канонические входы: [дорожная карта](roadmap.md), [история](history/README.md), [архитектура](system/README.md), [исследования](RESEARCH/README.md), [контракт v0.1](versions/v0.1/contract.md), [приёмка v0.1](versions/v0.1/acceptance.md), [ресурсы R-08](versions/v0.1/resources.md), [эксплуатация](operations.md), [рабочее пространство](workspace.md), [верификация](verification.md) и [правила ведения](documentation.md). Старые пути `ROADMAP/`, `STAGES/` и `RELEASES/` пока сохранены для исторических ссылок.

| Вопрос | Раздел | Что там находится |
| --- | --- | --- |
| Что принято в v0.1? | [Контракт](versions/v0.1/contract.md), [приёмка](versions/v0.1/acceptance.md) и [релизные заметки](versions/v0.1/release-notes.md) | Профиль, R-01–R-10, точный SHA и известные ограничения |
| Как мы сюда пришли? | [История разработки](history/README.md), [Core](history/core-v0.1.md) и [Memory](history/memory-integration.md) | Stage D0–11, typed Core и параллельная интеграция после Stage 6 |
| Как устроена система сегодня? | [Архитектура и исполняемые профили](system/README.md) | Runtime, Events/Authority, Memory, Goals/Execution, FAST/DEEP и SLEEP с кодом и профильными тестами |
| Что дальше? | [Дорожная карта](roadmap.md) | Завершённый v0.1 и направления будущих исследований без преждевременного назначения следующей версии |
| Какие идеи остались экспериментами? | [Исследования](RESEARCH/README.md) | Memory E1–E4, VAL/M0–M6, альтернативы и не принятые гипотезы |
| Что подтверждено испытаниями? | [Проверки и доказательства](verification.md), [исторические методики](TESTING/README.md) и [TV](TESTING/Results/README.md) | Условия, сценарии, SHA, Passed/Failed/Inconclusive, release gate и ограничения |
| Почему приняты именно такие решения? | [Архитектурные решения](DECISIONS/README.md) | ADR-001–010 и причины отказа от альтернатив |
| Как запустить и перенести экземпляр? | [Эксплуатация](operations.md) | Установка, профили v0.1, резервирование и восстановление |
| Как устроить локальные папки, модели, llama.cpp, worktree? | [Рабочее пространство](workspace.md) | Пути, локальная конфигурация, правила очистки и Obsidian |
| Где прежние материалы? | [Архив](ARCHIVE/README.md) | История старых структур и переносов |

**Быстрый маршрут:** [назначение ANIMA](../README.md) → [релиз v0.1](versions/v0.1/acceptance.md) → [действующая архитектура](system/README.md) → [история развития](history/stages.md).

## Статусы и терминология

Не смешивать **пять разных понятий**:

- **Историческая стадия (Stage)** — доказанное свойство на момент отдельного этапа. Старые `Complete / Planned / Stopped` остаются в [`project.json`](project.json).
- **Релиз** — конкретный зафиксированный набор функций, принимаемый через [отдельный контракт](versions/v0.1/contract.md). Завершение Stage не равнозначно выпуску версии.
- **Реализованный модуль** — код и интерфейсы существуют, но они могут быть необязательными для базовой сборки.
- **Проверенный эксперимент** — лаборатория прошла свои тесты, но это не значит, что её механизм включён в production.
- **Идея/исследование** — предложение без принятого релизного обязательства.

Например, Stage 4 `Stopped` не отменяет полезности Executor/Verification, а Stage 7 `Planned` не запрещает выпуск детерминированного v0.1. Историческое `current_stage=7` не является текущим списком задач релиза.

## Правила ведения

- **Один факт — одно каноническое место:** цели версии → `versions/`; история и статус Stage → `project.json` / `history/`; действующие механизмы → `system/`; исследования → `RESEARCH/`; первичные доказательства → `TESTING`; причины выбора → `DECISIONS`.
- Обзорные страницы могут ссылаться на один и тот же компонент, но не должны создавать альтернативные версии его контракта.
- Исходные TV-отчёты и проверенные commit не исправляются задним числом. Неподтверждённые результаты помечаются явно.
- Генератор `scripts/update_docs.py` меняет только `AUTO:...` блоки; не редактировать их вручную. Синтаксис, ссылки и доступность страниц проверяет `bash scripts/check.sh`.
- Если предлагается изменить фундаментальную границу полномочий или формат хранения, сначала определить инвариант, миграцию и критерии приёмки. Развитие компонентов допустимо, но не через скрытую несовместимость.
- Будущие релизы сохраняются как концепции. Полные этапы и приёмка создаются **только для выбранного следующего релиза**.
- Исторические черновики, пока на них ссылаются тесты и отчёты, не перемещать механически: [архивная карта](ARCHIVE/Development_Snapshots.md) и Git сохраняют путь к первичным данным.

**Для обновления документации:** `python3 scripts/update_docs.py --check`, затем `bash scripts/check.sh`. Полный редакционный порядок: [правила документации](documentation.md); исполняемые команды: [Verification](verification.md).
