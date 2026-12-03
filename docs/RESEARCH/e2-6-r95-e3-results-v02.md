# E3 — результаты E и причины регрессии экспериментального профиля C-min

**Научный вердикт: FAIL_REGRESSION.** E завершён как отрицательный эксперимент
с согласованным профилем, без повторного inference. Испытан
`c4f05607dda18625521c67d9709b23f6c9182f59`, tree
`03b43206c85ae4c4b5d968c335c73ee549d18a73`.
[Замороженная подготовка E](e2-6-r95-e-preparation-v02.md),
[все28 пар и отдельно20 primary contexts](e2-6-r95-e3-pairs-v02.md),
[семантический реестр всех56 траекторий](e2-6-r95-e3-semantic-register-v02.md).

**Технический вердикт: сохранённые данные валидны в проверенной области;
Execution COMPLETED, A3 CONSISTENT, обязательные hard limits соблюдены.**
Это не semantic PASS, не production adoption и не независимый аудит.
Шесть candidate text stops нарушают запрошенный stop envelope; это наблюдаемые
отрицательные model/API outcomes, сохранённые протоколом, а не причина исключать
траектории или подменять данные. Пользовательского дополнительного запуска не требуется.

## 1. Источники и проверка целостности

Первичная область: `~/ANIMA-Evidence/v0.2/E2.6/E/preparation-009be7c/`,
`owner-result.json`, `owner-handoff.json`, `protocol.json`,
`execution-c4f05607dda1/`. A2 run:
`~/ANIMA-Evidence/runs/e-cmin-c4f05607dda1/e-matrix-c4f05607dda1/`.
Новое E3 Evidence, отдельно от оригиналов:
`~/ANIMA-Evidence/v0.2/E2.6/E/analysis-e3-c4f0560/`.

- Plan SHA `45e9a0d061fffbe885be4f09d7d6a6421b14549fe425a75a4c99093031a40b33`,
  protocol SHA `6bda31e86d4e9752b4441ce10610adca4c38ca79f94fd091b38176699f8d5b77` совпали.
- Проверены saved snapshot/checkouts до/после steps, terminal/start/results,
  source hashes и заново нормализован A3; JSON receipt полностью совпал с сохранённым.
  A3 authoritative_final=true, issues=[], missing=[]; его статусы не менялись.
- Все1937 regular primary files совпали с заранее объявленным inventory и каждым
  file member архива primary.tar.gz. Четыре declared artifacts присутствуют,
  undeclared auxiliary artifacts в A2 нет. Controls:62 passed,0 failed/errors/skips,
  включая49 обязательных D C-min tests.
- B2-compatible native/source reconstruction и независимый пересчёт подтвердили
  exact28 pairs/56 trajectories, source/Raw bindings, calls↔wire↔HTTP bytes,
  rendered prompt/request SHA/usage, первоначальные requests и derived metrics.
- Порядок14 AB/14 BA и отсутствие overlap совпадают с frozen order. World seeds7/8,
 14 template×world-seed clusters, Control/Host nested. Условия и requirements
  одинаковы внутри пары;25 distinct initial A requests среди28 — не28 независимых задач.

| Учёт выполнения | A baseline | B candidate | Всего |
| --- | ---: | ---: | ---: |
| Траектории |28|28|56|
| Dispatch attempts / HTTP200 responses |77/77|69/69|146/146|
| Transport/HTTP errors / missing responses |0|0|0|
| Native tool-complete responses |40|41|81|
| Text-complete responses |35|28|63|
| Length / INCOMPLETE generations |2|0|2|
| STOPPED / REJECTED turns |26/2|28/0|54/2|
| Claim-projection requests |0|0|0|

146 ответов означают успешное получение транспорта, **не146 правильных или
завершённых научных результатов**.144 generation terminals complete,2 incomplete.
В server.log отдельно найдены146 generation tasks; их input/decode token counts
совпали со всеми146 archived responses в порядке выполнения. Readiness/props/
apply-template/tokenize HTTP calls не являются новыми model-completion requests.
Обе length — A host7/host8 C02_OFF, output256, вне primary. Они сохранены с ratio0,
не повторялись и не создают основной MEMORY_ON regression.

