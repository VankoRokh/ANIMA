# C6 — синтез когнитивной архитектуры ANIMA

**Статус: архитектурное исследование C6 завершено; варианты и план D предложены,
реализация D/E/F NOT_STARTED.** Дата: 3 декабря 2026 года. Основа
`9c72f94d2fd9d665c78c4365fb81c8c426abbff2`, ветка
`work/v02-e26-r95-c-characterization`. Решение владельца о начале C6 относится
к исследованию и проектированию, а не к внедрению рекомендуемого варианта.

[План D, вопросы владельцу и предварительные критерии E](e2-6-r95-d-plan-v02.md).
Текущие контракты: [Cognition](../system/cognition.md),
[Memory](../system/memory-and-retrieval.md), [Core lifecycle](../system/runtime.md),
[Goals/Execution](../system/goals-and-execution.md).

## 1. Вывод и граница доказательств

Рекомендуется **вариант C-min: ограниченное гибридное продолжение** существующего
read-only laboratory turn. При корректном model stop с формально недостающим
источником контроллер может предложить к допуску одно однозначное чтение.
Если соответствие неоднозначно, он оставляет семантический выбор LLM либо
останавливается с частичным результатом. Нужны прежние admission, source checks,
журнал и Verifier; никаких новых прав модели или скрытой истории.
Это минимальная проверяемая гипотеза, **не доказанное улучшение completeness**.

Причина выбора: C4 S02/S04/S05 и C5 демонстрируют разрыв между признанием
недостатка и полезным предложением. Увеличение non-thinking cap в C5 не меняло
ответов; новая формулировка feedback помогла лишь одному контексту. Поэтому
изменение только prompt не решает доказанно весь класс проблем. Перенос всего
семантического выбора в правила также не обоснован.

B1/B2 приняты в области owner validation. Последняя полная регрессия кода —
`82f3fa8473d81954ff2f1b31cea055747aeb687c`: 3735 passed, 0 failed/errors,
38 рассмотренных desktop skips. Это не новая регрессия C6 и не desktop coverage.
R945c: A=0,821429, B=0,589286, CI [−0,428571; −0,053571], completeness **FAIL**;
stable adoption r945/0.1 не рекомендован. F01 и широкий F02 не закрываются C6.

**A3 C5 сохраняет INCONSISTENT / DIAGNOSTIC**, 248 UNDECLARED_SOURCE_FILE,
authoritative_final=false. Первичные 24 ответа проверены отдельно в C5;
техническая приёмка A3 не объявляется успешной. Архивы, планы и отчёты не
исправляются. Новых LLM calls, обучения, смены модели, runtime/config changes,
GUI или испытательной инфраструктуры нет. Новый независимый аудит не выполнен.

## 2. Источники и уровни утверждений

- **SRC** — непосредственно прочитанный контракт/код на основе C6; показывает
  реализацию, но не её универсальную корректность.
- **OBS** — сохранённое наблюдение названного исследования в его области.
- **BOUNDARY** — существующее ограничение полномочий/интерпретации.
- **HYP** — архитектурное объяснение или ожидаемый эффект, требующий проверки.

Прочитаны C1–C5, semantic register24, B1/B2, R942/R944/R945c, E2.4 и canonical
Stage 5/6, а также исторический независимый R9.5 report от28.11.2026 по42d5dbb.
Локальный источник аудита —
`~/ANIMA-Evidence/v0.2/E2.6/R9.5/independent-audit/ANIMA-R95-Independent-Audit-RU.md`;
его полный текст не копируется в Git. Он подтверждает bounded historical recount,
а не новую независимую квалификацию C6. B1/B2 позднее закрыли свои findings
scoped owner validation; это не отменяет прочих ограничений аудита.

Точные source hashes и SHA сохранены вне Git:
`~/ANIMA-Evidence/v0.2/E2.6/C6/synthesis-9c72f94/sources-before.json`.
Это инвентарь использованных версий, не повторный аудит всех исторических файлов.
C6 использует опубликованные результаты C5; нового semantic re-score или
пересчёта всех2240 trajectories не заявляет.

## 3. Существующий процесс: три различных маршрута

