# C — реестр существующих экспериментальных доказательств

[Граница C1/C2](e2-6-r95-c-characterization-v02.md).
Реестр различает source inspection, сохранённые measurements и ограничения вывода.
MC-0 как отдельный документ/immutable artifact **NOT_FOUND** в просмотренных
tracked docs, commit subjects и доступных Evidence именах. Его определения и
результаты не выдуманы; R940 ниже не объявляется тождественным MC-0.

## Точные определения C01–C14 R9.4.0

Это namespace причин полного лабораторного цикла. Не смешивать с одноимёнными
номерами scenario cases C01/C02/C03/C06/C09 и не переопределять F01–F17.
Ниже исходная таблица из [R940 §3](e2-6-r940-characterization-v02.md#3-причины-и-исполняемые-воспроизводители),
с сохранёнными ограничениями. Test suffix имеет префикс `test_r940_`.

| ID / проявление | Причина по коду; измеренное воспроизведение | Test suffix / граница |
| --- | --- | --- |
| C01: premature finish | Continuation только после stop, максимум один возврат, без проверки recoverability. search → stop → stop: STOPPED, incomplete, 3/4 calls, один ещё доступен, CONTINUATION_LIMIT | `second_stop_leaves_missing_evidence_with_budget_remaining`; STOPPED корректно не объявляется Task success; произвольное увеличение retry не обосновано |
| C02: no-gain continuation и расход после достаточности | После completed read цикл продолжает без evaluate_completion/gain check. Четыре lookup одного event: уже после первого SATISFIED, unique sources 1, ещё три чтения, 4 calls/16 synthetic reported output tokens, STEP_BUDGET_EXHAUSTED | `repeated_reads_consume_budget_after_sufficiency`; отсутствие финального текста не означает утрату полученных фактов; stop/presentation policy ещё предстоит спроектировать |
| C03: cross-tool redundancy | Latest и explicit Raw идут разными operation signatures, но в тот же `raw_evidence`. past → latest → explicit latest → stop: 3 acquisition source rows, 2 unique, `assess.repeated_proposals=0`; third read не меняет completeness | `cross_tool_same_source_is_not_repeated_proposal`; показывает слепую зону старой метрики, не нарушение provenance |
| C04: Memory OFF и bounded empty | evaluate_completion(empty_search) учитывает returned/possible_matches/truncated/query, но не availability; при OFF crate search пуст и SATISFIED, хотя history существует вне разрешённого scope | `memory_off_empty_search_is_satisfied_without_availability_verdict`; existing Cognitive Result правильно маркирует BOUNDED_MEMORY_SEARCH_NOT_WORLD_ABSENCE и не верифицирует всю прозу |
| C05: продолжение при недоступном history | Continuation не различает insufficient-retrievable и out-of-scope. При OFF: empty search → stop → такой же empty search → stop; 4 calls, нулевые Raw sources и completeness gain | `memory_off_continuation_repeats_unproductive_search`; не предлагает обход Memory OFF |
| C06: retrieval vocabulary | ASCII tokenization, minimum length 3, нет alias/translation: crate → 1, box/ящик/cr → 0 при существующем crate | `lexical_retrieval_has_no_alias_language_or_short_token_recall` (4 cases); только lexical lab path |
| C07: ranking/top_k | OR/category tie разрешается lexical ref; obstacle возвращает aaa раньше shortcut при top_k=1. Exact ref выбирает shortcut | `ranked_or_tie_and_top_k_can_omit_requested_entity`; проверка pure ranking, не реальная recovery C03_ALT trajectory; generic category query сам по себе не задаёт, какой из двух obstacles релевантнее задаче |
| C08: retrieval не обязательно acquisition | Source crate уже exposed из frozen context; search возвращает 1 row, exposed bindings до/после одинаковы | `retrieval_can_return_only_already_exposed_source`; metadata может быть полезна, zero new IDs не равно zero semantic gain |
| C09: verifier work смешивается с acquisition | На одном и том же журнале past/latest/stop: build_cognitive_result делает 2 Raw rereads, Host ещё 2; повтор Host ещё 2, journal/requests/report неизменны; Host new_service_reads=0 | `host_on_off_same_journal_changes_no_acquisition_but_rereads_raw`; это необходимые integrity reads, не повод их удалить |
| C10: input identity | Изменение только native tool-call ID меняет следующий request SHA; event aliasing это не нормализует. Согласованная замена assistant id и tool_call_id восстанавливает равенство | `tool_call_id_only_difference_changes_subsequent_exact_request`; не проверяет model sensitivity |
| C11: replay boundary | Два replay_request посылают одинаковый request, новый tool ответ не исполняется; bundle bytes неизменны | `frozen_replay_repeats_one_request_without_dispatching_new_tool`; не full trajectory replay |
| C12: cost boundary | reserve допускает первый call, settle(8193 input) превышает default 8192 и запрещает следующий | `input_limit_is_post_call_reported_boundary_not_inflight_ceiling`; документированная граница reported accounting, не новый дефект terminal contract |
| C13: service unavailable до контекста | context_for_cognition вне model-call error handler. Controlled E24MemoryError из world_model выходит без report/result, calls=0, journal пуст | `unavailable_memory_before_context_has_no_turn_result`; fault injection показывает границу, не утверждает факт backend outage в Recovery |
| C14: requirement/tool asymmetry | verified_observation не считает inspect_latest_observation, хотя admitted Raw row содержит entity; latest → stop → stop остаётся incomplete | `latest_tool_does_not_satisfy_lookup_only_requirement`; намеренный существующий контракт, не менять его молча |


В исходном файле 14 test functions; C06 параметризован четырьмя lexical queries,
поэтому collected test cases **17**. C1/C2 collect-only подтвердил именно17;
нового выполнения этих тестов и fresh LLM здесь не было. Historical R940 сообщает
17 passed /0,99 s, clean full3095 на dc737ec5…; это developer synthetic
characterization, не 17 real-model capability benchmarks. Первичный отдельный
MC-0 raw report не найден, поэтому к нему эти результаты не привязываются.

## Реестр запусков и доказательная сила

| Материал | Источник / snapshot | Подтверждение и предел |
| --- | --- | --- |
| R940 | [Characterization](e2-6-r940-characterization-v02.md), tests/test_e26_r940_cycle_characterization.py | Source+исторические synthetic assertions; policy/retrieval/budget недостатки, не изолированная оценка весов |
| R941b | [Отчёт](e2-6-r941b-baseline-model-experiments-v02.md), d34b472e…, R9.4/r941b-run-01 | В C1/C2 непосредственно пересчитаны2640 response files, каждый request/response canonical SHA сверён с sample, errors0. 560 Q,1120 I-event,960 I-tool; H4 eligible fixed journals отдельно; T-recorded28/93 отдельно |
| R941b ограничения | preflight/backend-state/analysis-final/protocol-validation | Q/I — single-request без tool dispatch. I-turn28 unsupported, I-tool4 context exclusions. 20 repetitions не20 независимых scenarios. Cache/template/effective defaults раннего запуска UNKNOWN |
| R942 | [Control](e2-6-r942-cognitive-control-v02.md), 2a9cb1b… | Opt-in sufficiency/availability/continuation synthetic validation; не доказательство real-model improvement |
| R944 | [Controlled evaluation](e2-6-r944-controlled-evaluation-v02.md),baseline15be9a5… / execution b533475b… | 560 pairs/1120 trajectories/3060 responses; completeness regression/uncertainty, F01/F02 открыты; template/backend confounds |
| R945c | [Confirmatory](e2-6-r945c-confirmatory-evaluation-v02.md),2136b6e… execution | 560 pairs/1120 trajectories/3060 responses; A0,821429 B0,589286, CI[-0,428571;-0,053571], completeness FAIL; r945 stable adoption не рекомендован |
| R9.5 | Локальные independent-audit report/reproduction ZIP, [реестр R9](e2-6-r9-remediation-v02.md) | Исторический независимый bounded recount подтверждает отрицательный итог; не полная новая аттестация backend и не full independent recreation common verdict |
| B1 | [Owner validation](e2-6-r95-b1-historical-replay-v02.md),4a46572… | Original28/Recovery28,185 exact requests,56 journals/semantic results, recorded replay PASS; не fresh-model generalization |
| B2 | [Final acceptance](e2-6-r95-b2-evaluation-validation-v02.md),82f3fa8 code/93a8bfe docs |3735 passed/0 failed/errors/38 reviewed desktop skips; R95-03 CLOSED_OWNER_VALIDATED. Shared source verifier/independent arithmetic разделены; нового independent audit нет |

В R941b Q decisions stable280/280 в каждом Control/Host; I-event operations
равны440/560 pairs, I-tool480/480 (prose475/480). Эти числа — historical analysis,
новый source-binding recount не повторяет весь semantic analysis. Prose variation
наблюдалась и внутри original repetitions, поэтому ID-only causal attribution
ограничена. Переход от token/model reply к verified information требует permitted
service acquisition и verifier: protocol success не равен information completion.

Новый `C1-C2/matrix-review.json` описывает bounded первичную проверку. Исходные
2640 responses не переписывались; повторной матрицы и новых запросов нет.
Подтверждённые отрицательные результаты R945c сохраняются независимо от B2 PASS.
