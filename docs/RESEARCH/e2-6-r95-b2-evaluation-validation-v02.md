# B2 — проверяемость экспериментальной оценки R95-03

**Текущий итог: B2 ACCEPTED_SCOPED; R95-03 CLOSED_OWNER_VALIDATED** на
`82f3fa8473d81954ff2f1b31cea055747aeb687c`. Исторические PENDING/NOT_RUN ниже
относятся к подготовительным записям; окончательное решение — в конце страницы.

## Граница и исходные источники

Разрешённый владельцем этап от 2 декабря 2026 года; ветка
`work/v02-e26-r95-b2` от финализированного B1 `b9fac47`.
Изучены регламент, Verification, R944/R945c, независимый R9.5 отчёт и `recount.py`
из оригинального reproduction ZIP вне Git. Минимум §8 независимого отчёта
требует fail-closed identity/order/strata/source-derived verdict и независимого
пересчёта. Runtime, когнитивные профили, frozen требования, prompts и бюджеты
не изменяются. Development Console заморожена, этапы C–F не начаты.

## Дефект и источники истины

[Evaluator](../../labs/virtual_anima_lab/python/lifecycle/e26_r944_analysis.py)
доверял completeness, cluster и availability из pair JSON, а счётчики читал
отдельно из trajectories. Допускал неполное множество зарегистрированных пар
с отдельными gates, включая median calls. Pair JSON является производной копией,
а не независимым доказательством качества или полноты выборки.

| Показатель | Проверяемый источник |
| --- | --- |
| Scenario, profile, cluster, stratum, AB/BA, N | Execution manifest; R945c сравнивается с утверждённым immutable plan/hash; case requirements со штатным frozen корпусом |
| Completeness / common verdict | Frozen Raw + source/native journal verification; повторное evaluate_completion из turn/journal; отдельный подсчёт requirement units |
| Model calls, terminal metadata, usage | calls.jsonl + отдельный claim-projection call + соответствующие wire exchanges |
| Redundant acquisition rows | Повторяющиеся scoped source identities из admitted journal rows |
| Post-sufficiency typed research calls | Common completion на каждом call prefix; учитываются только последующие typed research proposals |
| Accepted final | Терминальный turn status; не является Task success |
| Secondary Hybrid / consumer inputs | Existing exported-result reconstruction и равенство result.json экспортированному Cognitive Result |
| CI / cluster denominator | Context means, вложенные Control/Host, 14 template-seed clusters; отдельная агрегация/bootstrap/quantile implementation |
| Planned / completed / received | Manifest, exact pair/trajectory/initial-state sets, summary и реальные wire exchanges |

[Обязательный validator](../../labs/virtual_anima_lab/python/lifecycle/e26_evaluation_validation.py)
вызывается до вычисления gates в общем R944 evaluator; R945c supplement использует
этот же вход. Противоречие/отсутствие данных останавливает оценку до публикации
научного JSON. Анализ не восстанавливает отсутствующие исторические результаты.
Отчёт включает SHA-256 проверенных первичных файлов; изменение этих bytes
между валидацией и публикацией блокирует результат.
Технический статус VALID_IN_CHECKED_SCOPE, научные gates и независимость проверки
разделены. Численное согласование проверяется с допуском 1e-12, frozen границы
научных gates не меняются. Boolean не заменяет числовую метрику.

## Проверки и исторический пересчёт

Новые [позитивные и негативные controls](../../tests/test_e26_evaluation_validation.py)
проверяют подмену completeness, common verdict вместе с ratio, profile, cluster,
availability, pair identity, AB/BA, missing/duplicate pairs, неверный знаменатель,
pair/metrics contradiction, incomplete run, missing journal и необоснованный
verdict при отказе validator. Синтетические 560 пар используются только для
metadata boundary; настоящая trajectory validation проверяется отдельно.
Существующие R944/R945c controls сохраняются.

