**Текущее состояние, 07.12.2026:** [итоговая сверка F0/F1 и сокращённый F1.6](docs/TESTING/ANIMA-F1-Completion-Report-RU.md). Владелец принял **F1.5_2H_ACCEPTED_SCOPED** на R2 `d0ff3fae8beb7f1dd7d9004d668fec8b21bdb6f5`; 24 ч — **DEFERRED_BY_OWNER / NOT_RUN**. **F1.6_READY_FOR_OWNER_REVIEW**, AC-01–09 PASS в заявленной области; окончательная приёмка остаётся за владельцем. Дальнейший план — ограниченный A1 и параллельный C1.1 после согласования соответствующих контрактов; A/M/C не начаты. GAP-11–13 OPEN, F1.3b_RESEARCH_COMPLETED_IMPLEMENTATION_DEFERRED и исторические отрицательные результаты сохранены. Датированные записи ниже отражают прежние состояния и не отменяют это обновление.

**Решение владельца, 06.12.2026: [F1.4.1-R2_ACCEPTED_SCOPED](docs/TESTING/ANIMA-F1.4-Service-Lifecycle-Report-RU.md#15-решение-владельца).** Принята реализация `d0ff3fae8beb7f1dd7d9004d668fec8b21bdb6f5` в утверждённой синтетической headless-области §6 R2, профили B/T. F14-AC01–12 PASS: 149 планов и восемь дополнительных замеров AC05. Записи ниже сохраняют историю до приёмки. Длительная устойчивость, desktop/Tk, произвольные нагрузки и универсальный предел размера разобранного JSON не приняты; GAP-11–13 OPEN. F1.5 и Sleep 8 МиБ требуют отдельного решения.

**AC05 supplement,06.12.2026:** [F1.4.1-R2_READY_FOR_OWNER_REVIEW](docs/TESTING/ANIMA-F1.4-Service-Lifecycle-Report-RU.md).8new graph measurements наd0ff3fa закрыли только missing AC05 metric;все12AC PASS в утверждённой области.149series не повторялась, код/observer/критерии неизменны.Исторические PARTIAL/BLOCKED/FAIL сохранены;owner acceptance не объявлена,GAP-11–13 OPEN.

**Регистрация R2,06.12.2026:** [F1.4.1-R2_PARTIAL_EVIDENCE_GAP](docs/TESTING/ANIMA-F1.4-Service-Lifecycle-Report-RU.md).149/149COMPLETED/A3consistent,3910PASS/0FAIL/0ERROR/38SKIP,R-08PASS; AC05BLOCKED из-за отсутствия отдельного parsed-JSON size measurement. Остальные11AC PASS в заявленной области; приёмка владельца не объявлена. Код/критерии/Evidence неизменны, GAP-11–13 OPEN. Исторические записи ниже сохраняют свои исходные статусы.

**F1.4.1-R2,06.12.2026:** [F1.4.1-R2_PARTIAL_AWAITING_OWNER_RUNS](docs/TESTING/ANIMA-F1.4-Service-Lifecycle-Report-RU.md). Owner-approved background budget/first-byte→newline AC09; implementationd0ff3fa,149targeted PASS, short preflight positive.149plans checked (10COMPLETED reused/139NOT_RUN). Исторические36e2a7a/4440fe0 verdict и GAP-11–13 OPEN сохранены.

**F1.4.1-R1,06.12.2026:** [F1.4.1-R1_PARTIAL_CPU_LATENCY_CONFLICT](docs/TESTING/ANIMA-F1.4-Service-Lifecycle-Report-RU.md). CPU/latency admission-only conflict по модели; CPU policy не менялась. Независимое AC09 исправление4440fe0:139targeted PASS, strict5s real-time FAIL. Полная квалификация не подготовлена; исходные AC04/07 FAIL, AC09 BLOCKED и GAP-11–13 OPEN сохранены в истории.

**Регистрация полной серии F1.4.1,06.12.2026:** [Отчёт F1.4.1](docs/TESTING/ANIMA-F1.4-Service-Lifecycle-Report-RU.md) — **F1.4.1_PARTIAL_ACCEPTANCE_GATES_FAILED**. 145/145 исполнений,3888 PASS /0 FAIL /0 ERROR /38 SKIP, отдельный R-08 PASS; F14-AC04/07 FAIL, F14-AC09 BLOCKED. Приёмка владельца не объявлена. Записи ниже о handoff/NOT_RUN сохраняют исторический момент; текущая матрица — раздел10 отчёта. Runtime, tests, configs и критерии при регистрации не менялись; GAP-11–13 OPEN.

**06.12.2026 — [F1.4.1_PARTIAL_AWAITING_OWNER_RUNS](docs/TESTING/ANIMA-F1.4-Service-Lifecycle-Report-RU.md).** Явный [service lifecycle](docs/system/service-lifecycle.md) реализован на36e2a7a;127targeted PASS,3869baselineIDs+57new сохранены.145планов owner series проверены, но NOT_RUN; technical PASS/owner acceptance не объявлены. F1.3b_RESEARCH_COMPLETED_IMPLEMENTATION_DEFERRED и GAP-11–13 OPEN сохраняются; C0/R1 не интегрированы.

**Историческая запись подготовки05.12.2026:** [F1.3b_RESEARCH_COMPLETED_IMPLEMENTATION_DEFERRED](docs/ROADMAP/ANIMA-F1.3b-Research-Conclusion-RU.md); C0/R1 заморожены без интеграции. Принятая основа — F1.3a. [Подготовка F1.4.0](docs/RESEARCH/ANIMA-F1.4-Readiness-Report-RU.md) имеет статус **F1.4.0_READY_FOR_OWNER_REVIEW**; реализация не начата, GAP-12 OPEN, M1 не начат.

**05.12.2026 — текущее направление:** [F1.3a](docs/TESTING/ANIMA-F1.3a-Diagnostic-Retention-Report-RU.md#11-решение-владельца-по-f13a-05122026) принят владельцем как **F1.3a_ACCEPTED_SCOPED** на6d5b433. Все AC-01…AC-11 PASS; регрессия3831 PASS / 0 FAIL / 0 ERROR / 38 SKIP, прежние IDs/исходы сохранены. GAP-11 OPEN / частично адресован, count cap не абсолютный bytes/RSS cap; desktop/Tk, concurrency и endurance не подтверждены. Причина увеличения времени регрессии не установлена, наблюдение сохранено для последующего анализа, в том числе Sleep. F1.2 scoped/AC-03 FAIL сохранён. Результат F1.3b зафиксирован в заключении исследования; ниже историческое описание v0.1.

# ANIMA

**Autonomous Neural Intelligence & Modular Architecture**

ANIMA — исследовательский проект модульного агента с сохраняемым опытом.
Цель — система, которая продолжает работу после перезапуска и замены компонентов,
помнит происхождение опыта и позволяет наблюдать, почему она действует.
Языковая модель рассматривается как заменяемый когнитивный компонент такой системы,
а не как её память или главный runtime loop.

Главный вопрос: можно ли развивать память, cognition и действия агента, сохраняя
проверяемую непрерывность данных при замене моделей и оборудования?
Первый релиз ANIMA v0.1 Foundation принят владельцем 15 ноября 2026 года для
детерминированного профиля без обязательных LLM, Godot и Raspberry Pi. История уже завершённых стадий, реализованная архитектура
и планы будущих версий документируются **раздельно**.

## Принятая версия: ANIMA v0.1 Foundation

Главный путь разработки — создание **постоянного детерминированного экземпляра** без обязательных LLM, Godot, Raspberry Pi и периферии. Цели и приёмка — в [контракте версии](docs/versions/v0.1/contract.md); [полная история Stage D0–6](docs/history/stages.md) и [карта исполняемых механизмов](docs/system/README.md) отделены от рабочего плана. Финальный код версии принят на **`0c334a0cc51782eb460028f643ba7c2b83d5e821`**; [решение R-10](docs/versions/v0.1/acceptance.md) и [описание релиза](docs/versions/v0.1/release-notes.md) зафиксированы отдельно. Создание и публикация Git tag `v0.1` — отдельное действие, оно не должно изменять этот SHA.

Запуск из новой пустой директории данных (Linux, Python 3.12+):

```bash
.venv/bin/python -m anima.release_v01 --data-dir /tmp/anima-v01-instance
```

Протокол — по одному JSON-объекту на строку: `{"op":"report","text":"..."}`, `{"op":"search_events","query":"..."}`, `{"op":"context","query":"..."}`, `{"op":"status"}`, `{"op":"stop"}`. Базовый профиль не содержит исполнительных полномочий. Небольшой SQLite sandbox для проверки Goal/Task подключается **только** при явном `--sandbox-door` и в отдельном экземпляре.

Существующие Stage ниже описывают **историю развития и архитектурные исследования**; их `Complete/Planned` не являются критерием выпуска v0.1. Будущие релизы пока не детализируются.

## Статус первого релиза

**15 ноября 2026 года: R-01–R-10 приняты в пределах контракта v0.1.** Финальный Git SHA `0c334a0cc51782eb460028f643ba7c2b83d5e821` проверен CI (Python 3.12/3.13/3.14) и на ноутбуке Python 3.14.4. Публикацию тега `v0.1` необходимо подтверждать отдельно от принятия решения. Конкретные доказательства и границы — [карточка приёмки](docs/versions/v0.1/acceptance.md). Поле `current_stage=7` в [историческом `project.json`](docs/project.json) не обозначает текущую версию.

[Актуальные задачи](docs/roadmap.md) · [Хронология разработки](docs/history/stages.md).

Рабочие компоненты и ограничения — в [архитектуре](docs/system/README.md),
[завершённые и остановленные стадии](docs/history/stages.md) — в хронологии,
показательные проверки — в [результатах](docs/TESTING/Results/README.md).

## Принципы

- Данные экземпляра отделены от общего кода и переносимы между совместимыми компонентами.
- Модули имеют проверяемые границы; логический модуль не требует отдельной платы.
- LLM используется как сменяемый когнитивный механизм; системные сервисы владеют
  памятью, событиями, состоянием, проверкой и исполнением.
- Сначала минимальный наблюдаемый контур и deterministic baseline, затем усложнение
  после измеренной необходимости.
- Принятый замысел, гипотеза и подтверждённая реализация различаются явно.
- FAST предназначен для оперативного reasoning с компактным контекстом; DEEP — для
  более дорогого анализа. Они используют общую память и историю ANIMA, а не являются
  отдельными личностями.
- Hardware и физическая форма выбираются по измеренному workload; корпус не является
  отдельной смысловой целью проекта.
- Код и воспроизводимые результаты предназначены для открытого развития;
  лицензию проекта и права на будущие модели ещё нужно определить.

Сохранение «личности» здесь — перенос идентичности, опыта и правил обновления;
само по себе оно не доказывает субъективное сознание.
[Существенные решения и причины](docs/DECISIONS/README.md).

## Начать работу

Linux/Bash, Git и Python 3.12+. Рабочий контур использует стандартную библиотеку;
для тестов нужен pytest из requirements-dev.txt.

```bash
bash scripts/setup.sh
bash scripts/check.sh
.venv/bin/python -m pytest -q
bash scripts/run.sh
```

Run создаёт или продолжает локальный экземпляр. Его данные резервируются
отдельно от Git. Восстановление, внешний ANIMA_DATA_DIR и наблюдение тестов —
в [эксплуатации](docs/operations.md), [проверках](docs/verification.md) и [правилах документации](docs/documentation.md).
Локальные модели и llama.cpp, конфигурация путей, worktree и Obsidian — [рабочее пространство](docs/workspace.md).
Полная навигация: [документация](docs/README.md).
