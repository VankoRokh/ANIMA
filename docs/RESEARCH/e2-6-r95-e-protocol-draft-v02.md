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