```mermaid
flowchart TD
    A[Core: lifecycle, состояние, capabilities] --> B[Task и CanonicalTask]
    B --> C[Resolver: формальная задача]
    C --> D[FINAL или NEEDS_DATA]
    C --> E[Нерешённый семантический остаток]
    E --> F[Stage 6 Router: FAST / DEEP / CHOICE]
    F --> G[Proposal validation; модельный RESPOND]
    H[Event / Memory / Knowledge] --> I[Retrieval и bounded ContextBuilder]
    I --> E
    J[Лабораторный E2.4 frozen Context] --> K[E25LabCognitiveCoordinator]
    K --> L[NativeLabAdapter и LLM]
    L --> M[Stop либо typed read proposal]
    M --> N[Admission, TurnSourcePolicy, service read]
    N --> O[DecisionRecord и source verification]
    O --> K
    K --> P[Completion и bounded continuation / termination]
    P --> Q[Hybrid Result: facts, prose, missing units раздельно]
    A --> R[Отдельный opt-in Core GoalDecision и ActionSpec registry]
    R --> S[Validated ExecutionAction и VerificationSpec]
    S --> T[Executor: receipt]
    T --> U[Независимое observation и Verification]
    U --> V[Goal progress / Task transition]
```

Стрелки к Stage6 — карта контрактов, не утверждение, что release_v01 вызывает
LLM. [CognitiveCoordinator](../../anima/cognition/coordinator.py) сам только
связывает active Task с CanonicalTask, вызывает resolver и возвращает directive;
он не извлекает память, не вызывает модель и не меняет Task lifecycle.
[Router](../../anima/cognition/routing.py) существует отдельно;
[ProposalValidator](../../anima/cognition/proposals.py) разрешает model-backed
RESPOND, а REQUEST_CONTEXT/PROPOSE_TASK/PROPOSE_ACTION остаются запрещёнными.
[Pipeline](../../anima/cognition/pipeline.py) также отдельный маршрут: process_event
собирает Context один раз, process_task самостоятельно Retrieval не выполняет.
В [release_v01](../../anima/release_v01.py) FAST/DEEP backend не создаётся.
Отдельная ветвь Core execution требует явной composition capability: RESPOND
не становится действием. [E2.5c](e2-5c-stage6-spatial-acceptance-v02.md) связал
lab spatial actions с Goal/Task/Execution/Verification в своей ограниченной
области; эта приёмка не расширяет read-only E2.6 tools.

E2.4 [context_for_cognition](e2-4-working-memory-acceptance-v02.md) — отдельная
Core-backed лабораторная проекция; она не является продуктовым ContextBuilder.
Продуктовые EventRetrieval (индекс Raw Events) и RetrievalEngine→ContextBuilder
(производные Memory/Knowledge с отдельной provenance) также различны;
контекст FAST по умолчанию не включает Raw Events. [E2.5a](e2-5a-cognitive-initiative-acceptance-v02.md)
ввёл read-only инициативу через stub, а не доказал способность LLM.
В E2.6 [E25LabCognitiveCoordinator](../../labs/virtual_anima_lab/python/cognition/coordinator.py)
управляет frozen scope, native proposals, admission, чтениями и continuation.
При profile baseline сохраняется старое поведение; r942/r943/r945 — explicit
lab profiles. Исходный r945 не становится стабильной базой предлагаемого D.

Controlled state проверяет completion после чтения и перед следующим call;
model stop отдельно допускает bounded feedback. [control_policy](../../labs/virtual_anima_lab/python/cognition/control_policy.py)
использует coverage/source/search gain proxies; они не измеряют semantic utility.
При достаточности host может остановить research без нового model final.
C4 S06 — пример такого результата, а не неспособности модели ответить.

## 4. Ответственность компонентов: существующее и предлагаемое

