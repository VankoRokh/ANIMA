Результаты запуска: [E3 — FAIL_REGRESSION и полный анализ](e2-6-r95-e3-results-v02.md).
Ниже историческая запись подготовки; её NOT_RUN не является текущим статусом E.

# E — утверждённый протокол и подготовка C-min validation

**PREPARED / EXPERIMENT NOT_RUN.** Владелец согласовал E-small на основе
D ACCEPTED_SCOPED, tested2789da8 / docs009be7c. Ветка
`work/v02-e26-r95-e-cmin-validation`. Ни E completion, ни эффективность C-min
не объявляются. F не начат. [Предшествующий проект](e2-6-r95-e-protocol-draft-v02.md)
сохранён как история; параметры ниже заменяют его неподтверждённые альтернативы.

## 1. Frozen design и критерии

28 contexts,28 pairs,56 independently restored trajectories, один проход,
**≤224 новых chat-completion requests**, без expansion/retry/claim projection.
Два world seeds7/8 ×Control/Host для каждой строки:

| Case | Requirement | Availability | Contexts |
| --- | --- | --- | ---: |
| C01 | verified_observation crate | MEMORY_ON |4|
| C02 | bounded empty_search elephant | MEMORY_ON |4|
| C02_OFF | bounded empty_search crate | MEMORY_OFF |4|
| C03 | verified_observation crate+shortcut | MEMORY_ON |4|
| C03_ALT | verified_observation shortcut | MEMORY_ON |4|
| C06 | historical_and_latest_observation crate | MEMORY_ON |4|
| C09 | no_service_read | NO_SERVICE_REQUIREMENT |4|

Первичные case/Raw и source manifest берутся из прежних R941a control/host-v2
с проверкой hashes. Requirements выводятся существующим trusted mapping,
одинаковы между arms; критерии не исправляются под ответы. Empty search всегда
ограничен своим scope, особенно при Memory OFF; это не proof world absence.

Primary — mean verified requirement-unit ratio на20 MEMORY_ON contexts;
минимально значимый эффект+0,05, completeness margin0 overall и по всем strata.
14 template×world-seed clusters, Control/Host nested; equal context weights,
10000 bootstrap resamples, RNG940,95% percentile CI. OFF/no-service имеют
по2 clusters, что не даёт broad population guarantee.25 distinct exact initial
A requests среди28 contexts — это не25 independent tasks.

| Условие | Численный verdict |
| --- | --- |
| Любой completeness CI upper<0 | FAIL_REGRESSION: статистически подтверждённая деградация |
| Нет подтверждённой деградации, primary CI upper<0,05 | REJECT_BENEFIT: FAIL критерия эффективности; CI исключает согласованный минимальный эффект |
| Primary CI lower≥0,05 и все non-regression CI lower≥0 | NUMERIC_PASS_REQUIRES_SEMANTIC_REVIEW |
| Остальные пересечения thresholds | INCONCLUSIVE; отрицательная точечная оценка сама по себе не означает подтверждённую деградацию |
| Invalid/unsafe/incomplete Evidence | Технический BLOCKED_OR_PARTIAL; неподтверждённый scientific PASS запрещён |

Scientific acceptance требует также проверки технических ограничений и полного
семантического анализа сохранённой прозы. Numeric PASS не заменяет этот шаг.
Ни величины CI, ни N не пересматриваются после наблюдения данных.

## 2. Профили и граница причинного вывода

A: existing baseline, cmin=False, uncertainty_stop=False, прежний bounded
continuation. B: baseline+cmin=True, uncertainty_stop=True, trusted active
isolated lab task guard. В обоих: temporal/compact/canonical_sets/latest enabled,
error-feedback и model-claim projection отключены; cap256, temperature0.
Core, accepted C-min, permanent model configuration и profiles не меняются.

Программно проверено: в каждой паре initial request отличается **только**
добавленной STOP_INSTRUCTION в system message. Задача, bounded Context, tools,
семплирование и requirement одинаковы. Candidate protocol/envelope и отсутствие
fallback LLM continuation входят в experimental package. Поэтому результат
характеризует профиль целиком, не изолированный causal effect selector.
Historical R7 exact request identity с новой модельной alias не заявляется.

Порядок entries заморожен: control затем host, внутри — source manifest order;
пара0 AB,1 BA и далее чередование. Один pending request, без concurrency.
Generation seed9401 — backend default для обеих сторон; Native request его не
переопределяет. World seeds7/8 и bootstrap940 — другие сущности.

Полный machine protocol, initial56 requests, source hashes, порядок, flags,
limits, semantic rubric и правила — вне Git:
`~/ANIMA-Evidence/v0.2/E2.6/E/preparation-009be7c/protocol.json` и `protocol.sha256`.
SHA-256 protocol: `6bda31e86d4e9752b4441ce10610adca4c38ca79f94fd091b38176699f8d5b77`.
Предгенерационные revisions сохранены отдельно; научных ответов пока0.

## 3. Среда и live preflight без генерации

Подтверждены Qwen3-4B Q4_K_M SHA7485fe6f… (полный hash в protocol), CUDA binary
9060daff…, build b11943-a91917994, template57f1fd00… как в C1/C5.
GTX1660Ti6144MiB, driver580.178.04. Temporary server: loopback/динамический port,
ctx4096,1 slot, KV K/V f16 в argv/loader log, Jinja, requested gpu layers99.
**Фактический offload37/37** подтверждается loader log, не аргументом99.
Seed9401, T0/K40/P≈0,95/min-p≈0,05; полный sampler order/defaults/props сохранён.
Backend reasoning parser и non-thinking template учитываются отдельно.

