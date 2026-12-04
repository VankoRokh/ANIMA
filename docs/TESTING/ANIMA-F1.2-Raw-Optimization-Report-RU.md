# ANIMA — F1.2: устранение повторной материализации Raw в association

**Решение владельца от 04.12.2026:** **`F1.2_ACCEPTED_SCOPED`** для snapshot `debf47ea7d9105ee23d8f56f6c05aa2c8e7fb0bf` с известным отклонением AC-03. [Полная запись решения и границы](#15-решение-владельца-по-f12-04122026). AC-03 остаётся **FAIL**, исторический технический статус — `F1.2_PARTIAL_PERFORMANCE_GATE_FAILED`, GAP-13 — **OPEN / частично адресован**. Приёмка владельцем не изменяет критерии и фактические результаты.

**Историческая техническая оценка до приёмки владельцем (регистрация на 22bc586):**

**Дата:**04.12.2026. **Итоговый технический статус:** `F1.2_PARTIAL_PERFORMANCE_GATE_FAILED`. Полная регрессия исправленного `debf47ea7d9105ee23d8f56f6c05aa2c8e7fb0bf`: **3808 PASS / 0 FAIL / 0 ERROR / 38 SKIP**, интеграционная регрессия устранена в заявленной headless-области. Все36 повторных performance cases R1 завершены и зарегистрированы. **AC-03 FAIL:**2048/1 median ingestion55.0977s >70%×76.2701s=53.38907s (ratio0.722402); остальные AC PASS. Пороги сохранены, отрицательный результат представлен владельцу для отдельного решения; полный PASS/окончательная приёмка F1.2 не объявляются.

Разделы1–9 сохраняют исходное решение, первую матрицу/отрицательную регрессию bc885b8 и диагностику/короткие испытания R1. Окончательная регистрация/сравнение/AC — разделы10–14; последующая приёмка владельцем — раздел15. Старые результаты относятся к своим SHA; документационный commit не подменяет проверенные snapshots. Повторных испытаний при этой регистрации не проводилось.

## 1. Исходное состояние и решение владельца

Фактический начальный HEAD/upstream `b63fa1800550f9002c1e436585d0bbe7b10a2b65`, CLEAN, `codex/anima-f1-0-readiness`. До реализации установлено: anima/labs/scripts/tests/config идентичны испытанному F1.1 baseline `23ccf241a490874b7a5d68c650b9610e881784b9` (и соответствующим F0 implementation trees). Ветка F1.0/F1.1 сохранена наb63fa18; от неё создана отдельная `codex/anima-f1-2-raw-association`, история/freezes/tags не переписаны.

**Отдельное решение владельца04.12.2026:** в ответ на проверку явной приёмки владелец подтвердил: «F1.1 принят; допуск F1.2 подтверждён». Это owner acceptance в заявленной области F1.1 и разрешение текущего ограниченного задания, отдельно от прежнего технического F1.1_BASELINE_COMPLETE_FOR_OWNER_REVIEW; не приёмка F1.2. Запись также добавлена к [F1.1 baseline](../RESEARCH/ANIMA-F1.1-Baseline-Report-RU.md), его цифры/verdict не переписаны.

**Первоначальный implementation candidate:** `bc885b8ba4867c8dc761e7f7d16cf11beb6019c4`. Точный clean checkout `/home/vanko/Projects/ANIMA-F1.2-candidate-bc885b8-20261204T165143Z` сохранён для самостоятельных испытаний. Control checkout на23ccf24 — `/home/vanko/Projects/ANIMA-F1.1-baseline-20261204T132823Z`. Итоговый документационный SHA — отдельный commit/receipt; тесты bc885b8 ему автоматически не приписываются.

Новые Evidence: `/home/vanko/ANIMA-Evidence/development-sources/F1.2/20261204T165143Z/` (далее F1.2 Evidence). preflight.json содержит исходные SHA/tree/branch/upstream, ресурсы/UID и owner decision; F1.2.0-decision.json и equivalence-obligations.json сохранены **до** изменения кода. Первичные runs — новые каталоги ~/ANIMA-Evidence/runs/f12-*. Scratch/data — `/home/vanko/ANIMA-Test-Scratch/F1.2/20261204T165143Z/`, вне Evidence и Git; parents созданы заранее.

## 2. Call graph и выбор F1.2.0

`EventLog.write → Coordinator.process → _require_raw_event → BEGIN IMMEDIATE/ledger claim → MemoryProcessor.process_event → _candidate_memories → _best_candidate/_score_candidate → writer freshness checks → effects/finalized`. Admission находится до SQLite lock, association после lock/candidate lookup; между ними возможны ожидание и изменение Raw/Memory. Отдельной общей Raw+SQLite транзакции нет.

Guard уже получает **все** Raw records после полного LF/schema/duplicate validation, затем сравнивает полный Event с исходным ID. Association нужны исходные records candidate Memory: anchors, declared signatures/identity conflicts, session/time gap, exact source IDs. Summary/Knowledge не заменяют это содержимое; порядок кандидатов/scoring/tie-break и writer stale-source checks должны остаться.

| Вариант | Оценка | Решение |
| --- | --- | --- |
|A: validated representation одного call |Убирает повторный JSON parse; требуется действительная проверка всего источника на прежней association boundary, не mtime/size cache |Выбран с byte SHA verification и legacy fallback |
|B: existing EventRetrieval/provenance source lookup |Уже есть полезные ID/locator APIs, но _stack не содержит index; source fanout может бытьN, sync/reopen проверяет полный accepted prefix, новые write boundaries |Не выбран для этого минимального пакета; индекс/provenance не активируются/не меняются |
|C: streaming JSON на каждом association |Уменьшает удерживаемые records, но повторяет Python parse/validation; early-return без проверки посторонних строк ослабил бы guard |Не выбран как основной CPU вариант; не исключён для иных будущих задач |

[Исторический H5.3–H5.5/H1.3 контекст](../RESEARCH/ANIMA-F1.1-Baseline-Report-RU.md#8-исторические-основания-доступ-к-уровням-и-техническое-чтение) сохраняется. Entity SQL shortcut H5.3c уже реализован; не внедрён повторно. PROCESSOR_VERSION1.0 — прежний namespace; Raw/Knowledge/Entity authority, finalized ownership, confirmed Evidence и rollback contracts не меняются. Semantic selection Knowledge/Memory/Raw вне scope.

## 3. Выбранная реализация

1. `EventLog.load_events` сохраняет default result/list и все проверки. Private optional `_digest` собирает SHA-256 **из тех же UTF-8 строк до strip**, включая blank/CRLF. Это CPU hashing уже прочитанных bytes, не дополнительный проход. Невалидный/оборванный/duplicate Raw не создаёт validated view.
2. `_require_raw_event` остаётся отдельным полным guard и equality check; возвращает private `_ValidatedRawRead` (ID→фактический record +digest+same EventLog/path) для текущего processing call.
3. На **прежней** association source-read boundary, после candidate lookup, весь текущий файл хешируется потоково блоками≤1MiB. Только same EventLog/path и совпадение физического digest разрешают reuse. Metadata-only cache нет.
4. При любом несовпадении/path mismatch/отсутствии источника берётся исходный полный load/validation route. Valid append/edit виден scoring; посторонняя порча/duplicate/torn source продолжает вызывать отказ. SHA equality опирается на ту же криптографическую предпосылку, что существующий index digest.
5. View хранится только в локальных переменных call; не на Coordinator/Processor, не в persistent store/общем cache. Return/error/rollback завершает срок использования; retry заново проходит guard. Во время SQLite lock wait map удерживается в RAM и затем физически проверяется — это ресурсный риск при множестве конкурентных calls, aggregate bound не введён.
6. Direct MemoryProcessor и прежние selection overrides сохраняют legacy read route. Оптимизация относится к стандартному Coordinator/MemoryProcessor. Один из профилей extension/subclass может остаться с2N loads; это явно не оптимизированная область.

Между чтением и использованием, как прежде, нет atomic isolation от noncooperative Raw writers. Новый hash pass сохраняет вторую проверку source bytes, включая изменения при lock wait, но не даёт обещаний о power-loss/hostile concurrent writers. Формат/схема/доверенная source boundary/владелец данных не менялись; нового canonical storage нет.

**Перемещённая работа раскрыта:** прежниеN−1 association Python materializations замененыN−1 полными **потоковыми SHA byte passes**. Logical Raw read bytes не сокращены. Guard дополнительно строит единственный lookup по уже распарсенным records; это учтено в guard/total timing. Structural load counter не выдаётся за устранение полного byte reading/O(N) проверки или закрытие GAP-13.

| Файл | Изменение |
| --- | --- |
|[event_log.py](../../anima/memory/event_log.py) |Private digest collection/read view/streaming physical verification; существующая validation logic сохранена |
|[event_processing.py](../../anima/memory/event_processing.py) |Возврат и call-local передача validated guard result; ledger/recovery algorithms не переписаны |
|[processor.py](../../anima/memory/processor.py) |Reuse/fallback источников; selection/scoring/tie-break/writer preflight неизменны; legacy `_best_candidate`/direct calls проверены; несовместимость `process_event` override установлена и исправлена в R1 (§8) |
|`labs/v02_h5_scaling_diagnostics.py` |Только forwarding optional args/kwargs в прежних observer wrappers; не новый benchmark framework |
|[test_f12_raw_association.py](../../tests/test_f12_raw_association.py) |18 новых tests semantic state/structural count/mutation/fail-closed/lifetime/direct route |

## 4. Эквивалентность и целевые проверки

Новые tests сравнивают decisions/candidate IDs/reasons, content, source links/relations и ledger с legacy association route на1/8 streams (UUID seed131; только ledger wall timestamps исключены). Проверены invalid unrelated row **до** claim, valid append/same-size middle edit с восстановленнымmtime **между** guard и association, duplicate/torn/unrelated corruption/deletion, rollback+fresh retry, replay, exact UTF-8/CRLF/blank SHA, direct route. Existing suites дополнительно покрывают совместные Coordinator claims, stale Memory/source after merge (R6/R7), finalized ownership, H4 Entity/anchor, H5.3c, H5.5 Knowledge/Evidence, index altered-prefix/partial/reopen и provenance/no-LLM.

| Проверка | Snapshot/область | Факт |
| --- | --- | --- |
|Первая короткая выборка |b63+manifest рабочего implementation tree |35 PASS/0 FAIL/ERROR/SKIP,1.56s; source hashes/JUnit сохранены |
|Расширенная выборка до commit |working tree |182 PASS/1 FAIL/0 ERROR/SKIP,8.04s. Единственный release gate отказал из-за dirty checkout; его критерий не менялся |
|Чистый candidate A2 targeted |bc885b8 |183 PASS/0 FAIL/ERROR/SKIP; включает прежний отказавший clean-tree gate |
|External semantic probes |23cc vsbc885,1/8 streams,32Events с injected rollback/retry/replay/recover |Полные decisions/SQLite/provenance/Raw bytes совпали; fixed UUID sequence, игнорируются только ledger started_at/finished_at |
|Final observer v2 preflight |23cc vsbc885,128Events×1/8 |Полные нормализованные decisions/content/source links/relations/ledger+Raw SHA совпали; A3 CONSISTENT/authoritative |
|Штатный отдельный R-08 |bc885b8,clean release gate128 |FUNCTIONAL_GATE_PASS, report p957.936ms<100, peak SELF34408KiB<262144; sources/Identity/index accounted |

Исходный1 FAIL сохранён в targeted.log/xml/json и targeted-diagnosis.json: это реальный отрицательный запуск на неподходящем dirty checkout, не новый функциональный дефект и не PASS. После commit выполнена та же выборка на clean SHA. Подготовка ещё остановила запуск на двух неверно угаданных filenames (до тестов) и на import path внешнего prepare script (до создания plans); исправления/отказы сохранены в отдельных diagnosis JSON, tests/критерии не менялись.

Последующие короткие runtime проверки после commit исполнялись через штатный A2/A3; исходные working-tree проверки выше сохранены отдельно. `f12-preflight-b/c-20261204T165143Z` и `f12-observer-v2-b/c-20261204T165143Z` CONSISTENT/authoritative. Generic UNKNOWN сохраняется; инженерные R-08/semantic assertions оценены отдельно. Нет LLM, рабочего пользовательского экземпляра, разрушительных user-data испытаний.

## 5. Предварительный performance effect — не приёмочная матрица

Финальный observer v2 одинаков по bytes/checksum на baseline иcandidate, переиспользует штатный measure_case. По **одному pilot** на128/1 и128/8; на момент этих pilots repeats1–3/512/2048 отсутствовали (завершённая матрица ниже). Эти числа не подтверждают AC-03…AC-07.

| streams | ingest B→C s | process p95 B→C ms | CPU B→C s | peak KiB B→C | loader calls B→C | association SHA calls C |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | 0.9599→0.7244 | 9.7707→7.1996 | 0.8299→0.6028 | 29164→28800 | 256→129 | 127 |
| 8 | 1.7505→1.3451 | 19.698→12.758 | 1.6137→1.2136 | 28580→28972 | 256→129 | 127 |

Для1 stream ingestion−24.5%, для8−23.2% в этих single pilots. Logical full-load+SHA bytes с первым recovery одинаковы:4925144/4958422B (1/8). Candidate guard-feed hash использует уже прочитанные bytes; association SHA создаёт полноценный второй byte pass. Source helper отдельно сохраняет SHA calls/bytes/ms, index-prefix hashing/batch/locator/index sync=0 (маршрут не использует index); index_bytes=null, не выдуманный0.

Observer v2 сохраняет semantic readback для **каждого** будущего размера, а не только count. Технические Memory UUID нормализуются по creation Event ID, Relation IDs по row_id; wall ledger started_at/finished_at отдельно классифицированы. Source timestamps/decision/candidate choices/content/links сохраняются. Дополнительный readback вне ingestion timing, decision append — внутри общего observer обоих вариантов.

Закрытый storage дополнительно наблюдается после выхода каждого Raw worker одинаковым storage_receipt_v2.py: логические размеры файлов (st_size)/SHA всех regular files (Raw/Memory, index если появится), с SHA binding к plan/raw artifact и source snapshot. Четыре128 preflight instances подтвердили доступность метода, native primary не менялись. Sidecars сохраняет owner-execution-v4/; они вне A3 inventory самого run и имеют собственный checksum в outer receipt. Это отдельный внешний read/hash после worker, вне его ingestion/CPU timing, не физический I/O wear.

Case SELF CPU/peak берутся после readback/сравнительных recoveries, до serialization artifact; CPU excludes imports/output dump. A2 duration включает их. Primary logical read metric отделён от3 repeat-recovery loads и auxiliary final Raw SHA/export; logical_all_case_raw_read_bytes учитывает и их. Никакие полные чтения не спрятаны за новым именем.

Observer/import set отличается от старого F1.1 probe (например, не импортирует Sleep); исторический F1.1 baseline сохраняется, прямое изменение RSS/CPU между разными observers не причинный эффект. Полная серия использует **новый matched baseline control** с тем же observer/нормализацией/seed/corpus/environment. Nested timings не складывать; host noise/page cache/GC и сбор readback влияют на результаты. Новые controls не подменяют исторические anchors удобными числами.

## 6. Регистрация первоначальных 36 измерений на bc885b8

Активный immutable manifest — F1.2 Evidence/`owner-series-v2.json`, результаты — `owner-execution-v4/`. Проверены **все36** `f12-raw-{b|c}-{N}-{streams}-r{1|2|3}-20261204T165143Z-v2`: COMPLETED, PROCESS_EXIT, exit0, без signals/таймаутов/termination reason, artifacts полны. Baseline B=`23ccf241a490874b7a5d68c650b9610e881784b9`, C=`bc885b8ba4867c8dc761e7f7d16cf11beb6019c4`; checkout before/after clean/exact SHA/tree; plan/input/artifact/stdout/stderr hashes проверены. Все36 A3 CONSISTENT/authoritative, issues=[]; generic UNKNOWN сохранён. Initial v1 plans остались superseded/PREPARED и не смешиваются с v2.

18 пар совпали по corpus/Raw SHA и **полному нормализованному содержанию** decisions, candidate/reasons, Memory, relations/source links, provenance и finalized ledger. Исключены только ledger wall timestamps и документированно нормализованы технические UUID; исходные Event IDs/timestamps сохранены. Каждый случай имеет собственный исходный data path/процесс/seed131. Все sources учтены, cross-group mixing/extra fragments=0. Это эквивалентность данного синтетического corpus, не доказательство отсутствия агентной регрессии (§7).

Полные rows/36 независимых repeats и SHA/tree/corpus/параметры: R1 Evidence/`old-series-rows.json`; min/median/max — `old-series-statistics.json`; A2/A3 bindings — `old-A2-A3-verification.json`. R1 Evidence: `/home/vanko/ANIMA-Evidence/development-sources/F1.2/R1-20261204T181305Z/`. Первичные JSON и closed-storage outer receipts сохранены отдельно, их bytes/hashes перепроверены. Размеры storage — длины файлов, не физический I/O и не выделенные filesystem blocks.

### Медианы и разброс: median [min;max], по3 повтора

B/C ниже — только23cc/bc885, **не исправленный debf47e**. Через → показаны B→C.

| N/streams | Ingestion, s B→C | p95, ms B→C | p99, ms B→C | SELF CPU, s B→C | peak SELF RSS, KiB B→C |
| --- | --- | --- | --- | --- | --- |
| 128/1 | 0.8113 [0.7606;0.8617] → 0.6758 [0.6658;0.6829] | 8.4806 [7.8385;10.2441] → 6.7313 [6.3243;6.8161] | 9.0172 [8.4815;11.2727] → 7.1285 [6.9020;7.3169] | 0.6709 [0.6305;0.7292] → 0.5429 [0.5425;0.5596] | 29044.0000 [29020.0000;29128.0000] → 29028.0000 [28828.0000;29076.0000] |
| 128/8 | 1.4414 [1.3945;1.4574] → 1.3213 [1.3144;1.3676] | 13.4452 [13.0618;13.4620] → 11.9220 [11.7734;13.9027] | 13.6286 [13.3350;13.7517] → 12.0766 [12.0670;14.9555] | 1.2804 [1.2277;1.2894] → 1.1691 [1.1578;1.2032] | 29036.0000 [29036.0000;29156.0000] → 28872.0000 [28848.0000;29128.0000] |
| 512/1 | 6.4768 [6.4523;6.5974] → 4.6620 [4.5828;4.6689] | 20.0764 [19.7916;20.1389] → 13.6925 [13.4080;13.9136] | 21.0031 [20.6364;21.0354] → 14.7607 [14.3563;17.0392] | 5.7655 [5.7595;5.8589] → 3.9901 [3.9028;4.0019] | 31256.0000 [31220.0000;31492.0000] → 31316.0000 [31224.0000;31556.0000] |
| 512/8 | 8.9460 [8.6461;9.0713] → 7.2176 [6.9101;7.4979] | 24.5695 [24.4620;35.2699] → 18.2305 [17.4514;19.5345] | 25.3726 [25.2837;37.2332] → 18.9052 [18.5369;22.8169] | 8.1827 [7.8504;8.3112] → 6.4500 [6.1375;6.8131] | 31504.0000 [31284.0000;31736.0000] → 31380.0000 [31368.0000;31444.0000] |
| 2048/1 | 75.7513 [72.5906;76.1151] → 49.9078 [49.0204;50.2712] | 66.1496 [61.5199;66.1942] → 42.8222 [41.3981;43.3731] | 69.7631 [68.7827;77.8384] → 46.0351 [44.5321;47.0071] | 72.5910 [69.4140;72.6483] → 46.8000 [45.8977;47.1535] | 41908.0000 [41724.0000;41908.0000] → 41552.0000 [41400.0000;41712.0000] |
| 2048/8 | 83.5306 [80.6244;84.2981] → 58.1113 [57.7516;60.7013] | 69.3823 [69.1947;70.9114] → 46.6516 [45.9681;47.5888] | 74.8640 [72.3985;80.4302] → 49.5615 [48.4931;60.9976] | 79.7188 [77.3585;80.3387] → 54.9280 [54.3940;57.4897] | 41284.0000 [41212.0000;41380.0000] → 41860.0000 [41432.0000;42020.0000] |

### Все36 исходных повторов

Полное содержимое observers/callers/Raw SHA и метрики, не поместившиеся в таблицу, остаются в перечисленных primary JSON; вложенные timings не складываются.

| N/streams | B/C | repeat | ingest s | p95 ms | p99 ms | CPU s | peak KiB | ingestion loads | logical bytes с first recovery |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 128/1 | B | 1 | 0.8617 | 10.2441 | 11.2727 | 0.7292 | 29128 | 256 | 4925144 |
| 128/1 | B | 2 | 0.8113 | 8.4806 | 9.0172 | 0.6709 | 29020 | 256 | 4925144 |
| 128/1 | B | 3 | 0.7606 | 7.8385 | 8.4815 | 0.6305 | 29044 | 256 | 4925144 |
| 128/1 | C | 1 | 0.6758 | 6.7313 | 7.3169 | 0.5425 | 28828 | 129 | 4925144 |
| 128/1 | C | 2 | 0.6658 | 6.3243 | 6.9020 | 0.5429 | 29028 | 129 | 4925144 |
| 128/1 | C | 3 | 0.6829 | 6.8161 | 7.1285 | 0.5596 | 29076 | 129 | 4925144 |
| 128/8 | B | 1 | 1.4574 | 13.4452 | 13.7517 | 1.2894 | 29036 | 256 | 4958422 |
| 128/8 | B | 2 | 1.4414 | 13.4620 | 13.6286 | 1.2804 | 29036 | 256 | 4958422 |
| 128/8 | B | 3 | 1.3945 | 13.0618 | 13.3350 | 1.2277 | 29156 | 256 | 4958422 |
| 128/8 | C | 1 | 1.3676 | 13.9027 | 14.9555 | 1.2032 | 28872 | 129 | 4958422 |
| 128/8 | C | 2 | 1.3144 | 11.7734 | 12.0670 | 1.1578 | 28848 | 129 | 4958422 |
| 128/8 | C | 3 | 1.3213 | 11.9220 | 12.0766 | 1.1691 | 29128 | 129 | 4958422 |
| 512/1 | B | 1 | 6.5974 | 20.1389 | 21.0031 | 5.8589 | 31220 | 1024 | 77897432 |
| 512/1 | B | 2 | 6.4768 | 20.0764 | 21.0354 | 5.7595 | 31256 | 1024 | 77897432 |
| 512/1 | B | 3 | 6.4523 | 19.7916 | 20.6364 | 5.7655 | 31492 | 1024 | 77897432 |
| 512/1 | C | 1 | 4.5828 | 13.4080 | 14.7607 | 3.9028 | 31224 | 513 | 77897432 |
| 512/1 | C | 2 | 4.6620 | 13.9136 | 17.0392 | 3.9901 | 31316 | 513 | 77897432 |
| 512/1 | C | 3 | 4.6689 | 13.6925 | 14.3563 | 4.0019 | 31556 | 513 | 77897432 |
| 512/8 | B | 1 | 8.9460 | 24.5695 | 25.2837 | 8.1827 | 31736 | 1024 | 78423766 |
| 512/8 | B | 2 | 8.6461 | 24.4620 | 25.3726 | 7.8504 | 31504 | 1024 | 78423766 |
| 512/8 | B | 3 | 9.0713 | 35.2699 | 37.2332 | 8.3112 | 31284 | 1024 | 78423766 |
| 512/8 | C | 1 | 7.2176 | 18.2305 | 18.9052 | 6.4500 | 31444 | 513 | 78423766 |
| 512/8 | C | 2 | 6.9101 | 17.4514 | 18.5369 | 6.1375 | 31380 | 513 | 78423766 |
| 512/8 | C | 3 | 7.4979 | 19.5345 | 22.8169 | 6.8131 | 31368 | 513 | 78423766 |
| 2048/1 | B | 1 | 75.7513 | 66.1496 | 77.8384 | 72.5910 | 41724 | 4096 | 1242726104 |
| 2048/1 | B | 2 | 72.5906 | 61.5199 | 68.7827 | 69.4140 | 41908 | 4096 | 1242726104 |
| 2048/1 | B | 3 | 76.1151 | 66.1942 | 69.7631 | 72.6483 | 41908 | 4096 | 1242726104 |
| 2048/1 | C | 1 | 50.2712 | 43.3731 | 47.0071 | 47.1535 | 41400 | 2049 | 1242726104 |
| 2048/1 | C | 2 | 49.0204 | 42.8222 | 46.0351 | 45.8977 | 41552 | 2049 | 1242726104 |
| 2048/1 | C | 3 | 49.9078 | 41.3981 | 44.5321 | 46.8000 | 41712 | 2049 | 1242726104 |
| 2048/8 | B | 1 | 83.5306 | 69.1947 | 72.3985 | 80.3387 | 41284 | 4096 | 1251122902 |
| 2048/8 | B | 2 | 80.6244 | 69.3823 | 74.8640 | 77.3585 | 41212 | 4096 | 1251122902 |
| 2048/8 | B | 3 | 84.2981 | 70.9114 | 80.4302 | 79.7188 | 41380 | 4096 | 1251122902 |
| 2048/8 | C | 1 | 58.1113 | 45.9681 | 48.4931 | 54.9280 | 42020 | 2049 | 1251122902 |
| 2048/8 | C | 2 | 60.7013 | 47.5888 | 60.9976 | 57.4897 | 41432 | 2049 | 1251122902 |
| 2048/8 | C | 3 | 57.7516 | 46.6516 | 49.5615 | 54.3940 | 41860 | 2049 | 1251122902 |

### Дополнительные стоимости, медианы B→C

| N/streams | p50/max ms | throughput events/s | cold stack open ms | first recovery ms | repeated recovery p50 ms | closed storage bytes |
| --- | --- | --- | --- | --- | --- | --- |
| 128/1 | 5.8366→5.0956 / 11.1306→7.5511 | 157.7810→189.4150 | 4.7893→5.3122 | 5.4749→5.5756 | 5.3665→5.4050 | 316416.0000→316416.0000 |
| 128/8 | 11.3846→10.5416 / 13.6822→12.2171 | 88.8010→96.8750 | 5.3615→4.7468 | 5.5501→5.5105 | 5.4525→5.4003 | 328960.0000→328960.0000 |
| 512/1 | 12.6325→8.9900 / 22.5207→17.8488 | 79.0510→109.8250 | 4.7922→4.7228 | 16.4688→16.5253 | 16.1978→16.1788 | 606208.0000→606208.0000 |
| 512/8 | 16.6829→14.0466 / 26.1746→23.2423 | 57.2320→70.9370 | 4.8226→4.4349 | 16.4675→16.3343 | 16.1025→15.8212 | 615424.0000→615424.0000 |
| 2048/1 | 37.4487→24.3900 / 87.1596→67.8707 | 27.0360→41.0360 | 14.0725→13.8120 | 60.6779→61.4645 | 57.4595→60.5622 | 1769472.0000→1769472.0000 |
| 2048/8 | 39.2986→28.6359 / 99.1148→73.0999 | 24.5180→35.2430 | 13.6875→14.0282 | 60.4830→60.0617 | 57.7276→57.8840 | 1789952.0000→1794048.0000 |

Структурно для всех18 C: guard=N, initial empty load=1, association Python loads=0, streaming full-source SHA=N−1. Итого ingestion N+1 против2N у B (включая пустую инициализацию); first recovery — отдельное полное чтение. Повторные recoveries/auxiliary Raw export учтены отдельно в `logical_all_case_raw_read_bytes`. Полный byte work **не сокращён**: SHA читает те же association bytes; guard digest feed повторно не читает файл. Index prefix hashing, sync, locator/batch calls=0, index отсутствует (index_bytes=null). Стоимость prefix в EventRetrieval не оптимизирована. Source mutation fallback сохраняет прежний полный load и его цену.

### AC-02…AC-07 первоначального candidate

Ratios — C median / matched B median; peak — max C / max B (что также ограничивает каждый repeat). Порог не менялся после результата.

| N/streams | ingest ratio | p95 ratio | p99 ratio | CPU ratio | peak ratio | ingest paired wins |
| --- | --- | --- | --- | --- | --- | --- |
| 128/1 | 0.832984 | 0.793729 | 0.790545 | 0.809218 | 0.998215 | 3/3 |
| 128/8 | 0.916678 | 0.886710 | 0.886122 | 0.913061 | 0.999040 | 3/3 |
| 512/1 | 0.719800 | 0.682020 | 0.702787 | 0.692059 | 1.002032 | 3/3 |
| 512/8 | 0.806796 | 0.741997 | 0.745103 | 0.788254 | 0.990799 | 3/3 |
| 2048/1 | 0.658838 | 0.647354 | 0.659877 | 0.644708 | 0.995323 | 3/3 |
| 2048/8 | 0.695689 | 0.672385 | 0.662020 | 0.689022 | 1.015466 | 3/3 |

При2048 снижение ingestion34.12%/30.43%, p9535.26%/32.76%, CPU35.53%/31.10% (1/8 streams) относительно свежего B. При2048/8 ingest ratio0.695689, запас до0.70 всего0.004311; точность одного прогона не гарантируется. Исторические F1.1 anchors83.0586/93.9722s, p9571.7815/81.4786ms, CPU80.0759/90.8142s сохранены: C также проходит цели58.1410/65.7805s,50.2470/57.0350ms,64.0607/72.6513s. Все small/tail/RSS thresholds проходят и против исторического reference, расчёты — `old-performance-gates.json`; разные observer/import sets ограничивают причинное сравнение CPU/RSS с историей. Свежий matched control является основным сравнением; удобный знаменатель не выбирался. Host noise/GC/page cache остаются смешивающими факторами, это инструментированные component measurements, не service SLO/универсальный закон масштабирования.

## 7. Первоначальная полная регрессия: отрицательный результат сохранён

`f12-full-c-20261204T165143Z`, snapshot bc885b8, whole pytest: **3798 PASS,4 FAIL,0 ERROR,38 SKIP**,3840 IDs; A2 COMPLETED/PROCESS_EXIT **exit1**, wall419.0907s, JUnit418.304s; A3 CONSISTENT/authoritative. COMPLETED и целостный A3 не означают PASS. Состав baseline3822+18 F1.2 IDs,0 удалённых. Все4 FAIL — `tests/test_agent_memory_integration.py`, TypeError unexpected keyword `_raw_view`:

- `test_agent_memory_integration_replay_does_not_duplicate_event_or_memory`;
- `test_agent_memory_processor_keeps_non_result_agent_events_out_of_memory`;
- `test_multi_step_agent_run_becomes_one_bounded_self_episode_with_full_provenance`;
- `test_recovery_adopts_published_agent_events_and_builds_missing_episode`.

Все38 SKIP классифицированы по первичному JUnit/-rs:31 `desktop unavailable`,6 `Desktop unavailable`,1 `Tk display unavailable`. Это отсутствие desktop/Tk в headless окружении, не PASS; полный desktop coverage не заявлен. Поимённые причины остаются в primary XML и stdout; `old-full-regression.json` сохраняет сводку/точные failure messages. Прежний инфраструктурный scratch/Evidence conflict не повторился: scratch вне Evidence, JUnit/A3 полны, signals/timeouts/errors нет. Первичные stdout/XML прочитаны и сохранены, их hashes входят в `old-primary-manifest-before.json`.

## 8. R1: воспроизведение, первопричина, минимальное исправление

Входной HEAD/upstream `bd7ea40859668572e1a67d7c902cd961be67679e`, CLEAN; implementation trees совпадали сbc885b8. Ветка `codex/anima-f1-2-raw-association` сохранена, F1.0/F1.1 и freezes не переписаны. R1 preflight/manifest — новая Evidence directory выше. Baseline/fixed processes принадлежат UID1000, Python3.14.4/pytest9.1.1/SQLite3.46.1/Linux x86_64;8 logical CPU, около14.9GiB RAM, до прогона MemAvailable около9GiB; disk/headroom проверяются штатным recipe. Рабочих пользовательских экземпляров/LLM нет.

| Воспроизведение тех же4 тестов | SHA | PASS/FAIL/ERROR/SKIP | A2 wall | A3 |
| --- | --- | --- | --- | --- |
| f12r1-repro-b-20261204T181305Z |23ccf241a490874b7a5d68c650b9610e881784b9 |4/0/0/0 |1.2559s |CONSISTENT/authoritative |
| f12r1-repro-c-20261204T181305Z |bc885b8ba4867c8dc761e7f7d16cf11beb6019c4 |0/4/0/0 |1.4353s |CONSISTENT/authoritative; exit1 |

**Общий продуктовый дефект:** Coordinator после полного `_require_raw_event` безусловно передал private `_raw_view` в polymorphic `process_event`. Базовый MemoryProcessor принимает новый аргумент, специализированный `AgentExperienceMemoryProcessor` имеет прежнюю допустимую сигнатуру `(event,*,connection=None,trace_result=True)` и отвергает его **до входа в тело обработчика**. Его non-result skip, сбор/композиция агентного эпизода, source links и recovery поэтому не выполняются. Изменения EventLog/full validation и `_best_candidate` не являются непосредственной причиной: их данные не доходят до специализированного обработчика. Прежняя проверка совместимости `_best_candidate` не покрывала `process_event`. Старый целевой набор не включал агентный модуль — пробел coverage, не дефект тестов.

Это имеет фактические последствия для Memory/recovery, а не только интерфейсное исключение: read-only осмотр disposable SQLite после4 воспроизведений показал baseline по1Memory/5source links, candidate по0/0. Ledger содержит failed с тем жеTypeError; при recovery non-results adopted/skipped, terminal agent.result failed, эпизод не построен. Опубликованный Raw сохранён, SQLite effects откатились. Полные counts/ledger/error rows — `causal-diagnosis.json`. Исправлять опубликованные Event IDs или менять ожидаемые эпизоды не требовалось.

**Исправленный implementation SHA:** `debf47ea7d9105ee23d8f56f6c05aa2c8e7fb0bf`. Единственное изменение runtime — [Coordinator](../../anima/memory/event_processing.py): private view передаётся только bound method с известной исходной базовой реализацией `MemoryProcessor.process_event` (фиксированная function identity); наследующий её subclass сохраняет fast path. Переопределения и instance/class wrappers получают ровно прежние аргументы. Нет introspection договора по названию параметра, catch-TypeError/retry или persistent cache: исключение после effects не переисполняется. Source guard остаётся отдельным/полным **до** выбора dispatch и finalized replay. Обёртки сохраняют legacy path с его полной стоимостью; здесь ускорение не обещается.

EventLog, MemoryProcessor, агентный процессор, scoring/tie-breaking, namespaces/PROCESSOR_VERSION, source authority, ledger/rollback/recovery algorithms не изменены относительноbc885. Нет новой схемы/формата/контракта доверия. Изменены только `anima/memory/event_processing.py` и новый [tests/test_f12_r1_processor_dispatch.py](../../tests/test_f12_r1_processor_dispatch.py) (6 cases). Все прежние тесты, включая18 F1.2 и агентные4, неизменны. Новые контрпримеры проверяют legacy override, instance/class wrapper, inherited fast path, TypeError после effect без повторного вызова+rollback/retry, unrelated Raw corruption до specialized dispatch.

## 9. R1: выполненные короткие проверки точного debf47e

Clean checkout `/home/vanko/Projects/ANIMA-F1.2-R1-debf47e-20261204T181305Z` сохранён. Все runtime проверки после фиксации SHA выполнены через прежний A2/A3, checkout before/after clean/exact; scratch `/home/vanko/ANIMA-Test-Scratch/F1.2/R1-20261204T181305Z/`, вне Evidence. Release gate использует штатный isolated TemporaryDirectory в /tmp. Прежняя scratch/symlink защита не менялась.

| Проверка | Результат |
| --- | --- |
| Precommit smoke |28PASS:4 agent+18 F1.2+6 R1; рабочее дерево, отдельно от clean-SHA результатов |
| f12r1-targeted-20261204T181305Z |**193PASS/0FAIL/ERROR/SKIP**, JUnit12.240s, step12.556s. Полный прежний21-suite набор183cases + весь агентный модуль4 +6R1; все18 F1.2 включены |
| Отдельный R-08 в том жеrun |FUNCTIONAL_GATE_PASS,128reports,0LLM calls, p95**7.211ms**<100ms, peak**34792KiB**<262144; source_links ALL_ACCOUNTED, Identity/reopen/index accounted; step2.552s |
| A2/A3 targeted и8 bridges |COMPLETED/exit0, CONSISTENT/authoritative; первичные artifacts полны |
| Collection-only наdebf47e |3846 IDs = старые3840+ровно6 R1,0 removed; это не исполнение полной регрессии |

Короткое сравнение `f12r1-bridge-{c|r}-{128|512}-{1|8}-20261204T181305Z`: c=старыйbc885, r=исправленныйdebf47e, поодному fresh процессу на каждую сторону/размер, порядок C/R при1stream иR/C при8streams; immutable probe-v2/observer те же, seed131, workload/corpus/Raw SHA совпали. **Восемь cases,0error/timeout**. В каждой паре совпадают полные normalized decisions/Memory/source/provenance/ledger и byte accounting. Полные loads129/513, SHA127/511; regression частной view передачи в стандартном пути не обнаружена.

| N/streams | ingest C→R s | p95 C→R ms | CPU C→R s | peak KiB C→R |
| --- | --- | --- | --- | --- |
| 128/1 | 0.8268→0.8203 | 9.4090→8.5581 | 0.7099→0.7014 | 29004→29240 |
| 128/8 | 1.4717→1.4448 | 14.0651→14.0350 | 1.3403→1.3178 | 29008→29004 |
| 512/1 | 5.8071→5.1273 | 18.8365→13.9239 | 5.1945→4.4682 | 31448→31528 |
| 512/8 | 8.2632→7.4430 | 23.3996→19.3247 | 7.5408→6.8051 | 31300→31508 |

Это single-repeat **C/R**, не B/R performance acceptance; улучшение отдельных timings не приписывается dispatch fix. Host variation существенна; median/2048 thresholds здесь не проверены. `short-verification.json`, `bridge-comparison.json` и отдельные bridge storage receipts сохраняют первичные bindings. R-08 поле performance_status=MEASURED_NOT_SLO_GATED сохранено, accepted R-08 thresholds проверены отдельно.

Сохранены также два отказа подготовки/анализа R1: native A2 отверг TMPDIR вне environment allowlist **до создания run**; v2 использует штатный /tmp без изменения guards. Первая наивная JUnit→pytest конверсия неправильно преобразовала4 unittest class IDs; исправлена по сохранённой collection без rerun, новых/удалённых тестов она не создавала. Это не скрытые runtime PASS/FAIL. Исходные scripts/refusal notes не перезаписаны.

## 10. Окончательная регистрация полной регрессии R1

Фактический входной HEAD/upstream `2ef4b91ae177e05671f1b495b47c775a92c4d1e2`, ветка `codex/anima-f1-2-raw-association`, CLEAN. Все implementation subtrees anima/labs/scripts/tests/config совпали с испытанным `debf47ea7d9105ee23d8f56f6c05aa2c8e7fb0bf`. Эта регистрация меняет только документацию, без runtime/tests/config/contracts. История F0/F1.0/F1.1/старого candidate сохранена.

Первичные `plan.json`, `terminal.json`, stdout/stderr, JUnit XML и A3 run `f12r1-full-c-20261204T181305Z` проверены непосредственно. Snapshot SHA **debf47e**, tree `43b40cac3b40d1573081f50206d56df5c409be3e`, checkout before/after clean/exact. A2 COMPLETED / PROCESS_EXIT / **exit0**, нет signal/timeout/termination reason. A3 CONSISTENT/authoritative, issues=[], required artifacts доступны, hashes bindings совпадают. Generic UNKNOWN в native receipt не переименован в автоматический PASS; инженерный verdict ниже основан на первичном JUnit/измерениях.

| Полная регрессия | Implementation SHA | PASS | FAIL | ERROR | SKIP | test IDs | A2 wall s | JUnit suite s |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| f12-full-c-20261204T165143Z |bc885b8ba4867c8dc761e7f7d16cf11beb6019c4 |3798 |4 |0 |38 |3840 |419.0907 |418.304 |
| f12r1-full-c-20261204T181305Z |debf47ea7d9105ee23d8f56f6c05aa2c8e7fb0bf |3808 |0 |0 |38 |3846 |422.7017 |421.797 |

Все3840прежних test IDs сохранены; изменились ровно4 исхода FAILURE→PASS из агентного модуля (§7–8), иных изменений исходов среди прежних IDs нет. Добавлены ровно6R1 tests, всеPASS, удалённых0. Транзитивно сохранены **все3822 исходных F1.1 IDs**,24добавленных =18F1.2+6R1; git diff baseline→debf47e меняет tests только добавлением этих двух файлов, существующие тесты/ожидания не изменены. JUnit IDs (включая unittest классы) совпадают с сохранённой collection-fixed.json, не только с общим счётчиком.

**Все4 ранее неуспешных теста** `test_agent_memory_integration_replay_does_not_duplicate_event_or_memory`, `test_agent_memory_processor_keeps_non_result_agent_events_out_of_memory`, `test_multi_step_agent_run_becomes_one_bounded_self_episode_with_full_provenance`, `test_recovery_adopts_published_agent_events_and_builds_missing_episode` теперь PASS. Таким образом устранение дефекта dispatch подтверждено полной доступной регрессией, включая фактическое формирование эпизода, source links/provenance, replay и recovery; старый4FAIL verdict не переписан.

### Классификация всех38 SKIP

Причины из primary XML/stdout:31 `desktop unavailable`,6 `Desktop unavailable`,1 `Tk display unavailable`. Поимённый набор и причины **совпадают** с первой регрессией; новых skips0. Все относятся к отсутствию desktop/Tk в headless окружении, не являются PASS.

| Модуль tests/ | SKIP | Ограничение |
| --- | --- | --- |
| test_dev_console_audit_refinement.py | 2 | desktop/Tk недоступен |
| test_dev_console_execution.py | 1 | desktop/Tk недоступен |
| test_dev_console_interactions.py | 1 | desktop/Tk недоступен |
| test_dev_console_native.py | 4 | desktop/Tk недоступен |
| test_dev_console_packaging.py | 2 | desktop/Tk недоступен |
| test_dev_console_popup_gesture.py | 2 | desktop/Tk недоступен |
| test_dev_console_reporting.py | 1 | desktop/Tk недоступен |
| test_dev_console_visual.py | 19 | desktop/Tk недоступен |
| test_dev_console_workflows.py | 6 | desktop/Tk недоступен |

`full-regression.json` новой регистрации сохраняет все38IDs/точные причины,4изменения исходов/6добавлений и suite durations; `test-identity.json` — соответствие исходным3822/3840IDs и git diff тестов. Полный desktop coverage не подтверждён. Scratch вне Evidence; прежнего scratch/symlink конфликта нет, primary JUnit/A3 целостны. Headless результат не удостоверяет GUI, LLM, длительную устойчивость или аппаратный power-loss.

## 11. Регистрация всех36 повторных performance cases R1

Manifest R1 Evidence/`owner-series-v2.json` и `owner-execution-R1/{01…37}-receipt.json`/storage/summary проверены. Все36 `f12r1-raw-{b|c}-{128|512|2048}-{1|8}-r{1|2|3}-20261204T181305Z` завершены COMPLETED/PROCESS_EXIT/exit0,0ошибок/таймаутов/signals; A3 CONSISTENT/authoritative, artifacts/stdout/stderr полны. Baseline B1=`23ccf241a490874b7a5d68c650b9610e881784b9`, candidate R=`debf47ea7d9105ee23d8f56f6c05aa2c8e7fb0bf`. Внутри старого manifest метка c обозначает R, а не bc885b8. Snapshot/tree/checkout clean before/after, plan/input/observer/Raw artifact/closed-storage hashes перепроверены. Сумма A2 wall36cases942.5847s; это не ingestion time и не elapsed всего owner workflow.

Условия прежние: seed131,128/512/2048×1/8×3fresh repeats с отдельным процессом/исходным экземпляром, порядок B1,C1,C2,B2,B3,C3 внутри группы. Общие immutable observer-scaling.py/raw-probe-v2.py и corpus/params одинаковы в обеих сериях; Linux x86_64/Python3.14.4/pytest9.1.1, noLLM. Scratch/data вне Evidence, штатные guards/stop rules сохранены; resources={} не принудительный governor. Измерения инструментированные, вложенные timings не складываются; logical byte work не physical disk I/O. Closed storage receipts описывают длины regular files/SHA после выхода worker, не фактический объём записи/allocated blocks.

Регистрация: `/home/vanko/ANIMA-Evidence/development-sources/F1.2/final-registration-R1-20261204T185832Z/` (далее Final Evidence). `all-series-rows.json` содержит все72raw rows с точными SHA/corpus/параметрами/receipts, `statistics.json` — значения3повторов/median/min/max для каждой метрики, `A2-A3-verification.json` —74проверенных run (обе36-case серии и2полные регрессии), `primary-manifest-before.json` — hashes неизменяемых первичных/outer receipt файлов. Исторические F1.1 данные/первый36-case набор/отрицательная полная регрессия сохранены отдельно. A3 проверялся штатным check=True, первичные Evidence не перезаписывались.

### 11.1. Медианы и разброс повторной матрицы: median [min;max]

В каждой ячейке **B1→R**,3 независимых повтора на сторону. Никакие outliers/repeats не исключены.

| N/streams | Ingestion s B1→R | p95 ms B1→R | p99 ms B1→R | SELF CPU s B1→R | peak SELF RSS KiB B1→R |
| --- | --- | --- | --- | --- | --- |
| 128/1 | 0.8597 [0.8187;0.8891] → 0.7237 [0.6926;0.7784] | 9.0212 [8.3715;9.6990] → 6.8727 [6.8345;9.8566] | 10.9923 [8.7277;11.0336] → 7.2764 [7.1139;11.4265] | 0.7446 [0.7030;0.7744] → 0.6139 [0.5925;0.6608] | 29048.0000 [29036.0000;29108.0000] → 29232.0000 [29164.0000;29328.0000] |
| 128/8 | 1.5285 [1.4403;1.6393] → 1.3801 [1.3459;1.3902] | 18.2348 [12.9201;19.1628] → 12.9417 [12.1838;13.2768] | 20.1537 [17.1444;20.3810] → 15.2367 [13.4010;16.3977] | 1.3884 [1.3013;1.5023] → 1.2407 [1.2141;1.2562] | 29044.0000 [29040.0000;29064.0000] → 29292.0000 [29016.0000;29392.0000] |
| 512/1 | 7.2485 [6.9760;7.5382] → 5.5699 [5.4933;5.7714] | 22.4330 [20.8097;24.1378] → 17.4028 [16.4740;17.6752] | 26.9487 [24.0849;29.4388] → 22.1796 [20.3743;22.6208] | 6.5322 [6.3499;6.8596] → 4.9187 [4.8503;5.1258] | 31168.0000 [31112.0000;31168.0000] → 31276.0000 [31192.0000;31276.0000] |
| 512/8 | 9.1359 [8.9961;9.7002] → 7.4084 [7.3500;7.5632] | 25.0548 [23.9011;25.4754] → 18.8829 [18.4357;19.3265] | 26.1166 [24.6345;32.1626] → 19.6402 [19.0465;20.2879] | 8.3904 [8.2624;8.9738] → 6.6481 [6.6190;6.8049] | 31496.0000 [31320.0000;31524.0000] → 31524.0000 [31464.0000;31568.0000] |
| 2048/1 | 76.2701 [75.9234;86.7236] → 55.0977 [49.2320;57.7231] | 66.3478 [66.2095;78.7348] → 44.9760 [40.2847;51.5186] | 70.9461 [70.1609;99.7501] → 52.9579 [43.0268;63.8173] | 73.0213 [72.7599;83.6857] → 52.1091 [46.0931;54.8437] | 41976.0000 [41748.0000;42300.0000] → 40860.0000 [40776.0000;40952.0000] |
| 2048/8 | 84.3900 [83.4117;84.4101] → 57.6456 [57.6078;58.3645] | 70.0331 [66.8727;71.6468] → 45.0685 [44.3152;46.2795] | 74.4432 [72.4289;76.1982] → 47.5309 [46.7849;49.4516] | 80.1826 [79.4499;81.0834] → 54.3482 [54.3460;55.0788] | 41388.0000 [41356.0000;41712.0000] → 40720.0000 [40580.0000;41032.0000] |

### 11.2. Все36 повторных случаев

B1=23cc в R1серии, R=debf47e. Logical bytes включают первый recovery;3повторных recovery и вспомогательный final Raw SHA/export учитываются отдельно в primary `logical_all_case_raw_read_bytes` (они также равны в сопоставленных вариантах).

| N/streams | SHA profile | repeat | ingest s | p95 ms | p99 ms | CPU s | peak KiB | ingestion loads | logical bytes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 128/1 | B1 | 1 | 0.8891 | 9.0212 | 11.0336 | 0.7744 | 29036 | 256 | 4925144 |
| 128/1 | B1 | 2 | 0.8187 | 8.3715 | 8.7277 | 0.7030 | 29048 | 256 | 4925144 |
| 128/1 | B1 | 3 | 0.8597 | 9.6990 | 10.9923 | 0.7446 | 29108 | 256 | 4925144 |
| 128/1 | R | 1 | 0.7784 | 9.8566 | 11.4265 | 0.6608 | 29164 | 129 | 4925144 |
| 128/1 | R | 2 | 0.7237 | 6.8345 | 7.1139 | 0.6139 | 29232 | 129 | 4925144 |
| 128/1 | R | 3 | 0.6926 | 6.8727 | 7.2764 | 0.5925 | 29328 | 129 | 4925144 |
| 128/8 | B1 | 1 | 1.6393 | 18.2348 | 20.1537 | 1.5023 | 29064 | 256 | 4958422 |
| 128/8 | B1 | 2 | 1.5285 | 19.1628 | 20.3810 | 1.3884 | 29044 | 256 | 4958422 |
| 128/8 | B1 | 3 | 1.4403 | 12.9201 | 17.1444 | 1.3013 | 29040 | 256 | 4958422 |
| 128/8 | R | 1 | 1.3801 | 12.9417 | 16.3977 | 1.2407 | 29392 | 129 | 4958422 |
| 128/8 | R | 2 | 1.3902 | 12.1838 | 15.2367 | 1.2562 | 29016 | 129 | 4958422 |
| 128/8 | R | 3 | 1.3459 | 13.2768 | 13.4010 | 1.2141 | 29292 | 129 | 4958422 |
| 512/1 | B1 | 1 | 6.9760 | 22.4330 | 26.9487 | 6.3499 | 31168 | 1024 | 77897432 |
| 512/1 | B1 | 2 | 7.2485 | 20.8097 | 24.0849 | 6.5322 | 31168 | 1024 | 77897432 |
| 512/1 | B1 | 3 | 7.5382 | 24.1378 | 29.4388 | 6.8596 | 31112 | 1024 | 77897432 |
| 512/1 | R | 1 | 5.7714 | 16.4740 | 20.3743 | 5.1258 | 31276 | 513 | 77897432 |
| 512/1 | R | 2 | 5.5699 | 17.6752 | 22.6208 | 4.9187 | 31276 | 513 | 77897432 |
| 512/1 | R | 3 | 5.4933 | 17.4028 | 22.1796 | 4.8503 | 31192 | 513 | 77897432 |
| 512/8 | B1 | 1 | 8.9961 | 23.9011 | 24.6345 | 8.2624 | 31496 | 1024 | 78423766 |
| 512/8 | B1 | 2 | 9.7002 | 25.4754 | 32.1626 | 8.9738 | 31320 | 1024 | 78423766 |
| 512/8 | B1 | 3 | 9.1359 | 25.0548 | 26.1166 | 8.3904 | 31524 | 1024 | 78423766 |
| 512/8 | R | 1 | 7.4084 | 18.4357 | 19.0465 | 6.6481 | 31464 | 513 | 78423766 |
| 512/8 | R | 2 | 7.5632 | 18.8829 | 19.6402 | 6.8049 | 31568 | 513 | 78423766 |
| 512/8 | R | 3 | 7.3500 | 19.3265 | 20.2879 | 6.6190 | 31524 | 513 | 78423766 |
| 2048/1 | B1 | 1 | 86.7236 | 78.7348 | 99.7501 | 83.6857 | 41976 | 4096 | 1242726104 |
| 2048/1 | B1 | 2 | 76.2701 | 66.3478 | 70.9461 | 73.0213 | 41748 | 4096 | 1242726104 |
| 2048/1 | B1 | 3 | 75.9234 | 66.2095 | 70.1609 | 72.7599 | 42300 | 4096 | 1242726104 |
| 2048/1 | R | 1 | 57.7231 | 51.5186 | 63.8173 | 54.8437 | 40952 | 2049 | 1242726104 |
| 2048/1 | R | 2 | 55.0977 | 44.9760 | 52.9579 | 52.1091 | 40860 | 2049 | 1242726104 |
| 2048/1 | R | 3 | 49.2320 | 40.2847 | 43.0268 | 46.0931 | 40776 | 2049 | 1242726104 |
| 2048/8 | B1 | 1 | 84.3900 | 66.8727 | 72.4289 | 81.0834 | 41356 | 4096 | 1251122902 |
| 2048/8 | B1 | 2 | 83.4117 | 70.0331 | 74.4432 | 79.4499 | 41712 | 4096 | 1251122902 |
| 2048/8 | B1 | 3 | 84.4101 | 71.6468 | 76.1982 | 80.1826 | 41388 | 4096 | 1251122902 |
| 2048/8 | R | 1 | 57.6078 | 45.0685 | 47.5309 | 54.3460 | 41032 | 2049 | 1251122902 |
| 2048/8 | R | 2 | 57.6456 | 44.3152 | 46.7849 | 54.3482 | 40580 | 2049 | 1251122902 |
| 2048/8 | R | 3 | 58.3645 | 46.2795 | 49.4516 | 55.0788 | 40720 | 2049 | 1251122902 |

### 11.3. Полнота источников, структурное улучшение и дополнительные стоимости

Во всех18парных R1 сравнениях совпали полные normalized decisions (create/update/candidate/reasons), Memory content, relations, source IDs/links/provenance и finalized ledger; не только итоговый count. Across обеих серий все4rows одного N/streams/repeat также совпали по semantic/corpus/Raw SHA/логическим bytes. UUID нормализованы по прежним правилам, только ledger started_at/finished_at игнорируются; source timestamps сохранены. Все source links учтены, false mixing/extra fragments=0. Эти результаты относятся к данному corpus; специальные integrity/recovery контрпримеры отдельно покрыты193targeted и полной регрессией.

В B1 ingestion guard=N, association loads=N−1, initial empty load=1:2N. В R guard=N, association Python loads=0, initial empty=1:**N+1** во всех18cases. Native full-source SHA=N−1, количество/bytes раскрыты ниже; guard digest feed обрабатывает уже прочитанные bytes без ещё одного чтения. First recovery отдельно1full read; repeat recovery ещё3; не включаются в ingestion counter. Logical source bytes B1/R **равны**, поскольку SHA заменил parse, сохранив byte pass. Ни один полный проход не скрыт новым API. Index prefix hashing/index sync/locator/batch calls=0, index отсутствует (null); это не оптимизация затрат EventRetrieval prefix validation.

Ниже медианы **B1→R**; SHA bytes/ms относятся только к R, совпадают с удалёнными association full-load bytes соответствующего B1. Размеры storage и Raw — полезные постоянные данные, а не утечка.

| N/streams | process p50/max ms B1→R | throughput events/s B1→R | Raw bytes | SHA passes / bytes R | SHA ms R | closed storage bytes B1→R |
| --- | --- | --- | --- | --- | --- | --- |
| 128/1 | 6.2579→5.4162 / 12.0334→9.4560 | 148.8970→176.8630 | 37888 | 127 / 2443480 | 9.4356 | 316416→316416 |
| 128/8 | 11.7907→10.7213 / 20.9558→15.8380 | 83.7420→92.7470 | 38144 | 127 / 2459990 | 10.1802 | 328960→328960 |
| 512/1 | 14.1477→9.5472 / 33.1527→26.4842 | 70.6350→91.9230 | 151552 | 511 / 38872792 | 113.7756 | 606208→606208 |
| 512/8 | 17.7870→14.7330 / 30.9751→20.6157 | 56.0430→69.1110 | 152576 | 511 / 39135446 | 100.5432 | 615424→615424 |
| 2048/1 | 37.5650→25.8874 / 109.7047→78.2838 | 26.8520→37.1700 | 606208 | 2047 / 621059800 | 1482.1213 | 1769472→1769472 |
| 2048/8 | 41.1866→28.5664 / 100.4140→52.0259 | 24.2680→35.5270 | 610304 | 2047 / 625256150 | 1375.5213 | 1785856→1789952 |

| N/streams | cold stack open ms B1→R | first recovery ms B1→R | repeat recovery p50 ms B1→R |
| --- | --- | --- | --- |
| 128/1 | 5.3197→4.4664 | 5.8853→6.2865 | 5.8503→5.9799 |
| 128/8 | 4.7499→4.3734 | 5.2567→5.5195 | 5.2050→5.4300 |
| 512/1 | 10.0094→4.6454 | 17.0594→16.7682 | 16.2743→16.3541 |
| 512/8 | 4.4162→4.3696 | 16.5283→16.5669 | 15.8746→16.1525 |
| 2048/1 | 16.0104→16.9009 | 60.9235→58.6790 | 57.2225→57.1311 |
| 2048/8 | 16.8457→13.0306 | 55.3047→58.1754 | 53.7801→57.5785 |

Все сравнения содержимого/байтов — `pair-equivalence.json`. RSS/CPU относятся к worker SELF (CPU после readback/recovery, до serialization; excludes imports), а не aggregate host/process-tree resource limit. Полные min/max всех дополнительных метрик — `statistics.json`; bytes не являются physical I/O/write amplification. NoLLM, desktop/длительные сценарии не запускались.

## 12. Сопоставление трёх SHA и неизменные performance gates

Разделение серий: H — исторический F1.1 baseline23cc (другой observer/import set); B0 — matched23cc перед первым candidate; C — первыйbc885b8; B1 — свежий matched23cc повторной R1серии; R — исправленныйdebf47e. Одинаковый SHA двух B controls не делает их одним измерением. Основные причинные comparisons C/B0 и R/B1, не C/R между разными временами host. Исторические anchors сохранены, не выбираются как удобная замена текущему control.

### 12.1. Median ingestion s: история и обе парные серии

| N/streams | H F1.1 /23cc | B0 /23cc | C /bc885b8 | B1 /23cc | R /debf47e |
| --- | --- | --- | --- | --- | --- |
| 128/1 | 0.9090 | 0.8113 | 0.6758 | 0.8597 | 0.7237 |
| 128/8 | 1.5878 | 1.4414 | 1.3213 | 1.5285 | 1.3801 |
| 512/1 | 6.8142 | 6.4768 | 4.6620 | 7.2485 | 5.5699 |
| 512/8 | 9.6728 | 8.9460 | 7.2176 | 9.1359 | 7.4084 |
| 2048/1 | 83.0586 | 75.7513 | 49.9078 | 76.2701 | 55.0977 |
| 2048/8 | 93.9722 | 83.5306 | 58.1113 | 84.3900 | 57.6456 |

### 12.2. 2048 events: median latency/CPU/RSS по snapshots

RSS ниже median, max дляAC-07 проверяется отдельно.

| streams | Серия / SHA | p95 ms | p99 ms | SELF CPU s | peak RSS KiB median |
| --- | --- | --- | --- | --- | --- |
| 1 | H /23cc | 71.7815 | 85.3413 | 80.0759 | 41100 |
| 1 | B0 /23cc | 66.1496 | 69.7631 | 72.5910 | 41908.0000 |
| 1 | C /bc885b8 | 42.8222 | 46.0351 | 46.8000 | 41552.0000 |
| 1 | B1 /23cc | 66.3478 | 70.9461 | 73.0213 | 41976.0000 |
| 1 | R /debf47e | 44.9760 | 52.9579 | 52.1091 | 40860.0000 |
| 8 | H /23cc | 81.4786 | 96.4191 | 90.8142 | 41236 |
| 8 | B0 /23cc | 69.3823 | 74.8640 | 79.7188 | 41284.0000 |
| 8 | C /bc885b8 | 46.6516 | 49.5615 | 54.9280 | 41860.0000 |
| 8 | B1 /23cc | 70.0331 | 74.4432 | 80.1826 | 41388.0000 |
| 8 | R /debf47e | 45.0685 | 47.5309 | 54.3482 | 40720.0000 |

### 12.3. R/B1 ratios, paired improvements и критерии

Пороги исходного задания неизменны:2048ingestion/p95≤0.70,CPU≤0.80;128/512ingestion/p95 иp99всехгрупп≤1.20; каждыйRpeakRSS≤1.20×maxB1 группы; ingestion improvement≥2/3 на2048. Ratios считаются по медианам, не median индивидуальных ratios и не среднему. На2048 CPU thresholds только; более высокие small-case CPU ratios не подменяют его область. Первоначальные C/B0 gates (§6) сохранены как PASS дляbc885b8 и не переносятся наR.

| N/streams | ingest R/B1 | p95 R/B1 | p99 R/B1 | CPU R/B1 | maxRpeak/maxB1peak | paired ingest wins | ingestion gate |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 128/1 | 0.841805 | 0.761839 | 0.661954 | 0.824440 | 1.007558 | 3/3 | PASS |
| 128/8 | 0.902911 | 0.709725 | 0.756025 | 0.893604 | 1.011285 | 3/3 | PASS |
| 512/1 | 0.768421 | 0.775768 | 0.823030 | 0.753003 | 1.003465 | 3/3 | PASS |
| 512/8 | 0.810911 | 0.753664 | 0.752020 | 0.792346 | 1.001396 | 3/3 | PASS |
| 2048/1 | 0.722402 | 0.677882 | 0.746453 | 0.713615 | 0.968132 | 3/3 | **FAIL** |
| 2048/8 | 0.683086 | 0.643531 | 0.638485 | 0.677805 | 0.983698 | 3/3 | PASS |

**AC-03 FAIL на2048/1:**55.0977s >0.70×76.2701s=**53.38907s**; превышение1.70863s (3.20% над целевым пределом), ratio**0.722402** вместо≤0.70. Все3paired repeats быстрееbaseline, но это не заменяет median criterion. При2048/8 ratio0.683086≤0.70, PASS. На2048 p950.677882/0.643531, CPU0.713615/0.677805 проходят; small/tails/RSS во всех группах проходят. ДляRSS проверен максимум всех3candidate repeats против1.2×max соответствующегоB1, не только median.

Исторические абсолютные цели выполняются:2048 R55.0977/57.6456s≤58.1410/65.7805s, p9544.9760/45.0685ms≤50.2470/57.0350ms, CPU52.1091/54.3482s≤64.0607/72.6513s. Всеsmall/tail/RSS критерии против H также проходят (`performance-gates.json` содержит historical ratios). **Расхождение historical PASS / matched FAIL не скрыто и не переопределено:** по заранее зафиксированной методике нельзя объявить полныйPASS по одному удобному reference, поэтому AC-03 итоговоFAIL.

На2048/1 старыйC49.9078s→R55.0977s (+10.40%), но это разные серии: B0 median75.7513→B1 76.2701s; B1 range75.9234…86.7236, R49.2320…57.7231s. Порядок/host/load/GC/page cache наблюдались неполно,3повтора не изолируют стоимость dispatch fix от вариации окружения; причина замедления **не установлена**. Удалять первый повтор, сравнивать лучший R с худшим B, менять порог или повторять доPASS оснований нет. Результат зарегистрирован отрицательно; нового замера/оптимизации в этом задании нет.

## 13. Полная итоговая матрица AC-01…AC-11

Статусы относятся к заявленной области и точному implementation candidate, отдельно от owner acceptance. Новый документационный коммит содержит регистрацию результатов, а не повторное исполнение runtime/tests.

| ID | Старый bc885b8 | Исправленный debf47e | Подтверждающее основание |
| --- | --- | --- | --- |
| AC-01 корректность | FAIL | PASS | 3808 PASS, 0 FAIL/ERROR; 4 агентные ошибки исправлены. Все 18 четырёхсторонних сравнений corpus совпали по decisions, Memory, source/provenance и ledger; integrity/recovery контрпримеры целевого и полного наборов прошли |
| AC-02 структура | PASS | PASS | Все 18 R cases: N+1 ingestion loaders вместо 2N, association Python loads=0. SHA=N−1 раскрыт; guard/first/repeated recovery не смешаны |
| AC-03 ingestion | PASS | **FAIL** | 2048/1: median 55.0977 > 53.38907s, R/B1=0.722402 > 0.70; 2048/8 PASS (0.683086). Paired wins 3/3 в обеих группах; historical PASS не заменяет fresh FAIL |
| AC-04 latency | PASS | PASS | На 2048 p95 ratios 0.677882/0.643531 ≤ 0.70; исторические абсолютные цели также выполнены |
| AC-05 CPU | PASS | PASS | На 2048 median SELF CPU ratios 0.713615/0.677805 ≤ 0.80 |
| AC-06 малые нагрузки/хвосты | PASS | PASS | На 128/512 median ingestion/p95 и median p99 всех групп ≤ 1.20 B1; min/max и все 3 повтора опубликованы |
| AC-07 память | PASS | PASS | Каждый R peak ≤ 1.2×max B1; max ratios по 6 группам ≤ 1.011286; Raw/storage/SHA costs раскрыты |
| AC-08 прежние контракты/R-08 | FAIL | PASS | Отдельный R-08 на debf47e: FUNCTIONAL_GATE_PASS, p95 7.211ms < 100, RSS 34792KiB < 262144. Прежние 193 targeted и полный набор source/identity/provenance/rollback/recovery прошли; source authority/версии не менялись |
| AC-09 техническая регрессия | FAIL | PASS | Точный debf47e: 3808 PASS / 0 FAIL / 0 ERROR / 38 классифицированных headless SKIP. Все 3840 прежних IDs сохранены, 6 R1 добавлены и прошли, удалённых 0; все 3822 baseline IDs также сохранены |
| AC-10 Evidence | PASS | PASS | Все 74 A2/A3 runs/bindings/closed-storage/primary hashes проверены; точные SHA/corpus/seed/params/repeats сохранены; исторические и отрицательные Evidence неизменны |
| AC-11 scope | PASS | PASS | Эта регистрация меняет только документацию; runtime/tests/config/contracts/пороги неизменны, другие пакеты не начаты |

## 14. Итоговый статус, ограничения GAP-13 и передача

*Историческая запись технической регистрации на 22bc586 до последующего решения владельца (§15). Её verdict и ограничения сохраняются.*

**`F1.2_PARTIAL_PERFORMANCE_GATE_FAILED`**: интеграционная регрессия устранена, техническая корректность и структурный эффект подтверждены в заявленной headless/corpus области, но обязательный AC-03 не выполнен для 2048/1. F1.2 полностью выполненным или принятым не объявляется. Все подготовленные 37 R1 plans теперь **COMPLETED и зарегистрированы**; прежний handoff 2ef4b91/команда остаются историей Git/Evidence, повторно запускать завершённые run IDs нельзя. Новых испытаний для этой регистрации не требуется. Отрицательный gate представлен владельцу для отдельного решения о дальнейшей работе, без автоматического исправления, ослабления критериев или перехода к F1.3.

**GAP-13 OPEN / частично адресован:** убраны N−1 повторных Python-materializations association в стандартном Coordinator route. Admission/full-source SHA/recovery и прочие callers по-прежнему зависят от объёма истории; total logical bytes не уменьшены. Prefix validation EventRetrieval не оптимизирована, locator/batch/index route не использован. Legacy specialized/wrapped processors сохраняют прежний путь и его цену. Map на call/SQLite wait, SHA buffer 1MiB, mutation fallback, раздельные Raw/SQLite transactions и noncooperative-writer assumptions сохранены; bounded aggregate resources и общий SLO не доказаны. Новая архитектура памяти и выбор уровня Knowledge/Memory/Raw здесь не вводились.

Все 38 desktop/Tk SKIP остаются пропусками, полный desktop coverage отсутствует. Synthetic noLLM component measurements не доказывают реальный service SLO, длительную устойчивость или перенос приобретённого опыта; aggregate host и physical I/O не измерены. Независимый аудит не проводился; owner acceptance F1.2 техническим отчётом не подменяется.

Короткие документационные/статические проверки регистрации: `tests/test_documentation.py`, `bash scripts/check.sh`, `scripts/update_docs.py --check`, `git diff --check`. Команды, результаты, JUnit и postcommit проверки — Final Evidence/`documentation-checks.json`, `static-checks.json`, `delivery.json`. Runtime regression, R-08 и повторная performance-матрица относятся к debf47e, старые цифры — к bc885/23cc; новый документационный SHA, tree identity, push и чистота — `delivery.json`. Повторная полная регрессия редакционного коммита не нужна: implementation subtrees идентичны испытанному debf47e, изменены только канонический отчёт, индексы и актуальные статусы. Отчёт: `docs/TESTING/ANIMA-F1.2-Raw-Optimization-Report-RU.md`.

F0/F1.0/F1.1 и отрицательные исторические Evidence сохранены, ветки и теги не удалялись. Рабочая ветка `codex/anima-f1-2-raw-association` отправляется в origin без merge/stable/force-push/релиза. Реализация, тесты, рабочие конфигурации, контракты и пороги этой регистрацией не меняются; F1.3/Sleep/retention/Governor/scheduler/A/M/C не начаты, Console заморожена. После фиксации и доставки регистрации работа остановлена; окончательная приёмка остаётся за владельцем.

## 15. Решение владельца по F1.2 (04.12.2026)

**Статус приёмки владельцем: `F1.2_ACCEPTED_SCOPED`.** Источник — явное сообщение владельца «ANIMA — решение владельца по F1.2» в текущем задании. Владелец принимает реализацию на **`debf47ea7d9105ee23d8f56f6c05aa2c8e7fb0bf`** с известным отклонением performance-критерия AC-03. Это отдельное owner acceptance, а не новый технический PASS или независимый аудит.

Основания и сохраняемые результаты:

- AC-01, AC-02 и AC-04…AC-11 — **PASS**; AC-03 — **FAIL**, без изменения результата или порога.
- Снижение времени ingestion относительно свежих matched controls: **27,76%** для 1 stream и **31,69%** для 8 streams на 2048 событиях. Отклонение 2048/1 от цели ≤70% baseline сохраняется: 55.0977s > 53.38907s, ratio 0.722402.
- Повторная материализация Raw устранена в оптимизированном association-маршруте; семантическая эквивалентность подтверждена.
- Полная доступная регрессия принятого snapshot: **3808 PASS, 0 FAIL, 0 ERROR, 38 SKIP**; пропущенные desktop/Tk проверки остаются пропусками.
- Технический статус **`F1.2_PARTIAL_PERFORMANCE_GATE_FAILED`** сохраняется в исторических результатах и матрице §13. Решение владельца принимает известное отклонение и не превращает AC-03 в PASS.
- **GAP-13 остаётся OPEN / частично адресован**; стоимость admission/full SHA/recovery и прочие ограничения §14 не снимаются.

**Границы решения:** критерии не ослабляются, испытания ради получения PASS не повторяются, дальнейшая оптимизация Raw в рамках F1.2 не производится. К масштабированию Raw возвращаться при исследовании более крупных информационных потоков либо при обнаружении соответствующего блокера длительной эксплуатации. Это условие будущего возвращения к проблеме, а не начало новой работы.

**F1.2 принят в указанной области. F1.3a требует отдельного задания.** Эта запись меняет только документацию, без реализации, испытаний runtime или изменения исторических Evidence. Регистрация результатов на `22bc58650354136f781dd9b103e97b7de8f70401` и все привязки испытаний к debf47e сохраняются; текущий документационный commit не подменяет принятый implementation SHA.

Новая запись решения, проверки документации и доставки: `/home/vanko/ANIMA-Evidence/development-sources/F1.2/owner-acceptance-20261204T191241Z/` (`owner-decision.json`, `preflight.json`, `checks.json`, `delivery.json`). Исторические Final Evidence §11/§14 не перезаписываются. После проверки, Git commit и отправки ветки в origin работа остановлена.
