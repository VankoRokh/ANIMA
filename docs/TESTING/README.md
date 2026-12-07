**07.12.2026 · F1_ACCEPTED_SCOPED.** Владелец принял [фундаментальный этап](../TESTING/ANIMA-F1-Completion-Report-RU.md) в установленной области. [A1.0 — подготовка наблюдения CPU и RAM](../RESEARCH/ANIMA-A1.0-Linux-Readiness-Report-RU.md) принята владельцем (A1.0_ACCEPTED). [A1.1 — реализация и короткие проверки](ANIMA-A1.1-Linux-Observation-Report-RU.md) принята владельцем как A1.1_ACCEPTED_SCOPED. Технический FAIL задержки сохраняется. [Подготовка A1.2.0](../RESEARCH/ANIMA-A1.2-Readiness-Report-RU.md) принята владельцем (A1.2.0_ACCEPTED). [A1.2.1](ANIMA-A1.2.1-Process-Self-Observation-Report-RU.md) квалифицирована с техническим статусом A1.2.1_PARTIAL_RESOURCE_GATE_FAILED: три командных latency gate FAIL, readers/R-08/regression PASS. Регистрация готова к решению владельца (A1.2.1_QUALIFICATION_READY_FOR_OWNER_REVIEW); приёмка A1.2.1 не объявлена. Ниже сохранена история этапов.

**F1.5,06.12.2026: F1.5_2H_READY_FOR_OWNER_REVIEW.** [Регистрация2ч и матрица](../RESEARCH/ANIMA-F1.5-Endurance-Readiness-Report-RU.md). F15-AC01–09 PASS,240/240commands,0errors/uncertain,24eligiblep95≤100ms,firststatus112,350ms≤200.2чcompleted,не повторять старые launcher commands ниже;они исторические.24ч NOT_GRANTED/NOT_RUN,требует owner decision/observer review. Runtime/criteria unchanged,GAP-11–13 OPEN,F1.6 не начат.

**F1.5, 06.12.2026: F1.5_PILOT60_PASS_AWAITING_OWNER_2H_RUN.** [Протокол v2](ANIMA-F1.5-Endurance-Verification-Plan-RU.md) утверждён владельцем до нового60с пилота;[результаты и одна команда2ч](../RESEARCH/ANIMA-F1.5-Endurance-Readiness-Report-RU.md). Status109,341ms≤200/report39,399ms≤100;32startup+96service,pending0до30с,readback/reopen PASS,A3CONSISTENT.7200с plan PREPARED/NOT_RUN,24чпослеегоразбора. Предыдущие записи ниже исторические;R2 неизменён,GAP-11–13 OPEN,F1.6 не начат.

[F1.5: проект протокола 2ч/24ч](ANIMA-F1.5-Endurance-Verification-Plan-RU.md) — короткий пилот зарегистрирован; длительные прогоны требуют отдельного решения.

