# ANIMA — F1.0: диагностика готовности существующей основы

**Дата:** 04.12.2026. **Статус:** диагностика и предложения готовы к рассмотрению владельцем; реализация F1.1–F1.6 не начата. [Протокол](../TESTING/ANIMA-F1-Verification-Plan-RU.md) и [предлагаемый план реализации](../ROADMAP/ANIMA-F1-Implementation-Plan-RU.md) требуют отдельного согласования. Это ограниченная инженерная диагностика, не повторный архитектурный/независимый аудит.

## 1. Идентичность и преемственность F0

Исходный фактический HEAD и upstream — `a9057af371a2174685ae337817ca863951f37c3e`, CLEAN, ветка `work/anima-f0-foundation`. От него создана отдельная `codex/anima-f1-0-readiness`; F0 ветка и её история сохранены. Во время диагностики HEAD оставался этим SHA. Деревья `anima/labs/scripts/tests/config` совпадают с испытанным F0 `d02f765d60830aecb796f13fd930436ce45c2007`. F0 full 3784 PASS/0 FAIL/0 ERROR/38 SKIP относится к d02f765 и своему baseline, не объявляется новой полной регрессией a9057af.

**Владелец окончательно принял F0 04.12.2026 в заявленной headless-области** — основание: явное указание владельца в задании F1.0. Это отдельное решение от технического F0_READY_FOR_OWNER_REVIEW; [отчёт F0](../TESTING/ANIMA-F0-Completion-Report-RU.md) сохраняет исходные результаты, отрицательные runs и ограничения desktop. В F1.0 проверены hashes 40 F0 primary/A3 files — MATCHED; их содержимое не изменялось. Концепция, P/H/CON/GAP идентификаторы и отклонение r945/E не пересматривались.

Окружение коротких диагностик: Linux x86_64, Python 3.14.4, pytest 9.1.1, SQLite 3.46.1; 8 логических CPU, MemTotal 15 657 680 KiB. RLIMIT_CPU/RLIMIT_AS текущего диагностического процесса unlimited; это наблюдение данной среды, не гарантия для других host/cgroup. Развёртывание на Pi/ARM и GPU/LLM не проверялось.

Нормативные маршруты сверены с [Runtime/ownership](../system/runtime.md), [Memory/Raw/index](../system/memory-and-retrieval.md), [Sleep/checkpoint/recovery](../system/sleep-and-recovery.md) и [ресурсным R-08](../versions/v0.1/resources.md). Они сохраняют свои действующие границы; F1.0 их не заменяет.

| Предыдущее свидетельство | Исходный snapshot | Что использовано / ограничение |
| --- | --- | --- |
| [TV-0014, Stage1 E2E](../TESTING/Results/TV-0014.md) | `dc718d995a12aca90bae38f2640204ddd0df4548` | Memory/provenance/restart исторического deterministic контура; не текущая длительная устойчивость |
| [TV-0030, Stage3 E2E](../TESTING/Results/TV-0030.md) | `f062f8e91fb7f28a854682d55c0d317846a45bb9` | Chunk/checkpoint/resume/derived provenance, включая synthetic large source; не физические10GiB |
| [TV-0048, Stage6 lifecycle](../TESTING/Results/TV-0048.md) | `207bc42ed10128036050dd9c1b11c58e55d167d4` | Task/Goal/SleepJob interruption/restart/effect boundary; не background B |
| [C3 PC baseline](../ROADMAP/Memory_Event_Retrieval_v1_Results.md) | `f27a6428e6b5b6cc26585d299def9305bd6a5e4d` | Индекс/точечное чтение10k/100k Events. Отдельный путь, не full Runtime admission; цифры не перенесены на a905 |
| [Ресурсная приёмка R-08](../versions/v0.1/resources.md) | `0c334a0cc51782eb460028f643ba7c2b83d5e821` | Accepted scoped release128 events: p95<100ms, peak SELF RSS<256MiB; норматив сохранён, новые F1 workload пороги его не ослабляют |

