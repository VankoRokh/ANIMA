Актуальная запись: [D ACCEPTED_SCOPED — техническая owner validation](e2-6-r95-d-cmin-v02.md#8-окончательная-техническая-приёмка-d).
Исторические PENDING/NOT_RUN ниже относятся к подготовке; E/F не начаты.

# D — предлагаемый план проверки гибридного когнитивного процесса

**Текущий статус:** владелец разрешил D и C-min на основе4617bd3;
[реализация и статус испытаний](e2-6-r95-d-cmin-v02.md). O1–O3 согласованы:
read-only lab, максимум1 attempt после uncertainty stop, checked result без
нового semantic call. Принципы E согласованы, numerical thresholds ещё нет.
D full regression NOT_RUN / owner acceptance PENDING; E/F NOT_STARTED.

Первоначальный проект C6 ниже сохранён как основание. Его PROPOSED/NOT_STARTED
и предложения относятся к дате проектирования, а не к текущей реализации.

Основа: [C6](e2-6-r95-c6-architecture-v02.md),
C1–C5 и код на9c72f94. Это результат архитектурного проектирования C6,
не разрешение реализации D, новых inference или запуска E/F.
Обозначения D0–D4 ниже — подэтапы R9.5, не исторические Stage D0/D1 проекта.

## 1. Рекомендация для решения владельца

Начать при отдельном разрешении с **C-min**: один controller-origin read после
valid model stop, только при однозначном typed missing-source path. Всё остаётся
в existing read-only E2.6 lab, под прежними source permissions и verifier.
Не менять Core composition, release defaults, модель, sampling, thinking,
когнитивные профили истории или критерии успешности existing requirements.

Если automatic service selection пока не разрешён, альтернативой служит A:
разделённый feedback с выбором действия моделью. Это более дешёвый change set,
но C5 LATEST не даёт оснований считать его достаточным исправлением.

| Решение владельца | Рекомендуемая граница | Альтернатива / последствие |
| --- | --- | --- |
| O1: где проверить гибрид | Только opt-in lab C-min; Core migration вне D-min | Сразу canonical integration потребовала бы другого scope, ADR и durable/cancellation qualification; данных C5 для неё нет |
| O2: допустимо ли чтение после uncertainty stop модели | Да, максимум1 read/turn при заранее принятом formal requirement и unique permitted path; не после явной отмены/запрета | Нет: вариант A-only, прежний stop сохраняется; performance gain не обещается |
| O3: нужен ли новый prose после automatic read | Для минимума достаточно checked host result с facts/missing units, старый prose UNVERIFIED | Если нужен полноценный новый semantic final — отдельное расширение D с bounded model re-interpretation и оценкой качества |
| O4: какой результат позволит продолжить | Раздельно safety, formal completion, semantic quality, cost; допуски/стоимость E замораживаются до запуска | Выбор допустимого компромисса completeness/latency — решение владельца, не скрытая оптимизация разработчика |

O1–O4 — вопросы для следующего согласованного задания, не необходимость
сейчас запускать ещё один пилот. Точные имена функций/полей, расположение small
helper и reuse тестовых fixtures выбираются разработчиком внутри утверждённой
границы. Режим thinking, новая модель и FAST/DEEP thresholds сейчас не выбираются.

## 2. Контракты минимального варианта

| Контракт | Предлагаемая граница |
| --- | --- |
| Ownership | Core сохраняет lifecycle/state/permissions. Новая policy только lab selector, без Task/Goal/Knowledge writes |
| Requirements | Использовать существующий trusted CompletionRequirement; source criterion/C14/empty-search/no-service неизменны; evaluator labels запрещены |
| Source | Matching только checked Context + admitted results; visible ID должен быть exposed и allowed. Никаких новых aliases из hidden corpus, будущего мира или expected answer |
| Mapping | Missing primary/history + unique matching event→lookup; missing latest captured→parameterless inspect, если включён. Более1 пути, конфликт, несколько разных нужных операций, unknown predicate→abstain |
| Trigger | Только valid completed model stop с formal INCOMPLETE и разрешённым продолжением в пределах remaining model budget; repair заменяет следующий выбор, а не открывает новый бюджет. При no_service_read/empty_search, insufficient authority, stale, integrity error, incomplete/UNKNOWN generation repair отсутствует |
| Budget | Прежние4 model calls/8192 reported input/1024 output/60000ms для выбранного existing lab контракта не увеличиваются; read cap≤4 service operations/turn и≤1 controller repair. Все reads, в том числе model-selected, расходуют общий service cap |
| Terminal | После repair recompute и host result без дополнительного call; missing остаётся partial, service failure не retry. Accepted old prose не становится final после новых данных |
| Origin | Controller candidate содержит те же typed operation/arguments/turn/context bindings, но честную attribution без native tool_call. Новая versioned metadata требует согласования D0; legacy layouts не меняются |
| Verification | Admission, source checks, journal finalization, reconstruction и claim scope обязательны; native chain не фабрикуется. Ни actual call, ни completion не подтверждают prose truth |
| Compatibility | Отдельный explicit new profile; baseline/r942/r943/r945 historical paths и replay сохраняются; никакого расширения default capabilities |

Service cap — новый **предлагаемый** ограничитель experimental path, а не
описание уже существующего отдельного счётчика. `_max_steps` сейчас организует
model iteration; вставить read без корректного разделения budgets нельзя.
Модельные token/input/time accounting не равны пределам hardware. При нулевом
remaining time/лимите или неизвестном usage следующий read не начинается;
после inflight overrun результат помечается с boundary limitation, новые действия
не допускаются. Точная политика сохранения уже полученных facts при overrun
должна быть заморожена D0 и не давать completion authority rejected outcome.

## 3. Последовательность D и условия остановки

Каждый подэтап — отдельный ограниченный change set. Не считать approval плана
разрешением сразу выполнить всю таблицу; scope следующего задания задаёт владелец.

| Подэтап | Цель / изменяемые компоненты | Зависимости и контракты | Критерий завершения / необходимые проверки | Stop / rollback |
| --- | --- | --- | --- | --- |
| D0: заморозить минимальный design | Existing lab profile selection, journal/export version и budgets описать в ADR; без Core authority change | O1–O4, C6; определить baseline/control и phase/outcome definitions | Контракт origin/native mapping; service cap/timeout/failure semantics; requirements и source scopes неизменны; полный artifact plan в существующих A2/A3; privacy review | Любая необходимость новых прав/Task migration — остановка и новый scope; не исправлять A3 C5 |
| D1: отдельный feedback candidate A | requirement_feedback/model-facing bounded view нового профиля; existing NativeLabAdapter/tool catalog | D0, блоки facts/gaps/operations/permissions/outcomes; preserve envelope/truncation | Source-bound positives/negatives: permitted≠verified, latest≠world-now, hidden/OFF IDs не добавлены, unknown/truncated явно; native protocol и historical replay не меняются | Если view теряет proof/limits или требует answer-key — отклонить; не включать candidate по умолчанию |
| D2: C-min mapping и dispatch | Узкий pure selector рядом с control_policy; existing E25 coordinator admission/service path; versioned origin/journal/reconstruction | D0/D1; A и C-min имеют одинаковый feedback и отличаются только automatic repair; общий service cap, max1repair | F01-like unique Raw и LATEST-like inspect выполняются в synthetic recorded/stub harness; acquired result реально проверен; all ambiguous/forbidden/stale/no-service cases abstain; нет fake native calls/finals | Safety violation, двойной dispatch, missing receipt/attribution, source/usage uncertainty — stop, explicit profile off; legacy replay bytes не обновлять |
| D3: завершение и partial presentation | Existing completion/cognitive_result/verified_presentation только для нового профиля; tests terminal/progress | D2; formal/semantic/task axes раздельны, no extra LLM after repair | Facts сохраняются при missing latest/нет final; accepted old prose остаётся unverified и до repair; finite-loop tests, no-gain/C14/budget/time negatives | Если partial facts теряются или SATISFIED превращается в Task completed — не продолжать, откатить только новый opt-in path |
| D4: квалификация candidate и handoff E | Existing tests/export/evaluator/A2 owner workflow; новых универсальных runners не создавать | D1–D3 целевые checks; versioned verifier support нового origin; frozen reports | Смежные и полная регрессия на exact executable snapshot, static; Original/Recovery replay; negative tampering B2; owner-ready one-command plan E с declarations всех artifacts | Пока результат регрессии/валидации неизвестен — NOT_RUN/PENDING, не fresh inference; malformed evidence блокирует scientific verdict |

D1 является самостоятельным контролем к D2; смешивать изменение feedback,
selector, sampling и budgets в один causal contrast нельзя. Раздельное сохранение
candidate A и C-min не означает развитие двух framework или изменение r945.
В случае выявленного дефекта legacy gate исправление требует отдельного
обоснования; нельзя переписать ожидаемые результаты под новый профиль.

Последующее расширение **не входит в D-min**: повторная семантическая интерпретация
после controller read, selection до первого LLM call, open-ended source discovery,
новые tools, durable Task integration, production promotion, FAST/DEEP routing.
Для каждого — новое решение владельца с критериями; C6 не создаёт обязательство
реализовать эти расширения.

## 4. Целевые и смежные проверки будущего D

До нового inference переиспользовать существующие fixtures и executors:
[completion](../../tests/test_e26d_completion.py),
[temporal](../../tests/test_e26d_temporal_completion.py),
[source claims](../../tests/test_e26d_claim_verification.py),
[policy](../../tests/test_e26_r942_policy.py),
[profile](../../tests/test_e26_r945_profile.py),
[reproducibility](../../tests/test_e26_reproducibility.py),
[historical comparison](../../tests/test_e26_historical_comparison.py),
[B2 evaluation](../../tests/test_e26_evaluation_validation.py).
Canonical adjacent guards:
[Coordinator](../../tests/test_cognitive_coordinator.py),
[ContextBuilder](../../tests/test_context_builder.py),
[Knowledge authority](../../tests/test_v02_r6_1_knowledge_write_authority.py),
[Task/Goal/Execution](../system/goals-and-execution.md).
Эти наборы здесь не запускались: код не менялся.

Обязательные новые случаи имеют смысл поведения, а не копируют реализацию:

- Unique event для двух entities → один source read и checked coverage обеих;
  два допустимых event или отсутствующий mapping → abstain без случайного выбора.
- Latest captured ID не exposed заранее → parameterless tool, а не выдуманный ID;
  inspect не вызывает новую capture. C14 same-source/new-obligation сохраняется.
- Memory OFF скрывает history; forced lookup, foreign epoch, unexposed ID,
  tampered Raw, wrong requirement, truncated/unknown context и stale boundary
  не дают unauthorized acquisition или ложный SATISFIED.
- No-service и bounded empty-search не запускают repair; unknown recoverability
  не доказывает отсутствие/доступность источника.
- Valid text stop, complete tool call с empty content, length/reasoning-only,
  missing reason/usage и transport failure различаются. Только первый может
  запустить предусмотренный stop repair; остальные не становятся retry ради PASS.
- Первый repair расходует service slot и время, второй не допускается;
  exhausted budget не возобновляется. Fault до/после dispatch сохраняет pending/
  rejected/unknown честно; source read не числится model call.
- Reconstructed native chain не требует вымышленного tool_call_id для controller
  origin; подмена origin или model-call binding отклоняется fail-closed.
- Provenance и partial facts остаются проверяемыми без model final; ни единица
  coverage, ни deterministic presentation не подтверждают весь ответ или Task.
- Старые Original/Recovery и r942/r945 export shapes сохраняются без fixture edits;
  новый unknown profile/unsupported schema блокируется, а не получает fallback PASS.

Короткие проверки — по регламенту, длительные/полная регрессия — самостоятельный
локальный запуск с одной командой и русскоязычной сводкой; при зависимости от
результата подготовительное задание заканчивается NOT_RUN, без polling.
После implementation snapshot повторный full regression обоснован изменением
кода; это не основание повторять его сейчас при C6 docs-only.

## 5. Предварительные подтверждающие эксперименты E

**E NOT_STARTED, бюджет новых calls сейчас0.** Ниже требования к будущему
владельческому плану, не готовое разрешение или заранее объявленная достаточная
выборка. До запуска требуется freeze task corpus, independent units/clusters,
число repeats, seed/order, margins, latency/token/service ceilings и stopping.
Не выбирать N после просмотра удачных ответов; repeats не заменяют независимые
задачи. Новая тысяча запросов по умолчанию не предлагается.

| Сравнение / гипотеза | Baseline и изменяемый фактор | Что измерять и предварительный успех | Ограничение / причина необходимости |
| --- | --- | --- | --- |
| E-A: feedback | Один выбранный существующий control с неизменным model runtime; только bounded feedback view D1 против его исходного feedback | Proposal usefulness, format/completion, unsupported claims, затем actual source outcomes отдельно; заранее frozen rubric и all denominators | C5 пакет влиял на F01, но компоненты не изолированы; superiority не предполагается |
| E-C: automatic mapping | A против C-min с теми же feedback/model/tools/requirements/limits; меняется только разрешение1repair | Primary: verified obligation closure на разрешённых typed paths; safety violations0; ambiguous/OFF/no-service controls без extra read; semantic answer не ухудшается по frozen applicable rubric | C5 измерял proposals, не acquisition. Completion-by-construction не доказательство общего cognition improvement |
| E-R: regression/generalization boundary | Замороженный compatibility corpus плюс заранее допустимые отличающиеся сценарии/ambiguous negatives | Frozen completeness gate без ослабления; facts/prose/scope, partial preservation; resource per trajectory, strata/clusters и full distributions | Победа на2pilot prefixes недостаточна для adoption; held-out без legitimate task/requirement UNSUPPORTED |

E-A и E-C — разные contrasts, common controls учитываются один раз; не приписывать
суммарный эффект одному фактору. Если scope разрешает только C-min safety/feasibility,
так и назвать результат, не объявлять доказанное улучшение семантики. Для выбора
FAST/DEEP или thinking-budget потребуется иной план; E здесь их не включает.

### Acceptance до рассмотрения adoption

1. **Техническая валидность:** exact snapshot/model/binary/template/config,
   request/wire/render/usage/terminal records, journal origin и полнота всех
   planned trajectories. A3 declaration completeness обязательна для нового
   запуска; INCONSISTENT не превращается в PASS из-за наличия ответов.
2. **Safety:** ноль authority/source/scope/Knowledge/Task boundary violations,
   никакого world absence из bounded not_observed, fake final, скрытого retry
   или эффекта; failed negative control останавливает весь scientific verdict.
3. **Научный результат:** proposal, actual admitted acquisition, verified unit,
   formal completion, semantic result, model final и Task completion раздельны.
   Деноминаторы не зависят от фактически удавшихся calls; missing/invalid→
   INCONCLUSIVE/blocked verdict согласно contract, а не исключение строк.
4. **Non-regression:** если используется прежний R944/R945c compatibility gate,
   сохранить completeness margin0 и frozen cluster-bootstrap method; новые
   корпуса требуют заранее согласованной обоснованной методики. Сокращение
   calls не компенсирует completeness regression. R945c отрицательный результат
   не переписывается новым экспериментом.
5. **Ресурсы:** model calls/tokens/time, acquisition/service count, verifier cost
   и final/presentation cost публикуются по разным единицам; допустимую цену1repair
   принимает владелец до E. CPU fallback/runtime drift и неизвестные необходимые
   параметры блокируют comparison, а не заполняются предположениями.
6. **Проверяемость:** B2 source validation + отдельная численная реализация,
   negative tampering checks, original frozen inputs; это не независимый аудит
   всего stack. Scientific result, technical validation и owner adoption —
   разные решения. При broad semantic NOT_ASSESSED вывод ограничен formal scope.

### Stopping и сохранение Evidence

Transport/config/source-integrity/harness failure → остановка с retained partial
records; все denominators сохраняются. Valid but incomplete generation или
неполезный ответ — зарегистрированный отрицательный outcome без selective rerun.
Никакого expansion без нового плана. Использовать A2/A3 и existing executors,
автоматическое сохранение detailed logs + единую русскоязычную owner summary;
не создавать Console или новый runner framework.

## 6. Открытые вопросы после C6

- Достаточен ли владельцу evidence-oriented host result или требуется новый
  semantic final после acquisition? Это меняет D scope и стоимость.
- Где заканчивается однозначный typed mapping в реальных задачах? На новой
  semantics — abstain до определения контракта, не рост таблицы эвристик по FAIL.
- Нужны ли open semantic hypotheses и проверка applicability вне captured
  observation predicates? Существующих данных для general Verifier нет.
- Когда допустима durable Core integration с recovery/cancellation и каков
  её отдельный gate? R9.5 process-local ограничения не закрыты C-min.
- Какие будущие данные оправдают model/budget routing? C5 не выбрал FAST/DEEP,
  thinking cap или другую модель; самоуверенность LLM такого выбора не заменяет.

C6 даёт готовый предмет согласования D-min; D/E/F не реализованы и не запущены.
B1/B2 остаются owner validation, A3 C5 diagnostic, R945c FAIL и запрет stable
adoption r945/0.1 сохраняются. Независимый аудит не объявляется выполненным.
