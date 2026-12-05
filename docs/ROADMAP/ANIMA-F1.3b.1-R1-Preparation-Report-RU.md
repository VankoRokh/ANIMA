# ANIMA — F1.3b.1-R1: локализация затрат и предложение реализации

**Последующее решение:** владелец утвердил вариантA и observer отдельно (§9). [Реализованный R1-A и его отрицательный preflight](../TESTING/ANIMA-F1.3b.1-R1-Sleep-Validation-Report-RU.md) зарегистрированы отдельно; исходные NOT_APPROVED/READY статусы ниже исторические. Полная серия не допущена, новая owner disposition требуется для продолжения.

Дата: **05.12.2026**. Подготовительный статус: **F1.3b.1-R1_READY_FOR_OWNER_REVIEW**. Реализация R1 и изменение действующего observer **NOT_RUN / NOT_APPROVED**. Технический вердикт C0 остаётся **F1.3b.1_PARTIAL_PERFORMANCE_GATE_FAILED**, AC-06 FAIL. Успешная полная регрессия не является приёмкой C0 или R1.

## 1. Основа и scope

| Идентичность | Значение |
| --- | --- |
| Исходный чистый documentation HEAD | `55324c8a9b965608eba7cce38b901b06cb5d3b05` |
| Изученная/испытанная реализация C0 | `072464ebba0b74a0ad3e1d06b5fcaae0511809b5` |
| Принятая основа F1.3a | `6d5b433473ea1ec52bf864bb551a27d719c0e412` |
| Контроль B основной матрицы | `7b36cacb4715e4a275c9efd9aea31ebab45c4e85` |
| Ветка регистрации | `codex/anima-f1-3b-1-sleep-checkpoint-storage` |

[Канонический отчёт C0 и текущая AC-матрица](../TESTING/ANIMA-F1.3b-Sleep-Checkpoint-Storage-Report-RU.md), [утверждённые критерии](../TESTING/ANIMA-F1.3b-Verification-Plan-RU.md), [codec2](../system/sleep-text-checkpoint-codec-2.md), [принятый проект C0](ANIMA-F1.3b-Design-Report-RU.md) не пересматриваются. Semantic `deterministic-text@1`, schema3, explicit opt-in, legacy compatibility, все checkpoint refs/source/provenance/effect guarantees сохраняются. GAP-12 OPEN; F1.2 AC-03 FAIL, scoped приёмки F1.2/F1.3a и GAP-11/13 сохранены. F1.4 не начат.

Задание разрешает только регистрацию, диагностику и предложение. Production code/tests/config/observer/timeout не изменены,8MiB не запускался. Новые Evidence: `~/ANIMA-Evidence/development-sources/F1.3b.1-R1-preparation-20261205T151918Z/`; scratch/data: `~/ANIMA-Test-Scratch/F1.3b.1-R1-preparation-20261205T151918Z/`. Исторические Evidence сохраняются.

## 2. Полная регрессия C0 зарегистрирована

Run `f13b1-full-c-20261205T125328Z`: exact072464e/tree783217443698b7ae998cb1908266bd7797fd4b3d, checkout before/after clean и совпадает, plan/input/JUnit checksums проверены. A2 COMPLETED/exit0, A3 CONSISTENT/authoritative_final=true/issues=[]. **3906 PASS /0 FAIL /0 ERROR /38 SKIP**;3944 test IDs, все3869 IDs/исходов/skip reasons F1.3a сохранены,75 новых из `tests.test_sleep_staged_text` PASS. Классификация:37 desktop unavailable (31+6 с сохранением исходного регистра сообщения),1 Tk display unavailable; не PASS. JUnit439,626s, A2 terminal440,536s — разные границы. Сведения/75IDs/38SKIPs и SHA-256 первичных файлов — `full-regression-registration.json`.

Это подтверждает доступную headless regression, AC-08/10 в заявленной области. Остальные limitations8MiB/concurrency/desktop/endurance остаются; AC-06 FAIL независим от functional regression. Причина прежнего увеличения suite421,797→535,283s не установлена; текущие439,626s не доказывают её исправление.

## 3. Call graph и измеренная локализация

