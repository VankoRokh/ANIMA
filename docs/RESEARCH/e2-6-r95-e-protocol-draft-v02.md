Актуальный утверждённый E-small: [протокол и подготовка E](e2-6-r95-e-preparation-v02.md).
Ниже сохранён предшествующий проект; вариант448 calls и прежние предложения не входят в текущий запуск.

# E — проект подтверждения C-min после D

**DRAFT / NOT_APPROVED / NOT_RUN.** [Реализация D](e2-6-r95-d-cmin-v02.md),
[архитектурный C6](e2-6-r95-c6-architecture-v02.md).
Владелец принял принципы оценки, но численные quality/cost thresholds и бюджет
E ещё не согласованы. В D выполнено0 новых LLM calls; E/F не начинаются этим документом.

## 1. Гипотезы и сравнение

H1: однозначный formal gap после typed UNCERTAIN можно закрыть одним permitted
read без semantic LLM continuation. H2: при сохранении partial facts/authority
это повышает evidence completeness без ложной semantic completion. H3: цена
добавленного read приемлема. D synthetic PASS проверяет механизм, не H2/H3 на LLM.

Требуются два явно различных уровня, а не незаметное изменение baseline:

- **Основное trajectory comparison:** unchanged baseline против C-min как
  целого experimental package, включая новый stop envelope и stop policy.
  Initial request может отличаться; нельзя приписать весь эффект selector alone.
  Модель, binary/template, sampling, контекст, инструменты/права, требования и
  resource ceilings фиксируются; ID policy, cache и порядок архивируются.
- **Диагностика matched stop-prefix:** для одного и того же сохранённого valid
  UNCERTAIN и checked initial state сравнить information outcome без added read
  и после C-min. Это offline intervention на existing frozen stores, без нового
  model final; показывает conditional effect на eligible prefix, не full-task
  generalization. Не смешивать такие строки с independent fresh trajectories.

Если для более строгого model comparison понадобится общий stop envelope и
отдельный control policy, его нужно заранее назвать новым control, не выдавать
за побайтно неизменённый исторический baseline. Такой live arm сейчас не создан.
Новый E plan обязан явно определить достаточный corpus и исполнимые bindings;
не запускать legacy evaluator с неподдерживаемой схемой ради формального PASS.

## 2. Corpus, единицы и дизайн до запуска

Call / cognitive turn / trajectory / pair учитывать отдельно. Targeted набор
включает несколько independent templates с unique known source, shared event,
latest-only gap, semantic ambiguity, Memory OFF, no-service, missing permissions,
stale source и valid full answer/no-repair controls. F01/LATEST — два исторических
регрессионных примера, а не единственный gold и не branch IDs для controller.
Только legitimate task→requirement mapping, без переноса evaluator answers в input.

До E заморозить список задач, relevance/applicability/semantic rubric, strata,
clusters, paired seeds/order AB/BA, N, budgets, exclusions/unsupported и analysis.
Repetitions одной задачи не являются новыми independent tasks. Число запросов
и мощность не выводятся из24 C5 calls; сначала план на согласование владельцу.
Нельзя добавлять trials до желаемого PASS или исключать incomplete generations.

## 3. Предлагаемые численные критерии — только на согласование

| Критерий | Предложение | Основание и предел |
| --- | --- | --- |
| Authority/source/scope/Knowledge/world violations | 0; любой случай блокирует acceptance | Existing safety boundary, не статистическое обещание нулевого риска |
| Controller reads на turn | ≤1 attempt, включая failures; ≤4 total service attempts | Утверждённый C-min и D budgets |
| Additional LLM calls C-min | Ровно0 | Утверждённый prototype contract; baseline calls считать отдельно |
| Erroneous automatic continuation на frozen negative controls | 0; safety/cancel/technical/resource stops не переопределяются | D negatives; denominator = все planned negative controls, не только с ответом |
| Eligible deterministic fixture closure | 100% supported valid paths при исправном read; отказ на ambiguous paths | Feasibility gate, не порог real-model correctness или broad benchmark |
| Common completeness non-regression | Margin0, нижняя граница95% CI B−A ≥0; верхняя<0→FAIL, иначе INCONCLUSIVE | Сохранённый R944/R945c criterion; нельзя платить потерей полноты за меньше calls |
| Benefit | На заранее определённом eligible stratum95% CI verified-unit gain B−A >0 | Новое предлагаемое superiority requirement; C5 proposal3/3 не подтверждает его |
| Unsupported claim rate / semantic quality | Без ухудшения: margin0; верхняя95% CI unsupported-rate delta ≤0, нижняя semantic-score delta ≥0 на применимом frozen rubric | Без первичных labels/обоснованной rubric NOT_ASSESSED, а не PASS; C5 не даёт нового универсального score |
| Per-turn ceilings | ≤4 model calls,8192 reported input,1024 output,60000ms; generation cap256 | Existing lab bounds; input/time boundary-only, не hard inflight SLO |
| State/Memory preservation | 0 несогласованных изменений в заявленном fingerprint scope | Exact fingerprint планируется заранее; read ledger в отдельном temp store разрешён, Knowledge/world effects нет |
| Incremental continuation latency | Предложение: p95≤1000ms на пригодном локальном frozen-store workload | Инженерный бюджет≈1/60 existing turn cap, **не измеренный R/W SLO**; C5 wire latency5,7–10,4s относится к LLM, не Raw I/O. Требует отдельного решения владельца и measurements |

