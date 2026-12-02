# D — Minimal Hybrid Cognitive Continuation C-min

**ACCEPTED_SCOPED — D завершён в области технической owner validation**
на `2789da82b431c4b984448df72b6016ebe6eeb2f7`. Исторические NOT_RUN/PENDING
ниже относятся к подготовке; окончательная приёмка приведена в конце. Основа4617bd3, ветка `work/v02-e26-r95-d-cmin`.
Решение владельца разрешает реализацию read-only C-min; эффективности по новым
LLM-экспериментам здесь не измеряли. [ADR-010](../DECISIONS/README.md#adr-010),
[утверждённая основа D](e2-6-r95-d-plan-v02.md),
[проект E и пороги на согласование](e2-6-r95-e-protocol-draft-v02.md).

## 1. Что реализовано

Локальный `cmin=True` в existing E25LabCognitiveCoordinator, совместимый только
с policy_profile=baseline. Default `False` сохраняет прежний маршрут;
r942/r943/r945 профили не переписаны и не используются как stable C-min.
Нет универсального Cognitive Manager, нового store, Core mutation или Verifier.

Одна additional attempt после native valid uncertainty stop; отказ до допуска
сохраняет stop. После попытки — checked facts, missing units, оригинальный model
result и причина завершения. Новых model calls/recursive continuation нет.
Лимит расходуется до dispatch, в том числе при последующей отмене или ошибке.

## 2. Компоненты и точка интеграции

| Компонент | Изменение |
| --- | --- |
| [cmin.py](../../labs/virtual_anima_lab/python/cognition/cmin.py) | Pure formal selector, explicit stop classifier, one-read driver, attribution verifier |
| [coordinator.py](../../labs/virtual_anima_lab/python/cognition/coordinator.py) | Opt-in hook на valid stop; existing service/source-validation block извлечён в общий _verified_read; остальной baseline flow сохранён |
| [native_lab.py](../../labs/virtual_anima_lab/python/cognition/native_lab.py) | Opt-in uncertainty_stop instruction/record flag; прежние defaults, tools и sampling без изменений |
| [cognitive_result.py](../../labs/virtual_anima_lab/python/cognition/cognitive_result.py) | Проверка cmin binding, controller_continuation metadata, pre-continuation prose и checked consumer view |
| [e26_reproducibility.py](../../labs/virtual_anima_lab/python/lifecycle/e26_reproducibility.py) | Проверяет controller-origin перед допуском journal row без native call; проверяет frozen Context даже при abstention без journal |
| [result reconstruction](../../labs/virtual_anima_lab/python/lifecycle/e26_result_verification.py) | Explicit cmin/0.1 variant и прежний scenario→requirement mapping |
| [recorded replay](../../labs/virtual_anima_lab/python/lifecycle/e26_r941_experiments.py) и [comparison](../../labs/virtual_anima_lab/python/lifecycle/e26_historical_comparison.py) | Явный новый layout, caller activity guard и known clock-only diagnostics; legacy layouts не ослабляются |
| [tests](../../tests/test_e26_cmin.py) | Synthetic positives/negatives, real Raw verification, export/reconstruction, resealed tampering и exact replay |

`anima/`, постоянная конфигурация, model/template/sampling и frozen profiles/
исторические fixtures не менялись. Извлечение общего verified read — необходимая
локальная refactoring boundary, чтобы controller не имел отдельного service path.

## 3. Как работает механизм

1. Trusted caller задаёт CompletionRequirement данного turn/task, ResourceLimits,
   `task_is_active` callback; NativeLabAdapter включает uncertainty_stop=True.
   Только caller имеет право задавать requirement; parser задачи из прозы не создан.
2. Новый text terminal имеет exact JSON keys `stop` и `answer`, stop из
   UNCERTAIN/FINAL/SAFETY/CANCELLED. Native transport, wire finish_reason,
   completion, nonempty text и request instruction должны совпасть.
3. После UNCERTAIN пересчитывается missing requirement из checked journal.
   Mapping использует только existing Context и completed retrieval metadata.
   Missing primary/history с единственным exposed matching event→lookup;
   единственный missing latest captured→parameterless inspect, если tool включён.
   Case/task IDs и строки F01/LATEST в selector не используются.
4. Если требуется несколько разных operations/sources, нет параметров/прав,
   context truncated, source неизвестен, задача отменена или resources исчерпаны —
   abstain. В этом C-min, согласно заданию владельца, нет fallback LLM CONTINUE.
5. Допущенная attempt записывается до read. Проверяются ещё раз activity, Context,
   budget; используется общий service executor с source policy и captured-claim
   verification. Любая ошибка сохраняется без повторения. Pending admission после
   process failure остаётся UNKNOWN, не восстанавливается как успешное чтение.
6. При отмене/time overrun после inflight read новый result не публикуется как
   COMPLETED. Проверенные ранее facts сохраняются; никакого rollback внешнего
   чтения не обещается. Итоговый turn остаётся STOPPED: model stop действительно был.
7. После успешного read formal completion пересчитывается и выводится checked
   result. Старый prose отмечен BEFORE_CONTROLLER_CONTINUATION / UNVERIFIED;
   semantic review и Task completion NOT_ESTABLISHED.

Применимость proof ограничена source_sample/latest_captured_sample; latest не
является новой world capture. Permitted reference не означает source success;
successful read не подтверждает произвольный смысл model answer.

## 4. Обеспеченные контракты

- Max1 attempt, общий service cap4; max4 model steps и прежние ceilings
  8192 input/1024 output/60000ms не увеличиваются; допускаются меньшие лимиты.
- После C-min stop нет LLM resume, error-feedback retry или claim projection.
  Для нового профиля конфликтующие режимы отклоняются до inference.
- Memory OFF/foreign source/epoch/freshness/hidden IDs проверяются existing policy;
  parameterless latest получает ID через host service, не из answer key.
- Callback активности обязателен, проверяется после stop, перед и после read;
  исключение/не-boolean означает UNKNOWN и отказ. Это trusted lab binding,
  не атомарная cancellation guarantee canonical TaskStore.
- `anima.lab.cmin_continuation/0.1` сохраняет request/response hashes, task/
  requirement binding, initial/remaining completion, selection/reason, attempts,
  activity checks, resource snapshots, actual read/error/verification status.
  Outcome реальной attempt имеет controller_origin decision seal, без native ID.
  Отвергнутые возвращённые данные сохраняются отдельно как DIAGNOSTIC_NOT_EVIDENCE;
  source/completion verifier не использует их как подтверждённые facts.
- Отказ без attempt — report metadata, не фиктивный service/journal row. Existing
  no_service_read/strict operation assessor сохраняет свою семантику.
- Controller decision seal исключает только continuation_elapsed_ms и
  budget_before/after.elapsed_ms; source/config/limits/units/reasons остаются.
  Outer manifest всё равно хеширует полный исходный файл, включая timing.
- Report original stop и model text не переписываются; facts/prose/Task разделены.
  Unknown schema, altered origin, unsupported native binding и reconstructed
  contradictions fail closed. Самосогласованный импорт не получает authenticity.

## 5. Последовательность и проверки D

D0: архитектурное решение и scope приняты владельцем, ADR-010 фиксирует protocol.
D1: explicit stop contract + structured checked before/after state; модельный
feedback package не заменён generic. D2: selector/common executor и origin;
D3: partial result, consumer projection и bounded termination.
D4: targeted/adjacent validation, static/docs checks и подготовка owner full run.
Точные команды, counts, elapsed и JUnit сохраняются в
`~/ANIMA-Evidence/v0.2/E2.6/D/cmin-4617bd3/`.

Проверяются unique/shared source, latest без visible ID, no-service/empty search,
OFF/unknown/multiple/malformed source, absent catalog permission, safety/cancel/
plain/malformed/length stop, missing usage/input/output/call/time limits,
cancellation до/после read, technical/context fault, stale/inapplicable Raw,
repeat attempt, partial facts, unsupported whole-answer/Task success, resealed
origin и export/reconstruction/exact recorded replay. Смежные gates покрывают
старые r942/r945 layouts, B1 comparison, B2 validation и canonical contracts.
Результаты коротких наборов: **49 C-min +250 adjacent +100 compatibility
+59 canonical =458 passed**, без failed/errors/skips; JUnit и logs раздельны.
Документационные fixtures потребовали включить ровно два новых link targets в
существующий bounded source manifest tests/source_tree.py; правила link checks
не менялись. После исправления **39 documentation/source-snapshot tests passed /7,84с**;
дополнительно8 synthetic owner-summary cases прошли без запуска D full run. Начальные failures/logs сохраняются; frozen assertions не переписаны.

Полная регрессия нового executable snapshot **NOT_RUN здесь**: самостоятельное
локальное исполнение по правилу8 AGENTS.md. Результат3735/0/38 относится только
к82f3fa8 и не переносится на D. Owner validation PENDING до полного результата
и анализа пропусков/привязок. Независимая проверка не заявлена.

## 6. Одна команда владельцу

```bash
/home/vanko/Projects/ANIMA/.venv/bin/python -B /home/vanko/ANIMA-Evidence/v0.2/E2.6/D/cmin-4617bd3/owner-validation.py
```

Подготовленный handoff привязан к финальным SHA/tree и hashes всех локальных
входов. Используются существующие A2/A3, полный pytest/JUnit и offline
Original/Recovery replay через прежний B1 executor. Полная регрессия и replay
не вызывают LLM. Все outputs создаются в новом run directory; оригиналы
B1/B2/C5/R945c не перезаписываются. JUnit, replay summary/inventory/archive
заранее объявлены; logs/runner records идут штатным механизмом A2.

Терминал выводит этап, counts либо явное «данные недоступны», причины/недостающие
артефакты, сравнение skip identities с B2, статус и одно дальнейшее действие.
Detailed logs и единый owner-result.json сохраняются автоматически. Успешная
механика не означает scientific effectiveness или independent audit.

## 7. Ограничения и следующие решения

C-min — prototype contract, не предел возможностей будущей ANIMA. Typed stop
может быть не выдан моделью либо семантически неправильно объявлен; это нужно
измерить в E. C5 не проверял новый envelope, не измерял actual acquisition
эффект и не обосновывает numerical resource SLO для Raw I/O.

Остаются process-local budget/activity semantics, cancellation race, pending
read recovery fail-closed и неаттестованная подлинность импорта/backend.
Formal SATISFIED не означает full semantic answer. Старый offline numeric
R944/B2 matrix driver не переименован в новый E runner: новые experiment bindings
и statistical plan требуют отдельного согласования E.

R945c completeness FAIL, DO NOT ADOPT r945/0.1, A3 C5 INCONSISTENT / DIAGNOSTIC,
F01 и широкий F02 сохраняются. Development Console заморожена. E/F не начаты.
Владельцу нужны результат полной регрессии для завершения D, затем отдельное
решение о предложенных E thresholds/объёме; новых архитектурных выборов для
текущего C-min не требуется.

## 8. Окончательная техническая приёмка D

На испытанном2789da8: execution COMPLETED, A3 CONSISTENT,
authoritative_final=true, issues=[], missing/unsupported отсутствуют.
JUnit3822: **3784 passed,0 failed/errors,38 skipped**, collection errors0;
все49 обязательных C-min tests PASS.38 skip identities/messages совпали с B2,
DISPLAY отсутствует в allowlisted environment:31 desktop unavailable,
6 Desktop unavailable,1 Tk display unavailable. Desktop coverage не доказана.

| Replay | Trajectories | Exact requests / terminal checks | Exact journals | Semantic results |
| --- | ---: | ---: | ---: | ---: |
| Original Control |14|45|14|14|
| Original Host |14|47|14|14|
| Recovery Control |14|47|14|14|
| Recovery Host |14|46|14|14|
| Всего |56|185|56|56|

Расхождений0. Original28/28 и Recovery28/28; semantic equality version-aware,
не утверждение byte equality агрегатов. Проверены hashes всех A3 source records,
COMPLETE seal, JUnit и plan/tree binding, полный replay inventory и group summaries;
663 прежние source bindings совпали. Historical replay before/after MATCHED.

Исходная нормализация обоих A3 steps остаётся UNKNOWN: pytest имеет skips,
generic replay не назначает scientific PASS автоматически. Owner wrapper
COMPLETED_REQUIRES_OWNER_REVIEW сохранён. После отдельного анализа оформлено
**D ACCEPTED_SCOPED**, без изменения автоматических критериев или старых records.
Запись: `~/ANIMA-Evidence/v0.2/E2.6/D/cmin-4617bd3/final-acceptance/owner-acceptance.json`.

Повторных regression/LLM calls нет. Это техническая квалификация laboratory
prototype, не доказанная эффективность, production adoption, закрытие F01/F02
или независимый аудит. R945c FAIL, запрет stable r945 и C5 A3 DIAGNOSTIC сохранены.
E предложен для согласования, E/F NOT_STARTED.
