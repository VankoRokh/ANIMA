# ANIMA — F1.1: исходные измерения и характеристика масштабирования

**Дата:** 04.12.2026. **Статус:** `F1.1_BASELINE_COMPLETE_FOR_OWNER_REVIEW`. Все18 Raw случаев и ранее зарегистрированные короткие матрицы завершены; результаты проверены по primary Evidence. Это готовность baseline F1.1 к рассмотрению владельцем, не принятие оптимизации/SLO и не разрешение F1.2. Испытания при итоговой регистрации не повторялись; реализация не менялась.

## 1. Snapshot и область доказательств

Фактический исходный HEAD/upstream — `23ccf241a490874b7a5d68c650b9610e881784b9`, ветка `codex/anima-f1-0-readiness`, CLEAN. Деревья `anima/labs/scripts/tests/config` совпали с испытанным F0 `d02f765d60830aecb796f13fd930436ce45c2007`. Измерения выполнены в отдельном чистом detached worktree `/home/vanko/Projects/ANIMA-F1.1-baseline-20261204T132823Z` на23ccf24; он сохранён; полная серия выполнена на этом точном SHA. Итоговый documentation SHA фиксируется отдельно в delivery.json и не получает результатов этих измерений автоматически. F0 принят владельцем в headless scope, прежние Evidence/отрицательные verdict сохраняются.