Исторические TV/результаты прочитаны как документы своих snapshots; первичные внешние artifacts этих старых лабораторий заново не скачивались/не пересчитывались. F0 primary/A3 и новая F1 диагностика проверены локально; эти классы доказательств различаются.

## 2. Карта реально подключённых механизмов

| Область | Фактическая организация и граница |
| --- | --- |
| Базовый профиль B | `anima.release_v01.open_release` + `build_core`: один кооперативный writer, новый/совместимый data-dir, wake при открытии, последовательный JSONL stdin, sleep в finally при штатном выходе/EOF |
| Состояния | AnimaState: created/awake/sleeping; Active/Standby/Sleep концепции не являются готовой трёхрежимной runtime-машиной. Отдельного Standby в этой сборке нет. Internal State TimeMode awake/recovery и его явные time-evaluation calls — другой контракт |
| Непрерывность | Процесс может оставаться открытым и ждать stdin; это сохранение процесса/Identity, а не работа автономного непрерывного service loop. Автоматические источники, heartbeat и фоновая консолидация не подключены |
| Базовые функции | Приём допустимого report, Raw/Memory/ledger, ограниченные search/context, status, stop, recovery. Нет обязательных LLM, Godot или Pi; нет внешних исполнительных полномочий |
| Typed Core | Явно зарегистрированный ingress → SQLite events/Belief/outbox → bounded synchronous drain (по умолчанию 32). Durable backlog сохраняется, но без новых runtime entries сам по таймеру не обслуживается |
| Autonomy | Отдельный opt-in sandbox-door: max_steps=4, max_triggers=32, max_new_events=64 по умолчанию. Это синхронный driver, не фоновый thread/daemon и не расширение полномочий |
| Профиль S | SleepRuntimeIntegration, SleepStore, SleepChunkExecutor, Recovery/DerivedResult подключаются отдельно через существующие интеграционные сборки/fixtures. В штатном release_v01 sleep_runtime=None |
| Обслуживание Sleep | Явная активация job и явные process_sleep_work вызовы только при sleeping; по умолчанию один новый chunk. Wake прерывает/восстанавливает безопасную границу. `_active_job_id` в RAM; после restart требуется выбор/активация job |
| Смена/недоступность LLM | B не создаёт модельный backend; наблюдался no-LLM путь. Отказ отдельно подключённого FAST/DEEP backend и его влияние на общий service loop в F1.0 не измерялись |

Схема существующих путей (не проект новой архитектуры):

```text
B: stdin → ReleaseSession → Runtime → RAM EventBus → EventLog JSONL
      → EventProcessingCoordinator → Memory/links/ledger SQLite → state counter
T: trusted ingress → canonical Core SQLite + outbox → bounded dispatcher → B downstream
S: explicit Sleep job → chunk → checkpoint SQLite → DerivedResult → keyed recovery/effect
```

## 3. Потоки, накопление и блокирующие границы