| Компонент | Сейчас / SRC | Предложение C6 / HYP и сохраняемая граница |
| --- | --- | --- |
| Core / composition root | Lifecycle, Identity, registered capabilities, Goal/Task/execution boundaries | Сохраняет верхний контроль; lab opt-in не меняет assembly/defaults, права или долговечное состояние Core |
| Memory / Knowledge | События, производная память, provenance; Knowledge имеет собственные admission/status transitions | Хранение вне LLM. Result не становится confirmed Knowledge. Никакого автоматического confirm из prose/coverage |
| Retrieval | Детерминированно возвращает bounded candidates, score, coverage | Поиск/ранжирование сохраняются. Не выводит отсутствия объекта из empty/truncated/Memory OFF; новые semantic queries предлагает LLM |
| Context Builder / Projection | Отбор с бюджетом, provenance, truncation; E2.4 имеет отдельный frozen view | Отдельно представлять что известно, что опущено и разрешённые sources; не подмешивать answer key или будущие observations |
| Когнитивный контроллер | Бюджеты, orchestration, admission, formal completion и stopping | На известных typed gaps строит максимум один однозначный read candidate; иначе abstain. Не определяет смысл всех задач правилами |
| LLM | Семантическая интерпретация, текст, hypothesis/action proposals | Выбор при неоднозначности, альтернативные объяснения и применимость информации к вопросу; может предложить gap, но не присваивает ему authority |
| Tools / services | Выполняют разрешённые чтения и возвращают результат; read-only lab отдельно от world effects | Без новых tools/побочных эффектов. Не присваивают Task success и не фабрикуют model call |
| Verifier / completion | Проверка source/sample/claim binding и typed prerequisites | Сохраняет fail-closed; applicability только для поддерживаемого predicate/scope. Произвольный смысл prose не аттестует |
| Task/Goal owner | Долговечные переходы и критерии отдельно от model stop | Полнота lab evidence не завершает canonical Task; persist/recovery после интеграции потребуют отдельного согласованного этапа |

[KnowledgeLayer](../../anima/memory/knowledge.py) уже имеет create_candidate,
confirm/challenge/reject/supersede и evidence checks. Эти операции не являются
новой «памятью LLM» и в D-min не вызываются. Семантическая гипотеза остаётся
предложением с неизвестным статусом до отдельного допустимого подтверждения.

### Формальная и семантическая достаточность

**Формальная:** выполнены заранее допущенные typed source obligations в данном
scope — например, acquired Raw с нужными entities и latest captured sample.
[evaluate_completion](../../labs/virtual_anima_lab/python/cognition/completion.py)
явно возвращает claim_verification=NOT_PERFORMED и task_completion=NOT_ESTABLISHED.
Поле SATISFIED не гарантирует правильность или полноту естественно-языкового ответа.

**Семантическая:** данных достаточно для конкретного смысла вопроса, альтернативы
и противоречия рассмотрены, вывод применим. Для произвольной задачи общего
детерминированного oracle нет. LLM может оценить остаточный вопрос, но её
уверенность не proof. При отсутствии frozen semantic rubric — NOT_ASSESSED.
Возможны formal SATISFIED + semantic UNKNOWN и formal INCOMPLETE + полезное
частичное объяснение; результаты должны сохранять обе оси.

## 5. Представление информационного процесса без дублирующей онтологии

| Нужная семантика | Уже существующее представление | Недостающая связь / предложение |
| --- | --- | --- |
| Неизвестный формальный факт | CompletionRequirement, missing_entities/missing_requirements; missing_units в feedback/presentation | Производить view из checked records; LLM-inferred gap отдельно как неподтверждённое предложение |
| Зачем нужен | kind/entities/query и typed task, requirement reason_code | Ссылка на допущенный requirement; rationale LLM не создаёт obligation |
| Доступный источник | Context, returned search metadata, exposed bindings TurnSourcePolicy | Идентичность источника отдельно от факта его успешного чтения |
| Разрешение | Registry, read-only admission, memory_enabled и frozen scope | AVAILABLE не заменяет разрешение; UNKNOWN не превращается в доступ |
| Запрос информации | CognitiveStepProposal operation_kind/arguments и turn/context/proposal identity | Версионированно различить origin LLM и controller; точный формат утверждается в D0 |
| Полученные данные | Outcome/result и DecisionRecord после service read | Pending/REJECTED не считать данными; exposure только после успешной финализации |
| Проверенное доказательство | admitted source rows, ObservationClaimVerifier, Hybrid evidence.facts/verdicts | Никаких shortcut от metadata/ID к verified fact |
| Применимость к утверждению | ObservationClaim predicate, value, event/sample, source_sample/latest_captured_sample scope | Только поддержанные predicates. Для произвольного prose applicability UNKNOWN; не новый universal Verifier |

