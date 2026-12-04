# ANIMA — F1.2: устранение повторной материализации Raw в association

**Дата:**04.12.2026. **Технический статус:** `F1.2_PARTIAL_AWAITING_OWNER_RUNS`. Реализован ограниченный candidate, короткий preflight/эквивалентность/R-08 пройдены; парная полная матрица и full regression **PREPARED/NOT_RUN**. Полный технический PASS и окончательная приёмка не объявляются.

## 1. Исходное состояние и решение владельца

Фактический начальный HEAD/upstream `b63fa1800550f9002c1e436585d0bbe7b10a2b65`, CLEAN, `codex/anima-f1-0-readiness`. До реализации установлено: anima/labs/scripts/tests/config идентичны испытанному F1.1 baseline `23ccf241a490874b7a5d68c650b9610e881784b9` (и соответствующим F0 implementation trees). Ветка F1.0/F1.1 сохранена наb63fa18; от неё создана отдельная `codex/anima-f1-2-raw-association`, история/freezes/tags не переписаны.

**Отдельное решение владельца04.12.2026:** в ответ на проверку явной приёмки владелец подтвердил: «F1.1 принят; допуск F1.2 подтверждён». Это owner acceptance в заявленной области F1.1 и разрешение текущего ограниченного задания, отдельно от прежнего технического F1.1_BASELINE_COMPLETE_FOR_OWNER_REVIEW; не приёмка F1.2. Запись также добавлена к [F1.1 baseline](../RESEARCH/ANIMA-F1.1-Baseline-Report-RU.md), его цифры/verdict не переписаны.

**Implementation candidate:** `bc885b8ba4867c8dc761e7f7d16cf11beb6019c4`. Точный clean checkout `/home/vanko/Projects/ANIMA-F1.2-candidate-bc885b8-20261204T165143Z` сохранён для самостоятельных испытаний. Control checkout на23ccf24 — `/home/vanko/Projects/ANIMA-F1.1-baseline-20261204T132823Z`. Итоговый документационный SHA — отдельный commit/receipt; тесты bc885b8 ему автоматически не приписываются.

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
|[processor.py](../../anima/memory/processor.py) |Reuse/fallback источников; selection/scoring/tie-break/writer preflight неизменны; legacy overrides/direct calls сохранены |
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

Финальный observer v2 одинаков по bytes/checksum на baseline иcandidate, переиспользует штатный measure_case. По **одному pilot** на128/1 и128/8; repeats1–3/512/2048 пока отсутствуют. Эти числа не подтверждают AC-03…AC-07.

| streams | ingest B→C s | process p95 B→C ms | CPU B→C s | peak KiB B→C | loader calls B→C | association SHA calls C |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | 0.9599→0.7244 | 9.7707→7.1996 | 0.8299→0.6028 | 29164→28800 | 256→129 | 127 |
| 8 | 1.7505→1.3451 | 19.698→12.758 | 1.6137→1.2136 | 28580→28972 | 256→129 | 127 |

Для1 stream ingestion−24.5%, для8−23.2% в этих single pilots. Logical full-load+SHA bytes с первым recovery одинаковы:4925144/4958422B (1/8). Candidate guard-feed hash использует уже прочитанные bytes; association SHA создаёт полноценный второй byte pass. Source helper отдельно сохраняет SHA calls/bytes/ms, index-prefix hashing/batch/locator/index sync=0 (маршрут не использует index); index_bytes=null, не выдуманный0.

Observer v2 сохраняет semantic readback для **каждого** будущего размера, а не только count. Технические Memory UUID нормализуются по creation Event ID, Relation IDs по row_id; wall ledger started_at/finished_at отдельно классифицированы. Source timestamps/decision/candidate choices/content/links сохраняются. Дополнительный readback вне ingestion timing, decision append — внутри общего observer обоих вариантов.

Закрытый storage дополнительно наблюдается после выхода каждого Raw worker одинаковым storage_receipt_v2.py: реальные allocated bytes/SHA всех regular files (Raw/Memory, index если появится), с SHA binding к plan/raw artifact и source snapshot. Четыре128 preflight instances подтвердили доступность метода, native primary не менялись. Sidecars сохраняет owner-execution-v4/; они вне A3 inventory самого run и имеют собственный checksum в outer receipt. Это отдельный внешний read/hash после worker, вне его ingestion/CPU timing, не физический I/O wear.