Новые Evidence: `~/ANIMA-Evidence/v0.2/E2.6/B2/`, исключительно новые файлы.
`targeted-03.log`: **46 passed / 5,30 с**; с documentation tests
`targeted-04.log`: **73 passed / 12,93 с**. Дополнительные primary/wire/timing/unit
controls: `targeted-06.log`, **28 passed / 5,97 с**; обязательность R945c
Hybrid при удалении aggregate: `targeted-07.log`, **29 passed / 6,95 с**.
Static checks (`git diff --check`, update_docs, check.sh) прошли; после commit
повторяются на чистом финальном SHA. Ранние отрицательные записи сохранены:
`targeted-02.log` содержит ошибку fixture stratum (общий mock requirement вместо
реальных case requirements); исправлена fixture, production критерий не ослаблен.

Исторический источник:
`~/ANIMA-Evidence/v0.2/E2.6/R9.4/r945c-c4f4eb0/`;
manifest `preparation/execution/execution-manifest.json`, данные `fresh/`.
Новые отчёты `historical-analysis-03.json`, усиленный `historical-analysis-04.json`
и финальный `historical-analysis-05.json` с primary hashes сохраняются отдельно.
Дополнительно проверены exported Hybrid,
result binding, frozen requirements и initial-state sets. Ранние ошибки
`historical-analysis-01.log` / `02.log` сохранены: exporter включает projection
в all calls, а RESEARCH_TERMINATED требует сохранения terminal control fields.
Исправлен validator, исторические bytes не менялись.

| Итог R945c | Значение |
| --- | --- |
| Проверенные пары / траектории / received requests | 560 / 1120 / 3060 |
| Baseline completeness | 0,8214285714285714 |
| Candidate completeness | 0,5892857142857143 |
| Delta B−A | −0,23214285714285715 |
| 95% CI, отдельный расчёт | [−0,4285714285714285; −0,05357142857142856] |
| Completeness gate | FAIL_OBSERVED_REGRESSION |
| Joint reduction gate | INCONCLUSIVE |
| Stable adoption r945/0.1 | Не рекомендован; прежний отрицательный вывод воспроизведён |

Различия порядка 1e-16 между двумя CI обусловлены численной агрегацией и
интерполяцией; они не меняют отрицательную верхнюю границу. Ожидаемые значения
не зашиты в validator. Оригинальный `recount.py` из R9.5 ZIP также отдельно
исполнен без изменения алгоритма: `r95-reference-recount.json` содержит тот же
CI/means и SHA-256 исходного скрипта. Это исполнение методики аудитора разработчиком,
не новый независимый verdict. Новый научный experimental run не выполнялся.

## Доказательная сила и оставшаяся работа

Отдельный подсчёт unit coverage и bootstrap не вызывает `_coverage`,
`cluster_differences` или `interval` основного evaluator. Это независимая
численная реализация внутри developer validation, не новый независимый аудит.
Source/native/result reconstruction переиспользует общий штатный verifier.
Происхождение согласованно подделанного архива, backend attestation, prose truth,
внешний мир и generalized causal benefit не доказаны. I/O instrumentation и
first-divergence diagnostics сохраняются как recorded secondary diagnostics,
не как независимые аппаратные измерения.

**R95-03: FIX_IMPLEMENTED, historical validation PASS в указанной области;
окончательное owner acceptance PENDING.** Первоначальная подготовка полной
регрессии имела статус **NOT_RUN**; владелец выполнил запуск, прерванный
инфраструктурной ошибкой. Разбор и новый handoff — ниже. До её результата B2 не объявляется полностью испытанным/принятым.
Первоначальные wrapper/plan сохранены как исторические inputs в
`~/ANIMA-Evidence/v0.2/E2.6/B2/owner-validation.py` и `owner-handoff.json`.
Не использовать их повторно: актуальная команда повторного запуска указана ниже.
Следующий этап не разрешён этим handoff.


## Разбор пользовательского запуска B2