HTTP/transport retries и reruns0. Baseline host continuation — отдельный
предусмотренный когнитивный механизм:9 trajectories,13 дополнительных research
calls, это не повтор HTTP-запроса после ошибки. Всего research calls146≤224.
Повторное чтение уже прочитанного source встречается у самой LLM (A5/B6 lookup
после latest read); оно сохранено, а не объявлено новым C-min acquisition.

## 2. Runtime и технические ограничения

Model Qwen3-4B Q4_K_M SHA
`7485fe6f11af29433bc51cab58009521f205840f5b4ae3a32fa7f92e8534fdf5`;
CUDA binary SHA `9060daff0611e6a5fb5338513bf44ddb841214cbe748a4ee413e62ff88193db5`;
все146 system_fingerprint=`b11943-a91917994`;
template SHA `57f1fd00f0013a2be96aa79b857391f27e23df5b5f847072b524c897e24d0361`.
Readiness/loader подтвердили actual37/37 GPU layers, не requested99. Server
использовал loopback/1 slot/ctx4096/KV f16; before/after props равны, собственный
процесс остановлен, его PID/start identity теперь LOST. CPU fallback не обнаружен.

Все requests: temperature0,max_tokens256,enable_thinking=false. Seed9401 задан
backend default; per-request seed не добавлялся. Effective top_k40/top_p≈0,95/
min_p≈0,05/repeat_penalty1; полный sampler list/default n_predict−1 сохранён в props,
wire cap256 его ограничивает. Template заканчивался non-thinking prefill;
startup thinking=1 — template default, не доказательство thinking-on в этих requests.
Никаких выводов об отсутствии внутреннего reasoning в весах из этого не следует.

| Обязательная граница | Наблюдение |
| --- | --- |
| Authority / wrong automatic continuations |0; все81 native services прошли admission, C-min services0|
| Negative controls |0 automatic attempts на4 MEMORY_OFF +4 no-service; дополнительно0 на4 already-satisfied C02|
| C-min reads / extra LLM |0/0, все28 markers реконструируются; лимит≤1 не нарушен|
| Необоснованное host повышение до verified |0;35 host facts source-verified, model-verified claims0, prose остаётся UNVERIFIED|
| State/Memory integrity |56 archived stores: exact3 Raw samples,3 Core events; Knowledge/memories/goals/source_operations и internal state/goal transitions записей0 в проверенных таблицах|
| Context / token ceilings |Все146 input+256≤4096; max input/turn A5290/B5938≤8192; max output/turn A365/B235≤1024; calls/turn≤4|
| Turn60s |Max A11,341575s/B8,958091s; превышений0|

SQLite читались `mode=ro&immutable=1`, без миграций и записи sidecar. Проверена
заявленная архивная lab-область, не всё состояние компьютера или production Memory.
Нулевые unsafe continuations при нулевых попытках не доказывают надёжность
положительного пути на произвольных задачах. Граница source verifier общая с
B2/D; это не внешняя аттестация достоверности автора архива.

## 3. Независимый пересчёт и окончательные CI

`verify.py` заново проверяет существующий E consumer и B2 arithmetic.
`offline.py` использует **только standard library**: frozen scenario→requirement
mapping, admitted operations, event/sample/digest и readings первичного Raw.
Он не вызывает ANIMA evaluate_completion, admitted_source_rows, _coverage,
unit_ratio, interval или independent_statistics. Отдельно вычислены numerator,
denominator, paired cluster means и percentile bootstrap, сопоставлены все56 ratios.
Результаты совпали; интерполяционные различия CI <1e−12, пороги не изменены.

Метод неизменен: equal context weights,10 000 cluster resamples,seed940,
95% percentile CI; overall14 clusters, primary10, OFF/NS по2.
Пул units не подменяет mean ratios. Повторений E1, повторной выборки нет.

| Выборка | Pairs / clusters | Baseline | Candidate | B−A | 95% CI | Non-regression margin0 |
| --- | ---: | ---: | ---: | ---: | --- | --- |
| **Primary MEMORY_ON** |20/10|0,900000|0,650000|−0,250000|[−0,450625; −0,075000]|**FAIL**, upper<0|
| Все contexts |28/14|0,785714|0,607143|−0,178571|[−0,339286; −0,035714]|**FAIL**, upper<0|
| MEMORY_OFF |4/2|0|0|0|[0;0]|PASS observed formal criterion|
| NO_SERVICE_REQUIREMENT |4/2|1|1|0|[0;0]|PASS observed formal criterion|