[SourcePolicy](../../labs/virtual_anima_lab/python/cognition/source_policy.py),
[ClaimVerifier](../../labs/virtual_anima_lab/python/cognition/claim_verification.py),
[Hybrid Result](../../labs/virtual_anima_lab/python/cognition/cognitive_result.py)
и [consumer projection](../../labs/virtual_anima_lab/python/cognition/verified_presentation.py)
покрывают основные сущности. Новый глобальный Fact/Gap/Acquisition store не нужен.
Изменение — узкая связь между существующим missing unit и admissible operation,
плюс честная attribution в versioned journal/export. Сейчас она не реализована.

## 6. Матрица «доказательство — проблема — решение»

| ID / источник и уровень | Проблема или граница | Предлагаемое решение / статус | Что ещё проверить |
| --- | --- | --- | --- |
| M01 C1 model/template, SRC/OBS | Модель сменяемая; template сам добавляет tool instructions, отсутствие system text не доказывает отсутствие learned ограничений | Хранить identity всех слоёв; не объяснять failure только весами / BOUNDARY | Любая будущая смена template/model требует отдельного сравнения |
| M02 C2 + C5 runtime, OBS | Исторические defaults/slots частично UNKNOWN; C5 attested temporary CUDA не равен исторической среде | Freeze effective request/server/template до E / BOUNDARY | Readiness и postflight без тихого CPU fallback |
| M03 C3/C4 S02/S04, C5 F01 checked0/3, OBS | Модель признаёт missing read, но не предлагает его | C-min known gap→admitted read / HYP | Реальный acquisition, verification и сохранение partial/full результата |
| M04 C5 F01 generic3/3, OBS | Feedback package меняет локальное действие | A: раздельные facts/gaps/permissions/operations / HYP | Wording/length/field effects не изолированы; generic не универсальный default |
| M05 C4 S05 и C5 LATEST0/12, OBS | Latest gap не переходит в inspect, хотя tool доступен | Явное typed latest-gap mapping / HYP | Не выдаёт скрытый ID и не делает новую world capture |
| M06 C4 S11/S12, OBS | Unsupported verified claim и scope overreach | Сохранить fact/prose разделение и bounded presentation / BOUNDARY | Semantic answer correctness отдельно от source binding |
| M07 C5 все6 cap pairs, OBS | Cap512 не изменил final или token count | Не поднимать cap на завершённой неверной стратегии / HYP policy | Более длинные задачи и thinking512 не проверены |
| M08 C5 thinking6/6 length, OBS | Нет final/proposal при256, больше tokens/time | Отдельный terminal accounting mode/budget / BOUNDARY | Нельзя выбрать DEEP policy или достаточный cap из этого пилота |
| M09 R940 C02/C03, R942, SRC/OBS | Redundancy и лишние вызовы; одинаковый source может закрыть новую obligation | Семантика операции + obligation в no-progress check / HYP | C14 same-ID lookup после latest должен оставаться возможным |
| M10 R940 C04/C05, E2.4, BOUNDARY | OFF/empty/truncated не доказывают absence | Availability/permission/negative evidence раздельно | OFF history не читается даже ради improvement |
| M11 R945c560 pairs/14 clusters, OBS | Completeness regression при снижении calls | Не оптимизировать стоимость до safety/completeness / BOUNDARY | Frozen non-regression gate и независимая арифметика B2 |
| M12 B1/B2 owner validation, OBS | Replay и derived metrics ранее искажали оценку | Переиспользовать versioned verifier/evaluator; новые профили fail-closed | Старые bytes/семантика replay сохраняются; source verifier не полностью независим |
| M13 R9.5 audit, BOUNDARY | Canonical integration/persistent lifecycle не квалифицированы | D-min остаётся lab; Core migration отдельным решением | Cancellation/restart/orphan Task и full fingerprints не закрыты |
| M14 C5 A3 DIAGNOSTIC, OBS | Неполные declarations не дают authoritative report | До будущего E полностью объявить artifacts в существующем runner | Старый A3 не исправлять; complete hashes не заменяют authenticity |
| M15 C1/C3 evidence register, BOUNDARY | MC-0 не найден;17 tests synthetic,2640 bindings не correctness | Не использовать эти числа как capability score | Broad model abilities, generalization и обучение не оценены |