Проверяемый SHA `f5476d06af781ffd0b54d71edda2b70f4fb46010`;
исходные `owner-result.json`, `owner-validation.py`, A2/A3 и journals сохранены
без изменения. Каталог запуска:
`~/ANIMA-Evidence/runs/b2-f5476d06af78/b2-full-f5476d06af78/`.
Новые диагностические Evidence: `~/ANIMA-Evidence/v0.2/E2.6/B2/finalization-01/`.

### Установленные причины и классификация

1. **Дефект инфраструктуры исполнения.** `steps/full-regression.result.json`
   и `terminal.json` содержат FAILED / INFRASTRUCTURE_ERROR,
   `[Errno 3] No such process`, duration 89,669 с для step, exit_code=null.
   В [runner](../../scripts/dev_runner.py) монитор сканирует все процессы через
   `members()` → `proc()` → чтение `/proc/<pid>/stat`. При исчезновении процесса
   чтение может дать не только ENOENT, но и ESRCH / ProcessLookupError.
   Обрабатывался только FileNotFoundError. Остальное попадало в общий обработчик
   инфраструктурной ошибки с остановкой workload. Детерминированная инъекция ESRCH
   в stat чужого исчезающего процесса воспроизвела отказ; до исправления
   `runner-red.log`: 2 failed, 3 passed. После исправления workload завершается.
   Исходный record не сохранял traceback и исчезнувший PID; конкретный процесс
   исторического ESRCH не установлен. Исправлен воспроизводимый путь отказа,
   согласующийся с сохранёнными наблюдениями. Ошибки permission/I/O по-прежнему
   распространяются, проверки session/PID reuse и остановки группы не ослаблены.
2. **Отдельный дефект теста в headless окружении.** В stdout до прерывания
   уже был один `F`. Сопоставление с collect-only на том же исходном tree указывает
   на `test_text_and_table_interactions`; в точном allowlisted окружении он
   отдельно воспроизвёл CalledProcessError. При отсутствии DISPLAY `pytest.skip`
   вызывался внутри обычного дочернего Python, где превращался в exit 1, затем
   в FAIL родительского теста. Skip перенесён перед запуском child. Assertions
   GUI-теста не изменялись. Новый контроль запрещает запуск child без DISPLAY.
   `headless-original.log`: 1 failed; `headless-fixed.log`: 3 passed, 1 skipped.
   Это не развитие Development Console и не доказательство desktop coverage.
3. **A3 корректно обозначил недостаток Evidence.** В `artifacts/` нет JUnit,
   stdout обрывается около 23%, итоговой строки pytest нет, подтверждённого exit
   нет. A3 `missing=['artifacts/full-regression.xml']`, normalized UNKNOWN /
   trusted=false / `No completed process result`; testcase counts недоступны.
   `issues=[]` относится к противоречиям и не отменяет `missing`.
   Хэши сохранённого receipt/report/COMPLETE проверены без регенерации.
4. **Дефект пользовательского вывода wrapper.** Печать `str(counts)` скрывала
   причины за `None`. В [A3](../../scripts/dev_report.py) добавлено чистое
   текстовое представление `owner_summary`: execution reason, недоступность
   числа тестов, недостающие artifacts; частичные counts не становятся
   подтверждёнными итогами. Новый task-local wrapper использует это представление
   и сохраняет `count_status`, execution/criterion reasons, missing в JSON.
   Старый wrapper остаётся историческим input исходного immutable plan.

Это не доказательство runtime-регрессии ANIMA. В неполном suite могли оставаться
и другие проблемы: полноценного положительного или отрицательного общего verdict
из имеющихся данных восстановить нельзя. Текущая проверка сохранённой workload
identity — LOST; повторный запуск прежнего run не производится.

### Проверки, статус и повторная приёмка

`targeted-01.log`: **83 passed / 9,55 с** — runner lifecycle, process ownership,
A3 и тестовые взаимодействия. Отдельный headless контроль: **3 passed, 1 skipped**.
Documentation tests: **27 passed / 6,74 с**, `documentation.log`.
После обработки отсутствующего state повторены formatter controls: **2 passed**,
`owner-summary-final.log`. Markdown/static checks прошли; повторяются на финальном SHA.
Старые SHA-256 исходного run сохранены в `original-run-sha256.json`; финальная
проверка подтверждает их неизменность. Runtime и научный evaluator не менялись,
исторический R945c completeness FAIL и отрицательная adoption recommendation
сохраняются с исходной областью доказательств, без переноса PASS на новый SHA.