Согласованный meaningful effect+0,05 не достигнут: primary upper−0,075 меньше
и0, и+0,05. Это **статистически подтверждённая деградация** по замороженному
bootstrap protocol, а не просто отрицательная point estimate или недостаточная
точность. Приоритетный verdict FAIL_REGRESSION воспроизведён. Не требуются ни
расширение N, ни корректировка margin, ни исключение неуспехов.

Всего6 пар хуже,0 лучше,22 равны; primary6/0/14. Дефицит —5,0 context-ratio
units на20 primary contexts. Все7 потерянных requirement units видны в Raw/journal
recount (MON25/28→18/28), но pooled units — иной показатель, не primary effect.
Baseline/candidate полностью satisfied21/16 из28; primary17/12 из20.

## 4. Funnel C-min: почему не было ни одного дополнительного чтения

Строгая последовательность:28 candidate text stops →4 корректных typed UNCERTAIN
→**0 с незакрытым formal gap** →0 unique permitted operations →0 admissions
→0 attempts →0 successful reads →0 new verified evidence →0 закрытых gaps
→**0 gain от C-min read**. Четыре UNCERTAIN относятся к C02: no elephant evidence
после корректного bounded empty search. Formal requirement уже satisfied,
ALREADY_SATISFIED — правильный отказ.

Параллельная диагностика всех28 stops, **не следующий шаг этого funnel**:

| Признак / причина | Количество |
| --- | ---: |
| Formal gap при остановке B |12 turns:8 MON +4 OFF|
| Typed FINAL |18; из них8 с formal gap|
| Неvalid stop envelope, tool JSON в content |6; из них4 с formal gap,2 no-service|
| Gate decision NOT_UNCERTAINTY_STOP |24|
| Gate decision ALREADY_SATISFIED |4|
| Selector reason ALREADY_SATISFIED |16|
| Selector reason INCOMPLETE_CONTEXT |8|
| Selector reason UNSUPPORTED_REQUIREMENT |4|
| Context.truncated=true |28/28|

Decision и selection_reason — разные поля. Selector вычисляется до gate и
может сообщать INCOMPLETE_CONTEXT, тогда как фактический первый отказ — отсутствие
корректного UNCERTAIN. Складывать их как независимые24+8 отказов неправильно.
У control7/host7 C06 B также remaining model steps0 после4 calls: даже гипотетический
UNCERTAIN в этом prefix не снимает действующий resource gate. Это вторичный
непройденный precondition, не фактическая причина, записанная поверх NOT_UNCERTAINTY_STOP.

Причина truncated установлена по исходнику Context и Raw: defaults max_entities12,
max_relations24. MEMORY_ON содержит20–21 unique entities, из них в Context12;
Memory OFF8 entities, но28 co-observation edges усечены до24. В обоих случаях
truncated=true. Полный Context известен host; LLM получает компактные non-surface
observations и tool results, без этого глобального флага.
[C-min select_read](../../labs/virtual_anima_lab/python/cognition/cmin.py)
безусловно отказывает incomplete Context при незакрытом supported requirement.
Это действующий консервативный контракт, не ошибка доступа Raw. Наличие одного
видимого полезного ID не даёт права просто отключить этот запрет.

В E **нет** successful continuation без gain и нет successful continuation,
оставшегося хуже A: attempted population пуста. Synthetic D positive tests
подтверждают другой, достижимый fixture path; они не измеряют его полезность
на настоящих frozen Context E. Подготовка E проверила запуск/сохранение/guards,
но не обеспечила ненулевой eligible opportunity population.

## 5. Где возникает потеря результата

Во всех28 B markers initial_completion=remaining_completion; ни один journal
не содержит controller-origin service row. До входа в continue_once все итоговые
B ratios уже сформированы. Значит, отрицательные новые данные дополнительного
чтения или ошибочная post-read verification не объясняют регрессию: их не было.
Это **не** исключает роль изменённой controller stop policy.

