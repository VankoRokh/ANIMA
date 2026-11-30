# B1 — совместимость исторического replay R95-02

Граница владельца от 30 ноября 2026 года: исправить только historical comparison,
выполнить короткие целевые проверки и подготовить самостоятельный replay.
Исходная ветка `work/v02-development-infrastructure`, чистый SHA
`e212d3e370cb919346a6b9a7950339f8591c7a96`; ancestry аудируемого snapshot
`42d5dbbd6543a952d2aa88f42321f51104038b2f` подтверждена до создания
`work/v02-e26-r95-b1`. Идентичность окончательного snapshot — Git HEAD этой ветки
и immutable task вне Git; SHA в собственный commit не подставляется.

Решение о заморозке Development Console — в [каноническом регламенте](../development.md#статус-и-область-действия).
Runtime, GUI, executor contracts и исторические Evidence не изменяются.
B2, новые inference/Godot experiments и independent audit вне этой работы.

## Исходные источники и причина

Оригинальный независимый аудит прочитан локально:
`~/ANIMA-Evidence/v0.2/E2.6/R9.5/independent-audit/ANIMA-R95-Independent-Audit-RU.md`.
Из сопроводительного `ANIMA-R95-Independent-Reproduction.zip` изучены
`REPRODUCE.md`, replay aggregate и historical inventory. Первичные архивы,
requests, logs, model prose и базы не публикуются в Git.

На аудируемом snapshot Original имеет 92/92 exact requests, 28/28 журналов,
0/28 строгих результатов; Recovery — 93/93, 28/28, 28/28 соответственно.
Дефект в [recorded_trajectory](../../labs/virtual_anima_lab/python/lifecycle/e26_r941_experiments.py):
прямое сравнение turn отвергало добавленное `claim_projection.call.termination_status`
(14 случаев), fallback принимал legacy aggregate за Hybrid Result (ещё 14).
Это несовместимость версий comparator, а не доказательство изменения архивов.

Legacy layout проверен по реализации `e26b_cognitive_suite.py` на
`508851d458cf759902aa35c9ae140780fb29c4a0`. Recovery регистрирует
`anima.lab.cognitive_result/0.1`. Эти форматы сравниваются раздельно.

## Реализованный контракт

[Historical comparison v1](../../labs/virtual_anima_lab/python/lifecycle/e26_historical_comparison.py)
выбирает legacy temporal_completion aggregate либо aggregate с Hybrid Result.
Неизвестные/недостающие ключи и неподдерживаемая схема не получают fallback PASS.
Вычисление метрик переиспользует действующие `assess`, completion predicate,
model claim evaluation и canonical claim verifier; runtime policy не меняется.

- Все записанные поля legacy aggregate проверяются: identity/task/profile,
  operation gates, search/verification/probes, continuation, token accounting,
  model text, claim projection/evaluation, temporal coverage, budgets и read-only
  assertions. Hybrid целиком сравнивается внутри собственной схемы; он не
  подменяет legacy scoring. Старый алгоритм выбора projection claims сохраняется
  для legacy, современный accepted-final selection — для Hybrid.
- Каждая generated model-call запись сравнивается с оригиналом, а запрос
  проверяется до выдачи записанного ответа; журнал остаётся точным и упорядоченным.
- Terminal metadata проверяются отдельно для всех calls, включая projection:
  `finish_reason` должен совпадать с wire, присутствующий `termination_status` —
  с classifier. В generated calls поле обязательно. При его отсутствии в старом
  архиве записывается `NOT_RECORDED`, вычисленная классификация хранится отдельно
  с hash wire response. Неизвестный reason остаётся `UNKNOWN`.
- Исключаются только `latency_ms`/`elapsed_ms` в известных schema locations.
  Одноимённые поля внутри wire/request/claims не исключаются. Бюджетные лимиты,
  счётчики, статусы, flags, IDs и порядок сохраняют значение; сравнение через
  canonical JSON различает boolean и integer.
- Отсутствующий исторический `cognitive_result` не восстанавливается как факт
  записи прошлого. Современный generated Hybrid сохраняется отдельно. Для
  fixture без result проверяется современная проекция checked sources, а
  отсутствие записанного результата остаётся явно зарегистрированным.

`comparison.json` содержит `anima.lab.historical_comparison/1`, выбранный формат,
terminal checks, unrecorded historical fields и `result_bytes_equal=false`.
Совместимый `result_equal` в summary означает только успешное version-aware
семантическое сравнение в описанном scope, не равенство bytes.
`generated-result.json`, `generated-aggregate.json`, turn, journal, requests,
responses и first divergence сохраняются как первичные научные artifacts.

Read-only assertions сопоставляются с проверкой изолированного восстановления:
event hash, memory count и отсутствие Core execution. Полные исторические
world/Core fingerprints **NOT_RECORDED**, live world validation **NOT_RUN**;
сравнение flags не является повторным выполнением исходных внешних проверок.
Backend attestation и подлинность происхождения archive не устанавливаются.

| Историческое поле | Современный источник сравнения |
| --- | --- |
| `information_completion` | `evaluate_completion`; также `Hybrid.information.completion` |
| `resource_budget` | turn budget и `Hybrid.execution.resource_budget` без diagnostic elapsed |
| `model_claims` | Legacy evaluator либо Hybrid model-claim evaluation с явной фазой |
| `final_text` | Последний research call по legacy scoring; accepted presentation проверяется отдельно в Hybrid |
| `claim_projection_call` | Полная generated projection call плюс отдельная terminal validation |
| Отсутствующий `cognitive_result` | `NOT_RECORDED`; новая проекция не становится историческим result |

## Короткие проверки

На изменённом рабочем дереве выполнены
[B1 positive/negative controls](../../tests/test_e26_historical_comparison.py) и
[существующий harness](../../tests/test_e26_r941_harness.py): **46 passed**, 3,69 с.
Это targeted developer validation, не independent audit и не acceptance полного SHA.
Log/JUnit: `~/ANIMA-Evidence/v0.2/E2.6/B1/targeted-02.{log,xml}`.

Отдельные оригинальные пробы seed 7: Original Control C01 (3 requests),
Control C02 (3), Host C06 (3), Recovery Control C01 (4) — MATCHED.
Первичные artifacts: `~/ANIMA-Evidence/v0.2/E2.6/B1/targeted-v1/`.
Они проверяют оба пути R95-02 и Recovery, но не заменяют 56-case replay.
Расширенный targeted набор с reproducibility, Cognitive Result, terminal,
documentation и source-copy contracts: **200 passed**, 17,36 с;
`~/ANIMA-Evidence/v0.2/E2.6/B1/targeted-05.{log,xml}`. Предыдущие два запуска
сохранили шесть documentation failures: новый документированный lab module
отсутствовал в явном whitelist временных source copies. Добавлен только этот
путь в `tests/source_tree.py`; критерии проверок не ослаблялись, прежние logs
сохранены. Static checks и `git diff --check` прошли на рабочем дереве.
Последующие final-tree checks и исходный/итоговый SHA регистрируются отдельно
в `~/ANIMA-Evidence/v0.2/E2.6/B1/` и handoff, без изменения этих ранних artifacts.

Негативные controls охватывают изменённый ответ, operation/claim verdicts,
source/probe/search fields, token/budget accounting, boolean/integer mismatch,
неизвестное/пропущенное поле, wire/request corruption, неподдерживаемый Hybrid,
forged knowledge authority и terminal metadata. Диагностика времени не скрывает
семантические изменения вложенных данных.

## Самостоятельный replay и автоматизация

При подготовке статус полной матрицы был **NOT_RUN** (исторический handoff
сохранён). Результат исполнения зарегистрирован ниже. Immutable A7 task привязан
к окончательным SHA/tree, Python/tool hashes, оригинальным input hashes и новым
output roots. Его локальное расположение и готовые команды — в
`~/ANIMA-Evidence/v0.2/E2.6/B1/owner-handoff.json` и `owner-workflow.sh`.
Сначала `inspect`, затем отдельный `start`, после завершения `summary`.
Start использует существующий A7 approve + detached dispatch, A2 исполняет argv;
ожидание длительного replay в сеансе Codex не требуется.

План повторяет штатные prepare → T-recorded для Original Control/Host и
T-recorded по зарегистрированным Recovery manifests. До/после используется
[существующий historical inventory](../../scripts/audit_e26_r941_evidence.py),
сверяемый также с независимым reproduction inventory. Критерии фиксированы:

| Источник | Cases / semantic comparisons | Exact requests | Exact journals |
| --- | --- | --- | --- |
| R7 Original Control / Host | 14 + 14 | 45 + 47 | 14 + 14 |
| R7 Recovery Control / Host | 14 + 14 | 47 + 46 | 14 + 14 |
| Итого | 56 | 185 | 56 |

Нужны все terminal checks, отсутствие divergence и неизменность исторических
архивов/bundles/Recovery files. Неполное исполнение либо нарушение любого
критерия не становится PASS. Дополнительно предусмотрена ограниченная offline
регрессия reproducibility/result/harness и B1 negatives на том же snapshot.

A3 generic producer сохраняет outcome **UNKNOWN** даже при exit 0; научный verdict
остаётся только в специализированном replay summary. A7.3 не пересчитывает его.
У A7.1 стандартного профиля лимит 512 primary selectors: множество отдельных
replay файлов размещается в новом внешнем scientific root, а обязательные
inventory, специализированный summary и архив первичных artifacts включаются
в A2 artifacts для A3/A4. Оригинальные каталоги также сохраняются. Это task-local
композиция существующих scripts, не новый infrastructure component. A4 package
LOCAL_ONLY; техническая целостность не означает independent audit или принятие
R95-02 владельцем. При превышении существующих размеров/лимитов пакет не
объявляется готовым, первичные scientific outputs остаются доступны отдельно.

Повторный запуск требует нового task/run/output; historical Evidence не
перезаписываются. После реализации и подготовки B1 работа останавливается.

## Финализация B1 Owner Validation — 30 ноября 2026 года

Пользовательские научные испытания завершены на чистом snapshot
`4a465720fda3230ff5721fd20a1df786ced19aa0`, tree
`a61cde5954280bc9207050155ffe45046da930b8`. Это snapshot испытаний;
последующие изменения CLI и документации не получают его научный PASS автоматически.
Владелец подтвердил Scientific verdict **PASS**. Проверены сохранённые bindings
и результаты; повторный replay не выполнялся.

Источник: `~/ANIMA-Evidence/v0.2/E2.6/B1/scientific-4a465720fda3/b1-replay-summary.json`,
SHA-256 `6d8eb862531bca5f5a453cffe3ad060fe8914bf9dab73efc299a8eeadddad13c`.
Семантика сравнения — VERSION_AWARE_SEMANTIC_NOT_BYTES.

| Проверка | Результат |
| --- | --- |
| Original / Recovery | 28/28 / 28/28 |
| Exact requests / exact journals | 185/185 / 56/56 |
| Semantic results | 56/56 |
| Terminal checks | 185 |
| Расхождения | Нет, во всех четырёх группах |
| Исторические bytes | `historical_bytes_unchanged=true` |
| Offline regression того же запуска | 235 passed, 0 failed/errors/skipped |

Workflow `~/ANIMA-Evidence/workflows/b1-4a465720fda3/b1-4a465720fda3`:
ledger/state согласованы (sequence 24), task SHA-256
`7b5cb0d31aa9576028fd1d436940451ff41be33f69b810f3498a4083ede80b80`.
Проверены hashes семи outcome records и связанные Summary/A3 bundles.

| Этап Owner Workflow | Состояние |
| --- | --- |
| execution | DONE; A2 COMPLETED, 32,906 с |
| reporting | DONE; A3 CONSISTENT, authoritative_final=true |
| summary | DONE; A3_SUMMARY |
| resolver | DONE; READY |
| prepare | DONE |
| build | DONE |
| verify | DONE; cli_exit=0, readiness=true |
| Workflow / delivery | COMPLETED / опубликована |

Научный replay — generic process для A3: сохранённый normalized criterion
`UNKNOWN`, trusted=true. Это отсутствие специализированной научной нормализации,
а не отрицание PASS из `b1-replay-summary.json`. UNKNOWN не переписан в PASS.
Owner validation не является независимым аудитом.

Локальный пакет:
`~/ANIMA-Evidence/packages/b1-4a465720fda3/b1-4a465720fda3-package/package.zip`,
2 855 295 bytes; SHA-256
`f5463fbafa8a27f45768e95e6d2dfa1547f70a2e47f3d481b3ce34e4d4297815`.
Размер и текущий hash повторно сопоставлены с build record. Сохранённая verification
от `2026-11-30T18:31:34.780465+00:00`: Integrity MATCHED, Completeness COMPLETE,
Provenance CONSISTENT, Authenticity UNVERIFIED. Повторная полная verification
не выполнялась, публикация пакета не разрешена и не производилась.

### Причина сообщения Summary unavailable

В [view](../../scripts/dev_summary.py) сообщение выдавалось, если delivery index
отсутствовал и ledger ещё не содержал `summary=DONE`, либо summary завершилась
другим состоянием. Оно смешивало ожидание и ошибку. В B1 сохранённая summary
завершилась без ошибки: outcome зарегистрирован в
`2026-11-30T18:31:30.803704+00:00`, весь workflow — в
`2026-11-30T18:31:35.145464+00:00`. Текущее чтение исходной команды успешно.
Время первого неудачного запроса не записано. Ранний запрос до регистрации
summary — совместимая с фактами гипотеза, но историческая причина **UNKNOWN**.
Повреждение или сбой генерации сохранёнными outcomes не подтверждаются.

Исправлена только CLI-диагностика: NOT_STARTED/PENDING/PARTIAL и сохранённые
ERROR/WAITING различаются, показываются этап, результат, действия и путь к logs.
Готовая CLI-сводка перечисляет семь этапов и объясняет generic UNKNOWN.
`--json` готовой сводки, immutable bundles и renderer/1 не изменены.
Подробные журналы остаются в `operations/`; автоматических retries/polling нет.
Исторические handoff, task, Evidence и `owner-workflow.sh` не редактировались.

Повторное чтение из актуального checkout:

```bash
.venv/bin/python -B -m scripts.dev_workflow summary "$HOME/ANIMA-Evidence/workflows/b1-4a465720fda3/b1-4a465720fda3"
```

Первоначальная wrapper-команда также работает; её прежний вывод raw scientific
JSON сохранён. Исправленный CLI даёт русскую краткую сводку перед ним.

### Статус R95-02 и граница следующей работы

**R95-02 закрыт в области B1 owner validation**: historical comparison исправлен,
полная согласованная Original/Recovery матрица PASS, инфраструктурные этапы
завершены. Это не закрытие остальных findings R9.5 и не независимый verdict.
Backend attestation NOT_VERIFIED; live world validation NOT_RUN; исторические
world/Core fingerprints NOT_RECORDED. B2, fresh inference, Godot experiments,
independent audit и Development Console не запускались. Следующая граница требует
отдельного решения владельца; повторять завершённый B1 run не требуется.

### Проверки изменений финализации

Targeted developer validation: `tests/test_dev_summary.py` — 49 passed за 44,16 с;
после уточнения generic UNKNOWN и добавления фактического CLI/read-only контроля —
8 passed, 42 deselected за 4,79 с. `tests/test_documentation.py` — 27 passed
за 7,64 с. Это короткие проверки исправления CLI и документации, не повторный
научный replay. Полная регрессия NOT_RUN: runtime/comparator/executors не менялись;
Summary suite включает positive/negative, integrity, publication/recovery и
реальные synthetic workflow cases. Финальные static checks повторяются после
commit; новые протоколы сохраняются отдельно в
`~/ANIMA-Evidence/v0.2/E2.6/B1/finalization-20261130-01/`.
