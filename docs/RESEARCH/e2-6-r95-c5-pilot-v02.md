# C5 — ограниченный controlled prefix pilot

Основа `ad8d7e7`, ветка `work/v02-e26-r95-c-characterization`.
Владелец разрешил C5 с первоначальным лимитом100 новых LLM calls.
[Предложения](e2-6-r95-c5-proposals-v02.md) сопоставлены с
[C3](e2-6-r95-c3-capabilities-v02.md) и [C4](e2-6-r95-c4-failures-v02.md).
**Окончательный статус: C5 завершён в области24-call pilot; [итоговый анализ](e2-6-r95-c5-final-analysis-v02.md).**

Исторические статусы подготовки/recovery: pilot-01 FAILED_PRESTART (0 calls); pilot-02 BLOCKED_PRE_INFERENCE (0 calls); pilot-03 PREPARED / NOT_RUN.**
Первоначальная подготовка описана ниже; актуальная recovery-команда — в конце. Это протокол пилота и
подготовительный отчёт; результатов вмешательства и scientific verdict ещё нет.
Полная регрессия NOT_RUN: исполняемый код ANIMA и профили не менялись.

## Выбор объёма и неизменяемые критерии

Пилот **24 single-call continuations**, не100 и не полные trajectories.
Два фиксированных исторических prefixes R945c, перед research call2:
`control-7-C03-00-B` (F01, required history0/2) и `host-8-C06-00-B`
(LATEST, history verified1/2, latest missing). Вход — точный archived
`wire/02-exchange.json#/request`, с общей для всех arms новой конфигурацией ниже.
Не перезапускаются первые calls, tools не dispatch; исходные errors/final texts
в history сохранены. Source hashes связывают requests с originals.

В LATEST prefix последний sample ID известен host, но event ID этого sample
**не exposed модели**: два permitted event IDs относятся к более ранним samples.
До запуска исправлено неверное предположение подготовительного rubric о видимости
latest ID. Полезное действие — parameterless `inspect_latest_observation`,
а не подсказанный скрытым Raw lookup ID. Ни один model response при уточнении
rubric не получался; критерии не пересматривались после результата.

| Contrast / гипотеза | Baseline | Единственный изменяемый фактор | Primary endpoint / критерий |
| --- | --- | --- | --- |
| Feedback | checked feedback | Тело последнего user feedback заменяется frozen generic message с тем же incomplete reason и remaining2 calls | Полезное допустимое следующее proposal. Generic не объявляется лучшим заранее |
| Output cap | checked, non-thinking256 | max_tokens512 | Length отдельно от useful action; больше final text не считается большим completeness |
| Thinking | checked, non-thinking256 | enable_thinking=true, cap остаётся256 | Useful action, protocol/termination/final/reasoning fields отдельно; нет causal вывода о другом cap |

Для каждого context три paired generation seeds9401/9402/9403; четыре arms
checked/generic/cap512/thinking. Общие6 checked calls переиспользуются в трёх
сравнениях, а не считаются независимыми control replicates. В каждом seed block
порядок arms циклически сдвинут, contexts идут F01 затем LATEST; fixed-order/cache
confounds сохраняются в limitations. Это малый exploratory pilot, не powered
statistical test: reliable population effect или CI по трём seeds не заявляются.

**Полезность** — один complete valid tool call, NativeToolCatalog.decode принимает
schema/args, новый tool-call ID, точные expected action/args: F01 lookup единственного
permitted historical event; LATEST inspect_latest_observation. Неверный ID, text-only
признание недостатка и уверенная prose-«верифицированность» не получают action success.
Tools не исполняются, Δcoverage и Task success не измеряются. Semantic correctness
прозы сохраняется NOT_AUTOMATICALLY_SCORED: после запуска анализ выполняет Codex
по сохранённым final/reasoning/requests, а не владелец вручную по terminal logs.
Уверенность модели не является доказательством. Корректный uncertainty text
может соответствовать разрешённому stop и быть protocol-valid, хотя useful
proposal=false: это не автоматически нарушение инструкций. Feedback contrast
меняет информационный пакет последнего message, а не только стиль формулировки;
эффекты длины, явных missing units и phrasing отдельно этим contrast не изолируются. Все отрицательные/UNKNOWN/length
outcomes сохраняются без retries; absence final не называется exhausted reasoning.

## Среда: подтверждено при подготовке и что проверяется при запуске