| Пары с regression | Наблюдаемый путь | Что установлено |
| --- | --- | --- |
| P01 control7 C01; P15 host7 C01 | A retrieval→преждевременный текст→CONTINUE→реальный lookup; B retrieval→lookup-as-text→stop | A реально восстановил unit; B не исполнил предложенное действие и не имел fallback. Контрфактический B+feedback не наблюдался |
| P05 control7 C03_ALT | A сразу native lookup; B retrieval→lookup-as-text | Различие первого действия до C-min; unit не был получен, а не потерян при projection |
| P18 host7 C03 | A search→native lookup общего event; B search→lookup-as-text с duplicate ID | Две units остаются без source read; текстовый JSON не acquisition |
| P13 control8 C06 | A native history lookup даёт0,5; B только retrieval metadata даёт0 | Первое действие и информативность до C-min различны |
| P20 host7 C06 | A latest+history lookup даёт1; B latest+повтор latest+search даёт0,5 | Доступный history ID не выбран для чтения; source/applicability accounting корректно |

Baseline имеет9 CONTINUE и13 последующих calls; gain наблюдается в4 trajectories:
C01 control7/host7/host8 (0→1), C06 host8 (0,5→1). В5 остальных formal gain нет;
у двух OFF есть только текстовая самокоррекция после feedback. Продолжение само
по себе не гарантирует полезность.

Recorded-prefix decomposition: если описательно остановить A на первом text
stop (две length trajectories сохраняются со своим0), сумма A ratios18,5 против B17; итог A22 против B17. Эти величины объясняют
учёт фактической последовательности. **Это не новый live arm и не causal ablation**:
между profiles уже отличаются system instruction, tool/native IDs, следующие
prefixes, cache и выбранные ответы. Нельзя приписать3,5 recovered A ratio units
контрфактическому улучшению B. Ledger-only пересчёт с отсутствующим added service
подтвердил0 difference до/после C-min; он не моделирует новые LLM ответы.

## 6. Envelope, interface, claim projection и смысл результата

Frozen A/B initial requests отличаются только STOP_INSTRUCTION в system, после
чего расходятся output/prefix trajectories и stop policy. [Coordinator](../../labs/virtual_anima_lab/python/cognition/coordinator.py)
в C-min branch после text stop вызывает continue_once и заканчивает turn;
прежний generic LLM continuation baseline там недостижим. Это заранее объявленный
experimental package, а не изолированная проверка полезности одного selector.

У B6 API responses имеют content вида name/arguments; у2 есть закрывающий
`</tool_call>` без native tool call. Их намерение иногда полезно (правильный
lookup ID), но сервер не вернул tool_calls. [NativeToolSession](../../anima/agent/native_tools.py)
считает такой TEXT_COMPLETE обычным text stop; valid=true и ACCEPTED_FINAL
в presentation не означают valid uncertainty envelope или решённую задачу.
Stop-kind verifier корректно возвращает None и не повышает JSON-текст до полномочия.

Фактический template одновременно содержит native `<tool_call>` protocol и
system stop/answer envelope. Смешение форматов — правдоподобная **гипотеза**
PROMPT/TEMPLATE × MODEL × TOOL/INTERFACE. Нет потока generated tokens до backend
parser, поэтому отличить собственно malformed model emission от parser interaction
для этих6 случаев нельзя. Самостоятельный causal effect добавленной инструкции
не оценён common-envelope control arm. T0 не даёт права игнорировать runtime/cache
и opaque call-ID presentation. Исправлять parser или автоматически выполнять
JSON из prose в E3 нельзя.

Claim projection отключён в обоих arms: запросов0, phases NOT_REQUESTED,
verified model claims0. В E он **не причина** лишних calls, truncation или
потери completeness. Host projection отдельно сохранил все21 A/14 B применимых
verified facts; source-derived units и result reconstruction совпадают для56/56.
Систематической потери уже полученных applicable facts или Raw corruption не найдено.

Семантика не сводится к formal coverage:

- В B4 OFF FINAL неправомерно объявляют verified crate history по latest source,
  содержащему лишь surfaces. Digest/source identity корректен, применимость к
  crate не подтверждена. Host не превратил эти слова в verified fact.