| Путь | Ограничения/наблюдаемость | Риск или подтверждённое свойство |
| --- | --- | --- |
| EventBus | RAM list, append и pop(0), без cap/backpressure/drop counter | Подтверждён неограниченный по контракту объём; pop(0) сдвигает список. В обычном B каждый report дренируется синхронно, поэтому micro очередь после report=0. Переполнение/RAM OOM не воспроизводились |
| Runtime._process_events | Сначала извлекает из RAM, затем пишет Raw, затем SQLite Memory, затем state; цикл до пустой очереди без time slice | Медленная обработка блокирует вызывающего. Crash/error до Raw оставляет volatile окно; гарантии durable admission для emit нет. Потерю подтверждённого report нельзя выводить из этого окна без отдельного сценария |
| Протокол | Один stdin reader; report ≤4096 символов, query ≤256; OS pipe естественно тормозит producer | Это backpressure конкретного синхронного транспорта, не общая bounded source queue. При чтении строки stdin ещё нет frame-byte cap до json parsing |
| Raw → Memory | Raw и SQLite — разные транзакции; BEGIN IMMEDIATE сериализует Memory claim/effects/finalization; failure ledger, retries, finalized checks | Нужны учёт acked/unacked requests и восстановление. Нет общей JSONL/SQLite/state atomic transaction; нельзя обещать exactly-once для произвольного client retry |
| Полные чтения Raw | EventLog.load_events, coordinator raw guard/recover, processor candidate evidence index, dispatcher conflict check, TextSourceReader; fallback provenance | Даже bounded candidate count не ограничивает материализацию полного Raw/ID sets; холодный startup и per-event работа растут с историей |
| EventRetrieval | Уже есть offset/length/digest, FTS, incremental sync с max_events/max_bytes, point lookup, partial/source_changed | Переиспользуемая частичная альтернатива. При смене fingerprint append/reopen может потребоваться hash всего уже индексированного prefix; bounded new batch не означает constant total sync cost. Integrity guards нельзя отключать |
| Diagnostics | Trace._entries и Metrics._timings — списки без автоматического retention cap; явный clear() есть, B его автоматически не вызывает; snapshot/entries/timings копируют историю | Подтверждён рост удерживаемых records; текущие metrics учитывают только успешные operations и max RSS SELF, не aggregate дочерних процессов |
| Sleep budgets | committed_chunks/cost_units/elapsed; проверки на безопасных границах, defaults None | Это не CPU/RAM hard limit и не preemption середины медленного chunk. elapsed основан на wall clock; его поведение при clock jump требует отдельного контроля |
| Sleep observability/selection | list_work_items/list_checkpoints, fetchall; usage повторно обходит историю | Предполагаемая растущая цена статистики и выбора; в F1.0 большой граф/backlog не измерялся |

## 4. GAP-11–13 и H01/H12/H13

Оригинал прочитан из архитектурного ZIP `ANIMA-Architecture-Reconciliation-2026-12-03-4d58e97.zip`, D-Gap-and-Findings-Register-RU.md, SHA-256 `285e077c95b28032e76ef558330de2b784887ddc4742c1e5aa2c99b340de2881`. Это сохраняемые GAP, не новые идентификаторы.

| ID | Фактическая сверка | Статус и предел доказательства |
| --- | --- | --- |
| GAP-11 | Нет общей границы совокупной нагрузки; unbounded EventBus/trace/metrics, per-call/per-job limits и isolated tool timeout не aggregate policy | CONFIRMED_STATIC; рост diagnostics показан в micro probe. Aggregate CPU/RAM/backpressure/starvation и OOM не измерены; находка OPEN |
| GAP-12 | Text consolidation копирует и дополняет все fragments; limits применяются только finalize. Каждый chunk пишет полный checkpoint, старые rows сохраняются | CONFIRMED_STATIC_AND_SMALL_PROBE; measured checkpoint/history растут при постоянном output. Большой input/OOM и mixed contention NOT_RUN; OPEN |
| GAP-13 | Raw loader материализует весь журнал и seen IDs, несколько callers строят dict/set; отдельный EventRetrieval не используется для всех guards/processors | CONFIRMED_STATIC_AND_INSTRUMENTED_SCANS; median 2 Raw scans/event в малом существующем profiler. Не доказан порог непригодности длительной работы; OPEN |
| H01 | Базовая работа без LLM, сохранение Identity и краткие штатные reopen поддержаны | Проверена только ограниченная функция B. Полезный длительный непрерывный процесс без LLM и деградация optional backend — NOT_RUN |
| H12 | Checkpoint/restart/Raw сохранность не равны смысловой полезности сокращения памяти | Новая политика сокращения не вводится, Raw в probes неизменен. Смысловая сохранность и перенос на будущие задачи относятся к M1/M2 и не подтверждены |
| H13 | B single-host recovery и bounded Sleep chunk уже есть; aggregate backlog/reconnect/service minimum не установлен | Без потери acknowledged данных/эффектов — лишь поддержанные локальные сценарии. Resource degradation, worker transfer, distributed/Pi, power-loss — NOT_RUN |

## 5. Короткие фактические измерения на исходном SHA