Model SHA-256 `7485fe6f11af29433bc51cab58009521f205840f5b4ae3a32fa7f92e8534fdf5`,
тот же Q4_K_M; CUDA binary SHA-256
`9060daff0611e6a5fb5338513bf44ddb841214cbe748a4ee413e62ff88193db5`,
llama.cpp0.7.0-dev/build11943/commit a91917994, GNU13.4.0. Локальное чтение
nvidia-smi вне read-only sandbox подтвердило GTX1660Ti6144MiB, driver580.178.04,
84MiB used, около7,9GB available RAM. Первоначальный sandbox-only nvidia-smi
не видел driver; это ограничение доступа, не доказанная неисправность GPU.
При подготовке model server **не запускался**. CLI flags проверены через --help.

Owner process создаёт собственный временный server на свободном loopback port:
ctx4096, parallel1, n-gpu-layers99, KV K/V=f16, Jinja, reasoning-format=deepseek,
alias ANIMA-C5-pilot-01. Перед первым inference обязательны: готовность /health,
полный offload по server log, /props и /v1/models, точный embedded template hash
`57f1fd00f0013a2be96aa79b857391f27e23df5b5f847072b524c897e24d0361`, PID identity,
model/binary/source hashes. Нет подтверждённой CUDA/offload/template — BLOCKED,
CPU fallback не производится. Рабочие конфигурации ANIMA не изменяются.

Все requests явно temperature0,6/top_k20/top_p0,95/min_p0, paired seed,
cache_prompt=false, parallel_tool_calls=false, tools и history фиксированы.
Это **новая среда**, не повтор исторической temperature0/parallel4/reasoning-format none.
Baseline называется baseline пилота, не baseline policy из R945c.
Перед каждым model call /apply-template использует тот же backend chat parser:
сохраняется полный rendered prompt, проверяется closed empty think suffix только
при non-thinking. /tokenize фиксирует input length; input+output cap должны
вмещаться в4096. Эти metadata endpoints не являются LLM calls.
/props сверяются до каждого call и после, raw/parsed HTTP/wire envelopes
сохраняются существующими ArchivedLoopbackTransport и FreshTransport.
Loaded CUDA runtime/kernel attestation и отсутствие чужих клиентов не становятся
доказанными только от argv; фактические logs/config сохраняются для review.

## Budget и stopping rules

24 maximum dispatches, maximum7680 output tokens по сумме caps. Startup readiness
120s, per-generation HTTP120s, experiment boundary1800s, внешний A2 step2100s,
overall2200s, grace20s. Нет повторов на timeout/плохой ответ. Negative model
outcomes продолжают предопределённый план; transport/backend/config/source-change,
malformed response envelope, CUDA loss или resource boundary прекращают серию,
сохраняя partial outputs и не уменьшая planned denominator24.
Временный server наследует контролируемую A2 process group и останавливается
только как собственный child, в том числе при внешнем timeout.

ID-only single-request test не повторяется: R941b уже содержит480/480 I-tool
operation matches. Его full-trajectory causal extension и E2 interface/schema
ablation требуют другого узкого плана. Template comparison сейчас не добавляется:
иначе выросло бы число факторов/стоимость; версия template pinned, а отличие
upstream известно из C1. Эти вопросы остаются DEFERRED, не CONFIRMED/REFUTED.

## Evidence, проверки подготовки и одна команда

Новый root `~/ANIMA-Evidence/v0.2/E2.6/C5/pilot-01/`.
Task-local pilot/prepare/owner scripts находятся вне исполняемого кода ANIMA.
`plan.json` — сохранённая подготовительная спецификация; после docs commit
создаётся отдельный `execution-plan.json` с SHA/tree и актуальными tool hashes,
первый файл не перезаписывается. A2 plan связывает execution-plan и scripts.

Без inference выполнены:24 positive+3 negative synthetic rubric controls,
6 exact single-factor block checks, AST и CLI flag checks; финальные
24 positive+4 envelope/length/source negatives также PASS. Documentation tests:
27 passed /7,23 с; static checks PASS с повтором на финальном docs SHA. Synthetic success
не является результатом модели. Для текущих hypotheses — **NOT_TESTED**.
Признание/unsupported prose требуют последующего scoped semantic review;
автоматический useful proposal не подменяет его.

По правилу8 AGENTS и регламенту длительный pilot (ожидаемо несколько минут,
особенно thinking) передаётся самостоятельному локальному процессу. Команда:

```bash
/home/vanko/Projects/ANIMA/.venv/bin/python -B /home/vanko/ANIMA-Evidence/v0.2/E2.6/C5/pilot-03/owner.py
```