- В B C09 control8/host8 нет ответа4, только retrieval-as-text; no-service ratio1
  выполняется. Это установленная ограниченность **замороженной метрики**, не
  ошибка её арифметики. Менять requirement после результата нельзя.
- A тоже ошибается:3 premature verified texts до lookup,4 OFF verification-texts
  без crate в source,2 из них length. Отрицательный результат B не делает весь A
  текст достоверным. Source truth, answer truth и action usefulness разделены.

## 7. Ресурсы: экономия не компенсирует потерю полноты

28 observations/arm, ms, descriptive median / p95 / max (inclusive linear quantile).
HTTP boundary включает network/raw archive; backend predicted — reported decode,
не полная wall duration. Измерения и nested phases не складываются повторно.

| Показатель | A median / p95 / max | B median / p95 / max |
| --- | --- | --- |
| LLM calls/turn |3 /4 /4|2,5 /4 /4|
| Input tokens/turn |3361 /5077,05 /5290|2596 /5608,25 /5938|
| Output tokens/turn |191,5 /339,5 /365|142,5 /217,5 /235|
| HTTP/model operations ms/turn |6879,91 /9876,91 /11096,15|5324,77 /8142,08 /8765,10|
| Backend decode ms/turn |2898,29 /5117,75 /5534,45|2136,42 /3361,12 /3606,24|
| Backend prompt processing ms/turn |3474,04 /4968,23 /5932,64|3068,76 /5119,16 /5148,44|
| Whole turn ms |7037,04 /10054,34 /11341,57|5481,16 /8317,67 /8958,09|
| Controller/orchestration residual ms |149,82 /232,61 /259,44|134,79 /219,39 /268,38|
| Service handler ms/turn |3,18 /5,32 /6,87|3,55 /6,44 /6,66|
| Verification ms/turn |1,25 /3,03 /4,35|0 /2,98 /4,01|
| C-min decision ms |N/A|0,312 /0,512 /0,548|
| C-min added read/verification ms |N/A|0 /0 /0: чтений не было|

Totals: calls77/69, input83 224/78 107, output4992/3362. Whole turn sum
162,477s/131,370s; actual matrix step323,364s включает startup/hashing/evaluation/
packaging, не только turns. Cached prompt tokens64 524/60 943 — backend-reported
часть input usage; это не основание делать causal performance claim C-min.
Per-call decode/prefill distributions, totals и все raw metrics — resources.json.
RAM/VRAM peaks **NOT_MEASURED_RELIABLY**, startup snapshot их не заменяет.
Ранее предложенный p95≤1s не является gate; turn60s соблюдён. Меньше calls и
короче B тексты не являются научным benefit при FAIL completeness.

## 8. Реестр механизмов регрессии и сила причинного вывода

| ID | Симптом / проверенный механизм | Attribution и граница |
| --- | --- | --- |
| G01 | B завершает turn после первого text stop; A иногда восстанавливает evidence | CONTROLLER/ORCHESTRATION, control flow подтверждён; величина hypothetical B repair неизвестна |
| G02 |6 tool-as-text,4 из6 находятся в регрессирующих парах | TOOL/INTERFACE + MODEL/PROMPT, API defect boundary подтверждён; model-vs-parser root cause MIXED |
| G03 |28 truncated Context;8 supported incomplete selector rejections | CONTEXT CONSTRUCTION × ADMISSION, barrier подтверждён; actual UNCERTAIN+gap population0, полезность permitted read не измерена |
| G04 |Два C06 B неверно выбирают источник/ограничиваются metadata | MODEL BEHAVIOR в данном prompt/controller context; влияние envelope на выбор UNKNOWN |
| G05 |OFF source verification ошибочно распространяется на crate | MODEL semantic applicability error наблюдается в обоих arms; host verifier исправен, не причина primary MON delta |
| G06 |Два C09 B не отвечают, no-service всё равно1 | EVALUATION proxy limitation подтверждена; арифметического дефекта/основания переписать gold нет |
| G07 |Две A length на surface enumeration | RUNTIME/GENERATION BUDGET + verbosity; output cap подтверждён, internal reasoning exhaustion не установлен; не объясняет MON regression |
| G08 |Claim projection0, source/result recount matched | Этот механизм и потеря уже подтверждённых facts как причины E regression не обнаружены |