Case SELF CPU/peak берутся после readback/сравнительных recoveries, до serialization artifact; CPU excludes imports/output dump. A2 duration включает их. Primary logical read metric отделён от3 repeat-recovery loads и auxiliary final Raw SHA/export; logical_all_case_raw_read_bytes учитывает и их. Никакие полные чтения не спрятаны за новым именем.

Observer/import set отличается от старого F1.1 probe (например, не импортирует Sleep); исторический F1.1 baseline сохраняется, прямое изменение RSS/CPU между разными observers не причинный эффект. Полная серия использует **новый matched baseline control** с тем же observer/нормализацией/seed/corpus/environment. Nested timings не складывать; host noise/page cache/GC и сбор readback влияют на результаты. Новые controls не подменяют исторические anchors удобными числами.

## 6. Полная сравнительная серия и регрессия: PREPARED/NOT_RUN

Подготовлены36 одношаговых native A2 runs:128/512/2048 ×1/8 streams ×3 fresh repeats **для baseline и candidate**. В каждой группе порядок B1,C1,C2,B2,B3,C3, отдельные process/data directories; явные SHA23cc/bc885,seed131, общий observer/probe inputs hash. Никаких общих рабочих экземпляров. Все исходные F1.1 primary результаты неизменны.

Планы `f12-raw-{b|c}-{N}-{streams}-r{1|2|3}-20261204T165143Z-v2` и `f12-full-c-20261204T165143Z` зарегистрированы отдельно. Один fixed task recipe run-series-v4.py переиспользует только existing dev_runner.execute/dev_report.check и последовательно исполняет37 plans. Это не постоянная инфраструктура/универсальный runner, не новый scheduler. Проверенный --check подтвердил все37 snapshots/inputs/paths/parents без запуска. Source/plan hashes и порядок — owner-series-v2.json.

Первоначальные36 v1 matrix plans сохранены PREPARED, **superseded до запуска**: v2 добавляет полный semantic readback/auxiliary byte accounting. Они не исполняются owner командой; старый full-regression plan переиспользован неизменным. Source probes/планы прежних preflight сохранены. Ничто не перезаписано.

Full regression — на точном bc885b8, whole pytest, JUnit и -rs. Collection-only: baseline3822/candidate3840 IDs, добавлены ровно18 test_f12_raw_association cases, удалённых0; manifests/input hashes сохранены. Это **не результат full regression**. Исторические38 headless SKIP не объявляются фактическими candidate SKIP; после запуска нужно классифицировать каждый по первичному JUnit/-rs, проверить IDs/outcomes/0 FAIL/ERROR. A3 required_tests включает все18 новых cases.

Перед стартом: Python3.14.4/pytest9.1.1/Linux x86_64 (per-run environment), UID1000/own native A2 process group; scratch parents существуют. A2 resources={} не hard CPU/RAM caps. One-off Raw workers используют RLIMIT_AS1GiB, host floors MemAvailable≥2GiB/free disk≥max(2GiB,20%); recipe проверяет headroom перед каждым run. Raw timeout300s/case; full pytest3500s. Process stop только native A2 ownership/timeout, чужие PID/cgroup не затрагиваются. Physical disk read bytes/aggregate memory не обещаются.