**B2 owner acceptance PENDING; R95-03 FIX_IMPLEMENTED.** Предыдущая полная
регрессия FAILED/INCOMPLETE; новая полная регрессия **NOT_RUN**.
Необходим новый полный запуск на финальном snapshot, без фильтров или исключения
тестовых файлов. По правилу 8 AGENTS подготовлены новый A2 plan/run и одна команда
владельца (после commit привязаны к полному SHA):

```bash
/home/vanko/Projects/ANIMA/.venv/bin/python -B /home/vanko/ANIMA-Evidence/v0.2/E2.6/B2/finalization-01/owner-validation.py
```

Новый `owner-handoff.json`, stdout/stderr/JUnit, A3 receipt и `owner-result.json`
сохраняются автоматически в новых каталогах; терминал показывает причины и
действие при недоступности данных. После результата требуется анализ B2;
этап C и независимый аудит не начинаются. Полная приёмка не заявляется заранее.


## Finalization 02 — завершённая регрессия с тремя FAIL

Испытанный SHA `d8975cfa481306aad70d075cd4bfb20fbcc9bcff`; полный run
`~/ANIMA-Evidence/runs/b2-finalization-d8975cfa4813/b2-full-retry-d8975cfa4813/`.
Проверены JUnit, stdout/stderr, terminal/step outcome и сохранённый A3 bundle
по receipt/report/COMPLETE hashes. Execution **COMPLETED**, pytest exit **1**,
265,706 с; A3 **CONSISTENT**, authoritative_final=true, criterion FAIL.
Всего 3757: **3716 passed, 3 failed, 0 errors, 38 skipped**.
Это завершённый отрицательный результат тестов, не новый сбой runner или A3.
Acceptance REQUIRES_REVIEW обоснован.

### Три провала: причина, серьёзность, исправление

Все три — **P2 / Medium**: нарушена совместимость offline replay существующих
экспортированных результатов; изменение runtime или новый научный регресс этим
не установлены. Неизменённые исходные тесты повторно прошли в целевом наборе.

| Тест | Первопричина | Исправление / проверка |
| --- | --- | --- |
| `tests.test_e26_r942_policy::test_export_and_recorded_replay_system_termination` | B1 comparator принимал только claim_projection/temporal_completion aggregate. Штатный baseline assessed aggregate с полным Hybrid и claim_phase=None отвергался как UNSUPPORTED_RESULT_CONTRACT; request/journal были точными | Явный baseline assessed layout: все поля assess, identity, information completion и весь Hybrid вычисляются заново. PASS |
| `tests.test_e26_r945_profile::test_D_new_profile_export_reconstruction_and_exact_replay` | Компактный execution aggregate R945 сравнивался с полным R7 aggregate: comparator добавлял незаписанные поля полного R7 layout, получал COGNITIVE_RESULT_MISMATCH при совпадении реально записанных полей | Явный компактный temporal_completion Hybrid layout с фиксированным набором полей; проверяются counters, terminal status, completion, model claims и весь Hybrid. PASS |
| `tests.test_e26_r945_profile::test_r945_existing_safety_contracts[test_export_and_recorded_replay_system_termination]` | Тот же baseline-layout дефект первого теста, повторённый safety-contract parametrization под r945/0.1 | То же исправление baseline layout; исходная parametrization и assertion MATCHED сохранены. PASS |

Дефект внесён B1 commit `4a465720fda3230ff5721fd20a1df786ced19aa0` при усилении
[исторического comparator](../../labs/virtual_anima_lab/python/lifecycle/e26_historical_comparison.py).
B2 numeric validator и последующее исправление `/proc` эти lab paths не меняли.
Дополнительная проверка происхождения: изолированный tracked-source export
родителя B1 (`e212d3e370cb919346a6b9a7950339f8591c7a96`) — **3 passed / 1,06 с**;
текущий исходный snapshot до исправления — **3 failed**. Это три коротких
контроля из исторического исходного дерева, не полная валидация старого SHA.
Логи `pre-b1-controls.log` и `current-red.log` сохранены вне Git.