Новый A2 run `f1-0-diagnostics-20261204T124346Z`, snapshot `a9057af371a2174685ae337817ca863951f37c3e`, CLEAN до/после. Scratch: `/home/vanko/ANIMA-Test-Scratch/F1.0/20261204T124346Z/`; primary/receipts — отдельный `~/ANIMA-Evidence/runs/...`, без scratch/symlink внутри inventory. Пользовательский экземпляр не подключался.

- Контрактные tests: **14 PASS, 0 FAIL/ERROR/SKIP**, pytest 1.64 s; A2 step 1.934 s. Выборка: lifecycle/no-LLM reopen/single writer, atomic claim/rollback/state reconciliation, index restart/torn tail, text output bounds/resume, Sleep chunk/elapsed budget, wake→sleep/restart.
- Штатный `labs.v02_h5_scaling_diagnostics`: counts 32/128, streams=1, repeats=1, worker timeout=30; A2 step 1.002 s. Это instrumented synthetic Memory path, не полный Runtime/нагрузочная приёмка; nested timings нельзя складывать.
- Одноразовый API probe через существующий A2: RAM queue FIFO, 0.25 s idle B, 64 reports, no-LLM reopen и реальный SleepStore/Executor checkpoint/reopen на 4/16/64 chunks; A2 step 1.380 s. Source события физически сохранены в изолированном Raw; никакой M1-переработки рабочего опыта нет.

| Profiler: events | Raw loader calls за case | Median scans/process | process p95, ms | throughput, events/s | recovery, ms |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 32 | 64 | 2.0 | 4.0333 | 309.193 | 2.7921 |
| 128 | 256 | 2.0 | 6.5966 | 211.127 | 5.0073 |

Одна реализация корпуса, один repeat, одна memory stream; значимость/каузальность различия задержек не устанавливается. `NO_CROSS_GROUP_MERGE_OBSERVED` при streams=1 не является проверкой качества семантической группировки.

| Sleep input fragments/chunks | Последний checkpoint JSON, bytes | Сумма checkpoint JSON chars в SQLite | Checkpoint rows | SQLite allocated bytes | Output chars/items |
| ---: | ---: | ---: | ---: | ---: | --- |
| 4 | 816 | 2127 | 4 | 122880 | 256/2 |
| 16 | 3126 | 26982 | 16 | 163840 | 256/2 |
| 64 | 12390 | 404286 | 64 | 585728 | 256/2 |

В этой probe использованы явные существующие параметры max_items=2/max_chars=256 (default 32/4096 не менялся), по одному 128-char fragment/chunk. После pause/reopen финализация не перепроцессировала ни одного chunk; Raw hashes совпали. SQLite bytes — размер файла/страниц, не объём физических I/O. Сохранение каждого растущего prefix объясняет потенциально квадратичную сумму checkpoint payload; это не измерение общей сложности всех операций.

В B после 16/64 reports: trace 51/195 records, timings 17/65, finalized 17/65, RAM queue 0/0; peak SELF RSS 32684/32812 KiB. Это удерживаемые diagnostic records, не доказанный непрерывный memory leak или aggregate RSS. Отдельная FIFO probe удержала 16/64/256 events без cap и корректно дренировала; маленькие времена pop не устанавливают asymptotic performance gate. Idle 0.250 s не изменил ledger (1→1), SELF CPU delta около 0.000027 s; это отсутствие работы в данном кратком B, не доказательство устойчивого полезного 24/7 цикла.

A2 COMPLETED, все три exit=0. A3 CONSISTENT, authoritative_final=true, issues=[]; pytest criterion PASS, два generic measurement steps штатно UNKNOWN. Consistency не превращает наблюдения роста в performance PASS. План/argv/код probe, JUnit/JSON, hashes и source catalog находятся в `/home/vanko/ANIMA-Evidence/development-sources/F1.0/20261204T124346Z/` и соответствующем A2 run. Долгие проверки, 2 часа и сутки **NOT_RUN**.

## 6. Восстановление: что поддерживается