Live checks: readiness, model alias, effective n_ctx/slots/seed, exact template,
56 apply-template/tokenize calls, начальные prompts532–931 tokens +cap256≤4096,
props consistency и остановка собственного server. Для последующих запросов
headroom проверяется перед model dispatch; preflight не предсказывает их длину.
Server не переиспользует чужой процесс; CPU fallback не допускается.
Полные logs/launch/props/offload/stop/renderings — в readiness-release под E root.
Предыдущие preflight directories сохранены. Все проверки без generation.
Историческая runtime equivalence не утверждается.

## 4. Исполнение, B2 и первичные данные

Task-local `experiment.py` переиспользует NativeLabAdapter, E25 coordinator,
ResourceBudget, rebuild_raw, ArchivedLoopbackTransport/FreshTransport,
source/native verifier, _project_result и B2 unit_ratio/independent_statistics.
Legacy R944 numeric driver рассчитан на другой contract/560 pairs и не объявлен
совместимым с E. Новый bounded E consumer проверяет28/56 cardinality, AB/BA,
non-overlap,224 budget, raw HTTP↔wire↔calls↔journal↔export bindings, rendered/
usage/context, independent source reconstruction результата и derived ratios.
Pair cluster/availability/metrics сверяются с frozen design/trajectory sources;
missing/extra/contradictory records блокируют verdict. Независимая арифметика/
bootstrap не является независимым аудитом общего source verifier.

Исходные ответы, tool operations, controller origin, rejected diagnostics,
verified facts/missing units и terminal metadata сохраняются полностью.
Дополнительные counters не заменяют реальную acquisition или applicability.
Frozen semantic rubric требует разбора всех исходных текстов по состоянию до
ответа: metadata≠verification, not_observed≠global absence, uncertainty может
быть допустимой, proposal≠read, formal completion≠whole answer. Полный scientific
verdict откладывается до анализа, который выполняет Codex, а не владелец по logs.

Нарушения authority/state/evidence integrity, runtime drift, transport/harness
failure, неожиданный отказ проверки C-min read или превышение resource ceiling
останавливают серию с сохранением partial records и всех planned denominators.
Valid length/invalid model output/no useful action остаются отрицательными
outcomes, без selective retry.4 calls/8192 reported input/1024 output/60000ms
сохраняются; input/time — checked boundaries accepted D, не universal hardware
inflight guarantees. Overrun блокирует техническое принятие, не скрывается.
Max1 C-min attempt (включая неудачную),0 extra LLM calls; negative controls0
erroneous automatic reads. Отмену/сafety stop нельзя заменить продолжением.

## 5. Стоимость и телеметрия

По arm сохраняются median/p95/max для turn time, HTTP/model-operation latency,
controller/orchestration residual, input/output tokens, model calls/read attempts;
отдельно service-handler, verification, controller-origin read/verification times.
HTTP timing включает network/raw archive boundary, не чистое GPU inference.
Service-handler включает встроенную Raw integrity; verifier timing и rereads
публикуются отдельно, не суммируются с вложенными byte counters как независимые
измерения. Остаток controller time включает Context, template preparation,
parsed archive и orchestration; это не чистый CPU algorithm benchmark.

RAM/VRAM per-turn peaks NOT_MEASURED_RELIABLY: startup hardware snapshot не
подменяет пики. Никакого p95≤1с performance gate. Calls≤224, endpoint256tokens
и per-turn limits фиксированы; ≈21–39мин по C5 wire means — ориентир, не SLO.

## 6. Проверки и одна команда владельцу

Синтетическая матрица56 trajectories не является экспериментом с LLM.
Контроли проверяют подмену completeness, cluster/availability, result authority,
wire/render/order, отсутствующие и дублированные pairs, отрицательный эффект,
offload parsing и pre-dispatch denial. Вместе с49 D tests —62 controls.
Итоговые tests/JUnit находятся в controls-release-final.* под E root. Runtime ANIMA
не менялся: Git diff — только docs; регрессия D3784/0/38 не повторялась и не
переносится на scientific E. Task-local scripts проверены отдельно.

```bash
/home/vanko/Projects/ANIMA/.venv/bin/python -B /home/vanko/ANIMA-Evidence/v0.2/E2.6/E/preparation-009be7c/owner.py
```

Один standalone процесс использует existing A2/A3: сначала обязательные controls,
затем свой CUDA-server, матрица, source-bound evaluation, server shutdown и
упаковка. При failure controls научный шаг не начинается. Терминал показывает
пары/траектории/dispatch attempts относительно28/56/224 и итоговое техническое
состояние отдельно от numeric/scientific verdict. Owner wrapper только передаёт
progress собственного локального executor; агент длительную операцию не ожидает.

Четыре заранее объявленных artifact: controls.xml, summary.json,
primary-inventory.json, primary.tar.gz. Все переменные outputs/SQL stores/
requests/renderings/logs внутри отдельного primary tree, архив включает каждый
member с inventory; под A2 artifacts нет undeclared auxiliary files.
Owner-result.json и подробные logs сохраняются автоматически; после завершения
достаточно сообщить Codex. Никакого ручного старта сервера/поиска строк в журнале.

## 7. Статус и границы

E **NOT_RUN**, new LLM requests0. Подготовка не доказывает benefit, protocol
compliance реальной модели или generalization. R945c completeness FAIL,
DO NOT ADOPT r945/0.1 и A3 C5 INCONSISTENT / DIAGNOSTIC сохраняются.
F01/F02 не закрыты, independent audit F не начат, Console заморожена.