[Staged adapter](../../anima/sleep/staged_text.py): каждый process/finalize вызывает `_read_prefix`. [Reader](../../anima/sleep/store.py) уже использует `WHERE work_item_id=? ORDER BY sequence,row_id` и cursor, не `fetchall`; в одном read snapshot читает WorkItem/ref и все raw CP/local rows. На каждом row выполняются strict decode CP+batch, envelope validation (с новым initial binding/seed), batch validation, canonical batch encoding/digest и сравнение expected state. Финализация дополнительно собирает fragments и передаёт их прежнему finalizer.

Отдельно [Executor](../../anima/sleep/execution.py) читает latest при каждом run, chunk commit затем читает вставленный row через get_checkpoint, возвращаемый объект Executor игнорирует. Public return и specialized consumers существуют; это не разрешение молча убрать чтение. Full reopen создаёт новый Store/registry/processor/repository; `_initialize`/schema checks выполняются вновь. Default reader/safety/transaction boundaries остаются прежними.

### 3.1. Новые короткие профили неизменённого C0

Run **`f13b1-r1-profile-20261205T151918Z`**, exact072464e,9 fresh изолированных случаев16/64/256×continuous/pause/reopen. CProfile, без state observer, без LLM, seed131, прежние128-character fragments и max_chars256/max_items2. У каждого отдельные DB/Raw. Все9 exit0, exact output oracle и Raw hash invariants выполнены, без timeout. A3 CONSISTENT/authoritative; общий A2 wall22,409s, timeout30s/step/60s plan, RLIMIT_AS1GiB. **Это диагностические профили, не повтор основной acceptance матрицы.**

| Режим | Chunks | CPU, s | Wall, s | `_read_prefix` cumulative wall, s | Strict decode calls | Initial checkpoint calls |
| --- | --- | --- | --- | --- | --- | --- |
| Continuous | 16 | 0,045 | 0,067 | 0,023 | 272 | 171 |
| Continuous | 64 | 0,356 | 0,440 | 0,275 | 4160 | 2211 |
| Continuous | 256 | 4,229 | 4,600 | 3,900 | 65792 | 33411 |
| Pause, same objects | 16 | 0,080 | 0,136 | 0,023 | 272 | 171 |
| Pause, same objects | 64 | 0,463 | 0,699 | 0,248 | 4160 | 2211 |
| Pause, same objects | 256 | 4,906 | 5,834 | 3,948 | 65792 | 33411 |
| Full reopen/chunk | 16 | 0,092 | 0,148 | 0,024 | 272 | 171 |
| Full reopen/chunk | 64 | 0,564 | 0,836 | 0,277 | 4160 | 2211 |
| Full reopen/chunk | 256 | 6,194 | 7,333 | 4,773 | 65792 | 33411 |

Call counts точны для этой схемы: N+1 prefix passes, N(N+1)/2 rows, N(N+1) strict decodes CP+batch. При256 —32896 исторических row validations,33153 envelope validations,33152 batch digests. Initial checkpoint строится33411 раз; canonical_bytes и SHA вызываются66563 раза. Это наблюдается **даже без reopen**: в C0 отсутствует reuse проверенного prefix между calls.

В reopen256 профиле cumulative wall: strict JSON1,215s; envelope validation1,523s (включает initial/seed); initial checkpoint0,753s; batch validation0,540s; batch digest0,841s; canonical_bytes1,026s. **Эти времена перекрываются**, их нельзя складывать или выдавать за независимые CPU доли. Только native SHA primitive self time0,153s: объяснение «всё время уходит в SHA» неверно. Повторный JSON decode создаёт Python objects; стоимость allocations отдельно не измерялась. Decode, binding/field checks и orchestration видны в профиле, но их CPU-доли нельзя извлечь сложением cumulative timings.

| SQL / lifecycle при256 | Continuous | Pause same objects | Full reopen |
| --- | ---: | ---: | ---: |
| sqlite connect calls | 777 | 2313 | 2825 |
| sqlite execute calls | 3357 | 7453 | 9245 |
| commit calls | 258 | 770 | 1026 |
| commit cumulative wall, s | 0,400 | 1,029 | 1,263 |
| get_checkpoint calls /cumulative, s | 256 /0,092 | 256 /0,092 | 256 /0,114 |
| get_latest calls /cumulative, s | 1 /0,0002 | 257 /0,076 | 257 /0,091 |

