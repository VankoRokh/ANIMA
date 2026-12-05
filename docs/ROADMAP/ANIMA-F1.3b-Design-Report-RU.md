# ANIMA — F1.3b.0: проект ограниченного промежуточного состояния Sleep

**Последующее решение 05.12.2026: F1.3b.0_ACCEPTED**, см. §12. Проект утверждён владельцем; [реализация F1.3b.1 и её фактический статус](../TESTING/ANIMA-F1.3b-Sleep-Checkpoint-Storage-Report-RU.md) зарегистрированы отдельно. Исходные статусы подготовки ниже исторические; приёмки реализации нет.

Дата: **05.12.2026**. Статус: **F1.3b.0_DESIGN_READY_FOR_OWNER_REVIEW**. Это предложение архитектурного решения, а не принятая архитектура или production candidate. Реализация, новая запись checkpoint, миграция и candidate performance gates — **NOT_RUN**. Решение владельца по предлагаемому формату ещё не получено.

## 1. Основа, scope и доказательства

| Поле | Фактическое состояние |
| --- | --- |
| Принятая основа / начальный HEAD | `7b36cacb4715e4a275c9efd9aea31ebab45c4e85` |
| Испытанная реализация F1.3a | `6d5b433473ea1ec52bf864bb551a27d719c0e412` |
| Новая ветка | `codex/anima-f1-3b-0-sleep-design`, создана от 7b36cac |
| Preflight | Чистое дерево, исходная ветка и история сохранены; деревья `anima`, `labs`, `scripts`, `tests`, `config` совпадают с 6d5b433 |
| Выполнено | Анализ реализации/потребителей/исторических Evidence, две короткие изолированные диагностики, проект решения и [протокол](../TESTING/ANIMA-F1.3b-Verification-Plan-RU.md) |
| Не выполнено | Изменения runtime/schema/config/tests; удаление checkpoint; production adapter, миграция, полная регрессия или сравнительная candidate matrix |

Принятые F0/F1.1, **F1.2_ACCEPTED_SCOPED** и **F1.3a_ACCEPTED_SCOPED** сохраняются. F1.2 AC-03 остаётся FAIL, технический F1.2_PARTIAL_PERFORMANCE_GATE_FAILED и GAP-13 OPEN / частично адресован не меняются. GAP-11 OPEN / частично адресован; **GAP-12 OPEN**, проект его не закрывает. См. [F1.2](../TESTING/ANIMA-F1.2-Raw-Optimization-Report-RU.md), [F1.3a](../TESTING/ANIMA-F1.3a-Diagnostic-Retention-Report-RU.md), [F1.1](../RESEARCH/ANIMA-F1.1-Baseline-Report-RU.md), [F1.0](../RESEARCH/ANIMA-F1-Readiness-Report-RU.md), [исходный план](ANIMA-F1-Implementation-Plan-RU.md).

Новые Evidence вне Git: `~/ANIMA-Evidence/development-sources/F1.3b.0-20261205T112257Z/`. Там сохранены `preflight.json` (Git, subtree IDs, SHA-256 реализации, окружение), `consumer-inventory.txt`, предварительное `design-decision-before-probes.json`, исходный `design-probe.py`, неизменный A2 plan и `historical-evidence-review.json`. Последний содержит пути/хеши 14 проверенных первичных Sleep JSON F1.1 (12 основных + 2 preflight), read-only сверку 12 прежних SQLite и источник duration deltas. Исторические Evidence не изменялись. Финальная формулировка решения находится здесь; предварительные файлы не являются утверждением формата.

## 2. Компоненты, поток данных и транзакции

```text
Raw / закрытая Memory / подтверждённая Knowledge
 → TextSourceReader → TextSourceRecord → chunks
 → WorkItem (SourceRef, processor, processor_version)
 → SleepChunkExecutor → ProcessorRegistry.resolve(name, version)
 → processor.process_chunk(previous checkpoint, chunk)
 → SleepStore: checkpoint_json + local_result_json + WorkItem.checkpoint_ref
 → pause / reopen / resume с sequence следующего chunk
 → processor.finalize → DerivedResultRepository
 → DerivedResult + output + вся последовательность checkpoint refs + completed
 → отдельная keyed operation / отдельная транзакция эффекта в Memory
```