| Сценарий | Доказательная граница |
| --- | --- |
| Штатный stop/EOF/reopen | Existing release tests, F0 и короткая F1 probe: Identity сохраняется, session меняется; finally sleep. Это не самостоятельный запуск сервиса после reboot |
| Process SIGKILL после подтверждённого report | Existing `test_release_sigkill_recovers_committed_report_in_new_process` прошёл в exact F0 full runs. В F1.0 повторно не запускался; не переносится на power-loss |
| Raw записан, Memory transaction не завершена | Coordinator recover + failure ledger, атомарный rollback и idempotent claim; targeted tests прошли. До Raw emit остаётся volatile |
| Typed ingress/outbox | Core SQLite canonical, повторяемая downstream доставка с identity conflict guard; нет общей межфайловой транзакции, внешняя authenticity источника не доказана |
| Sleep checkpoint / committed keyed effect | Существующие checkpoint/recovery stores, operation identity и readback; targeted reopen/wake checks и F0 tests. Не общий exactly-once arbitrary tool/client retry |
| Повреждение/несовместимость | Fail-closed torn Raw tail, отсутствующий finalized Raw/Memory owner, schema/version, digest/locator mismatches; не auto-repair и не право переписать источники |
| Backup | `labs/v02_h5_snapshot.py` create/verify/restore остановленного release, запрет overlap и проверка manifests. Применять к disposable copy; живой рабочий SQLite/Raw не копировать как доказанный согласованный backup |

Identity initial write — обычная JSON запись; state — fsync временного файла + replace. Raw append не вызывает явный fsync, общей JSONL/SQLite/state commit нет; directory-fsync/physical power-loss не обещаются. Это статические границы, не вновь воспроизведённая потеря данных.

## 7. Приоритеты и готовность к измерениям

1. Зафиксировать один исполняемый профиль B и отдельно opt-in S, workload/ack границы и внешние метрики; измерить cold/warm стоимость при росте истории, прежде чем вводить общий регулятор.
2. Сначала адресовать наблюдённые full scans/diagnostic retention; спроектировать bounded checkpoint с сохранением текущего deterministic output/provenance/recovery, без M1 и удаления Raw.
3. Установить композицию и meaning Standby/Active/Sleep, safe-point latency и aggregate budget по данным. Реальные параллельные writers/новые источники не включать как скрытое исправление.
4. После пилота и отдельного утверждения — 2h, затем 24h профиль, с независимыми счетчиками/ownership/ресурсными пределами. Сейчас timed continuous workload driver и aggregate monitor не являются готовой функцией штатного runner; нужна ограниченная спецификация/адаптация существующих средств, не новый комплекс.

**Готовность:** исходные короткие измерения B/Memory/Sleep доступны существующими API/CLI; приведённые probes воспроизводимы. Полная девятисценарная/timed mixed матрица — PROPOSED/NOT_RUN до фиксации профиля, observer/workload driver и одобрения порогов. Инженерные предложения не утверждены архитектурой.

## 8. Опорные места реализации и ограничения проверки

- [anima/core/event_bus.py](../../anima/core/event_bus.py), `EventBus`, строка 272;
- [anima/runtime.py](../../anima/runtime.py), `_process_events`, строка 189;
- [anima/runtime.py](../../anima/runtime.py), `_ensure_recovered`, строка 101;
- [anima/core/assembly.py](../../anima/core/assembly.py), `build_core`, строка 68;
- [anima/release_v01.py](../../anima/release_v01.py), `open_release`, строка 233;
- [anima/memory/event_processing.py](../../anima/memory/event_processing.py), `_require_raw_event`, строка 338;
- [anima/memory/event_processing.py](../../anima/memory/event_processing.py), `recover`, строка 185;
- [anima/memory/processor.py](../../anima/memory/processor.py), `_best_candidate`, строка 282;
- [anima/memory/event_retrieval.py](../../anima/memory/event_retrieval.py), `sync`, строка 248;
- [anima/sleep/text_consolidation.py](../../anima/sleep/text_consolidation.py), `_process_chunk`, строка 259;
- [anima/sleep/text_consolidation.py](../../anima/sleep/text_consolidation.py), `_finalize`, строка 318;
- [anima/sleep/store.py](../../anima/sleep/store.py), `commit_work_item_chunk`, строка 585;
- [anima/sleep/runtime_integration.py](../../anima/sleep/runtime_integration.py), `process_work`, строка 225;
- [anima/sleep/observability.py](../../anima/sleep/observability.py), `budget_decision`, строка 383;
- [anima/diagnostics/metrics.py](../../anima/diagnostics/metrics.py), `DiagnosticMetrics`, строка 5;
- [anima/diagnostics/trace.py](../../anima/diagnostics/trace.py), `DiagnosticTrace`, строка 4;