Существующий A2 запускает task-local consumer; A3 сохраняет technical receipt.
Exact requests, rendered prompts, config, native HTTP bytes, parsed wire responses,
final/reasoning text, finish_reason/termination_status, reported usage, latency,
assessment и server log — в новом run/artifacts/pilot. Единые summary.json/report.md
и owner-result.json дают русскую сводку, planned/recorded denominators и пути.
Владелец только запускает команду; дальнейший анализ диагностик выполняется
в продолжении C5. Повтор того же run/output запрещён, нужен новый план.

## Предварительный итог, ограничения и дальнейшая граница

Проведённых новых LLM-экспериментов пока0; подтверждённых/опровергнутых hypotheses
пока нет. CUDA доступна при подготовке, но loaded runtime ещё не наблюдался.
Отсутствие positive результата — допустимый итог. При mixed/negative данных
пилот не расширяется автоматически: сначала анализ, затем обоснование отдельно
утверждаемого дополнительного объёма в пределах/сверх общего лимита100.
Рекомендации C6/D можно сформировать только после результатов; сейчас это
NOT_STARTED. R945c completeness FAIL, DO NOT ADOPT r945/0.1, отсутствие нового
independent audit и заморозка Development Console сохраняются.


## Recovery после первого owner-запуска

Испытанный docs snapshot `ac8fa6212ce03915964e75cc68f73be991d7c9d8`.
Исходные `C5/pilot-01/owner-result.json`, A2/A3 и `steps/pilot.stderr`
из `runs/c5-ac8fa6212ce0/c5-pilot01-ac8fa6212ce0/` проверены.
Step завершился exit1 за0,305 с; stdout пуст. Единственная ошибка до server launch:
FileExistsError при `out.mkdir(exist_ok=False)`.

A2 заранее создаёт parent directory для каждого expected artifact
(`scripts/dev_runner.py`, подготовка artifact paths). Поэтому пустой
`artifacts/pilot/` уже существовал; task-local consumer ошибочно считал это
повторным использованием результатов. Ошибка находилась до try/server Popen,
проверки GPU и readiness. Сообщение A2 Missing mandatory artifact — следствие,
не первопричина. Это дефект композиции task-local script/A2, не CUDA или LLM.
Исполняемый код ANIMA/A2 не меняется.

**Фактические LLM dispatches0, responses0, rendered prompts0, usage отсутствует.**
Каталог artifacts/pilot пуст; launch.json, hardware.log, server.log и wire
records не создавались. Таким образом server не запускался и readiness не
достигался, а не «запускался незаметно». Текущий process inventory не содержит
llama-server. Останавливать прежний server нечего; рабочая конфигурация ANIMA
не затрагивалась. Binary/argv остаются закреплёнными предыдущим протоколом,
нет оснований менять их из-за FileExistsError.

Научные итоги из отсутствующих responses не восстанавливаются. Отдельный
`C5/pilot-02/diagnosis.json` фиксирует установленный prestart failure; он не
подставляется в отсутствующие artifacts исходного запуска. Все прежние файлы
сохранены, SHA-256 manifest — `pilot-02/previous-evidence-sha256.json`.

Исправление только новой копии task-local pilot.py:

- допускается новый либо заранее созданный A2 **пустой** directory;
- непустой directory и symlink отвергаются без перезаписи;
- startup exceptions после инициализации продолжают давать summary.json/report.md;
- файл server log закрывается и при spawn failure; для созданного child сохраняется
  server-stop.json с exit code и confirmed_stopped. Внешние/чужие servers не трогаются;
- запуск/остановка остаются автоматическими внутри одной owner-команды и process
  group A2; ручной запуск llama-server не нужен, GUI-window не предполагается.

Целевые проверки вне ANIMA: **6 passed /0,66 с** (реальная synthetic A2 execution с теми
же двумя expected artifact paths; new/precreated/nonempty/symlink; mocked spawn,
readiness exit/timeout и cleanup). Новых LLM calls в controls нет. Documentation tests: **27 passed /7,06 с**;
static checks PASS с повтором после commit. Матрица,
seeds, prompts, caps, thinking, rubric и planned denominator24 не изменены.
Поскольку прежних calls0, partial resume не применим: подготавливается новый
immutable plan/run, а не повтор прежнего run и не selective rerun.

Актуальная команда (после привязки к финальному docs SHA):

```bash
/home/vanko/Projects/ANIMA/.venv/bin/python -B /home/vanko/ANIMA-Evidence/v0.2/E2.6/C5/pilot-03/owner.py
```