Основания: [F1.0 диагностика](ANIMA-F1-Readiness-Report-RU.md), [протокол](../TESTING/ANIMA-F1-Verification-Plan-RU.md), [предложения реализации](../ROADMAP/ANIMA-F1-Implementation-Plan-RU.md), [Runtime](../system/runtime.md), [Memory](../system/memory-and-retrieval.md), [Sleep](../system/sleep-and-recovery.md), [регламент](../development.md#организация-испытаний). [R-08](../versions/v0.1/resources.md) со строгими <100ms/<256MiB на своём128-report gate не меняется; это другой workload.

**Профили разделены:** B — open_release без модели/Sleep; S — явные SleepStore/processor/executor; новый performance benchmark T — NOT_RUN (отдельный Typed Core/sandbox не нужен для компонентной матрицы). Штатный Raw profiler исследует legacy Memory/Raw stack, не полный B/T Runtime. EventRetrieval и diagnostic API — отдельные компонентные измерения, не замена целого профиля.

Окружение: Linux x86_64, Python3.14.4, SQLite3.46.1, pytest9.1.1,8 logical CPU, MemTotal15 657 680KiB. Исходно MemAvailable9 379 160KiB, free scratch disk280 783 339 520B. Seed=131/PYTHONHASHSEED=131. Raw generator детерминирован без RNG; seed выбирает20 point IDs индекса. Каждый case/repeat — новый process/instance; начальная история0 для ingestion/diagnostics/B и физически созданнаяN для index/Sleep. Порядок размеров фиксирован, host noise/OS page cache не изолированы.

## 2. Исполнение, безопасность и трассировка

Новые материалы: `/home/vanko/ANIMA-Evidence/development-sources/F1.1/20261204T132823Z/` (F1.1 Evidence). Scratch/data/pytest только `/home/vanko/ANIMA-Test-Scratch/F1.1/20261204T132823Z/`, вне Evidence/checkout. Пользовательские экземпляры, модели и данные не открывались. Одноразовые probe.py/v2/v3 и параметры сохранены вне Git; постоянной инфраструктуры/timed adapter не создавалось.

A2 без изменений: resources={}, UID1000 и owned PID/PGID в каждом JSON; clean SHA/tree, input hashes, paths/symlink guards, outputs и A3. Timeout35s/case; уточнённый B10s; Raw300s/case,2400s/run. Дополнительно только disposable probe получил RLIMIT_AS=1GiB (virtual address space, не RSS/CPU cap и не функция A2 resources). Floors MemAvailable≥2GiB, free disk≥max(2GiB,20%) проверяются перед case и каждым Sleep chunk; непрерывного aggregate observer нет. Сигналы/timeout — только штатной подтверждённой owned group, desktop cgroup/чужие процессы не затрагиваются. CPU hard cap не заявляется. В выполненных случаях остановок/исключённых размеров не было.

| Run в ~/ANIMA-Evidence/runs/ | Состав/длительность | Фактический результат |
| --- | --- | --- |
| f11-preflight-20261204T132823Z |8 pilots,17.188s |8 MEASURED,0 ERROR; A3 CONSISTENT/authoritative |
| f11-short-matrices-20261204T132823Z |34 measurements +19 tests,44.586s |34 MEASURED,0 ERROR;19 PASS/0 FAIL/0 ERROR/0 SKIP; A3 CONSISTENT/authoritative |
| f11-base-stop-scope-20261204T132823Z |3 уточнённых B repeats |3 MEASURED,0 ERROR; A3 CONSISTENT/authoritative |
| f11-raw-full-20261204T132823Z |128/512/2048 ×1/8 streams ×3;594.555s |18 MEASURED,18 exit0,0 ERROR/timeout/signal; A3 CONSISTENT/authoritative |

COMPLETED/A3 consistency не равны performance PASS; generic normalized criterion UNKNOWN сохранён. Явные invariants probes и19 tests проверяют только заявленные сценарии, не научные H01/H12/H13.

Точные argv/versions/bindings — plans, preflight.json и *-validation.json; source/parameters/corpus hashes — primary JSON, raw-corpus-manifest.json и corpora/*.json. analysis.json содержит median/min/max, per-repeat.csv — scalar показатели всех повторов; primary JSON также хранит full Sleep output/hash, provenance, ack IDs, prefix/caller counters. Полный run — immutable plan/checksum и18 primary JSON с результатами; прежний PREPARED handoff сохранён как историческая запись. Source code/readiness и historical manifests сохранены. Итоговая регистрация — `/home/vanko/ANIMA-Evidence/development-sources/F1.1/final-registration-20261204T162835Z/`: binding.json, rows.json, raw-statistics.json, primary-manifest-before.json, history-source-catalog.json, history-ancestry.json и итоговый delivery.json. Старые analysis.json/per-repeat.csv относятся к короткой серии; новые Raw summaries лежат отдельно. Полнота Evidence/доставка Git фиксируются в delivery.json, отдельные inventories с hashes — в этом новом root.

Единицы: latency ms; p50 median, p95/p99 nearest-rank, max отдельно. При20 samples p99=max не является устойчивой оценкой хвоста. CPU — SELF seconds probe после imports, peak RSS — SELF KiB свежего process, не aggregate. Sleep measured_phase_usage захвачен до контрольного uninterrupted run; case CPU включает его. /proc current RSS и ru_maxrss используют разные kernel accounting, не точная дельта heap. Deep bytes diagnostics — CPython recursive sys.getsizeof с identity dedup, не allocator/RSS. Cold object/process не означает сброшенный filesystem cache.

## 3. Полная Raw матрица:128/512/2048 ×1/8 streams ×3

Исходный snapshot `23ccf241a490874b7a5d68c650b9610e881784b9`, tree `b2ba7282e93320a4351063183643c1b2572715c3`, CLEAN before/after каждого шага. План SHA-256 `e75be6c07a694088358bf85914dbdeb5ffdbea2be5f188b7fa2a482164bfd65d` совпал с handoff. Проверены все18 IDs/argv/exit/results/logs/artifact checksums,6 corpus hashes,18 разных PID и scratch roots,3 независимых повторения каждой комбинации, одинаковые corpus/Raw hashes внутри группы.

A2 COMPLETED за594.554542s,18 PROCESS_EXIT/exit0,0 timeout/signal/termination reason,0 missing results. A3 read-only check: CONSISTENT, authoritative_final=true, issues=[], generic normalized UNKNOWN на всех18 шагах. Формальный pytest PASS/FAIL count здесь неприменим: producer generic; инженерные инварианты каждого JSON выполнены. Свежих регрессий/LLM/endurance tests при регистрации не запускалось.

Переиспользован штатный measure_case из labs.v02_h5_scaling_diagnostics: последовательный growing-history Raw→Memory, fixed Event IDs/timestamp,1/8 round-robin текстовых anchors (не Entity authority), начальный Raw0. Source/count/Memory/actions проверены: finalized/source_links=N, memories=streams, create=streams/update=N−streams,0 cross-group merges/extra fragments. Это synthetic grouping parity, не свободная семантическая точность. Observer добавляет p99/callers/stat/logical bytes/CPU/RSS; все показатели ниже **инструментированные**. Вложенные raw_guard/association/raw_scan timings не складываются.

### 3.1. Каждый независимый повтор

Latency — process p50/p95/p99/max в ms; throughput включает Raw append+processing, CPU case также включает открытие и recovery. Все значения JSON сохранены, округление только для отображения.

| N | streams | r | ingest s | p50 ms | p95 ms | p99 ms | max ms | events/s |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 128 | 1 | 1 | 0.8053 | 6.0752 | 8.3152 | 8.768 | 8.9663 | 158.938 |
| 128 | 1 | 2 | 1.0623 | 7.6104 | 12.911 | 17.7894 | 18.4636 | 120.492 |
| 128 | 1 | 3 | 0.909 | 6.4316 | 11.8681 | 14.6073 | 15.2762 | 140.817 |
| 128 | 8 | 1 | 1.6292 | 12.3689 | 19.0043 | 21.8908 | 23.0839 | 78.568 |
| 128 | 8 | 2 | 1.5878 | 12.4681 | 14.6416 | 20.0879 | 24.6706 | 80.617 |
| 128 | 8 | 3 | 1.5635 | 11.5865 | 16.4796 | 22.7971 | 23.3462 | 81.867 |
| 512 | 1 | 1 | 6.8142 | 13.6117 | 19.786 | 24.8387 | 29.7574 | 75.137 |
| 512 | 1 | 2 | 6.9168 | 13.2836 | 22.3794 | 28.5874 | 32.8241 | 74.023 |
| 512 | 1 | 3 | 6.7532 | 12.6297 | 19.8853 | 23.7825 | 31.7891 | 75.816 |
| 512 | 8 | 1 | 8.8437 | 17.0722 | 25.0964 | 25.8357 | 27.048 | 57.894 |
| 512 | 8 | 2 | 9.6728 | 18.763 | 28.2905 | 33.4702 | 37.0117 | 52.932 |
| 512 | 8 | 3 | 9.702 | 17.4506 | 29.1983 | 36.2699 | 46.8942 | 52.772 |
| 2048 | 1 | 1 | 83.0586 | 39.8082 | 70.0718 | 85.0416 | 103.2362 | 24.657 |
| 2048 | 1 | 2 | 77.8387 | 36.6182 | 71.7815 | 85.3413 | 154.9573 | 26.311 |
| 2048 | 1 | 3 | 84.238 | 39.6267 | 74.1072 | 91.2501 | 145.2127 | 24.312 |
| 2048 | 8 | 1 | 93.9722 | 42.9673 | 81.4786 | 104.9627 | 146.9501 | 21.794 |
| 2048 | 8 | 2 | 95.2639 | 46.0112 | 78.9574 | 94.0156 | 146.2625 | 21.498 |
| 2048 | 8 | 3 | 93.6247 | 44.9123 | 83.6029 | 96.4191 | 123.9051 | 21.875 |

| N/streams/r | CPU s | peak SELF KiB | Raw B | ingestion load calls | logical full-load B incl. first recovery | first recovery ms | repeat recovery p50 ms |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 128/1/1 | 0.6653 | 35408 | 37888 | 256 | 4925144 | 5.2237 | 5.3593 |
| 128/1/2 | 0.9139 | 35208 | 37888 | 256 | 4925144 | 6.5902 | 6.724 |
| 128/1/3 | 0.7707 | 35280 | 37888 | 256 | 4925144 | 4.9611 | 5.1036 |
| 128/8/1 | 1.4715 | 35204 | 38144 | 256 | 4958422 | 5.3031 | 7.2567 |
| 128/8/2 | 1.4202 | 35364 | 38144 | 256 | 4958422 | 5.2825 | 5.3592 |
| 128/8/3 | 1.4131 | 35328 | 38144 | 256 | 4958422 | 7.511 | 7.1818 |
| 512/1/1 | 6.1111 | 36756 | 151552 | 1024 | 77897432 | 19.1626 | 20.4121 |
| 512/1/2 | 6.2093 | 36640 | 151552 | 1024 | 77897432 | 15.9775 | 15.9442 |
| 512/1/3 | 6.0147 | 36916 | 151552 | 1024 | 77897432 | 14.7485 | 14.6488 |
| 512/8/1 | 8.0633 | 37760 | 152576 | 1024 | 78423766 | 16.8552 | 16.5442 |
| 512/8/2 | 8.9580 | 37648 | 152576 | 1024 | 78423766 | 16.09 | 16.3218 |
| 512/8/3 | 8.9621 | 37572 | 152576 | 1024 | 78423766 | 18.7575 | 18.1878 |
| 2048/1/1 | 80.0759 | 40992 | 606208 | 4096 | 1242726104 | 57.5843 | 58.8116 |
| 2048/1/2 | 74.5254 | 41212 | 606208 | 4096 | 1242726104 | 62.0302 | 62.7798 |
| 2048/1/3 | 81.3410 | 41100 | 606208 | 4096 | 1242726104 | 63.0486 | 65.5917 |
| 2048/8/1 | 90.8142 | 41336 | 610304 | 4096 | 1251122902 | 86.6232 | 67.6159 |
| 2048/8/2 | 92.1525 | 41236 | 610304 | 4096 | 1251122902 | 59.3852 | 59.7769 |
| 2048/8/3 | 90.5225 | 41172 | 610304 | 4096 | 1251122902 | 58.0649 | 58.9668 |

### 3.2. Медианы и полный min–max трёх независимых повторов

Это медианы per-case quantiles, не квантиль объединённых samples. Диапазон min–max — разброс трёх повторов, не доверительный интервал.

| N/streams | p50 ms | p95 ms | p99 ms | max ms |
| --- | --- | --- | --- | --- |
| 128/1 | 6.4316 [6.0752…7.6104] | 11.8681 [8.3152…12.9110] | 14.6073 [8.7680…17.7894] | 15.2762 [8.9663…18.4636] |
| 128/8 | 12.3689 [11.5865…12.4681] | 16.4796 [14.6416…19.0043] | 21.8908 [20.0879…22.7971] | 23.3462 [23.0839…24.6706] |
| 512/1 | 13.2836 [12.6297…13.6117] | 19.8853 [19.7860…22.3794] | 24.8387 [23.7825…28.5874] | 31.7891 [29.7574…32.8241] |
| 512/8 | 17.4506 [17.0722…18.7630] | 28.2905 [25.0964…29.1983] | 33.4702 [25.8357…36.2699] | 37.0117 [27.0480…46.8942] |
| 2048/1 | 39.6267 [36.6182…39.8082] | 71.7815 [70.0718…74.1072] | 85.3413 [85.0416…91.2501] | 145.2127 [103.2362…154.9573] |
| 2048/8 | 44.9123 [42.9673…46.0112] | 81.4786 [78.9574…83.6029] | 96.4191 [94.0156…104.9627] | 146.2625 [123.9051…146.9501] |

| N/streams | ingest s | events/s | CPU s | peak KiB | first recovery ms |
| --- | --- | --- | --- | --- | --- |
| 128/1 | 0.9090 [0.8053…1.0623] | 140.8170 [120.4920…158.9380] | 0.7707 [0.6653…0.9139] | 35280 [35208…35408] | 5.2237 [4.9611…6.5902] |
| 128/8 | 1.5878 [1.5635…1.6292] | 80.6170 [78.5680…81.8670] | 1.4202 [1.4131…1.4715] | 35328 [35204…35364] | 5.3031 [5.2825…7.5110] |
| 512/1 | 6.8142 [6.7532…6.9168] | 75.1370 [74.0230…75.8160] | 6.1111 [6.0147…6.2093] | 36756 [36640…36916] | 15.9775 [14.7485…19.1626] |
| 512/8 | 9.6728 [8.8437…9.7020] | 52.9320 [52.7720…57.8940] | 8.9580 [8.0633…8.9621] | 37648 [37572…37760] | 16.8552 [16.0900…18.7575] |
| 2048/1 | 83.0586 [77.8387…84.2380] | 24.6570 [24.3120…26.3110] | 80.0759 [74.5254…81.3410] | 41100 [40992…41212] | 62.0302 [57.5843…63.0486] |
| 2048/8 | 93.9722 [93.6247…95.2639] | 21.7940 [21.4980…21.8750] | 90.8142 [90.5225…92.1525] | 41236 [41172…41336] | 59.3852 [58.0649…86.6232] |

| N/streams | guard p95 ms | association p95 ms | repeat recovery p50 ms |
| --- | --- | --- | --- |
| 128/1 | 2.7328 [1.7408…3.1091] | 5.2752 [3.6446…5.6119] | 5.3593 [5.1036…6.7240] |
| 128/8 | 2.3579 [1.9190…2.5771] | 10.9137 [10.2167…12.9044] | 7.1818 [5.3592…7.2567] |
| 512/1 | 6.7578 [6.7330…7.6469] | 9.7880 [9.7044…11.2741] | 15.9442 [14.6488…20.4121] |
| 512/8 | 7.5915 [7.1654…8.0442] | 17.5811 [14.9620…17.9873] | 16.5442 [16.3218…18.1878] |
| 2048/1 | 30.1728 [29.1534…31.6507] | 36.6472 [35.9527…38.3003] | 62.7798 [58.8116…65.5917] |
| 2048/8 | 32.7650 [31.0480…32.9126] | 45.8346 [44.6382…47.7464] | 59.7769 [58.9668…67.6159] |

### 3.3. Callers, bytes и интерпретация

**Уточнение старого описания:** raw_scans_total=2N включает один initial _load_known_ids на ещё отсутствующем/пустом Raw. Фактически ingestion: _require_raw_event=N успешных полных чтений, _best_candidate=N−1 (на первом Event нет candidates), initial=1 empty call. Непустых ingestion scans2N−1, median scans/process2; recovery добавляет ещё1 полное чтение отдельно. Поэтому прежнее «поN вызовов обоих callers» неточно; первичные counters не менялись.

Все18 repeats подтвердили этот состав. Nonempty full materializations ingestion255/1023/4095; profiler total256/1024/4096. Guard вызывает полный валидирующий load до поиска Event; association строит полный dict Raw даже при ограниченных candidates. Дополнительные3 repeat-recovery timings — within-process samples, не независимые повторы и не входят в сохранённую сумму logical bytes.

| N | Raw B при1/8 streams | Logical full-load B incl. first recovery при1/8 |
| --- | --- | --- |
|128 |37888/38144 |4925144/4958422 |
|512 |151552/152576 |77897432/78423766 |
|2048 |606208/610304 |1242726104/1251122902 |

Здесь corpus имеет constant record size c=296/298B; logical bytes точно c×[N(N+2)−1]: сумма всех прочитанных prefixes плюс первый recovery. Это подтверждённый закон **логического объёма полных загрузок для данного corpus/алгоритма**, не закон физического disk I/O, произвольных payload или runtime latency. ПриN2048 перечитывается примерно2050× размер конечного Raw. Объём при128→2048 растёт252.323× (при input16×).

Для1 stream median ingestion0.9090→6.8142→83.0586s, CPU0.7707→6.1111→80.0759s, p9511.8681→19.8853→71.7815ms, throughput140.817→75.137→24.657events/s. Для8 streams ingestion1.5878→9.6728→93.9722s, CPU1.4202→8.9580→90.8142s, p9516.4796→28.2905→81.4786ms, throughput80.617→52.932→21.794events/s. Приinput16× ingestion×91.37/59.18 и peak RSS×1.165/1.167. Memory count1/8 и sqlite costs отличают группы; это не controlled ablation одной причины.

Полные повторные JSON parse/materialization — подтверждённый bottleneck mechanism; SQLite commits, candidate source counts, fingerprints/observer, GC/page cache и host noise также участвуют. Нельзя складывать phase p95 или объявлять долю CPU доказанной без ablation. Нет cold-cache/inference/mixed concurrency/steady capacity испытаний; новый процесс/объекты не очищают page cache. Raw path не создаёт index (index_bytes=null), отдельный индекс измерен в §4. SLO R-08 к этим process quantiles не применяется автоматически.

### 3.4. Сохранённые pilots (история подготовки)

Эти repeat=0 не включены в независимые full median/spread, числа сохранены:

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


Первоначальная оценка стоимости10–20min привела к самостоятельному handoff; фактически выполнено9.91min. Все18 cases уложились в300s/case и2400s/run, размеры/критерии не менялись. Не переисполнять завершённый run.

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

## 8. Исторические основания: доступ к уровням и техническое чтение

Рассмотрены локальные документы/код/Git history, оригинальный H5.5 audit и post-remediation report из ~/Загрузки. Доступны оба ZIP: initial H5.5 manifest351/351 MATCHED, post-remediation218/218 MATCHED. Hashes/paths — history-source-catalog.json нового registration root; архивы/пользовательские данные не добавлены в Git, код audits не запускался. Это восстановление контекста, не новый независимый аудит.

### 8.1. Что уже было сделано и что оставалось открытым

| Источник и snapshot | Фактический результат / решение | Что сохраняется сейчас |
| --- | --- | --- |
|[EXP-009 A/B/C/D](../ROADMAP/Memory_EXP009_Retrieval_ABCD_Results.md),5d679e0a7ca9866270d6f13c02175cf7fa46dec0 |На20 Events Event-only direct41/45; source-hop reachable43/45, но direct36/45 и больше non-targets при10items/1200chars. Выбран Event FTS5 + отдельный Memory retrieval + provenance on demand |Reachable не равно displayed. Source hops не default; graph/embeddings не оправданы этим corpus; semantic paraphrases без lexical overlap не решены |
|[Event Retrieval v1/C3](../ROADMAP/Memory_Event_Retrieval_v1_Results.md),f27a6428e6b5b6cc26585d299def9305bd6a5e4d |Производный FTS5, offsets/length/digest, get/search/events_for_memory/sync/rebuild, opt-in provenance. C3 10k/100k: get p950.8750/2.0641ms, index0.4391/4.6043s (исторический документ) |Отдельный компонент, не весь Runtime; C3 не Pi/power-loss. Automatic unified semantic routing/квоты контекста требовали отдельной integration policy |
|[Многоуровневая гипотеза](../ROADMAP/Research.md),[Memory roadmap](../ROADMAP/Memory_Architecture_v1_Roadmap.md) |Raw опыт→Memory интерпретации/эпизоды→Knowledge; метапамять как карта доступа, углубление по необходимости — согласованная гипотеза |Нет утверждённого общего level selector/метапамяти/миграционного плана. Экспериментальные E4/graphs не активируются для исправления I/O |
|[H1.3](https://github.com/VankoRokh/ANIMA/blob/23ccf241a490874b7a5d68c650b9610e881784b9/tests/README_v02_h1_3.md),4376d73a4512753865b9484ef4d15c9a63534780 |Head/tail не ловили middle edit+append. Введены prefix_digest/indexed_count, streaming SHA blocks1MiB и fingerprint cache. Verified append50k214.331→46.662ms (owner history) |Цена O(indexed bytes) осталась; unsafe unchecked benchmark control не production. Legacy index сначала проверяет старые locators, лишь затем получает digest |
|[H5.3](https://github.com/VankoRokh/ANIMA/blob/23ccf241a490874b7a5d68c650b9610e881784b9/tests/README_v02_h5.md),5a6f7ac8921178014fda3a7eed3d75abc0517fad |Owner160/640: process p957.8302→21.3727ms, throughput175.447→75.423ev/s, Memory count1. Measurement PASS, эксплуатационный SLO NOT YET ACCEPTED |Raw/recovery рост был известен; один длинный эпизод не весь граф и не длительная работа |
|H5.3b,7b701a0f19be20bb7771ddd4161614a3d0da3605 |12 owner runs160/640×1/8×3, median p957.487/17.4898/21.9708/36.7278ms; observed2N loader calls,0 synthetic mixing/extra fragments |Разделены Raw guard/association, nested times не суммировать; причиной не объявлять только число Memory |
|H5.3c,2c8c60e886ca659f9b84b4bb47d0057e3780ba72 |Убраны бесполезные Entity SQL при empty trusted entity_ids;8-Memory p95−28.0%/−31.8%.1-Memory медианы хуже+18.4%/+9.4%, каузальность не изолирована; owner full1947PASS |Оптимизация уже в текущем processor, не внедрять повторно. Глубокий Raw/cache/batch доступ не выполнен без отдельного safety gate; текущие full scans остались |
|[H5.4](https://github.com/VankoRokh/ANIMA/blob/23ccf241a490874b7a5d68c650b9610e881784b9/tests/README_v02_h5_4.md),[H5.4b history](https://github.com/VankoRokh/ANIMA/blob/23ccf241a490874b7a5d68c650b9610e881784b9/tests/README_v02_h5.md) |Locked offline snapshot/manifest/restore; compatibility triage ledger/Raw/legacy about. PROCESSOR_VERSION1.0 — namespace идемпотентности; старые about REVIEW_REQUIRED, Raw mismatch BLOCKED |Реальный legacy/Pi/power-loss gate не объявлялся пройденным. Нельзя менять namespace/переигрывать done/авторизовать Entity в ходе read optimization |
|H5.5 initial audit28e8438f8408e85b52e237eaedcf024354a4522a и post-remediation affae549d4521495d7502d1051243e7e804077c7 |Исторические BLOCKED и контрпримеры Evidence/Knowledge сохранены. Первые1967PASS на двух Python не исключили F-01/F-02/F-04; последующий аудит тоже был BLOCKED |Raw existence/physical source binding, source lifecycle/recovery guards не факультативны. Поздний [RC1/H5.8](../versions/v0.2/acceptance.md) отдельно принят scoped: старый BLOCKED не переносится как текущий статус F0, старые нарушения не «исправлены» этим отчётом |

Шесть key H5.3/H1.3/C3 SHA проверены как ancestors23ccf24 (history-ancestry.json). H5.3 численные A/B — owner-reported по историческим README; старые H5.3 JSON заново не получены/не перепроверены, прямое сравнение скоростей с F1.1 не является регрессионным A/B. H5.5 bodies/ZIP manifests проверены локально, повторный аудит не выполнялся. Не смешивать initial H5.5 и поздние post-remediation/H5.8 verdicts.

### 8.2. Семантический уровень и способ доступа — разные решения

Выбор Memory или Knowledge отвечает на вопрос «какое представление релевантно/достаточно?». Точечное чтение Raw по известному Event ID отвечает «как получить конкретное первичное свидетельство?». Для последнего не требуется новая метапамять или LLM. Наличие компактного Memory/Knowledge не отменяет необходимость фактических sources для проверки anchor/identity/conflict/provenance.

| Уже существующее средство | Что переиспользовать | Граница |
| --- | --- | --- |
|MemoryStore / RetrievalEngine |Get/FTS/filter Memory, ограниченный candidate set, source_events(memory_id) |Summary может опустить данные; это не complete Raw Evidence |
|KnowledgeLayer / LinkStore |Knowledge status/validity, supports/contradicts и source Memory links |Нельзя считать «подтверждённое» самостоятельной заменой Raw/physical binding; lifecycle guards обязательны |
|EventRetrieval |ID locator/digest, derived index, bounded tail sync, source_changed/partial |Не canonical storage; полнота/identity необходимы, index не подключён во все processor guards |
|ProvenanceResolver |Уже есть indexed Memory/Knowledge→sources, shared EventLog identity check |Fallback full scan сохранён; incomplete/corrupt не превращать в no_match. events_for_memory может потребовать много ID reads |
|Raw / Coordinator / Dispatcher |Валидирующие чтения, finalized/source owner/replay checks |Часть чтений — global integrity/recovery, не semantic retrieval; нельзя заменить произвольным ранним return |

### 8.3. Почему нельзя просто заменить load_events на get

1. EventLog.load_events проверяет весь журнал до возврата: LF/schema/duplicate IDs, а _require_raw_event сравнивает полный Event record. Target lookup не обнаружит постороннюю повреждённую строку, которую текущий guard блокирует. Streaming может уменьшить materialization, но должен дочитать/валидировать весь требуемый объём; uniqueness seen-ID state само тоже имеет размер.
2. _best_candidate использует реальные source Events каждой candidate Memory для anchors/declared signatures/identity conflicts. В1 длинной Memory sources могут быть почти всеN; наивные N раз get (SQLite/status/file open/hash) способны ухудшить стоимость. Candidate cap не равен cap source count. Пакетный/source iterator путь требует проверки эквивалентности, не замены sources summary.
3. В Raw benchmark _stack индекса нет, в release B он есть, build_core generic opt-in. Автоматический sync создаёт дополнительную derived-write boundary; Raw/Memory/index не имеют общей транзакции. Должны сохраниться partial/source_changed/refusal, rollback/recovery и single-writer assumptions.
4. Sync(max_events/max_bytes) ограничивает **новый хвост**. Смена size/mtime/ctime/inode/reopen инвалидирует prefix cache; старый accepted prefix проверяется целиком digest. Sync после каждого append оставляет растущую сумму hash bytes, даже если число full Python materializations уменьшится. Ни stat-only cache, ни «убрать hash» недопустимы.
5. Старый Event Retrieval v1 brief о tail+anchors описывает первоначальный контракт. Текущий H1.3/code усилил middle-prefix checking; ориентироваться на него, не восстанавливать старую слабую проверку ради benchmark.
6. Recovery/finalized ledger и Knowledge terminal guards имеют отдельные obligations; замена одного association caller не закрывает весь GAP-13. PROCESSOR_VERSION не повышать ради performance, старые done не переигрывать, source authority/adoption не менять.

F1.1 index probes подтверждают повторную цену: append prefix37888/151552/606208B, reopen38184/151848/606504B; warm unchanged get/sync без full prefix hash. При2048 median get p950.6119ms/append4.5958ms/reopen-sync1.7821ms, но эти отдельно подготовленные index timings не включают Memory/scoring или per-report index catch-up. Они обосновывают reuse/investigation, не готовую гарантию ускорения.

## 9. Сопоставление GAP и выбор первой работы

| Область | Измеренный масштаб | Риск/зависимость изменений | Рекомендация |
| --- | --- | --- | --- |
|GAP-13 Raw |2048: median83.06/93.97s ingestion,80.08/90.81s SELF CPU,1.24/1.25GB logical full-load bytes,~40MiB SELF peak |Высокая цена hot path; fail-closed/source/recovery/scoring нужно сохранить. Index/provenance уже есть; per-ID fanout и prefix hashing надо учитывать |**Первым узкий Raw пакет F1.2**, без новой семантической памяти, с отдельным safety gate |
|GAP-11 diagnostics |2048 pairs:1097657B graph, snapshot median0.317ms, exact linear record count в этой пробе; B64 reports195trace/65timings |Меньше риск storage, но retention меняет observable history/clear/counters/consumers; total byte bound требует message policy |Вторым отдельный retention scope; это полезная ограниченность, но не лечение измеренного Raw CPU bottleneck |
|GAP-12 Sleep |256 chunks:6372624B history/6782976B DB, output256chars;64→256 history×15.76 |Сильный рост intermediate storage, S opt-in. Format/resume/audit/history migration и deterministic output/provenance чувствительны |Следующий отдельный bounded-checkpoint пакет с migration decision; не включать в Raw diff |
|GAP-11 aggregate/service |Нет mixed/24h/scheduler measurements |SELF/component RSS не aggregate budget, роли процессов/профили не утверждены |Отдельная последующая верификация; Resource Governor не проектировать |

**Raw или diagnostics первым:** выбирается Raw. Его CPU/latency цена уже доминирует в измеренном growing-history пути; diagnostics растёт, но нет выявленного RSS/OOM блокера на этих размерах, а прямой component snapshot дешевле. У Raw выше риск, поэтому приоритет означает меньший целевой scope/строгую эквивалентность, а не массовую замену guards. Повторное использование index/provenance снижает потребность в новом механизме, но не снимает перечисленные риски.

Это уточнение прежней §9 рекомендации F1.1, где diagnostic retention стоял первым при ещё отсутствовавшей Raw матрице. Основание изменилось после18 измерений; история прежнего предложения сохранена в2c028101cec89fa768f13aa8668dfaf59c1ce258, owner direction/архитектура не пересогласовываются. При невозможности сохранить гарантии — локализовать blocker/предложение владельцу, не ослаблять контракт и не менять scope молча.

## 10. Измеримые критерии-кандидаты и рекомендуемый scope F1.2

**Предложение F1.2:** устранить повторную полную Python materialization Raw в association (_best_candidate/source access), сохранив отдельный admission guard _require_raw_event и всю его fail-closed область. Рассмотреть existing source ID/provenance + batch/index access либо валидируемое per-call представление; выбрать минимальный вариант только после source-equivalence проверки. Никакого semantic level selector, Knowledge authority change, нового canonical cache/формата, смены PROCESSOR_VERSION, general Resource Governor или broad recovery rewrite.

Альтернатива streaming без изменения guard semantics может уменьшить peak collections, но оставляет parse/I/O цену; необходимо измерять, а не объявлять выигрыш. Наивный loop get по всем sources не принять без1-stream и8-stream A/B. Если reuse требует изменения source validation timing/формата/контракта, сначала отдельное решение/ADR; этот отчёт не разрешает его.

Baseline criteria предлагаются на той же матрице/observer и versioned workload. Candidate SHA и source trees фиксировать отдельно; для причинности желательно чередовать свежие A/B процессы (урок H5.3c), сохранить старые/новые corpora/Raw hashes. Пороги — предложения для утверждения **до** реализации/запуска, не результаты.

| N/streams | baseline ingestion median s | candidate ≤70%, s | baseline process p95 median ms | candidate ≤70%, ms |
| --- | --- | --- | --- | --- |
| 2048/1 | 83.0586 | 58.1410 | 71.7815 | 50.2470 |
| 2048/8 | 93.9722 | 65.7805 | 81.4786 | 57.0350 |

- **Корректность обязательна:** source/finalized/action parity на том же corpus,0 new cross-group/extra-fragment findings, прежние source/anchor/Entity/Knowledge/recovery negative gates. Refusal corrupted/duplicate/torn Raw, missing owner/sources, stale/altered/relocated index, rollback/partial/reopen/done replay; compact Memory не подменяет факты. Проход полного regression по implementation diff организовать штатно отдельно.
- **Структурная цель:** убрать N−1 association full dict/materializations; если guard остаётся прежним, кандидат≤N+1 ingestion loader calls (N guard+1 empty initialization) против2N. Одновременно учитывать все новые prefix hash/batch/locator calls/bytes: уменьшенный load counter сам по себе не доказывает bounded total I/O.
- **Выигрыш:** при2048/1 и2048/8 median ingestion иprocess p95≤70% baseline (таблица); не менее2/3 matched paired improvements, объяснить min/max/overlap и host variation. SELF CPU median≤80% baseline:≤64.0607/72.6513s. Это инженерная цель, не универсальный закон.
- **Защита малых размеров/хвоста:**128/512 median p95/ingest не хуже20% baseline с учётом измеренного spread, иначе явная регрессия/решение; median p99 всех групп не хуже20%, peak RSS каждого group≤1.2×baseline group max. Публиковать max, failure counts, index/storage growth; никаких исключений1-stream ради8-stream выигрыша.
- **Граница:** даже успех этого пакета не закрывает all Raw guards/prefix/recovery/GAP-11–13 и не реализует многоуровневую semantic memory. Старые R-08 критерии/форматы/authority сохраняются.

Следом diagnostic window512 и clear/cumulative counters можно рассмотреть отдельным заданием (не первый блокер); критерии count≤512 после5120ops/tail/copy/totals остаются предложением. Sleep future≥75% history reduction/≤4× growth64→256 требует format/migration/semantic-equivalence решения; его не смешивать с Raw F1.2.

## 11. Итоговый статус, критерии приёмки и ограничения

Технический статус: **F1.1_BASELINE_COMPLETE_FOR_OWNER_REVIEW** в заявленной no-LLM synthetic/component области. Это инженерная регистрация baseline и предложений, не окончательная приёмка владельцем, независимый аудит или разрешение F1.2.

| ID | Критерий задания F1.1 | Статус | Основание |
| --- | --- | --- | --- |
|F11-01 |Исходное состояние однозначно |PASS |23ccf24/tree/clean, все18 checkout_before/after совпали; документационный HEAD2c02810 отделён |
|F11-02 |Воспроизводимость |PASS |18 Raw +12 S/9 diagnostics/9 index/3 B fresh repeats; saved source/seed/corpus hashes/params/env/timeouts |
|F11-03 |Раздельное исследование |PASS |Raw legacy component, S и B разделены; T performance NOT_RUN с обоснованием, не нужен для целевой матрицы |
|F11-04 |Трассировка |PASS |A2/A3/log/artifact hashes,18 primary rows,median/min/max,manifest/catalog/ancestry |
|F11-05 |Пропуски/ошибки/прерывания явны |PASS |18 exit0,0 timeout/signal/errors; generic UNKNOWN сохранён;19 прежних contract tests19/0/0/0, остальные NOT_RUN ниже |
|F11-06 |Integrity/recovery в проверенной области |PASS |Raw/finalized/source parity, consistent independent repeats; S Raw/provenance/reference/resume/keyed tests и index guards из короткой серии; implementation одинаков |
|F11-07 |Обоснованные предложения |PASS |§8–10: reusable mechanisms, semantic/technical separation, risks and quantified proposals; решения не утверждены |
|F11-08 |Runtime/tests/config/contracts неизменны |PASS |Только documentation diff; subtree identity относительно23cc иd02 проверяется при передаче |
|F11-09 |Историческое Evidence сохранено |PASS |Read-only checks/hash manifests, новые summaries отдельно; старый Raw PREPARED закономерно перешёл в COMPLETED владельцем, не переписан новым запуском |

Открыто/NOT_RUN:2h/24h, независимый offered-rate/mixed workload,5min idle,новыйT benchmark,GUI/Tk/LLM/Pi/распределение/physical power-loss/hostile writer tests. NOT_MEASURED:physical disk read bytes по caller,cache-cold I/O,per-file physical wear,aggregate processes,OOM/steady capacity/полезность semantic tiers. Новые T/LLM/24h измерения не требовались для F1.1 и здесь не заявляются. Три repeats/три размера/один corpus не дают окончательного закона runtime time/RSS на любых данных.

GAP-11–13 **OPEN**: измерены и уточнены, не устранены документацией. H01/H12/H13/отклонённые R945c/E не пересматриваются. Самостоятельный Raw run завершён и не должен запускаться снова. Дополнительная команда владельцу не нужна.

Первый документационный запуск регистрации получил0 PASS/0 FAIL/27 setup ERROR/0 SKIP (exit1): Codex не создал parent нового явного --basetemp. Это FileNotFoundError до создания fixture, не ошибка Raw/runtime и не конфликт Evidence. Исходные documentation-tests.log/xml/json сохранены. Для коррекции создан новый parent вне Evidence; только documentation suite повторяется с отдельными retry output/scratch. Точное основание — documentation-setup-diagnosis.json, итог корректирующей проверки — documentation-tests-retry.* и delivery.json. Никакие первичные measurement runs не переисполнялись.

Обязательные короткие docs/static checks, final documentation SHA/push и неизменность primary inventories — delivery.json в новом final-registration root; старые handoff/delivery/первичные файлы сохранены. F1.2/следующие этапы **не начаты**. После регистрации — остановка до отдельного решения владельца.


## 12. Приёмка владельцем и допуск F1.2

**04.12.2026:** владелец явно подтвердил в ответ на проверку приёмки: «F1.1 принят; допуск F1.2 подтверждён». Это отдельное решение owner acceptance в заявленной synthetic/no-LLM/component области после технического F1.1_BASELINE_COMPLETE_FOR_OWNER_REVIEW. Численные результаты18 Raw cases, прежних short matrices, IDs/hashes/SKIP limitations и исторические verdict не переписаны.

[Задание F1.2 и текущий отчёт](../TESTING/ANIMA-F1.2-Raw-Optimization-Report-RU.md) разрешают ограниченный association source access candidate с прежними guards и отдельной полной верификацией. Это не приёмка F1.2, не закрытие GAP-13 и не разрешение F1.3/других направлений. Исходная ветка codex/anima-f1-0-readiness сохранена наb63fa1800550f9002c1e436585d0bbe7b10a2b65.