Ожидаемо порядка20–35min на серию/полную регрессию, зависит отhost. По [регламенту](../development.md#организация-испытаний) и AGENTS.md7–8 продолжительная механическая работа передаётся самостоятельному процессу; не удерживается polling в этом задании.2h/24h endurance/LLM исследования не запускаются.

**Одна команда** в собственном терминале (при необходимости tmux):

~~~bash
/home/vanko/Projects/ANIMA/.venv/bin/python -B /home/vanko/ANIMA-Evidence/development-sources/F1.2/20261204T165143Z/run-series-v4.py --run
~~~

Recipe использует pinned source import path, не зависит отcwd. Запускается один раз; все37 должны быть PREPARED. При safety stop, любом non-COMPLETED native terminal (включая INTERRUPTED) или report integrity issue оставляет remaining NOT_RUN и evidence, не уменьшает матрицу молча. Нет автоматических retries/resume/cleanup. После terminal нельзя переисполнять старые run IDs. Logs/artifacts/A3 сохраняет native A2, последовательные receipts/summary — owner-execution-v4/ в F1.2 Evidence. COMPLETED/exit0 не F1.2 PASS: нужна отдельная регистрация всех результатов/AC.

## 7. Предварительная матрица AC-01…AC-11

Статус относится к **полному** критерию; успех короткого подмножества не превращён в полный PASS.

| ID | Статус | Основание / что остаётся |
| --- | --- | --- |
|AC-01 |NOT_RUN |183 targeted PASS и exact semantic parity32/128, но full-size readback и full regression ещё не выполнены |
|AC-02 |NOT_RUN |Stable128 pilots256→129=N+1, native SHA127;16-event structural test PASS. Полные18 candidate points ещё не выполнены |
|AC-03 |NOT_RUN |2048 median ingestion≤70% и≥2/3 paired improvements ожидают данных |
|AC-04 |NOT_RUN |2048 median p95≤70% ожидает данных |
|AC-05 |NOT_RUN |2048 SELF CPU≤80% ожидает данных |
|AC-06 |NOT_RUN |Нет3 repeats/512/2048 tail distribution;128 pilot не полный small-load gate |
|AC-07 |NOT_RUN |128 pilot RSS раскрыт; критерий каждого candidate repeat по group max baseline требует полной серии |
|AC-08 |PASS |Отдельный R-08 наbc885 пройден; guard/source/identity/recovery/Knowledge/Entity negative cases и namespace сохранены в заявленной области |
|AC-09 |NOT_RUN |Full available regression PREPARED наbc885;0 FAIL/ERROR и SKIP/ID classification пока не известны |
|AC-10 |PASS |Все выполненные наблюдения имеют SHA/tree/corpus/params/primary manifests;37 plan bindings подготовлены, historical Evidence сохранены; отсутствие будущих результатов явно указано |
|AC-11 |PASS |Ограниченный Raw association scope; нет Sleep/retention/Governor/scheduler/новых полномочий/следующих этапов |

До запуска thresholds **не изменены**. Для2048 исторические ingestion anchors83.0586/93.9722s, p9571.7815/81.4786ms, CPU80.0759/90.8142s сохранены. Цели70%:ingest≤58.1410/65.7805s иp95≤50.2470/57.0350ms; CPU80%≤64.0607/72.6513s. Рассчитать также те же ratios/min-max против свежих matched controls и≥2/3 paired wins. Расхождение исторического иfresh control выводов не скрывать/не выбирать выгодный знаменатель; представить владельцу, не объявлять полный PASS по одной удобной оценке.

Для128/512 ingestion/p95 иp99 всех групп≤1.2×baseline median; peak каждого candidate repeat≤1.2×max соответствующей baseline group; публиковать historical иfresh references/разброс. Index/storage/recovery/SHA/all read work раскрываются отдельно; counters не заменяют total cost. Если корректно, но thresholds не достигнуты — PARTIAL и отдельное решение владельца, без ослабления критериев.

## 8. GAP-13, ограничения и границы

GAP-13 **OPEN / частично адресован в короткой проверенной области**: повторный Python parse association устранён в stable Coordinator route, но admission/recovery/прочие callers и full SHA verification остаются растущими. Не заявлено полное устранениеRaw costs/O(1) lookup/bounded aggregate resources.

Открытые риски: удержание map на каждый concurrent processing call/lock wait, дополнительный bounded1MiB hashing buffer, fallback cost при source mutation, unchanged direct/subclass paths, assumptions о noncooperative writers, SHA collision model, peak/CPU operator overhead. SQLite/Raw не получили общей транзакции. Нет решения о retention/семантическом забывании/Knowledge tiers/новых форматах.

F1.2 не затрагивает PROCESSOR_VERSION,scoring/tie-breaking,storage schemas,source authority,Memory/Knowledge lifecycle,recovery algorithms,config/default profiles,Sleep/checkpoints/diagnostics. Отклонённые r945/E profiles не активированы; Console/Pi/распределение/обучение/самостоятельные инструменты и F1.3/A/M/C не начаты.

## 9. Передача и дальнейшая регистрация

Выполненные short tests/R-08 относятся кbc885b8; исторический baseline23cc сохранён. Итоговый documentation commit содержит этот отчёт/owner acceptance/индексы, implementation subtrees сравниваются сbc885 при передаче. Обязательные docs/static checks, final SHA/push/clean и hashes primary sources — delivery.json F1.2 Evidence. Длинные логи/одноразовые probes/данные экземпляров в Git не добавлялись.

Следующее действие владельца — самостоятельный запуск указанной команды; затем регистрация36 raw results/3-repeat distributions/semantic parity и full-regression JUnit/SKIP/IDs/A3 на точных SHA. Это продолжение проверки F1.2, не разрешение F1.3. После подготовки/передачи работа остановлена; окончательная приёмка F1.2 остаётся за владельцем.