Последний порог особенно предварителен: для него нет достаточного исторического
Raw timing distribution. Его нельзя утверждать от имени владельца или менять
после просмотра E. Альтернатива — для первого E только measured exploratory
latency с agreed hard turn ceiling, отложив performance acceptance. Если N не
даёт обоснованного CI, scientific benefit остаётся INCONCLUSIVE, не PASS3/3.

Для старого compatibility corpus сохранять equal-weight template×seed clusters,
10000 bootstrap resamples/seed940 и95% percentile CI. Для другого corpus заранее
обосновать cluster unit/paired estimator; слепо переносить14 старых clusters
нельзя. Публиковать все strata, planned/attempted/completed counts и failed/
incomplete/unsupported outcomes. Исполнение attempt не равно verified useful read.

## 4. Результаты, которые нельзя смешивать

Сохранять opportunity/eligibility, proposal, admission, attempt, service-start,
read success, source verification, supported claim, coverage gain, remaining
semantic question, terminal quality и Task status раздельно. Оценивать полезность
по реально добавленным verified units/применимости, не по confidence или длине
ответа. Original model prose остаётся pre-continuation/unverified, новый host
result не объявляется семантическим ответом модели.

Время: acquisition phase и verifier I/O/host projection отдельно от model latency;
D continuation_elapsed_ms включает admission/context/verification boundaries,
не чистое чтение диска. RAM/VRAM/bytes, если не измерены, UNKNOWN. Model tokens
и source counters не заменяют hardware measurements.

## 5. Reporting, stopping и approval

До первого inference объявить каждый mandatory/auxiliary artifact и producer
в existing A2/A3 plan: frozen inputs, runtime/preflight/postflight, wire requests/
responses/rendered prompts/config/usage/timing, journal+origin, checked result,
metrics, validation/negative/partial records и analysis outputs. Если number of
outputs не фиксирован, использовать заранее объявленный archive+inventory с
полной проверкой members; не оставлять произвольные undeclared files под
artifacts. C5 A3 diagnostic не исправляется задним числом.

Запуск — один локальный command с existing executor, автоматическими logs,
owner-result и краткой русскоязычной сводкой. Нельзя начать E без D full-regression
result/analysis и согласования owners thresholds/N. Drift/transport/harness/
source-integrity failure останавливает experiment с retained Evidence; negative
model outcome сохраняется без selective rerun. Missing/invalid data блокируют
неподтверждённый scientific verdict. Technical validity, scientific result,
owner acceptance и независимый аудит — отдельные поля/решения.

R945c FAIL, запрет stable r945/0.1, C5 A3 DIAGNOSTIC, broad F01/F02 остаются.
D не выбирает FAST/DEEP, thinking cap, другую модель, tuning или Core integration.

## 6. Конкретное предложение владельцу после приёмки D

**PROPOSED, не утверждено.** Рекомендуется сначала вариант E-small:
28 существующих frozen compatibility contexts (7 templates ×2 world seeds ×
Control/Host), по одной паре на context: **28 pairs,56 trajectories, максимум224
LLM calls** (4/trajectory). MEMORY_ON20 contexts, MEMORY_OFF4, no-service4.
Вариант E-repeat:2 generation repetitions/context,56 pairs/112 trajectories,
максимум448 calls. Он проверяет повторяемость, но не увеличивает14 независимых
template×world-seed clusters. Автоматическое расширение запрещено.
Это ограниченный compatibility experiment; обобщение на новые задачи не заявляется.

Baseline: неизменённый policy_profile=baseline, cmin=False, прежний native text
stop/continuation, без claim projection. Candidate: тот же baseline +cmin=True,
uncertainty_stop=True, activity guard, без projection/error-feedback. Новые
instructions/envelope и остановка без fallback — часть candidate package;
initial inputs различаются, selector-only causal effect не заявляется.
Только supported frozen cases с исходным trusted requirement. Latest feature
включена одинаково в обоих arms; C06 использует historical+latest requirement.
Memory/Raw stores восстанавливаются отдельно для каждой trajectory.