26 source files catalogued с SHA-256/AST symbol locators в source-catalog.json; чтение ограничено существующими механизмами и относящимися к ним tests/Evidence. Source locators относятся к a9057af. Полный архитектурный аудит, все consumer call graphs, реальные пользовательские DB, большие mixed workloads и платформа Pi не перепроверялись. Функционального блокирующего дефекта в исполненных коротких проверках не найдено. Подтверждены конкретные технические ограничения; OOM, starvation, lost acknowledged data, deadlock и длительная неустойчивость остаются рисками/неизмеренными свойствами, не зарегистрированными новыми авариями.

## 9. Проверки документации и критерии F1.0

На подготовленном documentation tree: `tests/test_documentation.py` — **27 PASS/0 FAIL/ERROR/SKIP**, 7.33 s (wall wrapper 7.54 s), pytest scratch вне Evidence. `git diff --check`, `scripts/update_docs.py --check`, `scripts/check.sh` — exit0. Проверены255 docs pages и локальные ссылки, все страницы достижимы, architecture references валидны; Python syntax503 files, Bash21, VS Code JSON3. Точные argv/JUnit/logs — documentation-tests.* и precommit-* в новом Evidence каталоге. Это проверка документации, не повтор полной F0 регрессии.

| Критерий задания F1.0 | Статус в диагностическом scope | Основание |
| --- | --- | --- |
| F0 сохранён без изменения результатов | PASS | 40 hashes MATCHED; приёмка отдельно в §13 F0, исходные цифры/SHA/Evidence сохранены |
| Исходный snapshot однозначен | PASS | a9057af, clean preflight; implementation trees==d02f765, новая branch от a905 |
| Механизмы изучены по реализации | PASS | §§2–3,6, source catalog26 files; scoped static review и short API tests |
| GAP-11–13 сопоставлены с кодом/Evidence | PASS | §4, оригинальный GAP register hash, §§5,8. Находки остаются OPEN |
| Измеримые сценарии подготовлены | PASS | Протокол:9 scenarios, workload/oracle/metrics/limits; full timed execution NOT_RUN |
| Пороги обоснованы или указаны недостающие измерения | PASS | Протокол §5: preliminary candidates, sizing/repeat/aggregate baseline требуется; SLO не утверждены |
| Факты отделены от предполагаемых ограничений | PASS | Static/unbounded и small measured growth отделены от NOT_RUN OOM/starvation/loss/24h |
| План не вводит необоснованные подсистемы | PASS | Existing index/store/executors; сначала измерения, thin adaptation только предложена |
| Runtime/контракты/config не изменены | PASS | Только README/docs diff; source tree binding проверяется при передаче |
| Последующие реализации не начаты | PASS | Нет code/test/config diff; F1.1–F1.6/A/M/C вне scope |

Это инженерная самооценка выполнения F1.0, не окончательная приёмка владельцем и не независимый аудит. После документационного commit обязательные static checks повторяются на его точном SHA; результаты, implementation tree equality, push и итоговый documentation SHA фиксируются в новом `delivery.json` этой записи. Полная регрессия нового docs-only commit NOT_RUN по регламенту: исполняемые деревья не изменены. После передачи — остановка до рассмотрения владельцем.