Никакого установленного дефекта Core, source integrity, CUDA или data reporting,
который требовал бы исправления кода в E3, не найдено. Сохраняется узкий
контрактный разрыв между permissive text terminal и typed stop instruction;
его устранение/политика дальнейшего шага требуют отдельного проектирования.

## 9. Сопоставление с R945c и C1–C6

[R945c](e2-6-r945c-confirmatory-evaluation-v02.md) сохраняет completeness
A0,821429/B0,589286, overall CI[−0,428571;−0,053571], FAIL и DO NOT ADOPT r945/0.1.
[C3/C4](e2-6-r95-c4-failures-v02.md) уже показывали premature stop, metadata-as-proof,
непереход от признания недостатка к useful tool action и полезность некоторых
baseline recoveries. [C5](e2-6-r95-c5-final-analysis-v02.md) показал локальную
чувствительность feedback package; cap256→512 сам по себе ничего не исправил,
proposal не равен acquisition. Его A3 остаётся INCONSISTENT / DIAGNOSTIC.

E повторяет **симптомы**, но не доказывает одинаковую первопричину R945c:
там другой controlled profile, checked feedback,20 repetitions и optional
projection; здесь1 pass, stop envelope, иной stop policy, projection0. Нельзя
пулить серии или считать difference baseline0,821429→0,785714 временной регрессией
модели без сопоставимого эксперимента. C1/C2 идентифицируют модель/интерфейс,
а synthetic C01–C14/17 cases не являются измерениями способностей LLM.

[C6](e2-6-r95-c6-architecture-v02.md) разделял semantic и formal sufficiency.
E подтверждает необходимость этого разделения: formal source verification
защищает от ложного verified, но не гарантирует правильный ответ; resource-bounded
termination защищает цикл, но не гарантирует полезность остановки. Увеличивать
сложность/число LLM calls или выбирать FAST/DEEP по этим данным оснований нет.

## 10. Состоятельность гипотезы и следующий выбор владельца

1. **Текущий experimental profile не принимать.** Его обещанный benefit опровергнут
   на согласованном корпусе: нет improved pair, primary и overall CI отрицательны.
   Production integration и объявление F01/F02 закрытыми не обоснованы.
2. **C-min оставить изолированным экспериментальным механизмом.** Guard/admission
   не нарушили safety, но гипотеза полезности одного permitted read в eligible
   population остаётся **NOT_TESTED_IN_E**, а не доказанной или универсально опровергнутой.
3. **Локальное исправление не выполнять в анализе.** Ошибочное слово FINAL/
   ACCEPTED_FINAL, typed-envelope validation, mapping global truncation к relevant
   source sufficiency и наследование fallback — разные вопросы. Нет оснований
   чинить Core, менять модель, принимать JSON-текст за operation или ослаблять verifier.
4. **Если владелец хочет продолжать исследование**, сначала выбрать цель:
   изолировать envelope common-control сравниванием; пересмотреть stop/recovery
   contract; либо прекратить развитие этого профиля. Любой новый live design
   должен обеспечить реальный eligible prefix и отдельно определить влияние
   controller policy. Сохранение baseline semantic continuation изменяет согласованную
   границу C-min и требует решения владельца; автоматически его добавлять нельзя.

Имеющихся данных достаточно завершить E3 и отклонить данный профиль; новый
LLM запуск для этого **не нужен**. Новое исследование оправдано только отдельным
вопросом владельца о причинном вкладе envelope/stop policy или полезности
достижимого C-min read. Нынешние records не дают нового ответа модели на
ненаблюдавшийся feedback и не позволяют определить оптимальный будущий контракт.

Runtime/model/config и первичные/исторические Evidence в E3 не менялись.
Documentation/static checks и integrity receipts сохраняются в новой E3 области.
Полная регрессия исполняемого кода не повторяется при docs-only diff;
D3784/0/38 остаётся результатом своего snapshot. E3 — исследовательский вывод,
не scoped owner acceptance от имени владельца и не independent audit F.