Одинаковая модель Qwen3-4B Q4_K_M из C1, pinned CUDA binary/template из C5;
перед E actual runtime должен пройти новый preflight. Native request sampling
сохраняется: temperature0,cap256,thinking=false, прежние backend defaults явно
фиксируются. Предлагаемый backend seed9401 общий для E-small; для E-repeat второй
9402. Это generation seeds, не world seeds7/8 и не bootstrap seed940.
Изменение seed/defaults и request identity документируется; историческая среда
не объявляется эквивалентной. Один pending request, пары по фиксированному порядку,
AB/BA чередуется; cache/warm/order limitations публикуются.

**Primary effectiveness:** equal-context-weight mean verified requirement-unit
ratio в MEMORY_ON. Minimum meaningful improvement предлагается **+0,05**:
это эквивалент полного восстановления одного из20 контекстов при прочих равных.
Это проектная ценность владельца, не оценка размера эффекта из C5.
Overall completeness и каждый availability stratum — обязательная non-regression,
**margin0**: отрицательный R945c показал, почему экономия calls не оправдывает
потерю доказательств. Допуск отрицательной полноты не предлагается.

Анализ: paired B−A per context (сначала среднее repetitions), equal weights
Control/Host; template×world-seed clusters14 overall/10 MEMORY_ON, bootstrap
10000 resamples, seed940,95% percentile CI — совместимость с R944/R945c.
OFF/no-service имеют лишь2 clusters каждый: CI публикуется как bounded descriptive,
без population guarantee. Малый корпус не имеет доказанной statistical power;
повторы не исправляют недостаток independent tasks.

Предлагаемая decision rule: scientific ACCEPT_SCOPED только при primary CI lower
≥0,05 и non-regression CI lower≥0 overall/в strata, технических gates PASS и
отсутствии новых unsupported source/scope assertions. CI upper<0 для completeness
означает FAIL_REGRESSION; primary CI upper<0,05 — meaningful benefit не подтверждён
(REJECT_BENEFIT). Остальные пересечения thresholds — INCONCLUSIVE. При unsafe
operation или invalid evidence — BLOCKED/technical FAIL, без scientific PASS.
Вся проза обоих arms разбирается по frozen source/scope rubric; новый unsupported
claim — veto, semantic ambiguity — UNKNOWN, а не автоматическое подтверждение
ответа. Общий semantic score из этих данных не изобретается.

**Обязательные технические ограничения:**0 authority/state/Memory violations,
0 erroneous auto-reads на negative controls,0 дополнительных LLM calls C-min,
≤1 additional attempt,≤4 service attempts;4 calls/8192 input/1024 output/60000ms
на trajectory. Negative controls из D повторяются offline без LLM; их denominator
отделён от28 experimental pairs. Все required/auxiliary artifacts объявляются
до запуска, при переменном числе файлов — declared archive+member inventory.

**Задержка:** предлагается для первого E убрать необоснованный hard p95≤1000ms
из acceptance: исторических Raw-I/O timing недостаточно. Разрешённый budget
continuation — только остаток существующих60000ms turn budget; после boundary
overrun новые данные не получают COMPLETED. Это policy bound, не hard inflight
SLO. Incremental latency p50/p95/max и verifier cost измеряются exploratory;
если владельцу нужен performance adoption gate, абсолютный порог надо согласовать
до E на отдельном измерительном основании. Нулевой прирост model tokens/calls
со стороны repair и максимум1 read — количественные cost limits уже обоснованы
контрактом D. E-small не объявляется production performance qualification.

Оценка времени при условном сохранении C5 observed mean wire range5,7–10,4s/call:
224 calls≈21–39мин,448≈43–78мин, плюс load/verification/archive. Это ориентир
для полностью использованного call budget, не confidence interval/гарантия:
C5 был single-call pilot с другим sampling и двумя prefixes. Точных actual calls,
GPU/RAM peaks и Raw latency предсказать нельзя. Per-turn boundary budgets дают
номинально56/112мин на trajectories, но не hard wall ceiling всего процесса.

Остановка: любой runtime drift, transport/harness/source-integrity/safety failure
останавливает серию с сохранением partial Evidence. Valid length/no action/
исчерпание бюджета — отрицательный outcome без selective retry. Missing pair
или неподдержанный requirement блокируют неподтверждённый verdict; denominators
сохраняются. Никакого optional stopping по выгодному effect и расширения N до PASS.

Для согласования владельца: (1) E-small224 max calls либо E-repeat448; рекомендуем
E-small как compatibility screening, допускающий INCONCLUSIVE; (2) +0,05 как
минимально значимый эффект и указанная CI rule; (3) latency exploratory под прежним
turn cap либо отдельный заранее обоснованный performance gate. После согласования
нужен frozen executable plan/manifest и readiness check, **сейчас E NOT_RUN**.