**Решение владельца, 06.12.2026: [F1.4.1-R2_ACCEPTED_SCOPED](ANIMA-F1.4-Service-Lifecycle-Report-RU.md#15-решение-владельца).** Принята реализация `d0ff3fae8beb7f1dd7d9004d668fec8b21bdb6f5` в утверждённой синтетической headless-области §6 R2, профили B/T. F14-AC01–12 PASS: 149 планов и восемь дополнительных замеров AC05. Записи ниже сохраняют историю до приёмки. Длительная устойчивость, desktop/Tk, произвольные нагрузки и универсальный предел размера разобранного JSON не приняты; GAP-11–13 OPEN. F1.5 и Sleep 8 МиБ требуют отдельного решения.

**AC05 supplement,06.12.2026:** [F1.4.1-R2_READY_FOR_OWNER_REVIEW](ANIMA-F1.4-Service-Lifecycle-Report-RU.md).8new graph measurements наd0ff3fa закрыли только missing AC05 metric;все12AC PASS в утверждённой области.149series не повторялась, код/observer/критерии неизменны.Исторические PARTIAL/BLOCKED/FAIL сохранены;owner acceptance не объявлена,GAP-11–13 OPEN.

**Регистрация R2,06.12.2026:** [F1.4.1-R2_PARTIAL_EVIDENCE_GAP](ANIMA-F1.4-Service-Lifecycle-Report-RU.md).149/149COMPLETED/A3consistent,3910PASS/0FAIL/0ERROR/38SKIP,R-08PASS; AC05BLOCKED из-за отсутствия отдельного parsed-JSON size measurement. Остальные11AC PASS в заявленной области; приёмка владельца не объявлена. Код/критерии/Evidence неизменны, GAP-11–13 OPEN. Исторические записи ниже сохраняют свои исходные статусы.

**F1.4.1-R2,06.12.2026:** [F1.4.1-R2_PARTIAL_AWAITING_OWNER_RUNS](ANIMA-F1.4-Service-Lifecycle-Report-RU.md). Owner-approved background budget/first-byte→newline AC09; implementationd0ff3fa,149targeted PASS, short preflight positive.149plans checked (10COMPLETED reused/139NOT_RUN). Исторические36e2a7a/4440fe0 verdict и GAP-11–13 OPEN сохранены.

**F1.4.1-R1,06.12.2026:** [F1.4.1-R1_PARTIAL_CPU_LATENCY_CONFLICT](ANIMA-F1.4-Service-Lifecycle-Report-RU.md). CPU/latency admission-only conflict по модели; CPU policy не менялась. Независимое AC09 исправление4440fe0:139targeted PASS, strict5s real-time FAIL. Полная квалификация не подготовлена; исходные AC04/07 FAIL, AC09 BLOCKED и GAP-11–13 OPEN сохранены в истории.

**Регистрация полной серии F1.4.1,06.12.2026:** [Отчёт F1.4.1](ANIMA-F1.4-Service-Lifecycle-Report-RU.md) — **F1.4.1_PARTIAL_ACCEPTANCE_GATES_FAILED**. 145/145 исполнений,3888 PASS /0 FAIL /0 ERROR /38 SKIP, отдельный R-08 PASS; F14-AC04/07 FAIL, F14-AC09 BLOCKED. Приёмка владельца не объявлена. Записи ниже о handoff/NOT_RUN сохраняют исторический момент; текущая матрица — раздел10 отчёта. Runtime, tests, configs и критерии при регистрации не менялись; GAP-11–13 OPEN.

# Проверки и наблюдаемость

**F1.3a:** [Решение владельца](ANIMA-F1.3a-Diagnostic-Retention-Report-RU.md#11-решение-владельца-по-f13a-05122026) — **F1.3a_ACCEPTED_SCOPED** на6d5b433. Все AC PASS;3831 PASS / 0 FAIL / 0 ERROR / 38 SKIP, прежние IDs/исходы сохранены. GAP-11 OPEN / частично адресован, count cap не absolute bytes/RSS cap; desktop/Tk/concurrency/endurance не подтверждены. Причина роста длительности suite не установлена; наблюдение сохранено для последующего анализа, в частности Sleep. Повторов без новых оснований нет, F1.3b требует отдельного задания.

**F1.2:** [Решение владельца](ANIMA-F1.2-Raw-Optimization-Report-RU.md#15-решение-владельца-по-f12-04122026) — **F1.2_ACCEPTED_SCOPED** на debf47e с известным AC-03 FAIL. Матрица AC и технический F1.2_PARTIAL_PERFORMANCE_GATE_FAILED сохранены; 3808 PASS / 0 FAIL/ERROR / 38 SKIP. Критерии не ослабляются, новых испытаний или оптимизации Raw в F1.2 нет; GAP-13 OPEN / частично адресован, F1.3a требует отдельного задания.

**F1.1:** [baseline report](../RESEARCH/ANIMA-F1.1-Baseline-Report-RU.md): полная18-case Raw матрица и короткие размерные серии зарегистрированы, A3 целостен. Итоговые medians/spread/история/предложения готовы к рассмотрению. Повторных испытаний, изменений реализации и2h/24h нет.

**F1.0:** [предлагаемый протокол F1](ANIMA-F1-Verification-Plan-RU.md) и [выполненная короткая диагностика](../RESEARCH/ANIMA-F1-Readiness-Report-RU.md). Пороги не утверждены; двухчасовые и суточные проверки NOT_RUN. Принятые результаты [F0](ANIMA-F0-Completion-Report-RU.md) сохраняют собственные SHA и ограничения.

**Каноническая методика текущего релиза:** [Verification](../verification.md), [контракт v0.1](../versions/v0.1/contract.md), [карточка приёмки](../versions/v0.1/acceptance.md). Ниже сохранены профильные лабораторные процедуры и исторические исследования; это не самостоятельный альтернативный release gate. [Исходный ноутбучный отчёт](../RELEASES/ANIMA_v0_1_Notebook_Evidence.md) и [архив TV](Results/README.md) относятся к своим SHA.

Организация запуска, роли и scope для documentation-only определены в [регламенте разработки](../development.md#организация-испытаний). Категории и профильные методики ниже сохраняются; последовательное исполнение всех приведённых команд не требуется для каждого изменения.

## Проверки текущей версии ANIMA v0.1

Запускаются из корня проекта в отдельном Git checkout с установленными dev-зависимостями. Используют временные каталоги и не требуют реальной LLM, Godot или Raspberry Pi.

```bash
bash scripts/check.sh
.venv/bin/python -m pytest -q tests/test_release_v01.py tests/test_release_v01_acceptance.py
.venv/bin/python -m scripts.run_release_v01_gate --events 128 --report /tmp/anima-v01-evidence.json
.venv/bin/python -m pytest -q
```

Приёмка различает **функциональное** подтверждение, сохранение источников и **измеренную, но не автоматически принятую** производительность. `FUNCTIONAL_GATE_PASS` не доказывает масштабирование до 10⁵ Events, произвольное отключение питания или корректность новых модулей.

## Лабораторные проверки и эксперименты

Исторические M0–M6-B2, E4 и Source Authority вынесены в [отдельный лабораторный раздел](Laboratory_Integrations.md). Эти тесты не являются обязательными зависимостями обычного v0.1 Runtime. Результаты Stage 7, проверки LLM и тесты производительности остаются ниже как самостоятельные исследовательские методики.

Для ANIMA v0.2 сохранено [техническое задание независимого повторного аудита H5.5 после R1–R5](ANIMA_v0_2_H5_5_Independent_Reaudit_Brief.md). Это историческое задание для проверки зафиксированного кандидата, а не подтверждение готовности v0.2 RC.

Тест доказывает заранее выбранное свойство; эксперимент сравнивает гипотезы.
Число тестов и длительность текущего прогона вычисляет pytest. Они не копируются
в статус или Roadmap. Исторические измерения остаются в отдельных отчётах.

## Команды

Из корня проекта после [Setup](../operations.md#требования-и-установка):

```bash
bash scripts/check.sh
.venv/bin/python -m pytest -q
```

Check — быстрая проверка метаданных/генерируемых блоков, Markdown-ссылок/якорей,
достижимости, code/test references архитектуры, синтаксиса Python/VS Code JSON/Bash
и отсутствия отслеживаемых персональных данных. Он не заменяет pytest.
Pytest проверяет функции, Foundation/D1, CLI/headless и саму систему документации.
Harness создаёт данные в tmp_path; subprocess-тесты явно задают временный ANIMA_DATA_DIR.

## Соответствие семантическому контракту Stage 7

Принятый pre-training/read-only semantic boundary проверяется отдельным
[Stage 7 Semantic Conformance v0](Stage7_Conformance_v0.md), [корпус проверок](Stage7_Conformance_Corpus_v0.md) и [журнал рецензирования](Stage7_Conformance_Review_Log.md).

До model training порядок такой:

```text
accepted semantic boundary
→ owner-reviewed semantic root fixtures
→ deterministic evaluator
→ constrained renderer / grammar
→ vanilla model evaluation
→ measure semantic residual
→ only then LoRA/SFT decision
```

Для первого corpus нужно не меньше 30 root situations; целевой диапазон — 40–50.
Все deterministic-decidable reviewed cases должны проходить с backend model call
count = 0. Partial CONTENT/REVISION results, Evidence replay/dependence,
Unknown/Unbounded time, incomplete coverage, protocol failures и adversarial source
text проверяются отдельно. Shape validity не считается semantic accuracy.

Старые FAST/DEEP audit labels остаются historical regression evidence и не являются
новым untouched training/evaluation gold.

## Реальные локальные модели

Обычный pytest suite проверяет deterministic contracts и fake-LLM сценарии; real-model experiments в него не входят. Они запускаются opt-in через [LLM experiment runner](../../scripts/run_llm_planner_experiment.py) и требуют явно доступных локальных backend и model. Наличие модели или работающего сервера не предполагается; обычные проверки не запускают inference и не загружают модели.

Исторический [ANIMA Tool Model Benchmark v1](Tool_Model_Benchmark.md) сохраняет сравнение лёгких моделей на tool/function-calling bridge: фиксированные 10 сценариев, одинаковые временные Memory/Internal State fixtures, раздельные quality-метрики и измерения latency/ресурсов. Этот benchmark относится к исследовательскому pull/tool path и **не является текущим каноническим FAST contract**. Real-model прогоны benchmark остаются opt-in и не входят в regression pytest suite. Сравнительные прогоны выполнялись по зафиксированному [runtime-профилю ANIMA FAST CPU v1](Tool_Model_Runtime_Profile.md), чтобы параметры `llama-server` не менялись между кандидатами. Representative результаты серии сохранены в [таблице сравнения tool-моделей](Tool_Model_Comparison.md).

Representative saved evidence оформляется отдельным TV report с implementation snapshot, условиями, canonical scenario, измеренными результатами и границами доказанного. Пример — [TV-0042](Results/TV-0042.md): integration Passed отделён от model reliability. Временные captures не заменяют сохраняемый проектный отчёт; каждый диагностический запуск копировать не требуется.

Для production pipeline, закрытого в Stage 5, доступен отдельный [Benchmark v2](Stage5_Benchmark_v2.md):
восемь bounded scenarios на том же inventory моделей; Benchmark v1 сохраняется отдельно как исторический эксперимент другого интерфейса.
Завершённый one-pass прогон документирован там только как preliminary / exploratory
evidence архитектурной границы, не как официальный рейтинг, reliability estimate
или решение о preferred FAST backend. До выбора модели нужны repeated runs с
paraphrased/equivalent scenarios; проценты v1/v2 напрямую не сопоставимы.
Raw captures остаются локальными ignored experimental artifacts.

## Дополнительная проверка когнитивной модели Stage 5

[Runner](../../scripts/run_stage5_smoke.py) проверяет production
`CognitivePipeline → complete_projected → llama.cpp`, отдельно от legacy FAST и
исторических Planner experiments. Обычный pytest не загружает модель и не делает
inference; [runner tests](../../tests/test_stage5_smoke.py) используют fake transport.

```bash
.venv/bin/python -m pytest -q tests/test_stage5_smoke.py
.venv/bin/python scripts/run_stage5_smoke.py
```

По умолчанию используются локальные Qwen3-0.6B-Q8_0 GGUF и llama-server из
`~/Projects/models/qwen3-0.6b/` и `~/Projects/llama.cpp/build/bin/`, endpoint
`http://127.0.0.1:8080`. Пути/endpoint, output и timeout можно задать через `--help`.
Thinking выключен, temperature=0, top-k=1, top-p=1, min-p=0, output limit=32 tokens,
call timeout=30 s, startup timeout=60 s. Неготовый сервер проверяется по readiness;
повторных model calls или output repair нет.

Runner переиспользует готовый сервер с нужной model identity. Если localhost
отклоняет соединение, runner запускает свой сервер по существующему CPU runtime
profile и останавливает только этот child process, включая failure paths. Чужой
сервер не завершается. Instance data создаются только во временном каталоге и
удаляются. Evidence JSON и лог собственного server сохраняются отдельно в
`.benchmarks/stage5-projected-smoke/<UTC timestamp>/` либо по `--output`.

Семь cases: exact arithmetic, missing fact, known infeasible action (zero calls),
один free-text semantic-delivery cognitive request с bounded Memory evidence, constrained action,
явно injected invalid candidate после real completion и controlled transport failure
до HTTP. Это integration smoke, не доказательство независимого memory recall или
model intelligence. Invalid-candidate injection сохраняет исходный real response
отдельно от подставленного backend result; он не выдаётся за ошибку самой модели.

Free-text case проверяет доставку уникального `COBALT47` в реальном projected
request и присутствие marker в raw model response и итоговом ответе при ровно
одном backend attempt / generation / completion, без retry и output repair.
Ответ `COBALT47.` допустим; ответы только `text`, `candidate` или `output_contract`
вместо task content не проходят. Запрос и fixture сохраняются без изменений.
`output_contract="text"` не гарантирует byte-exact форматирование unrestricted
text output. Такая гарантия потребовала бы будущего явного output contract или
constrained decoding и находится вне Stage 5 scope. Candidate-mode
validation остаётся точной: `CONTINUE.` не равен допустимому ID `CONTINUE`.

Evidence содержит model hash/server identity, параметры, projected view, role и
native prompts, raw response, final validation, attempt/completion counts и terminal
failure classification. Backend attempt, generation POST `/completion` и successful
backend completion — разные счётчики; `/apply-template` не считается generation.
В исправном live smoke три real generations; controlled failure даёт 1 backend
attempt / 0 generations / 0 completions. Любой failed case сохраняется и возвращает
nonzero exit status. Smoke сам по себе не определяет stage status; закрытие Stage 5
подтверждено отдельным acceptance report [TV-0043](Results/TV-0043.md).

## Наблюдать процесс

```bash
.venv/bin/python -m pytest -v -s tests/test_d1_validation.py
```

Показываются шаги wake → user_input → sleep, решения memory stored/skipped,
итоговая проверка эквивалентности CLI/headless и timings/CPU/peak RSS.
Остальные проверки удобно смотреть через `-v`; `-s` отключает захват stdout.
Данные trace/snapshot/metrics доступны через Runtime и harness; GUI/TUI —
представления над этим слоем и пока не обязательны. При росте параллельных
состояний потребность в визуальном интерфейсе оценивается отдельно.

## Исторические измерения производительности

Stage 1.12 использует отдельный runner, чтобы 100k-набор не входил в обычный
regression suite:

```bash
.venv/bin/python scripts/benchmark_stage1.py
```

По умолчанию каждый размер `1000`, `10000`, `100000` запускается в отдельном
subprocess. Это позволяет независимо измерить peak RSS. Runner фиксирует Event
append throughput, synthetic SQLite seed throughput, Memory create/update,
Entity/Knowledge lookup, FTS, 1-hop Relations, Retrieval, FAST/DEEP Context,
полный EventProcessing batch, CPU, RAM и размеры файлов.

Synthetic SQLite seed нужен только для воспроизводимого наполнения базы и явно
отделён от production `MemoryStore.create_memory()` latency. Результат сохраняется
в `.benchmarks/stage1-performance.json`; каталог локальный и не отслеживается Git.
Для проверки самого benchmark-контура в обычном pytest используется маленький
`tests/test_performance_baseline.py`, а не полный 1k/10k/100k прогон.

## Уровни и критерии

| Уровень | Что проверяет | Когда сохранять результат |
|---|---|---|
| Check | Целостность проекта и документации | Если обнаружена значимая проблема |
| Feature test | Новое поведение, отрицательные/граничные случаи | Первый показательный результат или регрессия |
| Stage validation | Целевое свойство этапа целиком | При закрытии Stage |
| Experiment | Гипотеза против baseline на одинаковых условиях | Если результат влияет на решение, включая Failed/Inconclusive |

До реализации этапа задаются Goal, Observable result, условия старта, Required
work, Test scenarios, Regression scope, Acceptance criteria и Evidence.
Текущие релизные критерии — в [контракте v0.1](../versions/v0.1/contract.md), а исторические этапы — в [хронологии](../history/stages.md). Эксперименты — в [RESEARCH](../RESEARCH/README.md) и первичном [Research Track](../ROADMAP/Research.md). Список функций не заменяет проверяемый
результат. Если свойство нельзя наблюдать, сначала создаётся наблюдаемость.

## Показательные отчёты

[Реестр результатов](Results/README.md) генерируется из метаданных `Results/TV-*.md`.
Обычные успешные прогоны остаются в терминале; копировать каждый запуск не нужно.
Сохраняются закрытие этапа, новый механизм, важный аварийный/граничный случай,
существенная регрессия/исправление и сравнение альтернатив.

Новая запись начинается с плоского YAML frontmatter. Значения задаются JSON-строками
в двойных кавычках; это поддерживаемое подмножество YAML без внешнего парсера:

```yaml
---
id: "TV-0004"
title: "Краткое название проверки"
date: "2026-10-24"
stage: "1"
result: "Passed"
snapshot: "полный SHA проверенного commit"
---
```

Имя файла совпадает с id. Допустимы Passed/Failed/Inconclusive; snapshot — commit
или явно `not-recorded` для перенесённого старого результата. После метаданных
нужны разделы «Цель», «Условия», «Сценарий и входные данные», «Ожидаемый результат»,
«Фактический результат», «Метрики», «Доказано», «Не доказано».
Задать команды воспроизведения и связи со Stage/ADR; метрики без измерений
отмечать как отсутствующие. При эксперименте дополнительно фиксируются baseline,
метод и метрики до запуска. Проверка целостности архива не заменяет проверку restore.

После добавления выполнить `python3 scripts/update_docs.py` и Check.
Нельзя дописывать отсутствующий commit, лог или результат по догадке.

[Приёмка инфраструктуры A5.1 и подготовка A5.2](Infrastructure_A5_1.md) — отдельный ограниченный acceptance scope, не полная регрессия ANIMA.

## Подготовка испытаний F1.4

[Предлагаемый протокол F1.4](ANIMA-F1.4-Verification-Plan-RU.md) — OWNER_DECISION_REQUIRED, future candidate и full plans отсутствуют. [Readiness](../RESEARCH/ANIMA-F1.4-Readiness-Report-RU.md) фиксирует8PASS коротких проверок существующей принятой основы, не проверку реализации F1.4. [Решение F1.3b](../ROADMAP/ANIMA-F1.3b-Research-Conclusion-RU.md) сохраняет C0 AC-06 FAIL, R1 AC-06 NOT_RUN,8MiB незавершёнными и GAP-12 OPEN.

## F1.4.1 — service lifecycle

[Канонический отчёт](ANIMA-F1.4-Service-Lifecycle-Report-RU.md) — **F1.4.1_PARTIAL_AWAITING_OWNER_RUNS**, exact implementation36e2a7a,127PASS targeted и3926collected IDs (3869baseline+57new). [Протокол](ANIMA-F1.4-Verification-Plan-RU.md) утверждён отдельным заданием;145immutable plans (143qualification/R-08/full regression) ещё NOT_RUN. Предыдущий раздел F1.4.0 отражает подготовку до разрешения реализации.

[A1.1-R1 — диагностика задержки команд](ANIMA-A1.1-R1-Resource-Diagnostics-Report-RU.md). Офлайн-анализ завершён, причина относительного превышения UNKNOWN, исходный FAIL сохраняется.

[A1.2.1-D1 — диагностика ресурсной деградации](ANIMA-A1.2.1-D1-Resource-Diagnostics-Report-RU.md). A1.2.1_D1_READY_FOR_OWNER_REVIEW; P-10 FAIL сохранён, физический диагностический проект ожидает решения владельца.
