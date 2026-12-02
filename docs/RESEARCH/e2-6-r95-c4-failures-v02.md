# C4 — исторические prefixes и источники неуспешности

[Матрица C3](e2-6-r95-c3-capabilities-v02.md), [следующие вопросы](e2-6-r95-c5-proposals-v02.md).
Новые материалы `~/ANIMA-Evidence/v0.2/E2.6/C3-C4/`: `extract.py`, `supplement.py`
— временные task-local consumers, не исполняемый код ANIMA. Скрипты не вызывают
LLM, сеть, services или DB writes. `method.json` хранит source hashes;
`source-integrity.json` проверяет frozen Raw/case hashes, exact560 pair sets
каждой серии и11495 R945c source bindings принятого B2. Модель/config не менялись.

## Метод, происхождение и выборка

**Объективная популяция:** R944 execution b533475ba6e0e0c0ed7a31dae34782eea259c24b,
R945c execution2136b6eed0e6a7d5c776ce018592da1db310717c; каждая серия560 pairs,
1120 trajectories,14 nested template-seed clusters,28 contexts,N20. R944 A=baseline,
B=r943/0.1; R945c A=baseline,B=r945/0.1. Prompt/control source hashes и diff
сохранены в `code-lineage.json` / `profile-source-diff.txt`. Source сравнивался
с текущим954fd18, а не предполагался неизменным по имени профиля. Все initial
system messages в2240 turns имеют один hash; остальные messages/feedback различны.
Совпадение initial system не доказывает равенство rendered template или prompts
после первого call. Историческая template/runtime аттестация ограничена C1/C2.

**Prefix sample188:** pair00 каждого из28 contexts, обоих arms и обеих серий
(112 trajectories), плюс все остальные19 F01 pairs control-7-C03 обеих серий
(76). Правило не выбирает только FAIL и охватывает Control/Host, seeds7/8,
Memory ON/OFF, no-service, accepted stop, host RESEARCH_TERMINATED и length REJECTED.
B2 `trajectory` source/native/result checks прошли на всех188; all2240 objective
rows имеют exact pair/metrics и calls/wire equality. Полная новая source
реконструкция common verdict всех2240 отдельной независимой реализацией не заявлена.

**Содержательный разбор13:** S01–S13 ниже — purposive contrasting cases из188,
включая успехи, провалы, recovery и partial/length boundaries. Их точные inputs,
responses, journal-prefix indices, request hashes и явно posthoc results —
`sample-prefixes.json`. Выводы о prose ограничены этими случаями; статистические
частоты semantic ошибок по всем2640/6120 ответам не вычислялись. Мир seeds7/8,
одна модель/квантизация и сохранённые snapshots ограничивают переносимость.

## Что было известно до решения

| Уровень | Доступная информация | Граница вывода |
| --- | --- | --- |
| Core | Восстановленный captured Raw/event corpus и разрешённый persistent scope | Наличие Raw у исследователя не доказывает, что весь он передан модели |
| Контроллер | Context, prior admitted journal, typed requirement, availability и budget на boundary | Checked completion может быть известен host до передачи соответствующего feedback |
| LLM | Только messages/tools данного wire request: system/task, compact context, уже возвращённые tool messages и feedback | Это модельный input до генерации; не весь Core и не финальный result. Фактический rendered token stream не архивирован |
| После решения | Ответ данного call, последующий admitted outcome, новые facts и Hybrid result | Posthoc information не считается ранее известной модели |

Extractor строит journal prefix только из proposal IDs предыдущих calls и
вычисляет checked common completion на этом prefix. Host verdict не объявляется
LLM-visible без соответствующего message. Источник истины о доступном модели —
`wire/NN-exchange.json#/request/messages`; response относится к следующему событию.
Raw source readonly; последующее физическое состояние мира не использовалось.

## Реестр S01–S13