Новые ветви выбираются по точному составу полей известных producer layouts и
variant; произвольная проекция на ключи архива не применяется. Unknown/missing
поля, неподдержанные schema/profile, искажённые значения и boolean вместо number
не получают fallback PASS. Legacy full aggregate, terminal metadata checks,
точность requests/journals и исключения только известного diagnostic timing
сохранены. Исходные проваленные тесты не менялись. Новые positive/negative controls
добавлены в [тот же профильный файл](../../tests/test_e26_historical_comparison.py).

### Обоснованность всех 38 SKIP

JUnit содержит только desktop-проверки: 31 × `desktop unavailable`,
6 × `Desktop unavailable`, 1 × `Tk display unavailable`. Checked A2 plan/environment
содержит PATH/PYTHONDONTWRITEBYTECODE/PYTHONUNBUFFERED, без DISPLAY.
Просмотрены соответствующие guards в audit_refinement, execution, interactions,
native, packaging, popup_gesture, reporting, visual и workflows tests. Первые
37 требуют DISPLAY до GUI-действий; execution отдельно регистрирует отсутствие
Tk display по результату своего child. Причины соответствуют реально отсутствующему
предусловию. Статусы не менялись; desktop coverage **NOT_VALIDATED**. Эти пропуски
не доказывают GUI acceptance и не возобновляют замороженную Development Console.
Полный список по test IDs и причинам — `junit-diagnosis.json` нового Evidence root.

### Проверки, Evidence и следующий локальный запуск

Новые Evidence: `~/ANIMA-Evidence/v0.2/E2.6/B2/finalization-02/`.
Первый исправленный набор: **92 passed / 7,21 с**, `targeted-01.log`.
После добавления mutation controls: **179 passed / 16,26 с**, `targeted-02.log`:
B1 comparator, R942/R945 profiles, recorded harness, B2 validation и R944/R945c.
Все три исходных провала входят в этот набор и прошли. Documentation tests:
**27 passed / 6,63 с**, `documentation.log`; static checks прошли и повторяются
на чистом финальном SHA после commit. Старые Evidence сохраняются;
их SHA-256 проверяются отдельно. Исторический научный R945c completeness FAIL,
CI и отрицательная stable adoption recommendation не пересматриваются:
численный evaluator/runtime не менялись, новый inference не запускался.

**B2 owner acceptance PENDING; R95-03 FIX_IMPLEMENTED.** Завершённый suite на
`d8975cf` остаётся FAIL; результат targeted controls не переносится на новый
полный suite. Повторная полная регрессия на новом SHA **NOT_RUN**. По правилу 8
AGENTS новый immutable A2 plan и task-local wrapper подготовлены в новом root.
Одна команда для владельца, сохраняющая stdout/stderr/JUnit/A3 и русскую сводку:

```bash
/home/vanko/Projects/ANIMA/.venv/bin/python -B /home/vanko/ANIMA-Evidence/v0.2/E2.6/B2/finalization-02/owner-validation.py
```

Команда Finalization 01 остаётся исторической; не повторять прежний run.
После нового результата требуется финальный анализ B2. Этап C и независимый
аудит не начаты и не объявлены пройденными.


## Окончательная пользовательская приёмка B2

Испытанный snapshot: SHA `82f3fa8473d81954ff2f1b31cea055747aeb687c`,
tree `a2fe1206dda0471df85edf753735dae9168c078c`.
Run `~/ANIMA-Evidence/runs/b2-final02-82f3fa8473d8/b2-full-final02-82f3fa8473d8/`;
исходный owner report — `~/ANIMA-Evidence/v0.2/E2.6/B2/finalization-02/owner-result.json`.
Проверены immutable plan/hash, snapshot в handoff/A3/plan, чистые checkout
before/after, terminal и step outcomes, JUnit и все source descriptors A3,
receipt/report/COMPLETE hashes. Execution COMPLETED, pytest exit 0,
A3 CONSISTENT / authoritative_final=true, missing/unsupported отсутствуют.