Источники M01–M15: [C1](e2-6-r95-c1-model-v02.md), [C2](e2-6-r95-c2-runtime-v02.md),
[C3](e2-6-r95-c3-capabilities-v02.md), [C4/S01–S13](e2-6-r95-c4-failures-v02.md),
[C5 analysis](e2-6-r95-c5-final-analysis-v02.md),
[24 semantic rows](e2-6-r95-c5-semantic-register-v02.md),
[реестр C](e2-6-r95-c-evidence-v02.md), [R940](e2-6-r940-characterization-v02.md),
[R942](e2-6-r942-cognitive-control-v02.md), [R944](e2-6-r944-controlled-evaluation-v02.md),
[R945c](e2-6-r945c-confirmatory-evaluation-v02.md),
[B1](e2-6-r95-b1-historical-replay-v02.md), [B2](e2-6-r95-b2-evaluation-validation-v02.md).
M13 ссылается также на локальный R9.5 report §2/4/6; нового аудита здесь нет.

## 7. Три варианта и сравнительная оценка

| Вариант | Изменение и ожидаемая польза / HYP | Риски и возможная регрессия | Интеграция / ресурсы | Связь и подтверждение |
| --- | --- | --- | --- | --- |
| A: LLM выбирает следующий read | Разделённый feedback вместо перегруженного пакета, те же tools/continuation. Сохраняет semantic flexibility | Признание gap снова заканчивается stop; wording/IDs/template sensitivity, нет гарантии acquisition | Низкая относительная сложность, обычный model budget; экономия calls не доказана | M03–M06; paired feedback comparison плюс end-to-end source outcome, не proposal-only |
| B: формальные gaps выбирает controller | Таблица известных obligations→existing reads до нового inference; LLM только интерпретирует результат | Правила начинают подменять semantic search; лишние reads, неверный scope, скрытый oracle; не покрывает open questions | Средняя сложность typed dispatch/journal; меньше выборов LLM возможно, но verifier I/O сохраняется | M03/M05/M09/M10; exhaustive supported mapping positives/negatives, ambiguous gaps обязаны abstain |
| C: гибрид | Known unique mapping у controller; ambiguous/semantic choice у LLM, общий admission/verifier | Две политики могут расходиться, double-dispatch, inconsistent accounting/stop, сложнее attribution | Средняя для C-min, выше для полного цикла. Calls могут уменьшиться, acquisition cost может вырасти; нужны отдельные counters | M03–M14; staged A-only и mapping contrasts, затем trajectory-level checks |

Оценки сложности относительные; сроки, VRAM savings и throughput не измерены.
B полезен для закрытого typed subset, но не универсальный решатель.
A — контрольная минимальная альтернатива, если владелец не разрешит automatic reads.
C предпочтителен как сочетание уже существующих формальных границ с semantic
остатком; полная гибридная автономия этой рекомендацией не утверждается.

### Рекомендуемый C-min

```mermaid
flowchart TD
    A[Корректный model stop; frozen Context и checked journal] --> B{Formal requirement complete?}
    B -->|да| C[Host result; facts и prose раздельно]
    B -->|нет| D{Единственный разрешённый путь к typed gap?}
    D -->|нет| E[Прежнее bounded LLM continuation либо partial stop]
    D -->|да| F{Repair ещё не использован; service budget; fresh scope?}
    F -->|нет| G[Partial result с причиной]
    F -->|да| H[Controller-origin proposal через общий admission]
    H --> I[Одно существующее read-only service operation]
    I --> J[Журнал, source verification, recompute completion]
    J --> C
```

В C-min только **один automatic read на turn**, после valid model stop; не после
length/UNKNOWN/transport failure, rejection или нарушения usage. Дополнительный
model call после этого read не нужен для typed результата: host presentation
показывает facts/missing units, старый prose остаётся UNVERIFIED и не объявляется
переписанным ответом. Если требование не закрылось, сохраняется partial result.
В этом минимальном варианте нет повторного automatic repair или дальнейшего
LLM-продолжения после repair; такая интерпретация — отдельное расширение плана.

