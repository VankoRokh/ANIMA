# C2 — runtime characterization

[Граница](e2-6-r95-c-characterization-v02.md), [идентичность модели](e2-6-r95-c1-model-v02.md).
LOCAL process inventory при осмотре не содержит запущенного llama-server.
Ни сервер, ни модель не запускались; активные `/props` не опрашивались.
UNKNOWN текущей среды нельзя заполнять историческими значениями.

## Две сборки, одна модель

LOCAL llama.cpp checkout `a919179942157e0554f92c1c6f31ac874f50b40a`,
version 0.7.0-dev, build 11943. `build/bin/llama-server`: GNU 15.2.0,
CMake Release, GGML_CUDA=OFF, SHA-256
`6d108b77c9897d1b4aa552168efcabd8963aa24b0258c5a7ebb295ddbcbbbac3`.
`build-cuda/bin/llama-server`: GNU 13.4.0, та же version/commit строка,
SHA-256 `9060daff0611e6a5fb5338513bf44ddb841214cbe748a4ee413e62ff88193db5`;
это hash HISTORICAL executable R941b/R945c. LOCAL build-cuda CMake cache:
Release, GGML_CUDA=ON, CUDA compiler12.4.131 (`/usr/bin/nvcc`); это build metadata,
не аттестация реально загруженной CUDA runtime исторического процесса. Одинаковый Git SHA не означает
одинаковый binary/toolchain. Стандартный путь workspace ведёт к первой сборке;
исторические испытания использовали вторую. Конфигурация не исправлялась.
Upstream: [llama.cpp](https://github.com/ggml-org/llama.cpp),
[server docs](https://github.com/ggml-org/llama.cpp/tree/master/tools/server).
Версионный источник локальной реализации — checkout и hashes, не текущий master.

## Параметры: кто их устанавливает

HISTORICAL source: `R9.4/r941b-run-01/preflight.json`, `backend-state.json`;
более полный `R9.4/r945c-c4f4eb0/preparation/preflight.json`.
Последний уже содержит defaults/slots/template, неизвестные для раннего R941b.
Не переносить эту позднюю информацию задним числом на R941b.

| Параметр | Request ANIMA / source | HISTORICAL backend / UNKNOWN |
| --- | --- | --- |
| Endpoint / модель | Native lab `/v1/chat/completions`, alias из frozen request | Loopback 8085, hash модели из C1; current loaded model отсутствует |
| CUDA / GPU offload | Не задаётся каждым request | argv `--n-gpu-layers 99`; GPU 1660 Ti, driver 580.178.04. Это запрошенный offload, не доказательство числа реально offloaded layers; CUDA toolkit/runtime loaded version UNKNOWN |
| Context | Не путать с max_tokens | argv ctx-size=4096, R945c `/props` n_ctx=4096, parallel slots=4; per-sequence allocation и context-shift state UNKNOWN, не обещать 4096 на каждый slot |
| KV cache | Request не фиксирует dtype/placement | dtype K/V, actual capacity, flash attention и slot reuse UNKNOWN; CMake capability не runtime activation |
| Temperature | Native lab явно 0 | R945c default ≈0,8 переопределяется запросом; это не effective temperature 0,8 |
| top-k / top-p / min-p | В Native lab request отсутствуют | R945c props: 40 / ≈0,95 / ≈0,05; для R941b defaults UNKNOWN |
| Другие samplers | Lab не переопределяет | R945c: penalties→dry→top_n_sigma→top_k→typ_p→top_p→min_p→xtc→temperature; typical_p=1, repeat_penalty=1, repeat_last_n=64, frequency/presence=0, dry_multiplier=0, mirostat=0; dynatemp_range=0, xtc_probability=0 |
| Seed | Lab не устанавливает | R945c seed=4294967295 (random-seed sentinel), не фиксированный experimental seed; seed7/8 мира и bootstrap940 — другие сущности |
| Output cap | Native lab max_tokens=256 | R945c default max_tokens/n_predict=-1 не отменяет request cap; нативный Planner использует n_predict |
| Input / turn budgets | Lab max_calls=4, reported input=8192, output=1024, elapsed=60000 ms | Native request serialization также ограничена16000 bytes; это отдельный предел. Input budget проверяется по backend usage после call; не гарантирует inflight ceiling и не равен context window |
| Reasoning | Lab chat_template_kwargs.enable_thinking=false | R945c props reasoning_format=none, reasoning_in_content=false; current state UNKNOWN |
| Stop sequences | В Native lab request явно не заданы | gguf EOS151645 есть; полная effective backend stop-list UNKNOWN. EOS, template markers и caller stop-list — разные механизмы |
| Structured/tool output | Native tools JSON schemas, tool_choice=auto (либо required для явно запрошенного первого tool), parallel_tool_calls=false | Server parsing/enforcement зависит от build; принятие response_format не доказывает enforcement |
| Timeouts | Native loopback transport 45 s; Budget elapsed 60 s на checked boundaries | Не равны hard timeout всего turn или server default timeout; server timeout UNKNOWN |

Source ANIMA: [native_tools](../../anima/agent/native_tools.py),
[NativeLabAdapter](../../labs/virtual_anima_lab/python/cognition/native_lab.py),
[ResourceBudget](../../labs/virtual_anima_lab/python/cognition/resource_budget.py).

## Canonical Planner — другой путь

[llama_cpp_transport](../../anima/agent/llama_cpp_transport.py) явно вызывает
`/apply-template` с enable_thinking=false, затем `/completion` с json_schema
при включённом constraint. Source defaults: temperature0,6, top_k20, top_p0,95,
min_p0; SmallModel default max_output_tokens512, timeout из Planner60 s.
[SmallModel transport](../../anima/agent/small_llm.py) на chat endpoint может
добавлять response_format=json_object. Эти code defaults не означают, что именно
этот canonical path исполнял R941b/R945c, и не доказывают активные параметры сейчас.

OFFICIAL Qwen рекомендует для non-thinking иной sampling (T0,7/P0,8/K20/min_p0);
Native lab использует T0. Это confound, а не установленная причина ошибки.
Смена параметров и новый A/B находятся вне C1/C2.

## Termination, budgets и пустой ответ

[Typed classifier](../../anima/agent/generation_termination.py): chat stop→TEXT_COMPLETE,
tool_calls→TOOL_CALL_COMPLETE, length/content_filter→INCOMPLETE; native eos/word→TEXT_COMPLETE,
limit/none→INCOMPLETE. Неизвестные/отсутствующие reasons→UNKNOWN. Generation complete
не означает корректный JSON, разрешённую операцию, verified fact или Task success.
Host RESEARCH_TERMINATED не является model STOP. Reported token counters не
становятся измерением hardware ресурсов.

Нативный Planner отвергает пустой content типизированной ошибкой; metadata и
ограниченный rejected-response history сохраняются без фабрикации успешного
LLMCallResult. Reasoning-only text не автоматически принимается как final.
Native lab отдельно проверяет tool calls/text и terminal reason; truncation не
получает retry ради PASS. Эти ветви и границы зафиксированы R9.3/R9.4/B1,
а не проверены новым inference в C2. Все current inference defaults остаются
UNKNOWN до наблюдения реального сервера в отдельно согласованной работе.