Store init256calls/0,137s и repository init256/0,094s видны в reopen профиле. Их нельзя считать всей разницей режимов: prefix/SQL timings тоже различаются, одного instrumented случая недостаточно для causal partition. Reopen имеет дополнительные connections/schema checks/commits и теряет instance context. CPU/latency из профиля не сопоставляются напрямую с обычной матрицей: instrumentation и отсутствие observer меняют условия.

### 3.2. Finalize и факты против гипотез

Finalize C0 — один полный prefix pass с collect и затем canonical finalizer. При256 reopen `_finalize`0,034s cumulative, а canonical `_validate_checkpoint` всего0,0023s за257 calls (почти все нормализуют пустой state; один — полный finalize state). Нового основного bottleneck в повторной базовой finalizer validation не найдено. Сохранять прежний algorithm/virtual dispatch безопаснее, чем оптимизировать его ради небольшой части времени. RAM reconstruction/unique/sort по-прежнему O(fragments), большим8MiB profile это не подтверждалось.

**Подтверждено:** лишняя повторная cold/warm history validation; две JSON декодировки на row; повторное построение одинакового binding/seed; дополнительные SQL/durability операции pause/reopen; отдельный observer scan. **Гипотеза:** устранение этих накладных расходов даст AC-06 PASS. Величина выигрыша и достаточность минимального варианта пока UNKNOWN; профиль не доказывает performance будущего candidate.

## 4. Граница доверия и варианты R1

Текущий C0 на каждой границе проверяет все persisted CP/batches. Изменение старого batch/CP при неизменном latest digest должно по-прежнему выявляться до следующей обработки/finalize. Последний digest, metadata ref, row count или file stat сами по себе не свидетельствуют неизменность всей истории. Нельзя считать чужую SQLite запись доверенной лишь потому, что номер latest не изменился.

| Вариант | Работа и выгода | Trust/invalidation/cold reopen | Оценка |
| --- | --- | --- | --- |
| A. Полный pass, меньше избыточной работы | Binding/seed один раз на snapshot; canonical expected-CP byte comparison + strict fallback вместо отдельного CP decode/validation на каждой строке | Все rows/CP/local bytes читаются на каждой границе. Не нужен cache; работает после любого reopen/process restart. Прошлое повреждение выявляется тем же pass | **Рекомендован первым** |
| B. Bounded validated-prefix context + полная byte witness проверка | Старый prefix читается и length-framed хешируется без JSON decode; после exact unchanged-prefix witness переиспользуется компактное typed state, новые rows полностью валидируются | Witness включает порядок, sequence/IDs и CP/local raw values, binding/limits. При mismatch — полный pass в том же read snapshot; на ошибке context отбрасывается. Только один bounded context, без fragments/cache второго canonical store | Жизнеспособное отдельное предложение, но полный cold reopen теряет context и не ускоряется |
| C. Контекст по latest digest/ref/count/mtime | Мало чтения | Не замечает изменение старых rows, если latest сохранён; fresh data_version values разных connections также не являются доказательством | **Отклонить** |
| D. Сессия на постоянном writer connection / immutable generation | Может отслеживать собственные commits и внешние изменения | Нужно доказать token/snapshot/commit races, ownership, все writers, WAL/rollback/reopen. Существующий Store использует fresh connections; потребуются новые lifecycle/transaction границы | Не минимальный R1, отдельная архитектурная граница |
| E. Сохранить trusted prefix index/receipt в DB | Cold reuse без полного pass выглядит привлекательным | Новый persistent trust witness/format/migration, tamper authority, recovery/downgrade. Само хранимое подтверждение тоже может измениться | Вне текущего предложения, schema/codec не менять |