| Результат полного suite | Число |
| --- | ---: |
| Passed | 3735 |
| Failed / Errors | 0 / 0 |
| Skipped | 38 |
| Всего | 3773 |

Все 38 skip IDs и причины точно совпали с предыдущим рассмотренным запуском:
31 `desktop unavailable`, 6 `Desktop unavailable`, 1 `Tk display unavailable`.
В A2 environment нет DISPLAY. Необоснованных пропусков в этой области не найдено;
статусы не менялись, desktop coverage остаётся NOT_VALIDATED.

### Почему сохранён REQUIRES_REVIEW

Штатная A3 normalization назначает UNKNOWN при любом skipped testcase, даже
при exit 0 и отсутствии failures/errors. В этом запуске normalized UNKNOWN,
trusted=true; task-local wrapper требует normalized PASS и поэтому корректно
сохранил REQUIRES_REVIEW. Это не ошибка counts, исполнения или целостности.
Автоматический gate и ручная scoped приёмка имеют разные области полномочий.
Исходные UNKNOWN/REQUIRES_REVIEW не переписаны; критерий A3 не ослаблен.

После проверки причин skips и всех B2 criteria принято отдельное решение:
**B2 ACCEPTED_SCOPED; R95-03 CLOSED_OWNER_VALIDATED** в области fail-closed
experimental evaluation, проверенного исторического пересчёта, отдельной
численной реализации и headless полной регрессии. Positive/negative controls,
primary bindings, frozen denominators и отрицательный научный результат
зарегистрированы выше. Три регрессионных дефекта B1 устранены и подтверждены
PASS уже в полной регрессии на этом SHA:

- `test_export_and_recorded_replay_system_termination` — r942 baseline layout;
- `test_D_new_profile_export_reconstruction_and_exact_replay` — compact r945 layout;
- `test_r945_existing_safety_contracts[test_export_and_recorded_replay_system_termination]` — baseline safety под r945.

Новая итоговая запись: `~/ANIMA-Evidence/v0.2/E2.6/B2/final-acceptance/owner-acceptance.json`.
Она связывает решение с SHA/tree, plan/JUnit/A3 hashes, полным списком skips,
тремя исправленными тестами и проверками сохранности. Исторические run manifests,
scientific files и все не-self-referential checksum entries предыдущих receipts
совпали. Два task-local `finalization-01/final-receipt.json` и
`finalization-02/final-receipt.json` имеют ошибочную запись собственного hash:
она равна SHA-256 пустого файла, поскольку вычислялась при первоначальном
создании receipt до записи payload. Это ограничение старого self-seal;
первичные A2/A3/JUnit bindings проверены отдельно и согласованы. Старые receipt
не исправлялись, их текущие hashes и исключения зарегистрированы явно.

### Ограничения и готовность к C

Исторический R945c сохраняет A=0,821429, B=0,589286,
CI [−0,428571; −0,053571], completeness FAIL; stable adoption r945/0.1
не рекомендован. Общий source/native/result verifier не является независимой
реализацией всего trust stack. Независимая арифметика и исполнение audit recount
разработчиком не являются новым независимым аудитом. Происхождение архивов/backend,
prose truth, generalization и desktop не получили нового подтверждения.
Другие findings R9.5, broad F01/F02 и closure E2.6 не закрываются этим решением.

B2 завершён; материал достаточен для согласования отдельной цели и критериев C.
**C NOT_STARTED**: реализация требует отдельной согласованной границы; это
решение не разрешает переход автоматически. Development Console заморожена,
независимый аудит не объявлен пройденным. В финализации изменена только документация;
исполняемый код не менялся, успешная полная регрессия не повторялась и её PASS
не переносится автоматически с испытанного SHA на последующий docs-only commit.