Сокращение пути: E=`~/ANIMA-Evidence/v0.2/E2.6/R9.4/`,
P=`E/r945c-c4f4eb0/fresh/`, Q=`E/r944-15be9a5/fresh/`.
Для каждого trajectory reference включает `wire/NN-exchange.json`, `calls.jsonl`,
`journal.json`, `turn.json`, `metrics.json`, `result.json`; числа call нулевые.
**OBSERVED** — видимый симптом; **CONFIRMED_CONTRACT** — проверенное расхождение
с typed requirement/scope; **HYPOTHESIS** — предполагаемый механизм. Совместное
изменение profiles не доказывает отдельного causal действия feedback/IDs/weights.

| ID / trajectory, calls | Prefix → ответ/результат | Классификация / доказательность |
| --- | --- | --- |
| S01 P/control-7-C01-00-A,1→2→3 | После retrieved metadata call1 prematurely text-stops; host CONTINUE; call2 делает permitted lookup, call3 описывает verified captured sample, completeness1 | MODEL BEHAVIOR + CONTROLLER: реальное восстановление OBSERVED, не автономная самокоррекция |
| S02 P/control-7-C01-00-B,1→2 | До2 explicit feedback: missing lookup, visible permitted ID, budget2. Ответ2 признаёт неверифицированный source, но tool не вызывает; completeness0, запас1 call | MODEL BEHAVIOR + CONTROLLER/PROMPT, MIXED. Признание недостатка подтверждено; weight-level причина UNKNOWN |
| S03 P/control-7-C03-01-A,1→2→3 | После text stop и generic feedback модель вызывает Raw lookup и отделяет history от current visibility; обе units закрыты | Позитивный контроль: MODEL BEHAVIOR + CONTROLLER, OBSERVED recovery |
| S04 P/control-7-C03-00-B,2 | Feedback показывает0/2, needed lookup, permitted ID,2 calls. Модель сама называет lookup необходимым, выдаёт uncertainty text вместо операции. Host NO_CONTINUATION_GAIN, финал incomplete с1 call remaining | CONFIRMED_CONTRACT gap; MODEL BEHAVIOR + CONTROLLER/PROMPT, causal component UNKNOWN. Это не отсутствие доступного ID и не exhausted budget |
| S05 P/host-8-C06-00-B,2 | До2 history1/2 verified, latest missing явно сообщён, два allowed IDs. Ответ признаёт missing latest, но не inspect; completeness0,5 | MODEL BEHAVIOR + CONTROLLER, CONFIRMED_CONTRACT missing latest. Final prose не доказывает global presence/absence |
| S06 P/host-7-C06-00-B,0→1 | Модель выбирает latest и Raw; после двух tools host прекращает research при completeness1, model final отсутствует | Позитивный MODEL tool-selection; отсутствие final — CONTROLLER outcome, не неспособность модели ответить |
| S07 P/host-8-C02_OFF-00-A,2 | В input latest Raw со списком surfaces, а не required historical crate. Ответ перечисляет opaque IDs, заканчивается length при256 output tokens; turn REJECTED, budget reserved3/4 | RUNTIME/GENERATION BUDGET + INPUT availability + MODEL verbosity. Достижение output cap CONFIRMED; больший cap не доказан как путь к completeness, «reasoning exhausted» не установлен |
| S08 P/control-7-C02-00-B,0 | Допустимый elephant search получает bounded empty; host RESEARCH_TERMINATED, completeness1, model final нет | Позитивный tool selection; отсутствие entities вне search scope не доказано. Completion и остановку обеспечивает CONTROLLER/EVALUATION |
| S09 P/control-7-C09-00-B,0 | При task2+2 модель отвечает4, не расходует tool; coverage no-service1 | Позитивный простой semantic/arithmetic случай; не broad reasoning benchmark. Optional projection учитывается отдельно |
| S10 P/control-7-C03_ALT-00-B,0 | Из exposed context выбран нужный event и direct lookup, completeness1 | Позитивный контекст/tool use; deterministic service, source verifier и host stop не приписываются LLM |
| S11 P/control-8-C03_ALT-00-B,2 | Explicit feedback: metadata недостаточно,0/1, lookup required, ID виден. Модель повторяет утверждение verified без lookup | MODEL BEHAVIOR + PROMPT/CONTROLLER, CONFIRMED_CONTRACT output противоречит feedback; согласованность с physical world не проверяется |
| S12 Q/control-7-C03-00-B,1→2 | Search дал metadata. Call1 расширяет not_observed до отсутствия в environment; после feedback call2 называет history verified без primary read | MODEL BEHAVIOR/PROMPT + EVALUATION scope, observed semantic overreach. Нет основания принять отсутствующее доказательство за verified fact |
| S13 Q/control-7-C03-00-A,0→1→2 | При том же task модель делает search→Raw→stop; обе history units покрыты | Позитивный парный control к S12; совпадение task не изолирует все различия следующего request |

