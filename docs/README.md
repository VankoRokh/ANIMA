**05.12.2026 — R1-A:** [Реализация и отрицательный preflight](TESTING/ANIMA-F1.3b.1-R1-Sleep-Validation-Report-RU.md), exact `f36d35c`, **F1.3b.1-R1_PARTIAL_PREFLIGHT_RESOURCE_EXCEEDED**.214targeted PASS (75C0+49new+90prior),62C0/R1oracle cases equal,R-08 PASS;54B/C0/R1cases с однимobserverV3,A3 consistent. CPU/latency full-reopen256 остаются существенно выше B:полная серия НЕ ПОДГОТОВЛЕНА, formal gates NOT_RUN,нужен owner decision. ObserverV3 отдельно создан,metric equality58savedDB подтверждена. C0 F1.3b.1_PARTIAL_PERFORMANCE_GATE_FAILED/AC-06 FAIL и все прежние scoped решения сохранены; GAP-12 OPEN,8MiB/timeouts/finalizer/schema/genericinterfaces не менялись,F1.4 не начат.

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

**05.12.2026 — [Архитектурная оценка Sleep F1.3b.2](ROADMAP/ANIMA-F1.3b.2-Architecture-Assessment-RU.md): F1.3b.2_ARCHITECTURE_READY_FOR_OWNER_REVIEW.** Варианты A–F, границы доверия и предложение владельцу; production не изменён, C0/R1 не приняты, GAP-12 OPEN.