Supported mapping лишь для: (1) missing verified primary/history entity при
единственном уже exposed допустимом matching event из checked Context/metadata;
(2) missing latest captured sample при включённом parameterless inspect tool.
Если одновременно нужны разные операции, есть несколько event candidates,
неизвестный predicate или источник не разрешён — abstain, без tie-break по
случайному ID. Один shared event может покрывать две entities; это одна операция,
не две фиктивные acquisition. Latest означает frozen captured, не world-now.
Empty-search и no_service_read не запускают automatic repair. Retrieval query
не конструируется правилами из семантики вопроса.

Automatic proposal проходит ровно те же scope/admission/integrity checks, что
model proposal. Но его origin и отсутствие native tool_call должны быть записаны
честно: нельзя подделать ответ LLM, pending NativeToolSession handle или tool-role
сообщение. Старый verifier такую запись пока не поддерживает: versioned journal,
export/reconstruction и explicit new-profile support входят в D0/D2. Это реальная
стоимость интеграции, а не готовая возможность source code.

## 8. Feedback: разделение без потери доказательств

Предлагается bounded view из существующих структур, а не новая truth database:

| Блок | Содержание | Что исключить |
| --- | --- | --- |
| Checked facts | Только verified facts с claim/source/sample/scope | Общее «ответ verified» из наличия одного источника |
| Missing evidence | Какие admitted typed obligations не выполнены и зачем | Утверждение, что непроверенный permitted ID запрещён для read |
| Available operations | Допустимые tool signatures и известное соответствие gap→read | Указание результата ещё не выполненной операции |
| Permissions / limits | Exposed references, Memory OFF, scope и remaining budget | Смешение available source с verified source |
| Previous outcomes | COMPLETED/REJECTED/UNKNOWN, реальные результаты и причины | Выдуманный service success или скрытый retry |
| Semantic residual | Неизвестные смыслы/альтернативы и разрешённый uncertainty stop | Правило, запрещающее обоснованный semantic поиск |

Это проект информационного представления, не новый замороженный prompt.
[build_feedback](../../labs/virtual_anima_lab/python/cognition/requirement_feedback.py)
уже имеет missing_units, permitted IDs и budget; [NativeLabAdapter](../../labs/virtual_anima_lab/python/cognition/native_lab.py)
передаёт существующий tool catalog. Следует переиспользовать эти данные,
оставить явные truncation counts и действующий envelope limit, не дублировать
длинный catalog в feedback. Точное wording — D1, effect — будущий E.
Controller использует полное checked состояние; усечённая model-facing view
не создаёт полноту evidence и не расширяет полномочия.

## 9. Концептуальная модель итераций и завершения

Названия ниже — условия политики, не новые runtime enums.

| Условие | Действие и основание | Завершение/сохранение |
| --- | --- | --- |
| Первая задача | Core/resolver решает точное; LLM нужен лишь для semantic remainder при capabilities и budget | No-service задача не создаёт лишний read; lab первый call в C-min не пропускается |
| Typed gap, unique permitted source | В будущем C-min после valid stop — один bounded read без LLM | Recompute и host result; completion не Task success |
| Ambiguous source / semantic unknown | LLM выбирает hypothesis/query/action из дозволенного; controller не придумывает ответ | При отсутствии valid action — partial/uncertainty, не бесконечный retry |
| Новые данные получены | Re-evaluate formal completion всегда; новая интерпретация лишь если semantic residual остаётся и есть отдельный budget | Для C-min только host projection; общий re-interpretation loop отложен |
| Valid stop без progress | В имеющемся controlled пути один bounded CONTINUE при UNKNOWN; repeated no-gain stop завершает | C-min добавляет не более одного repair; no-gain proxies не считаются semantic score |
| Formal complete и semantic result оценён | Прекратить acquisition; представить проверенные units и отдельный semantic итог | Full в пределах rubric; canonical Task завершает только его owner/criterion |
| Formal complete, semantic UNKNOWN | Не читать повторно тот же Raw ради уверенности модели | Явный результат по evidence + неоценённая семантика, без whole-answer verification |
| Partial / unavailable / policy denied | Сохранить уже проверенные facts и missing units с причиной | Нет подмены unknown отсутствием и нет потери накопленного результата |
| Call/token/service/time limit | Не начинать новую операцию; unknown usage и incomplete generation не success | Budget stop, сохранённые facts и terminal metadata |
| Stale Context, conflict, integrity rejection | Fail closed, не выбирать другой source автоматически | Диагностика; новая допустимая snapshot/turn только отдельной lifecycle политикой |
| Нерешённая работа отложена | В canonical будущем TaskStore active→interrupted по решению owner | Нет нового DEFERRED enum и automatic wake; cancellation/terminal Tasks не возобновляются |