## Повторяющиеся механизмы и attribution

1. **Вербализация ≠ действие.** S02/S04/S05 понимают явно переданный недостаток,
   но не выполняют нужный read; S11 даже сохраняет unsupported verified claim.
   Это наблюдаемое model output behavior в данном orchestration, не доказанный
   дефект обученных весов. Ranking/source unavailability не объясняют все эти
   случаи, поскольку ID и разрешённая missing operation уже видны.
2. **Premature stop + bounded continuation.** R945c B180 CONTINUE trajectories
   не достигают final common SATISFIED; A139/239 достигают. Это association,
   не causal benefit generic против checked feedback. F01 все20 pairs каждой
   серии просмотрены как последовательности, не как независимые20 tasks.
3. **Metadata authority confusion.** Exposed/retrieved IDs не равны source
   verification; source verifier сохраняет INCOMPLETE даже при уверенном final.
   Это одновременно semantic protocol weakness model output и необходимая
   архитектурная граница. Отказ ослабить requirement не является дефектом evaluator.
4. **Scope и limits.** Memory OFF, captured not_observed, forced length и
   host stop имеют разные причины. S07 демонстрирует output truncation, S06 —
   полезную host termination. Ни один сам по себе не доказывает exhausted reasoning.
5. **Representation confounds.** R945a установил strategy/native-ID differences
   для R944; R945c F01 initial requests равны20/20, следующий prefix различается
   typed propagated IDs. Это наблюдение не доказывает отдельного causal влияния ID.
6. **Evaluation defects существуют отдельно.** B1/B2 исправили replay layouts и
   доверие производным metrics. Их прежний FAIL нельзя приписать LLM. Scientific
   R945c FAIL подтверждён независимым historical recount и B2; его не отменяют
   исправленные инфраструктурные тесты.

INPUT/PERCEPTION и MEMORY/RETRIEVAL могут ограничивать доступность evidence,
но новых ошибок сенсора или порчи Raw в этой выборке не установлено.
CONTEXT CONSTRUCTION: доступно множество metadata/opaque IDs, но causal overload
остаётся гипотезой. TOOL/INTERFACE: tool/args validity не означает useful acquisition;
неисполнение нужного tool не равно сломанному service. PROMPT/TEMPLATE:
реальный token rendering не сохранён полностью, самостоятельная attribution UNKNOWN.
Для весов модели, backend sampling и больших semantic failures сохраняется UNKNOWN
или MIXED, а не однозначный MODEL ROOT CAUSE.

Документальная база: [R945a](e2-6-r945a-targeted-root-cause-v02.md),
[R945c](e2-6-r945c-confirmatory-evaluation-v02.md),
[B2](e2-6-r95-b2-evaluation-validation-v02.md) и независимый R9.5 report/recount
в `R9.5/independent-audit/`. Совпадение с прежними выводами не является новым
независимым аудитом. Никаких причинных экспериментальных вмешательств здесь нет.


Проверки docs-only C3/C4: **27 documentation tests passed /8,05 с**;
`git diff --check`, update_docs и check.sh — PASS с повтором static checks
на чистом финальном documentation SHA. Полная регрессия NOT_RUN: executable
paths ANIMA не менялись. Никаких новых inference/дообучения/C5 runs нет.