| Компонент | Фактическая обязанность и ограничение |
| --- | --- |
| [SleepStore](../../anima/sleep/store.py) | Schema 3; непрозрачные JSON checkpoint/local_result, последовательные rows. `commit_work_item_chunk` в одном `BEGIN IMMEDIATE` вставляет оба JSON и обновляет WorkItem ref. Затем отдельно читает вставленный row. Это не общая транзакция с Raw или Memory |
| [SleepChunkExecutor](../../anima/sleep/execution.py) | Читает latest/ref, вычисляет `sequence+1`, вызывает processor, фиксирует chunk; `iter_from(next)` позволяет не читать прежние chunks. У обычного iterable прежние элементы перебираются и пропускаются. `begin`, каждый chunk, pause и final commit — отдельные транзакции; process/finalize находятся вне них |
| [ProcessorRegistry / SleepProcessor](../../anima/sleep/processors.py) | Выбор по точным name/version, проверка WorkItem kind/source kind, JSON-совместимость. `checkpoint` и `local_result` принадлежат конкретному processor. Нет универсального текстового формата и инъекции новых аргументов во все подклассы |
| [TextSourceReader / deterministic-text@1](../../anima/sleep/text_consolidation.py) | Reader полностью материализует текстовые fragments; Event source читает Raw целиком. Processor копирует/валидирует накопленный список, нормализует и дописывает fragments. Finalize глобально дедуплицирует, сортирует, выбирает в пределах бюджета |
| [DerivedResultRepository](../../anima/sleep/derived.py) | Проверяет WorkItem/result/source, затем в одной sleep.db транзакции сохраняет DerivedResult, output, source link, transformation history и completed. История содержит все checkpoint IDs/sequence, а не копии fragment payload |
| [SleepRecoveryCoordinator](../../anima/sleep/recovery.py) | Сопоставляет status/latest/ref/DerivedResult; running без checkpoint возвращает queued, с согласованным checkpoint — checkpointed. Содержимое processor checkpoint не превращается автоматически в проверенный источник |
| [SleepRuntimeIntegration](../../anima/sleep/runtime_integration.py) | Opt-in stepping и бюджеты; не scheduler и не штатная активация Sleep в `build_core` |
| [SleepObservability](../../anima/sleep/observability.py) | Usage/snapshot используют `list_checkpoints`, которое читает и JSON-декодирует все checkpoint/local_result rows. Некоторые потребители используют полную историю лишь для count/latest |
| [SyntheticLargeAssetProcessor](../../anima/sleep/large_data.py) | Уже компактный checkpoint с количеством chunks/bytes, последним sequence и rolling hash. Текстовый рост к нему автоматически не относится |