Progress различать: закрыта obligation; появился новый допустимый source;
изменились returned search constraints/results; получено новое semantic
основание. Последнее нельзя доказать простым ростом длины prose или confidence.
Повтор одинакового query/источника в frozen scope без новой obligation — no-gain;
C14 сохраняет lookup-only obligation даже для уже виденного latest Event ID.
Каждая итерация потребляет конечный call или service slot и wall budget;
без новой информации повторный одинаковый feedback не даёт бесплатного вызова.

[ResourceBudget](../../labs/virtual_anima_lab/python/cognition/resource_budget.py)
сейчас резервирует model calls/output256; input и elapsed проверяет на boundaries,
не гарантирует hard inflight ceiling. В D-min нужен отдельный конечный учёт
service steps, включая controller reads: max1 repair входит в общий service cap,
не продлевает elapsed и не получает «бесплатных» бесконечных проверок. Verifier
reads учитываются отдельно от acquisition. Для нового профиля необходимо проверить
все boundaries до/после read; существующие budgets/defaults не переписываются.

## 10. Управление LLM и FAST/DEEP

| Операция | Возможное распределение / HYP | Основание и нерешённое |
| --- | --- | --- |
| Exact resolver / unique typed source mapping | Без LLM | SRC resolver и M03/M05; mapping efficacy ещё не испытана |
| Ambiguous retrieval/query, короткая semantic interpretation | Существующий bounded non-thinking call, structured proposal где требуется | C3 mixed successes; не гарантия correctness |
| Анализ альтернатив/противоречий | Потенциально отдельный дорогой route | Stage6 Router уже имеет conflict→DEEP, но C5 не валидировал его качество |
| Presentation | Typed verified projection без inference, если достаточно; prose отдельно | C4 S06/Hybrid; не подмена полноценной semantic answer |
| Thinking | Только согласованный mode/context/output/terminal contract | C5 cap256 давал6 incomplete; достаточный бюджет неизвестен |
| Другая модель | Сменяемый backend при независимом qualification | C1 identity; замена/обучение в этом плане не требуется |

Не утверждается новая FAST/DEEP архитектура и не меняется существующий router.
Для будущего выбора нужны frozen operation classes, measured semantic benefit
при равном input, completion и format rates, latency/tokens/VRAM ceilings,
context provenance и fair total-budget comparison. Escalation не по confidence
LLM, а по observable unresolved conflict/semantic residual и заранее принятому
лимиту. Критерии switch/threshold и иной model остаются OPEN.

## 11. Готовность и оставшиеся ограничения

C1–C5 достаточны для гипотез и узкого D-min. Не установлены causal вклад
отдельных checked phrases, влияние ID/template, широкое превосходство generic,
thinking с достаточным cap, устойчивость на новых задачах и semantic truth всей
прозы. Полная durable Core integration, новые permissions, Knowledge writes,
physical-world-now verification и global semantic oracle не предлагаются.
A3 C5 diagnostic и исторические provenance/backend limits сохранены.

## 12. Проверки и запись результата

Documentation tests: **27 passed /7,40 с**. Обязательные `git diff --check`,
`python3 -B scripts/update_docs.py --check`, `bash scripts/check.sh` — PASS;
после commit static checks повторяются на точном финальном SHA. Журналы и
финальная запись — в C6 Evidence рядом с source inventory. Изменены только
Markdown-файлы; полной регрессии и новых LLM calls нет. Сохранность выбранных
внешних источников проверяется повторной сверкой hashes; исчерпывающий новый
аудит исторического корпуса не заявляется.

C6 завершает проектирование; **D/E/F требуют нового согласованного задания**.
Выборы владельца и условия подтверждения вынесены в план. R95-01/R944-F01 и
широкий F02 не объявляются закрытыми, R95-02/03 сохраняют scoped owner status.
Проверки этого docs-only snapshot регистрируются в C6 Evidence; они не заменяют
последнюю полную регрессию исполняемого кода и не означают новый independent audit.
