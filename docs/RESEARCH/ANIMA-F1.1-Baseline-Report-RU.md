# ANIMA — F1.1: исходные измерения и характеристика масштабирования

**Дата:** 04.12.2026. **Статус:** `F1.1_PARTIAL_RAW_PREPARED_NOT_RUN`. Короткие матрицы завершены; полная Raw матрица передана для самостоятельного запуска. Окончательное завершение F1.1 не заявляется. Оптимизация не выполнялась.

## 1. Snapshot и область доказательств

Фактический исходный HEAD/upstream — `23ccf241a490874b7a5d68c650b9610e881784b9`, ветка `codex/anima-f1-0-readiness`, CLEAN. Деревья `anima/labs/scripts/tests/config` совпали с испытанным F0 `d02f765d60830aecb796f13fd930436ce45c2007`. Измерения выполнены в отдельном чистом detached worktree `/home/vanko/Projects/ANIMA-F1.1-baseline-20261204T132823Z` на23ccf24; он сохранён для handoff. Итоговый documentation SHA фиксируется отдельно в delivery.json и не получает результатов этих измерений автоматически. F0 принят владельцем в headless scope, прежние Evidence/отрицательные verdict сохраняются.

Основания: [F1.0 диагностика](ANIMA-F1-Readiness-Report-RU.md), [протокол](../TESTING/ANIMA-F1-Verification-Plan-RU.md), [предложения реализации](../ROADMAP/ANIMA-F1-Implementation-Plan-RU.md), [Runtime](../system/runtime.md), [Memory](../system/memory-and-retrieval.md), [Sleep](../system/sleep-and-recovery.md), [регламент](../development.md#организация-испытаний). [R-08](../versions/v0.1/resources.md) со строгими <100ms/<256MiB на своём128-report gate не меняется; это другой workload.

**Профили разделены:** B — open_release без модели/Sleep; S — явные SleepStore/processor/executor; новый performance benchmark T — NOT_RUN (отдельный Typed Core/sandbox не нужен для компонентной матрицы). Штатный Raw profiler исследует legacy Memory/Raw stack, не полный B/T Runtime. EventRetrieval и diagnostic API — отдельные компонентные измерения, не замена целого профиля.

Окружение: Linux x86_64, Python3.14.4, SQLite3.46.1, pytest9.1.1,8 logical CPU, MemTotal15 657 680KiB. Исходно MemAvailable9 379 160KiB, free scratch disk280 783 339 520B. Seed=131/PYTHONHASHSEED=131. Raw generator детерминирован без RNG; seed выбирает20 point IDs индекса. Каждый case/repeat — новый process/instance; начальная история0 для ingestion/diagnostics/B и физически созданнаяN для index/Sleep. Порядок размеров фиксирован, host noise/OS page cache не изолированы.

## 2. Исполнение, безопасность и трассировка

Новые материалы: `/home/vanko/ANIMA-Evidence/development-sources/F1.1/20261204T132823Z/` (F1.1 Evidence). Scratch/data/pytest только `/home/vanko/ANIMA-Test-Scratch/F1.1/20261204T132823Z/`, вне Evidence/checkout. Пользовательские экземпляры, модели и данные не открывались. Одноразовые probe.py/v2/v3 и параметры сохранены вне Git; постоянной инфраструктуры/timed adapter не создавалось.

A2 без изменений: resources={}, UID1000 и owned PID/PGID в каждом JSON; clean SHA/tree, input hashes, paths/symlink guards, outputs и A3. Timeout35s/case; уточнённый B10s; будущий Raw300s/case,2400s/run. Дополнительно только disposable probe получил RLIMIT_AS=1GiB (virtual address space, не RSS/CPU cap и не функция A2 resources). Floors MemAvailable≥2GiB, free disk≥max(2GiB,20%) проверяются перед case и каждым Sleep chunk; непрерывного aggregate observer нет. Сигналы/timeout — только штатной подтверждённой owned group, desktop cgroup/чужие процессы не затрагиваются. CPU hard cap не заявляется. В выполненных случаях остановок/исключённых размеров не было.

| Run в ~/ANIMA-Evidence/runs/ | Состав/длительность | Фактический результат |
| --- | --- | --- |
| f11-preflight-20261204T132823Z |8 pilots,17.188s |8 MEASURED,0 ERROR; A3 CONSISTENT/authoritative |
| f11-short-matrices-20261204T132823Z |34 measurements +19 tests,44.586s |34 MEASURED,0 ERROR;19 PASS/0 FAIL/0 ERROR/0 SKIP; A3 CONSISTENT/authoritative |
| f11-base-stop-scope-20261204T132823Z |3 уточнённых B repeats |3 MEASURED,0 ERROR; A3 CONSISTENT/authoritative |
| f11-raw-full-20261204T132823Z |128/512/2048 ×1/8 streams ×3 |18 PREPARED/NOT_RUN; все preconditions проверены без запуска |

COMPLETED/A3 consistency не равны performance PASS; generic normalized criterion UNKNOWN сохранён. Явные invariants probes и19 tests проверяют только заявленные сценарии, не научные H01/H12/H13.

Точные argv/versions/bindings — plans, preflight.json и *-validation.json; source/parameters/corpus hashes — primary JSON, raw-corpus-manifest.json и corpora/*.json. analysis.json содержит median/min/max, per-repeat.csv — scalar показатели всех повторов; primary JSON также хранит full Sleep output/hash, provenance, ack IDs, prefix/caller counters. Prepared run — immutable plan/checksum, **без результатов**. Source code/readiness и historical manifests сохранены. Полнота Evidence/доставка Git фиксируются в delivery.json, отдельные inventories с hashes — в этом новом root.

Единицы: latency ms; p50 median, p95/p99 nearest-rank, max отдельно. При20 samples p99=max не является устойчивой оценкой хвоста. CPU — SELF seconds probe после imports, peak RSS — SELF KiB свежего process, не aggregate. Sleep measured_phase_usage захвачен до контрольного uninterrupted run; case CPU включает его. /proc current RSS и ru_maxrss используют разные kernel accounting, не точная дельта heap. Deep bytes diagnostics — CPython recursive sys.getsizeof с identity dedup, не allocator/RSS. Cold object/process не означает сброшенный filesystem cache.

## 3. Raw: pilots и pending матрица

Переиспользован labs.v02_h5_scaling_diagnostics.measure_case: sequential write/process growing history, fixed IDs/timestamp, round-robin текстовые anchors (не Entity authority). Добавлены observer wrappers callers/stat/logical bytes и p99/CPU/RSS/open times. Это **инструментированная** производительность: inspect/stat/вложенные timers дают overhead; её отличие от F1.0 или B не объявляется регрессией реализации. По одному pilot на комбинацию, repeat=0; полные repeats1–3 пока отсутствуют.

| N | streams | ingest s | process p50/p95/p99/max ms | events/s | process scans | Raw B | CPU s | peak KiB |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 128 | 1 | 0.8408 | 6.4179/8.9791/12.3990/14.8765 | 152.233 | 256 | 37888 | 0.7103 | 35344 |
| 128 | 8 | 1.6548 | 12.4105/19.7194/22.0153/22.1633 | 77.353 | 256 | 38144 | 1.4963 | 35456 |
| 512 | 1 | 6.9601 | 13.6276/21.1263/22.6218/27.1889 | 73.562 | 1024 | 151552 | 6.2940 | 36676 |
| 512 | 8 | 9.6747 | 18.7404/28.5924/31.1165/37.1123 | 52.921 | 1024 | 152576 | 8.9971 | 37464 |

| N/streams | initial/reopen stack ms | first recovery ms | repeat recovery p50/p95/max ms | logical full-load bytes |
| --- | --- | --- | --- | --- |
| 128/1 | 5.7003/1.7801 | 9.2189 | 5.8630/6.8508/6.8508 | 4925144 |
| 128/8 | 5.3014/1.2797 | 6.1188 | 5.3688/5.4463/5.4463 | 4958422 |
| 512/1 | 5.5383/1.0358 | 17.2589 | 16.3249/16.6644/16.6644 | 77897432 |
| 512/8 | 5.2820/1.3405 | 18.6539 | 17.9101/25.6389/25.6389 | 78423766 |

Median2 full loads/event: _require_raw_event и _best_candidate поN calls; отдельно начальный _load_known_ids (пустой Raw) и первый recover. Logical bytes — размер полностью прочитанного файла после успешного load в отсутствие concurrent writer, включая первый recovery; три последующих recovery samples в сумму не входят. Это **не physical disk-read bytes**. Все callers/phase counters — primary JSON. Raw path не создаёт индекс: index_bytes=null, не выдуманный0. Повторные recovery3 раза внутри case — within-process samples, не независимые repeats.

При128→512 ingestion0.841→6.960s (1 stream),1.655→9.675s (8). С ростомN число scans2N и каждый prefix длиннее; это подтверждённый механизм растущей работы. SQLite/association/wrapper/host costs также влияют на время; по двум размерам закон времени/median spread полной матрицы не установлен. Все pilots дали finalized/source count=N,0 retried и0 cross-group merges только данного synthetic corpus.

Организационная экстраполяция: порядка2–4min на2048 case, около10–20min на полную серию с неопределённым host variation. Поэтому18 full cases переданы владельцу;2048 и независимые Raw repeats1–3 **NOT_RUN**. Timeout300s/case и2400s overall ограничивают запуск, отрицательный/partial result нельзя исключить или заменить меньшей матрицей.

## 4. EventRetrieval: отдельный путь

По3 fresh repeats на128/512/2048 физически записанных Events;20 seeded point gets с равенством исходному Event, unchanged sync, append1 Event, reopen/sync/get. Затем negative relocation/source-edit refusal на disposable data; исходный рабочий экземпляр не подключён. Сравнивать build этого индекса с полной обработкойN reports некорректно.

| N | r | build ms | get p50/p95/p99/max ms | append sync ms | reopen sync ms | Raw/index B | CPU s | peak KiB |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 128 | 1 | 7.3205 | 0.3157/0.3652/0.4062/0.4062 | 2.3295 | 0.5785 | 38184/114688 | 0.0326 | 35172 |
| 128 | 2 | 7.4048 | 0.3636/0.4260/0.4331/0.4331 | 2.1878 | 0.5037 | 38184/114688 | 0.0345 | 35380 |
| 128 | 3 | 7.0302 | 0.3198/0.3600/0.4098/0.4098 | 2.6604 | 0.5684 | 38184/114688 | 0.0323 | 35268 |
| 512 | 1 | 21.2065 | 0.3324/0.4562/0.5179/0.5179 | 3.2831 | 0.8513 | 151848/323584 | 0.0823 | 36532 |
| 512 | 2 | 36.0484 | 0.6893/0.9337/0.9855/0.9855 | 5.8160 | 1.6856 | 151848/323584 | 0.1232 | 36748 |
| 512 | 3 | 25.3400 | 0.3975/0.4851/0.5072/0.5072 | 3.3983 | 1.1103 | 151848/323584 | 0.0900 | 36680 |
| 2048 | 1 | 80.6426 | 0.4207/0.6119/0.6868/0.6868 | 4.5958 | 2.5962 | 606504/1122304 | 0.2855 | 40620 |
| 2048 | 2 | 81.0209 | 0.3927/0.4993/0.5031/0.5031 | 5.9913 | 1.7821 | 606504/1122304 | 0.2964 | 40588 |
| 2048 | 3 | 78.4135 | 0.4489/0.6868/0.7118/0.7118 | 4.1459 | 1.7709 | 606504/1122304 | 0.3244 | 40640 |

| N | build median[min…max] ms | get p95 median[min…max] ms | append median[min…max] ms | reopen sync median[min…max] ms |
| --- | --- | --- | --- | --- |
| 128 | 7.3205 [7.0302…7.4048] | 0.3652 [0.3600…0.4260] | 2.3295 [2.1878…2.6604] | 0.5684 [0.5037…0.5785] |
| 512 | 25.3400 [21.2065…36.0484] | 0.4851 [0.4562…0.9337] | 3.3983 [3.2831…5.8160] | 1.1103 [0.8513…1.6856] |
| 2048 | 80.6426 [78.4135…81.0209] | 0.6119 [0.4993…0.6868] | 4.5958 [4.1459…5.9913] | 1.7821 [1.7709…2.5962] |

Prefix observer: build hash cursor0; unchanged sync/20 warm point reads не вызывают full prefix hash. Append хеширует296×N B:37888/151552/606208; reopen —296×(N+1):38184/151848/606504B. Это объём реального prefix hashing, не cache misses/physical I/O. Index bytes114688/323584/1122304 послеN+1. Read row отдельно сохраняет SHA/identity check по locator. Все9 repeats отказали при relocation и edited prefix; pytest дополнительно проверил partial-tail/rotation.

Index open/reopen/get/unchanged timings, per-prefix hashing ms и hashes — primary JSON/CSV. Быстрый point lookup не доказывает его эквивалентность каждому processing/recovery guard. Source binding/invalidations нельзя выключать ради скорости. Streaming prefix hashing ограничивает рабочую RAM, но не полное время/прочитанные bytes после append/reopen.

## 5. Sleep

Один реально сохранённый Raw Event сN fragments по128chars, source/provenance через TextSourceReader. Fixture задаёт max_chars=256/max_items=2, defaults не менялись. По одному chunk в run(...interrupt_after_new_chunks=1), persisted pause после каждого; после последнего reopen/finalize без новых chunks. Separate uninterrupted executor на том же source даёт равный output/provenance. Chunk latency включает resume/list-prefix traversal/commit и не равна чистой _process_chunk. Эффект частых pause — смешивающий фактор.

| chunks | r | latest/history JSON B | rows | SQLite B | chunk p50/p95/p99/max ms | resume/finalize ms | phase peak KiB | case CPU s | proc write_bytes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 4 | 1 | 816/2127 | 4 | 122880 | 6.3418/6.6817/6.6817/6.6817 | 4.7802 | 35352 | 0.0366 | 491520 |
| 4 | 2 | 816/2127 | 4 | 122880 | 6.7198/7.5801/7.5801/7.5801 | 5.0161 | 35356 | 0.0375 | 491520 |
| 4 | 3 | 816/2127 | 4 | 122880 | 5.8328/6.9443/6.9443/6.9443 | 4.8474 | 35268 | 0.0385 | 491520 |
| 16 | 1 | 3126/26982 | 16 | 163840 | 6.4984/7.8521/7.8521/7.8521 | 6.3493 | 35704 | 0.0932 | 2007040 |
| 16 | 2 | 3126/26982 | 16 | 163840 | 6.0621/7.5805/7.5805/7.5805 | 4.8476 | 35776 | 0.0842 | 2007040 |
| 16 | 3 | 3126/26982 | 16 | 163840 | 6.4739/7.2763/7.2763/7.2763 | 4.7834 | 35480 | 0.0916 | 2007040 |
| 64 | 1 | 12390/404286 | 64 | 585728 | 6.3042/7.8736/13.4634/13.4634 | 6.7900 | 35452 | 0.2993 | 8323072 |
| 64 | 2 | 12390/404286 | 64 | 585728 | 6.7518/8.0551/8.1425/8.1425 | 6.2151 | 35572 | 0.3202 | 8323072 |
| 64 | 3 | 12390/404286 | 64 | 585728 | 7.1271/8.2341/13.3421/13.3421 | 6.9945 | 35460 | 0.3396 | 8323072 |
| 256 | 1 | 49602/6372624 | 256 | 6782976 | 7.6539/9.7847/11.0451/15.1969 | 9.8336 | 37432 | 1.6175 | 38711296 |
| 256 | 2 | 49602/6372624 | 256 | 6782976 | 7.3431/9.4317/12.6133/14.9082 | 11.9785 | 37568 | 1.5643 | 38678528 |
| 256 | 3 | 49602/6372624 | 256 | 6782976 | 7.7329/10.0226/11.9879/12.5955 | 10.3880 | 37540 | 1.6733 | 38670336 |

| chunks | chunk p95 median[min…max] ms | resume median[min…max] ms | peak median[min…max] KiB | write_bytes median[min…max] |
| --- | --- | --- | --- | --- |
| 4 | 6.9443 [6.6817…7.5801] | 4.8474 [4.7802…5.0161] | 35352 [35268…35356] | 491520 [491520…491520] |
| 16 | 7.5805 [7.2763…7.8521] | 4.8476 [4.7834…6.3493] | 35704 [35480…35776] | 2007040 [2007040…2007040] |
| 64 | 8.0551 [7.8736…8.2341] | 6.7900 [6.2151…6.9945] | 35460 [35452…35572] | 8323072 [8323072…8323072] |
| 256 | 9.7847 [9.4317…10.0226] | 10.3880 [9.8336…11.9785] | 37540 [37432…37568] | 38678528 [38670336…38711296] |

Размеры/rows/output hashes совпали во всех3 repeats каждогоN. Latest/history bytes — SQLite UTF-8 BLOB length; compact latest JSON сохранён отдельно. Все12 outputs256chars/2items, source refs совпали, Raw hashes неизменны, resume_reprocessed_chunks=0, output/provenance равны uninterrupted reference. Полное содержание и hash находятся в output/output_sha256 primary JSON. При256 выбранные тексты начинаются0001… и0101…: текущий group sort по payload.pieces[...] лексикографический. МеждуN output не обязан совпадать; «первые2 input» не является эквивалентным алгоритмом.

4→16→64→256: latest816→3126→12390→49602B, history2127→26982→404286→6372624B,SQLite122880→163840→585728→6782976B. Для64→256 input×4, latest×4.00, history×15.76,DB×11.58 при fixed output. Причина — все fragment prefixes копируются/сохраняются в historical rows. Четыре точки подтверждают рост промежуточного состояния, но не окончательный закон общей latency/RSS; OOM не наблюдался.

/Proc self write_bytes — kernel-attributed storage writes во время chunk phase: SQLite+journals/owned writes, не размер DB и не per-file physical wear/fsync proof. Получено около0.49/2.01/8.32/38.68MB; wchar/cancelled_write_bytes также сохранены. Частые pause и journal policy влияют на amplification. Phase RSS захвачен до reference, CPU всего case включает reference. Keyed effect/reconciliation не входят в text executor: отдельно прошли tests crash-after-effect/repeat-logical-key/conflict. Общий arbitrary exactly-once не заявляется.

## 6. Диагностическая история

Компонентный probe128/512/2048 operations ×3: по1 trace.record и1 metrics.measure(no-op),20 snapshots. Это не Raw workload и не число report B (у B иное соотношение records). Данные deep bytes учитывают graph обоих списков без повторного учёта общих объектов.

| ops | r | trace/timings | deep/shallow B | snapshot p50/p95/p99/max ms | peak before→after KiB | CPU s |
| --- | --- | --- | --- | --- | --- | --- |
| 128 | 1 | 128/128 | 68793/2160 | 0.0147/0.0203/0.2545/0.2545 | 34464→34848 | 0.0021 |
| 128 | 2 | 128/128 | 68793/2160 | 0.0137/0.0208/0.3339/0.3339 | 34192→34576 | 0.0023 |
| 128 | 3 | 128/128 | 68793/2160 | 0.0150/0.0211/0.2544/0.2544 | 34336→34720 | 0.0021 |
| 512 | 1 | 512/512 | 273977/8432 | 0.0743/0.1939/2.8223/2.8223 | 34304→34944 | 0.0101 |
| 512 | 2 | 512/512 | 273977/8432 | 0.0653/0.1165/2.9205/2.9205 | 34296→34936 | 0.0105 |
| 512 | 3 | 512/512 | 273977/8432 | 0.0800/0.0956/2.6870/2.6870 | 34396→35036 | 0.0097 |
| 2048 | 1 | 2048/2048 | 1097657/36464 | 0.3473/0.7063/0.7665/0.7665 | 34260→37460 | 0.0336 |
| 2048 | 2 | 2048/2048 | 1097657/36464 | 0.3170/0.5240/0.6574/0.6574 | 34424→37368 | 0.0282 |
| 2048 | 3 | 2048/2048 | 1097657/36464 | 0.3103/0.4423/0.4717/0.4717 | 34520→37720 | 0.0289 |

| ops | snapshot p50 median[min…max] ms | snapshot p95 median[min…max] ms | peak median[min…max] KiB |
| --- | --- | --- | --- |
| 128 | 0.0147 [0.0137…0.0150] | 0.0208 [0.0203…0.0211] | 34720 [34576…34848] |
| 512 | 0.0743 [0.0653…0.0800] | 0.1165 [0.0956…0.1939] | 34944 [34936…35036] |
| 2048 | 0.3170 [0.3103…0.3473] | 0.5240 [0.4423…0.7063] | 37460 [37368…37720] |

Deep bytes68793→273977→1097657: input×16, graph×15.96 (~536B/пара этого текста/CPython). Entry count=N; явный clear есть, автоматического retention нет. Это удержание диагностической истории, не доказанная утечка. Snapshot копирует всю историю; timings/RSS дополнительно зависят от allocator/GC/host. Full Runtime.snapshot с другими stores здесь не измерялся.

Потребители: Runtime.snapshot включает metrics.snapshot/trace.entries; trace/metrics tests проверяют copy/order/clear/messages; Stage5/6 smoke/benchmarks сохраняют trace и извлекают route/messages; Memory/cognitive tests ищут прошлые записи. Обычный release status не выдаёт full diagnostic snapshot. Scoped rg inventory — consumers.txt, не полный повторный consumer audit. Не доказано, что полная история нигде не нужна.

Требования будущего retention: bounded tail с totals/evictions/coverage, order/snapshot isolation, явный clear epoch, external diagnostic export без изменения исторического Evidence. Count cap не гарантирует byte cap при неограниченном message length; truncation потребует отдельного контрактного решения. Raw/Memory/ledger не подлежат diagnostic eviction.

## 7. Короткий B без LLM

64 sequential reports512 ASCII chars +16 заранее подготовленных requests,1s idle, stop/context exit/reopen,3 independent repeats. Producer ждёт ack каждого: это **не** independent offered-rate/burst/backpressure test. Timed0.1/1/5events/s не измерялись; полноценного timed adapter здесь нет.

| r | report p50/p95/p99/max ms | burst p95 ms | STOP_REQUESTED ms | exit+sleep ms | reopen+wake ms | CPU s | peak KiB |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 7.5585/10.3603/10.6985/10.6985 | 11.4950 | 0.0069 | 7.1027 | 19.3683 | 0.5639 | 35804 |
| 2 | 8.4670/10.2117/10.8233/10.8233 | 10.1847 | 0.0045 | 6.8876 | 17.1344 | 0.5806 | 35604 |
| 3 | 7.7396/9.9534/10.5995/10.5995 | 14.6028 | 0.0050 | 5.9483 | 22.7067 | 0.5655 | 35420 |

| metric | median[min…max] |
| --- | --- |
| report_p95_ms | 10.2117 [9.9534…10.3603] |
| burst_p95_ms | 11.4950 [10.1847…14.6028] |
| context_exit_ms | 6.8876 [5.9483…7.1027] |
| reopen_ms | 19.3683 [17.1344…22.7067] |
| rss_kib | 35604 [35420…35804] |
| cpu_s | 0.5655 [0.5639…0.5806] |

После64 reports trace195/timings65; после80+sleep+wake Raw/ledger83,80 ack IDs присутствуют по одному, Identity сохраняется, no model backend/Sleep injection. Idle1s/ledger1 и CPU facts в JSON недостаточны для5min idle gate/непрерывной полезной деятельности. Exit timing включает lifecycle sleep/обработку/lock release, не OS process termination. Reopen — same-process новая сборка/wake, не reboot/cold filesystem cache.

Методика уточнена без перезаписи: short-matrices v2 stop_ms измерял лишь handle(stop)→STOP_REQUESTED; это не shutdown. Для lifecycle выводов отдельный v3 run измеряет stop_request_ms и context_exit_sleep_ms. Старые данные сохранены, повтор обусловлен ошибочной границей измерителя, а не функциональным дефектом Runtime.

## 8. Выводы и предложения (не утверждённые решения)

| Механизм | Статус/приоритет | Причина и альтернативные объяснения | Минимальный вариант / контракты | Критерии-кандидаты и дополнительные проверки |
| --- | --- | --- | --- | --- |
| GAP-13 Raw |OPEN/P1 после полной серии |2 full loads/event; SQLite/association/observer/I/O также влияют на latency |Reuse существующего EventRetrieval/locators по одному caller; streaming recovery. Не убирать digest/conflict/source guards; при изменении контракта — ADR/миграция/решение |0 correctness regressions; убрать повторную materialization либо обосновать необходимость. Предложение≥30% снижения2048 p95/ingest в≥2/3 paired repeats вне baseline spread,128 не хуже>20%; full baseline пока отсутствует |
| GAP-12 Sleep |OPEN/P1 |Полный prefix/checkpoint/history при fixed output; frequent pause/journal — дополнительная цена |Bounded staging/доказанно эквивалентный finalize, не naive truncate. Format/history changes требуют versioning/migration/approval |Предложение≥75% меньше checkpoint history при256, growth64→256≤4× при прежнем output/provenance/recovery;0 replay/effect regressions. Старые checkpoints, interrupted migration, actual larger sources/duplicates/order |
| GAP-11 diagnostics |OPEN/P1 малый отдельный пакет |Lists до clear, snapshots всей истории; RSS не leak proof |Bounded tail+totals/coverage/eviction, API consumer review. Observable contract требует согласования |Предложение window512/collection, после5120 ops count≤512, totals/tail/copy точны. Snapshot зависит отwindow, не общего числа ops; bytes отдельно отcount |
| GAP-11 aggregate/service |OPEN/данных недостаточно |Нет общей resource/service composition; компонентный SELF RSS не aggregate |Сначала утверждённый profile/observer, не Resource Governor/scheduler |Mixed/standby/2h/24h NOT_RUN; отдельное задание |

Ни одна GAP не закрыта. Быстрота index не подтверждает эквивалентность guards/semantic/authority. Raw/index — полезные постоянные данные; Sleep history — промежуточные prefixes при constant output.30%/75%/4×/window512 — предложения для утверждения до оптимизации, не новые выполненные gates и не пересмотр R-08. По недостаточным точкам окончательного закона масштабирования не устанавливать.

Основания предварительных чисел:30% Raw gain — консервативная цель относительно двух полных чтений/event (сокращение одного не устраняет SQLite/association cost), требует pending baseline. Sleep≤4× history growth при input×4 — кандидат линейной промежуточной цены; по наблюдённым15.76× это соответствует примерно75% снижению на256. Window512 — уже измеренная точка (~274kB/пара-история этого corpus), не универсальная byte гарантия. Все пороги подлежат рассмотрению до кода.

Рекомендуемый порядок: полная Raw серия/регистрация → выбор одного bounded diagnostics пакета → Raw hot caller по размерным данным → bounded Sleep representation/format decision. Sleep эквивалентность спроектировать до миграции. Приоритет Raw условен до18 pending cases; реализация/порядок не утверждены.

## 9. Предложение задания F1.2

**Кандидат: ограничение оперативной диагностической истории**, после регистрации полной Raw серии и отдельного решения владельца о scope/window/clear/coverage semantics. Основание — повторяемый рост diagnostic count/deep bytes/snapshot cost без необходимости менять память/полномочия.

Scope-кандидат: DiagnosticTrace/DiagnosticMetrics и их snapshot consumers, bounded tail/cumulative counters. Альтернативы: существующий explicit clear (теряется наблюдаемость) или внешний экспорт с ограниченным окном; новый logging framework не нужен. Риски: full-history consumers, window-only quantiles, success/error counting, arbitrary message bytes. Raw/Sleep format/runtime scheduler не менять.

Приёмка-кандидат: window512 per collection, после5120 ops retained≤512, exact total/evicted/coverage и tail ordering, independent snapshot copies, ясный clear epoch; consumer positive/negative cases и paired128/512/2048/B no-regression checks, A2/A3/exact clean SHA. Это проект задания, не разрешение кода. Если полная Raw серия выявит более срочный блокер, смена scope F1.2 требует явного решения.

## 10. Приёмка, ограничения и handoff

| Критерий задания | Статус и основание |
| --- | --- |
| Snapshot однозначен |PASS:23ccf24/tree/clean и сохранённый detached checkout |
| Воспроизводимость |PASS коротких серий: source/params/corpus hashes/3 fresh repeats; full Raw NOT_RUN |
| Раздельное исследование |PARTIAL: S12/diagnostics9/index9/B3 завершены; Raw4 pilots,18 full cases не выполнены |
| Трассировка |PASS: immutable plans/A2/A3/JUnit/primary JSON/hashes, per-repeat таблицы/CSV |
| Ошибки/пропуски/прерывания |PASS регистрации:0 ERROR probes,19/0/0/0 tests; NOT_RUN/NOT_MEASURED явно ниже |
| Integrity/recovery |PASS в проверенной области: source/provenance/reference/resume/ack/keyed effect guards; не all-platform guarantee |
| Обоснованные предложения |PASS как предложения §8–9, Raw conclusions условны до полной серии |
| Runtime/tests/config/contracts |PASS: documentation-only diff, implementation trees неизменны |
| Историческое Evidence |PASS: hash manifests F0/F1.0 перепроверяются при передаче; F1.1 versions/runs отдельно |

NOT_RUN:18 full Raw cases (включая2048), новыйT benchmark, independent timed producer/mixed service,5min idle,2h/24h,GUI/Tk/LLM/Pi/distribution/power-loss. NOT_MEASURED: per-caller physical disk reads, per-file physical write wear, cold filesystem cache, aggregate children, OOM/steady capacity. Из выполненной матрицы размеры не исключались; исходная Raw матрица не изменена и не выдана за выполненную.

AGENTS.md пп.7–8 и [регламент](../development.md#организация-испытаний) требуют: «если дальнейшая работа зависит от результата, подготовительное задание завершается точной командой локального запуска и статусом NOT_RUN». Причина handoff — ожидаемые10–20min серии. Это подготовка самостоятельного исполнения F1.1, не разрешение F1.2. Одна команда в собственном терминале (при необходимости tmux); primary результаты сохраняет A2:

~~~bash
cd /home/vanko/Projects/ANIMA-F1.1-baseline-20261204T132823Z && /home/vanko/Projects/ANIMA/.venv/bin/python -B -m scripts.dev_runner run /home/vanko/ANIMA-Evidence/runs/f11-raw-full-20261204T132823Z
~~~

Prepared run запускается один раз; terminal outputs не удалять/не переисполнять. Все18 preconditions и input/corpus hashes проверены без запуска. После завершения отдельно проверить каждый status/exit/timeout,18 case identities/corpus hashes,3-repeat medians/spread и A3; обновить отчёт новым documentation commit, сохранив23ccf24 binding. COMPLETED/exit0 не performance PASS; timeout/partial/negative не исключать.

Обязательные документационные/статические проверки и итоговый Git/push SHA — delivery.json нового Evidence root. Реализация F1.2, другие roadmap этапы и2h/24h не начаты. Подготовительная работа остановлена до результатов самостоятельной серии.