Семантика `PRAGMA data_version` дополнительно сверена с [официальной документацией SQLite](https://www.sqlite.org/pragma.html#pragma_data_version): сравнивать значения имеет смысл на одном connection в разные моменты; собственные commits этого connection значение не меняют. Это не готовый receipt всего prefix для существующей схемы fresh connections.

Для B byte witness — не последний chain digest: он обязан покрывать **все ранее проверенные raw records**. Сначала полная проверка создаёт witness и immutable компактное state. При следующем call проверяется весь прежний prefix на одном snapshot; только после exact witness match разрешён reuse. Изменение binding/limits/WorkItem/DB generation, недостающий/reordered row, unknown/mixed state, failure — invalidation. При открытии другой DB/path или restart context не переносится молча. При fallback нельзя перечитать новое, уже другое SQL состояние: полный pass выполняется в том же snapshot.

B не требует считать собственные append доверенными: новые tail rows всё равно проверяются после фактического commit. Но он сохраняет O(history) чтение/хеширование, добавляет memory lifecycle и усложняет negative cases. Не хранить unbounded map на все WorkItems. Не переносить context через `reopen` посредством глобального cache или дополнительного caller argument **ради прохождения матрицы**: это меняет workload. Непрерывный/warm режим можно измерять отдельно, cold gate остаётся прежним.

## 5. Рекомендуемый минимальный R1-A — проект, не реализовано

1. Сохранить один consistent read snapshot, все нынешние identity/ref/sequence checks и строгую batch validation, включая normalization/counters/codec/limits/provenance binding.
2. Создать typed initial state/binding/seed **один раз на pass**, с прежними type/shape checks. Не строить его заново для каждого CP. Не начинать pass с доверия к caller/latest digest.
3. Декодировать и валидировать **каждый local_result**, вычислить следующий expected state/chain из seed и всех batches в порядке.
4. Для CP строки сравнить её raw canonical representation с `canonical_bytes(expected_state)`. При **точном равенстве** CP уже равен корректному объекту со всеми необходимыми типами/полями; отдельный JSON decode не нужен. Любое отличие — прежний strict decoder, envelope/type checks и exact state comparison. Noncanonical, но допустимый JSON остаётся поддержан через fallback; duplicate keys/NaN/повреждение не принимаются.
5. Обязательно сравнить final expected state с переданным checkpoint и latest/ref. Не пропускать CP rows и не ограничиваться final batch digest. Returned checkpoint и temporary state не становятся aliases, которыми caller может изменить proof.
6. Не трогать generic signatures, dispatch specialized processors, Store commit return, recovery/effects или legacy branch. Finalize по-прежнему собирает один canonical state и вызывает прежний finalizer; current batch normalization остаётся канонической.

Для canonical CP data это потенциально уменьшает **prefix strict JSON calls** при256 с65792 до32896 плюс fallback и переводит repeated initial seed work с O(N²) на O(N) по серии passes. **SQL history reads и batch digest verification остаются**. Более быстрый CPU пока не измерен; не обещать gate PASS. Если безопасный A не достигает критериев, сохранить FAIL и представить результат владельцу, а не автоматически подключать B/D/E.

SQL reader уже streaming и indexed. Проекция только public_id/sequence/CP/local могла бы уменьшить payload metadata, но изменение существующего `checkpoint_read_snapshot` result shape несовместимо с его текущим raw-row API и потенциальными потребителями. В первый R1 оставить метод прежним; при подтверждённой необходимости отдельно добавить специализированную проекцию, не менять старый API молча. Дубли get_checkpoint/get_latest — O(N), против O(N²) strict prefix calls; не расширять пакет до generic Store refactor.

### 5.1. Ограниченная проверка идеи

На сохранённых C0 DB16/64/256 проведена **read-only модель**, не production adapter: все336 CP rows точно равны canonical expected state, вычисленному из batch chain;24 CP counterexamples сравнили current strict acceptance и предложенный fast-path/fallback — совпали. Включены valid noncanonical JSON, duplicate key, malformed JSON, counter/digest/sequence-bool/codec mismatch. `proposal-checks.json` содержит результаты.

Это проверяет premise exact-byte shortcut на сохранённых данных и выбранных контрпримерах, не весь future implementation/corruption surface и не performance. Legacy/new/mixed/fault/reopen/concurrency/finalize integration этой моделью не доказаны. Обработка SQL TEXT/BLOB/Unicode и fallback должна сохранять фактическую текущую acceptance/rejection; нельзя некорректный canonical predicate выдавать за полноценный JSON validator.

## 6. Observer — отдельное предложение

Действующий `sleep-measure-v2.py` **не изменён**. Новый файл `observer-indexed-query-PROPOSED.patch` вне Git — только review patch, не применённая версия. Суть:

```sql
SELECT checkpoint_json
FROM work_item_checkpoints
WHERE work_item_id = ?
ORDER BY sequence DESC, row_id DESC
LIMIT 1;
```

WorkItem ID передаётся явно от существующего item во все calls `measure_state`; не брать global latest. Используется существующий composite index без schema/index changes. Product reader уже scoped/indexed и не нуждается в этом исправлении. Нельзя смешивать observer patch с R1 CPU эффектом.

Read-only проверка на **всех58 сохранённых завершённых DB**: old/new latest payload byte-equal; latest size, M и every-table breakdown точно совпадают с первичными artifacts; все new EXPLAIN plans — indexed SEARCH по work_item_id, без TEMP B-TREE sort. Синтетический multi-WorkItem counterexample показывает, почему global latest неверен для явно выбранного item. Multi-WorkItem пример проверяет только latest selection; он не вводит per-item M вместо утверждённого full fresh-instance accounting. Оригинальные файлы/mtime сохранены;8MiB не запускался и его DB в этой проверке не использовалась.

Процедура после отдельного разрешения: создать новую versioned observer копию и hash; применить только signature/caller binding + query patch; AST/SQL checks; повторить **offline**, не measurement, equality58bases/empty/one/multiple WorkItems/last/ref/Unicode/corrupt JSON cases. Сохранить M/field manifest, latest/history/local/rows/allocation и timing boundaries. На synthetic fresh4/16 B/C выполнить короткий A2/A3 preflight новой версии. Отличие только query не меняет DML/write instrumentation, но wall/cache/process I/O могут измениться — сравнивать будущий baseline/candidate только с одной новой observer версией. Сохранённые snapshots проверяют final states; полная эквивалентность всех transient observations и timing этим не доказывается.

Исходный8MiB timeout сохраняется. Ранее предложенные300s/случай и resource envelope остаются **не утверждёнными и не применёнными**. Сначала owner decision по observer/version/phase diagnostics/budget; затем отдельные fresh paired8MiB runs с тем же physical8388608 bytes и уникальными IDs. Не запускать старую серию повторно, не увеличивать timeout существующих планов, не выводить новый бюджет только из исчезновения sort. Если новая короткая оценка требует изменить60s cap, остановиться до отдельного решения. CPU/RSS8MiB и эффект исправления пока UNKNOWN.

## 7. Предлагаемый план верификации R1

До кода: approval точной границы A, observer отдельно; фиксировать неизменённый [AC-протокол](../TESTING/ANIMA-F1.3b-Verification-Plan-RU.md), criteria section hash, corpus/observer/accounting/timing boundaries. Форматы/semantic version/schema остаются прежними. Никакого implementation candidate в этом задании нет.

| Проверка | Требуемое свидетельство |
| --- | --- |
| Canonical fast path / strict fallback | Точное совпадение success/rejection с C0 на canonical/noncanonical/extra fields/duplicate keys/NaN/type/bool/Unicode/large ints/SQL raw types; валидная структура expected state строится из всех batches, не caller latest |
| Earlier history tampering | Повредить ранний CP/local, оставив latest digest/ref/count прежними; fail до следующей normalization/effect. Также matching latest digest с противоречивым earlier CP, missing/reordered/duplicate sequence и wrong binding |
| Context bounds (только если отдельно выбран B) | Full-prefix raw witness; mismatch/full fallback на том же snapshot; invalidation при exception/source/DB/limits/WorkItem switch/restart; никаких fragments/unbounded maps/global cache |
| Continuous / pause / full reopen | Раздельные workloads, одинаковые данные; полный reopen не сохраняет скрытый validation context. Fresh process restart тоже cold. Без изменения исходного schedule ради gate |
| Resume/finalize | Before/inside/after chunk commit, after-last-before-finalize, repeated resume, exact source/provenance/operation key/receipt; canonical finalizer и legacy path unchanged |
| Sources / specialized processors | Существующие guards/eligibility/dispatch, agent integration, knowledge/anchors, source integrity, no-LLM Runtime; не вводить новые mandatory generic args |
| Main comparative matrix |4/16/64/256×3 fresh B/R1, alternating order, same source seed131 and frequent pause/**full reopen**; отдельно timed/audit. Все M/read/write/hash/CPU/RSS/latency captured, не только decode count |
| Semantic controls | Fresh accepted B как oracle и неизменённый C0 как дополнительный semantic/error oracle. Historical C0 measurements остаются на072464e; диагностические profile times не используются как baseline gates |
| Observer | Отдельная версия/patch/equality proof и одинаковая версия в B/R1. До новой матрицы короткий RED/GREEN4/16, observer accounting/source hashes/A2/A3 |
| Full technical | Exact clean R1 SHA: targeted, full available regression, все test IDs/SKIP diffs, отдельный R-08. Результаты C0 не переносить на R1 |
| Physical1/8MiB | Physical corpus/fragment grouping прежние.8MiB и любое увеличение timeout только после отдельного owner decision, без уменьшения source или повторов старых IDs |

AC-01…AC-11 и guard cumulative logical writes256 C≤B **не меняются**: exact output/provenance/integrity/recovery,0 committed redo, M256≤25%B в каждой паре, affine≤1,05, прежние CPU/RSS/latency gates (20%, отдельный+1ms приB<5ms), legacy/downgrade/effect identity, full regression0FAIL/ERROR с классификацией SKIPs, полный resource accounting и scope. M включает все stores/metadata/новый cache, если он появится; runtime byte cost нельзя скрывать API rename или новым storage.

Будущие повторные **контрольные** B/R1 runs требуют новой утверждённой серии/IDs; текущие завершённые C0 runs не повторяются в подготовке. Нельзя gate сравнивать R1 только с медленным C0 вместо утверждённого B. Warm-case improvement не заменяет cold-reopen gate. Порог/режимы после результатов не менять.

Safety: separate owned processes/data/scratch вне Evidence, проверенные parents/диск/MemAvailable, AS cap где применим, одинаковые instrumentation modes/timeout. Fault/integrity/source mismatch, timeout/resource stop или failed preflight — сохранить результаты и остановить соответствующий rollout; не отключать guards. Long matrix/full regression после clean R1 commit — owner standalone с одной проверенной командой. Сейчас runnable R1/8MiB план **не подготовлен**, поскольку реализации и разрешения нет.

## 8. Готовность подготовки и решение владельца

| Результат | Статус |
| --- | --- |
| Full C0 regression/JUnit/A3/75new/38SKIP зарегистрированы | PASS |
| Локализация SQL/JSON/seed/digest/reopen/finalize/observer с отдельными Evidence | PASS в описанной диагностической области |
| Варианты/границы доверия/invalidation/earlier corruption рассмотрены | PASS |
| Минимальное предложение A и точная observer patch подготовлены | PASS как проект; не implementation PASS |
| Протокол R1 сохраняет прежние gates и full-reopen workload | PASS как план |
| Product/observer/criteria/timeout/исторические Evidence не изменены;8MiB/F1.4 не запускались | PASS |
| Производительность и работоспособность R1 | NOT_RUN |

**F1.3b.1-R1_READY_FOR_OWNER_REVIEW** относится только к готовности предложения. Рекомендуется утвердить сначала узкий A без долгоживущего cache и observer fix отдельной частью; если approval имеет иные границы, не расширять реализацию автоматически. Ни это предложение, ни full C0 regression не являются scoped acceptance C0. Остановиться до утверждения реализации владельцем.

Документационная фиксация: `tests/test_documentation.py` — **27 PASS /0 FAIL/ERROR/SKIP,7,84s**, с отдельным заранее существующим scratch parent вне Evidence; обязательные diff/generated/static checks повторяются на финальном docs SHA. Результаты, production/tree equality и SHA регистрации сохраняются в `finalization.json` нового Evidence каталога; прежняя regression не приписывается документационному коммиту.

## 9. Последующее решение владельца — 05.12.2026

Владелец утвердил **вариант A** и **отдельное исправление observer** от documentation `fea82c16dab3cf6b40c333cc9adcb329798e0a50`. Разрешена ветка `codex/anima-f1-3b-1-r1`, реализация per-pass binding/seed + canonical CP comparison/strict fallback без persistent cache. Semantic@1/codec2/schema3/finalizer/generic interfaces/transaction boundaries неизменны. Все75 C0 tests сохраняются; acceptance baseline B7b36cac, C0oracle072464e. До полной серии обязателен ограниченный B/C0/R1 preflight16/64/256 отдельно continuous/pause/full reopen, timed/instrumented и одна observer версия. Если ресурсное превышение существенно сохраняется — остановиться для owner decision, не подключать B/D/E.8MiB не разрешены, timeout/envelope/AC не меняются. Это разрешение реализации, не приёмка R1 и не отмена C0 AC-06 FAIL; статусы подготовки выше исторические.