История [Stage 3](../history/stages.md#stage-3), [его описание](../STAGES/03_Sleep.md) и [TV-0030](../TESTING/Results/TV-0030.md) задают durable chunk/resume/provenance. [Stage 6](../history/stages.md#stage-6), [описание](../STAGES/06_Core_Integration.md), [TV-0051](../TESTING/Results/TV-0051.md) добавляют управляемую интеграцию и восстановление эффектов. Логический источник 10 GiB в Stage 3 не является физическим корпусом 10 GiB. Ни один исторический результат не доказывает постоянную память при произвольном processor или атомарность разных SQLite.

## 3. Подтверждённая причина роста

В `deterministic-text@1` checkpoint имеет ровно три поля: `fragments`, `input_fragments`, `dropped_empty`. После каждого chunk туда попадают **все ранее принятые нормализованные fragments**, включая будущие duplicates/элементы, не вошедшие в итоговый бюджет. `local_result` содержит лишь счётчики `input_fragments` и `accepted_fragments`, поэтому восстановить текст только из него сейчас нельзя. Все полные prefixes сохраняются отдельными rows.

| Chunks | Latest checkpoint JSON, bytes | History JSON, bytes | Local result JSON, bytes | History + local JSON, bytes | SQLite allocation, bytes |
| --- | ---: | ---: | ---: | ---: | ---: |
| 4 | 816 | 2127 | 176 | 2303 | 122880 |
| 16 | 3126 | 26982 | 704 | 27686 | 163840 |
| 64 | 12390 | 404286 | 2816 | 407102 | 585728 |
| 256 | 49602 | 6372624 | 11264 | 6383888 | 6782976 |

Это исторический F1.1 S на `23ccf241a490874b7a5d68c650b9610e881784b9`: по три независимых повтора, одинаковые указанные размеры во всех трёх. Физически сохранён Raw; один 128-character fragment/chunk, max_chars=256/max_items=2, pause после каждого chunk. Итог — 256 символов / 2 items. Read-only SQLite-сверка подтверждает history/local bytes, не запускает прежние испытания заново.

Для фиксированного размера fragment накопление полных prefixes объясняет треугольную сумму сохранённого текста. Наблюдения 64→256: latest ×4,003; history ×15,763; allocation ×11,580. Это вывод о данном маршруте и корпусе. JSON encoding, длина group paths/counters и page allocation меняют коэффициенты. Это не универсальный закон Sleep.

Разные затраты:

- **Storage growth:** множество одновременно сохранённых prefixes; полезные Raw и итоговый bounded output учитываются отдельно.
- **Write amplification:** каждый commit сериализует весь очередной prefix плюс SQLite/journal/metadata. Физическая запись и износ SSD не выводятся из размера JSON.
- **RAM:** processor копирует полный prefix; reader уже создаёт полный SourceRecord; finalize строит unique set/sorted collection. Ограниченный output не ограничивает эти объекты.
- **Resume/finalize:** latest JSON decode, проверка списка; полный итоговый dedup/sort; повторный проход обычного iterable; observability может дополнительно перечитать все исторические payload. Это отдельные механизмы, не одна latency.

## 4. Контрактные обязательства и потребители

| Потребитель / контракт | Что сохранить |
| --- | --- |
| `get_checkpoint`, `get_latest_checkpoint`, `list_checkpoints` | Порядок sequence/row, refs, доступность сохранённых данных. Старый exact-three-field текстовый формат продолжает читаться без reinterpretation |
| DerivedResult transformation history | Один chunk step на **каждый** checkpoint ref плюс finalize. `test_sleep_derived_results.py` явно сопоставляет все refs. Простое удаление истории/обнуление старых payload не совместимо с текущим API |
| Recovery / checkpoint resume tests | Metadata ref=latest, последовательность, атомарность checkpoint/local_result, отсутствие повторной обработки committed chunks; незакоммиченный chunk после crash может быть выполнен заново |
| Observability / integration / `benchmark_stage3.py` | Count/latest/полная история, бюджеты и диагностируемые ошибки. Нельзя молча изменить их ответы или скрыть malformed JSON заменой полного чтения на COUNT |
| Сменные/специализированные processors | Их произвольные JSON, методы, descriptor/version и семантика остаются прежними. Новый текстовый adapter не становится обязательным generic checkpoint protocol |
| DerivedResult / source authority | Точное содержание, source refs, authority=derived, группировка/сортировка/duplicates/stats/limits; никакой подмены источника компактным summary |
| Keyed effects / identity | `stable_operation_key` включает processor_version. Изменение версии меняет логическую идентичность эффекта, даже если текст совпал. Существующие конфликты/receipts/recovery нельзя обойти новым ключом |

SourceRegistry — набор bool-resolvers. Создание WorkItem и final commit требуют существования источника согласно resolver; `SourceRef` **не содержит content digest**. Reader проверяет Raw и eligibility Memory/Knowledge на момент чтения. Между чтением chunks и finalize нет общей транзакции, неизменяемого source snapshot или автоматической повторной проверки всего содержания. Корректная запись с тем же SourceRef и новым содержанием не гарантированно обнаруживается. F1.1 fixture resolver сравнивал ID, а не существование файла. Это ограничение исходного контракта, не разрешение ослабить реальные guards.

`process_chunk` выполняется до durable commit. Гарантия не повторять **committed** chunks отличается от произвольного exactly-once исполнения внешнего кода processor. Повторный run завершённого WorkItem сейчас отвергается; recovery completed проверяет наличие DerivedResult. Эти различия сохранить.

## 5. Альтернативы

| Вариант | Размеры / достоинства | Формат, восстановление, риски | Решение |
| --- | --- | --- | --- |
| A. Только последний полный checkpoint | Снижает число prefixes; latest всё ещё O(fragments) | Удаление rows ломает refs; замена payload tombstones меняет публичное чтение/аудит. Требуются новый history contract, правила удаления и downgrade. Оставить rows как есть не устраняет рост | Не рекомендован для ограниченного пакета |
| B. Delta checkpoints | Одна порция данных на chunk, линейное хранение | Новое versioned представление, цепочка base/delta, validation/rebuild. Периодический полный snapshot снова дублирует prefixes; его период/retention/migration требуют дополнительных правил | Возможен, но сложнее C0; не создавать универсальную chain framework |
| C. Fragment один раз + checkpoint прогресса | Сохраняет данные/refs, убирает повторный текст. Уже есть атомарный `local_result_json` | Нужны новый codec, reader привязанный к тому же store, проверка batch prefix и compatibility dispatch. Независимая fragment table не нужна | **Рекомендован C0: использовать существующий local_result** |
| D. Компактный итоговый accumulator | Потенциально меньше текста | Первые два/256 символов неверны. Порядок выбора глобальный; oversized item пропускается, поиск продолжается. Точные unique/drop stats требуют помнить уникальность либо другого внешнего состояния; Unicode casefold/group order существенны | Без отдельного доказательства полной эквивалентности не рекомендован |

Совместимость жизнеспособных вариантов до выбора:

| Вариант | SQLite / representation / processor | Старые данные, migration и downgrade |
| --- | --- | --- |
| A, если пересмотреть history contract | Возможна прежняя таблица с tombstones либо новая metadata table; representation меняется. Processor version не повышать автоматически: effect identity требует отдельного решения | Старые full checkpoints читаются legacy path; удаление/замена payload потребовало бы согласованной миграции с backup/atomic journal. Старый reader tombstones не понимает. Не допускается в текущем C0 |
| B delta chain | Schema 3 возможна для цепочки в opaque JSON; новый codec обязателен. Для периодических bases нужен явный marker; semantic version/effect key — та же отдельная граница решения | Legacy continuation без rewrite возможен. Конвертация существующей цепочки — отдельная migration с проверкой каждого sequence/hash, interruption recovery и новым reader; старый processor должен отвергать delta codec. При missing base/delta нет восстановления из произвольного latest |
| C0 local_result | Schema 3 остаётся; новые CP/local envelopes, semantic identity предлагается сохранить явно | Legacy без конвертации, fresh opt-in new codec; атомарность внутри существующего row/ref commit. Старый processor не возобновляет новые checkpoints; §7 |
| D exact accumulator, если эквивалентность доказана отдельно | Как минимум новая representation; возможное отдельное unique-set storage также входит в учёт и потребует schema/transaction решения | Состояние старого WorkItem нельзя просто обрезать. Нужна доказанная deterministic conversion или legacy continuation; старый reader не поддерживает новый shape. Пока нет основания для production/migration |

C0 не создаёт новое canonical storage и не меняет алгоритм консолидации. Отдельная fragment table (C1) потребовала бы schema upgrade, FK/uniqueness и согласованного commit; при наличии local_result её необходимость не подтверждена. Перед ней нужен отдельный пересмотр решения и план миграции.

## 6. Рекомендуемое решение — проект ADR, не утверждено

### 6.1. Представление и граница интерфейсов

Предлагается **явно включаемый специализированный текстовый adapter** с доступом только на чтение к staged batches того же SleepStore. Существующие generic Executor/Registry/SleepProcessor signatures и прочие processors не меняются. В Registry остаётся ровно одна реализация на `(name, version)`. Нельзя добавлять новые kwargs к вызовам всех processor или обходить их переопределённые методы. Сборка должна проверять совпадение store у reader/executor/repository; никаких скрытых default stores.

Для новых opt-in WorkItems — отдельный envelope **checkpoint representation 2**, отличный от строгого legacy shape. SQLite schema остаётся 3. Это изменение processor-owned формата, требующее одобрения владельца, даже при одинаковом DerivedResult.

Предлагаемый состав (точный schema contract и fixtures фиксируются **до** production implementation):

- checkpoint: codec marker, WorkItem/SourceRef binding, последний committed sequence, накопительные input/accepted/empty counters, max_items/max_chars, versioned rolling batch-prefix digest;
- local_result: codec marker, **только текущие** нормализованные fragments с полными group/text, прежние `input_fragments`/`accepted_fragments` и необходимые empty counters. Ни prefix, ни второй полный список в соседнем поле;
- digest: SHA-256 по versioned length-framed canonical UTF-8 batch encoding, sequence и binding, с документированным начальным состоянием. Это проверка согласованности staged data, не новая source authority или защита от согласованной перезаписи всей БД.

Точная длина checkpoint не константа для бесконечных counters/sequence, но текстовый prefix в нём отсутствует. Все chunks, включая пустые/duplicates, сохраняют порядок и соответствующие counters/refs.

### 6.2. Processing, resume и finalize

1. Adapter распознаёт legacy/new/unknown representation **до** дальнейшей обработки. Legacy WorkItem продолжается старым алгоритмом/форматом; смешанные rows не допускаются. New codec без подходящего reader или неизвестный codec — отказ с диагностикой.
2. Новый chunk проходит те же source/shape/normalization проверки. Для максимального reuse можно делегировать каноническому processor нормализацию отдельного batch из пустого legacy state. Подклассы не переводятся на этот путь автоматически.
3. Перед продолжением и finalize проверяются binding, последовательность всех staged batches, exact shapes/counters и prefix digest. Ordered reader работает с согласованным SQLite read snapshot; локальный read-only iterator по существующей таблице — минимальное дополнение, если существующее list API требует полной материализации. Ошибка/пропуск/несогласованность не заменяются пустой порцией. Latest checkpoint и staged rows должны относиться к одному согласованному состоянию.
4. Fragment batch + compact checkpoint + WorkItem ref фиксируются **существующим** atomic chunk commit. Не отдельный файл/commit. Crash до commit оставляет прежнее состояние; после commit resume начинает с next sequence; after-last-before-finalize не переигрывает chunks.
5. Finalize один раз восстанавливает canonical legacy state в исходном порядке и вызывает прежний canonical finalizer. Сохраняются exact duplicates/stats/sort/tie-breaking/skip-over-budget/groups/limits/source. Derived commit и transformation history не меняются.
6. Нет общих транзакций с Raw/Memory. Предпосылка — существующая управляемая последовательная обработка WorkItem; одновременные writers не объявляются поддержанными. Конфликт sequence/status/ref должен завершаться отказом, а не silent adoption.

Предложение сознательно сохраняет проверку prefix. Она может требовать O(history) чтения при каждом resume/chunk. Поэтому после устранения дублированной записи остаётся риск переноса стоимости в чтение/валидацию. Это включено в CPU/I/O/latency gates; не скрывается «константным checkpoint». Finalize всё ещё O(total fragments) RAM и глобальная сортировка; SourceReader materialization и Raw reads остаются. Компактный storage не означает ограниченность всей RAM Sleep.

### 6.3. Processor version и effect identity

Предпочтительно оставить **семантический descriptor deterministic-text@1**, введя отдельную версию representation. Основание — неизменные алгоритм, output и происхождение; иначе `stable_operation_key` меняется и создаёт риск второго эффекта по тому же источнику. Это **часть предлагаемого решения для одобрения**, а не разрешение незаметно писать новый формат под старой версией.

Проверки должны подтверждать одинаковый stable operation key и поведение existing operation/receipt при повторной логической работе; различие processor_version не нормализуется как технический UUID. Если политика versioning требует processor@2, необходимо **остановить реализацию** и отдельно согласовать cross-version effect identity/adoption и совместимость. Простого повышения VERSION недостаточно.

## 7. Совместимость, rollout и отсутствие обязательной миграции

| Данные / направление | Предлагаемое поведение |
| --- | --- |
| Старый WorkItem без checkpoint | Legacy queued item сам не содержит codec marker. Не определять формат по возрасту/текущему default. Перед opt-in запуском требуется явный режим выбора для пустого WorkItem; существующий маршрут по умолчанию legacy, fresh staged запуск выбирается вызывающим явно |
| Старый незавершённый exact-three-field checkpoint | Read + resume прежним processor path, без конвертации/удаления rows; прежний quadratic growth для него сохраняется |
| Старый completed | Read/DerivedResult/recovery без изменений, не пересчитывать результат и не применять эффект заново |
| Новый codec2 | Только совместимый opt-in adapter; строгая проверка всех batches, limits и binding; восстановление с next committed sequence |
| Unknown/mixed/missing/corrupt codec2 | Fail closed до нового chunk/effect; сохранить исходные данные и диагностировать причину |
| Откат на прежний бинарный код | Legacy rows читаются; новый codec старый text validator должен отвергнуть. Незавершённые codec2 нельзя продолжать старым processor. Остановить их scheduling, вернуть совместимый adapter либо восстановить согласованную резервную копию; completed DerivedResult не перепроигрывать |

**Массовая миграция не предлагается и не выполнялась.** Нет удаления старых checkpoints, schema upgrade или backfill fragment tables. Окончательный способ выбора codec для нового пустого WorkItem должен быть зафиксирован владельцем: предпочтительно explicit opt-in adapter/run mode с сохранением legacy default; при crash до первого commit выбор снова передаётся явно, после первого commit он однозначно хранится в envelope. Не вводить эвристику по одному descriptor@1. Допустима новая маленькая совместимая фабрика сборки, но не изменение базового Runtime.

Preflight будущего rollout: остановить только принадлежащую испытанию обработку, согласованно скопировать sleep/Memory/Raw и проверить hashes/integrity на копии; inventory форматов/processor identities/queued-running-checkpointed-completed; verify source bindings и existing operation keys; dry-run codec classification без записи; затем **только свежий opt-in экземпляр**. Проверить old+new readback/recovery, duplicate/conflict guards, interrupt before/after commit и rollback refusal. Возобновление после прерывания rollout не переписывает legacy rows. Downgrade fixture обязан доказать отказ старого кода на codec2; потерю данных или автоматическую конвертацию не принимать.

Если впоследствии потребуется in-place migration: отдельное задание и versioned migration journal, consistent backup, row/sequence/ref audit, hash oracle до/после, единая явно проверенная transactional граница upgrade, crash injection на каждом этапе и downgrade policy. Нельзя считать существующий `_initialize`/`executescript` готовым атомарным migration framework; SQLite schema/version change и implicit commits требуют отдельной проверки.

## 8. Короткие проверки и ограничения результата

Run **`f13b0-design-probes-20261205T112257Z`**, snapshot **7b36cac**, implementation tree **6d5b433**. A2: COMPLETED, 2/2 steps exit 0, без timeout; native steps имеют raw **UNKNOWN**, не pytest PASS. A3 `dev-validation-2`, report ID `d826e12f05f22647c805134996583b87794154d05d126243ac275edd6b21be6a`, `--check` успешен; validation **CONSISTENT**, authoritative_final=true, issues=[]. Интерпретация ниже основана на assertions и первичных JSON, не статусе COMPLETED.

| Probe | Фактическое наблюдение | Не доказано |
| --- | --- | --- |
| Serialization / semantic model | 4/16/64/256: old history bytes точно совпали с F1.1; separate batches дали exact output equality; ещё 9 комбинаций duplicates/empty/Unicode/order/oversized/zero limits равны | Новый processor, DB codec, recovery, prefix integrity и performance candidate |
| Иллюстративный CP+local JSON | 1651 / 6637 / 26653 / 107185 bytes; это модель с provisional fields, **не полная граница учёта и не AC performance result** | Реальный storage, transaction metadata, SQLite allocation, миграция, ≥75% production gate |
| Контрпример early truncation | При 16/64 fragments canonical выбирает `0001`,`0011`; при 256 — `0001`,`0101`; первые два дают другое содержание. При 4 selected text совпал, но meaningful stats отличаются | Эквивалентность произвольного bounded accumulator |
| Инструментированный прежний large-source test | Existing assertions прошли; 2048 chunk commits, 2048 `get_checkpoint`, 2 `get_latest_checkpoint`, 1 `list_checkpoints`, 4120 `_connect`; 4,817 s, SELF CPU 2,376 s, peak SELF RSS 41908 KiB | Производительность будущего решения; причинная атрибуция F1.3a suite slowdown |

Изолированные scratch/data: `~/ANIMA-Test-Scratch/F1.3b.0-20261205T112257Z/{model,native}`; UID 1000, Python 3.14.4, Linux x86-64. На preflight MemAvailable около 9,37 GiB, свободно около 242,7 GiB. Probe имеет RLIMIT_AS 1 GiB; A2 resources={} **не** принудительный CPU/RAM limit. Timeouts 20/40 s, общий 60 s; собственная process group runner. Raw остаётся неизменным; fixture 256 содержит примерно 34 KiB физического Raw, не большой production corpus.

## 9. Наблюдение о длительности F1.3a

Из сохранённого `F1.3a-final-registration-20261204T222615Z/full-regression.json`: suite **421,797 → 535,283 s**, delta **113,486 s**. Два наибольших Sleep deltas:

| Неизменённый тест | F1.2, s | F1.3a, s | Delta, s |
| --- | ---: | ---: | ---: |
| `test_executor_resume_requests_next_uncommitted_chunk_directly` | 4,100 | 9,509 | +5,409 |
| `test_stage3_canonical_large_source_direct_resume_preserves_bounded_storage` | 4,108 | 8,273 | +4,165 |

Оба используют 2048 synthetic chunks, direct Executor, компактный large-asset processor; **не** текстовые prefixes и **не** SleepObservability. Сумма 9,574 s не объясняет весь suite delta. Код подтверждает независимые durable transactions и readback каждого checkpoint, возвращаемый объект которого Executor игнорирует. Короткий счётчик выше подтвердил этот механизм, но единичные 4,817 s нельзя использовать как доказательство восстановления скорости или причины прежнего замедления.

Полные повторные regression timings не проводились. Причина увеличения общей длительности **UNKNOWN**: host/I/O/order/cache и другие факторы не изолированы. C0 не обещает ускорить эти два теста. Изменение generic commit-return API/тестовой инфраструктуры не включено в предлагаемую первую реализацию; потребители возвращаемого row существуют. Избыточный observability decode связан с историей текстовых prefixes, но не с указанными двумя deltas.

## 10. Решение, риски и готовность

К рассмотрению предлагается **C0 + versioned processor-owned codec + legacy continuation без миграции**, с сохранением семантической версии/effect identity после явного одобрения. Численные критерии и граница учёта зафиксированы в [протоколе](../TESTING/ANIMA-F1.3b-Verification-Plan-RU.md) **до** candidate. Это проект для утверждения; пороги не выдаются за пройденные.

Главные риски: ошибочный codec dispatch/выбор для empty WorkItem; самостоятельная effect identity при bump VERSION; расхождение counters/normalization; неполный staged prefix; storage выгода ценой чтения всех batches; RAM finalize/reader; downgrade незавершённого codec2; mutable source между чтением и finalize; независимые SQLite и неподтверждённая concurrency. Все включены в proposed protocol. Полное закрытие GAP-12 не заявляется.

| Критерий подготовительного F1.3b.0 | Статус | Основание |
| --- | --- | --- |
| Основа и принятые решения сохранены | PASS | Preflight/tree identity, ссылки на исходные owner verdict |
| Причина/границы роста и потребители установлены | PASS | Реализация, inventory, 12 read-only SQLite и исторические primary artifacts |
| A/B/C/D, форматы, recovery, rollback рассмотрены | PASS | §4–7; versioning/effect identity выделены как решение владельца |
| Методика/сценарии/метрики/предварительные критерии подготовлены | PASS | Связанный verification plan, широкий учёт промежуточных stores |
| Короткие диагностические probes | PASS в описанной области | A2 primary JSON/assertions, A3 check; не production verification |
| Runtime/schema/config/tests/Evidence не изменены | PASS | Новая ветка содержит только документационные изменения; исторические источники read-only |
| Реализация/миграция/candidate acceptance | NOT_RUN | Не разрешены текущим подготовительным заданием |

Рекомендация: владельцу рассмотреть границу C0, отдельный codec при semantic processor@1, explicit opt-in/legacy policy и предложенные критерии. До этого production implementation не начинать. F1.4 и направления A/M/C не начаты. Приёмка документации и последующее архитектурное решение остаются за владельцем.

## 11. Документационные проверки и фиксация

До коммита: `git diff --check`, `.venv/bin/python -B scripts/update_docs.py --check`, `bash scripts/check.sh` — PASS. `tests/test_documentation.py` с `-B -p no:cacheprovider`, отдельным basetemp вне Evidence и новым JUnit — **27 PASS / 0 FAIL / 0 ERROR / 0 SKIP, 9,47 s**. Проверены 260 Markdown pages, локальные ссылки/якоря/достижимость, generated blocks и architecture references, Python/JSON/Bash syntax. Эти результаты относятся к подготовленному документационному diff поверх 7b36cac, не к production candidate.

В Git изменены только два новых проектных документа и существующие документационные входы: README, docs/README, RESEARCH/README, ROADMAP/README и F1 implementation plan, TESTING/README, development, roadmap, system/sleep-and-recovery. Принятые отчёты F0/F1.1/F1.2/F1.3a и исторические TV не переписаны. Изменения runtime/tests/config/contracts отсутствуют; полная регрессия не требуется для этого документационного diff и не повторялась.

После фиксации обязательные static checks повторяются на точном documentation SHA; его идентичность, результаты и связь с исходными implementation subtrees сохраняются отдельно в `finalization.json` нового Evidence каталога. Самоссылка на SHA содержащего этот текст коммита в его теле не создаётся; точный итоговый SHA определяется Git и внешней записью. Архитектурное одобрение владельца по-прежнему требуется до реализации.

## 12. Решение владельца — F1.3b.0_ACCEPTED, 05.12.2026

Владелец утвердил C0, этот проект и связанный verification plan AC-01–AC-11, semantic `deterministic-text@1` с отдельным checkpoint representation 2, explicit opt-in, SQLite schema3, legacy continuation без миграции. Дополнительно утверждён cumulative logical writes guard C≤B при256. Разрешена отдельная реализация F1.3b.1 от `3fbfbbfe2d63c0e89d38df6c0bab62bed01ddf61`; это **не приёмка будущей реализации**. Предыдущие разделы сохраняют состояние на момент подготовки F1.3b.0. [Точный codec contract](../system/sleep-text-checkpoint-codec-2.md) фиксируется перед кодом; результаты реализации регистрируются отдельно.