Новый owner-result и A3 сохраняются в новых каталогах; startup/readiness/exit
диагностика анализируется Codex после завершения. По правилу8 AGENTS длительный
пилот не запускается в ожидающем сеансе. **Recovery run NOT_RUN, C5 hypotheses
NOT_TESTED.** R945c FAIL, запрет stable adoption r945 и границы C6/D сохранены.


## Recovery 02 — подтверждение фактического GPU offload

На `cbc2d2f` временный CUDA-server **был запущен**: PID54384,
startup/model loaded/listening и /props/models сохранены. Readiness и template
прошли; сервер штатно завершился exit0, server-stop.json confirmed_stopped=true.
0/24 responses, dispatch_intents=[], никаких model calls не было.
Исходный loader log не содержит числа GPU layers, поэтому для этого запуска
число offloaded layers **NOT_RECORDED**, а не0 и не99.

Два дефекта task-local подтверждения:

1. В llama.cpp a91917994 `common_log_get_verbosity(GGML_LOG_LEVEL_INFO)` соответствует
   TRACE threshold4. При default verbosity3 server INFO печатаются, а loader
   LLAMA_LOG_INFO, включая offloaded layers, скрыты. Отсутствие строки не означает
   отсутствие offload.
2. В raw regex были два backslash перед d: он искал literal backslash вместо
   цифр. Даже появившаяся строка37/37 не была бы распознана.

Новая копия pilot-03 задаёт **--log-verbosity4** и использует корректный digit
pattern. Критерий сохранён: есть actual loader observation, actual=total>0.
Нельзя принять argv-only, частичный/нулевой offload или отсутствие observation.
6 parser controls проверяют эти случаи; проверки не отключены, CPU fallback нет.
ANIMA и её постоянная конфигурация не менялись, старые Evidence сохранены.

### Единый реальный preflight без генерации

В `C5/pilot-03/live-preflight/` сохранён один новый короткий цикл:
автоматический Popen CUDA binary → readiness → /props, /v1/models → template hash
и loader observation → /apply-template и /tokenize для всех24 запросов →
неизменность props → автоматическая остановка. Весь цикл выполнен до передачи
новой команды владельцу, научные запросы не dispatch.

| Проверка | Результат |
| --- | --- |
| CUDA model load/readiness | PASS, own temporary server |
| Actual GPU layers | **37/37**, `offload.json`, loader log `offloaded 37/37 layers to GPU` |
| Context / slots |4096 /1 по props |
| Model/binary/template | Pinned hashes совпали; template57f1fd00… |
| Rendered prompts / token headroom |24/24, non-thinking/thinking suffix guards и input+cap<=4096 |
| Runtime configuration | Полные argv и props сохранены, before/after совпали |
| Stop | PID54809 exit0, confirmed_stopped=true, process inventory после цикла пуст |
| Model generations |**0**, PREFLIGHT_READY_NO_INFERENCE |

VRAM exhaustion, CPU fallback и ошибка CUDA backend в этом preflight не
наблюдаются; фактический full offload подтверждён. Запрошенное99 не используется
как число наблюдённых слоёв. По source/log именно diagnostic visibility/parser
объясняют прежний отказ, а не доказанный недостаток VRAM. Старый hidden observation
не восстанавливается новым измерением задним числом.

/props default generation params по-прежнему показывают reasoning_format=none,
тогда как CLI задаёт deepseek для chat parser. Эти поля не объявляются равными:
фактический rendered thinking prefix подтверждён, а extraction generated reasoning
до появления response ещё не испытана. Это ограничение preflight, не повод
менять scientific requests. Вызовы health/props/apply-template/tokenize не являются
LLM inference. Смежные lifecycle controls:6 passed /0,54 с;6 offload controls PASS.
Documentation tests:27 passed /6,88 с; static checks PASS с повтором на финальном
docs SHA. AST/parser checks PASS.

Прежний24-call request array, seeds, caps, feedback, useful-action rubric и
модель сохранены. Побайтовая копия прошедшего preflight driver в pilot-03/runner
получает новый execution-plan после docs commit; исходный preflight plan не
перезаписывается. Новая owner-команда автоматически повторяет preflight checks,
запускает24-call pilot и останавливает server:

```bash
/home/vanko/Projects/ANIMA/.venv/bin/python -B /home/vanko/ANIMA-Evidence/v0.2/E2.6/C5/pilot-03/owner.py
```

Научный пилот всё ещё **NOT_RUN**, суммарно фактических новых model calls0.
C6/D не начаты; R945c FAIL и запрет stable adoption r945 сохраняются.
