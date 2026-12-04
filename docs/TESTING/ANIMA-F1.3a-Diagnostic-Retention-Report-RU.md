# ANIMA — F1.3a: ограничение оперативной диагностической истории

**Решение владельца от 05.12.2026:** **`F1.3a_ACCEPTED_SCOPED`** на implementation snapshot `6d5b433473ea1ec52bf864bb551a27d719c0e412`. [Запись решения и сохраняемые ограничения](#11-решение-владельца-по-f13a-05122026). Все AC-01…AC-11 — PASS в проверенной области. GAP-11 остаётся **OPEN / частично адресован**. Count cap не является абсолютным bytes/RSS cap; desktop/Tk, concurrency и длительная устойчивость не подтверждены. Причина роста длительности регрессии не установлена, наблюдение сохранено для последующего анализа, в частности при работе над Sleep.

**Историческая техническая регистрация на ee18d0d до последующей приёмки владельцем:**

**Измерения:** 04.12.2026. **Полная регрессия и окончательная регистрация:** 05.12.2026. **Итоговый технический статус:** `F1.3a_READY_FOR_OWNER_REVIEW` в заявленной headless-области. На точном implementation SHA `6d5b433473ea1ec52bf864bb551a27d719c0e412` полная доступная регрессия дала **3831 PASS / 0 FAIL / 0 ERROR / 38 SKIP**. Все AC-01…AC-11 — PASS по указанным основаниям. Пропуски desktop/Tk не являются PASS; count cap не является byte/RSS cap. Окончательная приёмка F1.3a остаётся за владельцем.

Предыдущая передача на `3e028e8c14dbfde6a4805dd8dd6cb4bd819644a0` имела статус F1.3a_PARTIAL_AWAITING_FULL_REGRESSION и PREPARED/NOT_RUN. Это историческое состояние handoff; новый результат получен самостоятельным запуском владельца. Регистрация ниже не повторяет испытания и не меняет реализацию/критерии. F1.3b не начат.

## 1. Исходная основа, scope и snapshots

Входной HEAD/upstream `8beffe66f00b05dea95918a4f1f6b5ae08994844`, CLEAN, `codex/anima-f1-2-raw-association`. Runtime implementation subtrees совпадали с `debf47ea7d9105ee23d8f56f6c05aa2c8e7fb0bf`. [F1.2 принят владельцем](ANIMA-F1.2-Raw-Optimization-Report-RU.md#15-решение-владельца-по-f12-04122026) как F1.2_ACCEPTED_SCOPED: его AC-03 FAIL, технический F1.2_PARTIAL_PERFORMANCE_GATE_FAILED, GAP-13 OPEN / частично адресован сохранены. F1.3a разрешён отдельным заданием владельца; это не приёмка нового candidate.

От принятого HEAD создана отдельная ветка `codex/anima-f1-3a-diagnostic-retention`, история/ветка F1.2 не изменены. Baseline **8beffe66f00b05dea95918a4f1f6b5ae08994844** (реализация debf47e); implementation candidate **6d5b433473ea1ec52bf864bb551a27d719c0e412**. Чистые frozen checkouts: `/home/vanko/Projects/ANIMA-F1.3a-baseline-8beffe6-20261204T192220Z` и `/home/vanko/Projects/ANIMA-F1.3a-candidate-6d5b433-20261204T192220Z`. Последующий документационный SHA не подменяет SHA испытаний.

Evidence: `/home/vanko/ANIMA-Evidence/development-sources/F1.3a-20261204T192220Z/` (далее Evidence). Scratch/data: `/home/vanko/ANIMA-Test-Scratch/F1.3a-20261204T192220Z/`, вне Evidence/Git. Python3.14.4/Linux x86_64/pytest9.1.1, UID1000,8logical CPUs, около14.9GiB RAM; доступные RAM/disk записаны в preflight.json. Только синтетические экземпляры, noLLM. Стандартные native A2 process groups/ownership/timeout; чужие процессы не останавливались. Timed diagnostic workers используют RLIMIT_AS1GiB; дополнительные object-bytes observations не вводили hard memory cap. resources={} не CPU/RAM governor. Timeouts35s/case,25s baseline preflight,40s targeted supplemental,15s отдельный R-08. Исходный preflight128/51200 занял1.10s; конечная матрица является короткой проверкой, endurance/LLM/full Raw matrix не запускались.

## 2. Анализ контрактов и потребителей до реализации

Scoped inventory — Evidence/consumers.txt; исходные hashes/preflight и **decision-before-implementation.json** сохранены до изменения runtime и candidate measurements. Изучены фактические [DiagnosticTrace](../../anima/diagnostics/trace.py), [DiagnosticMetrics](../../anima/diagnostics/metrics.py), [Runtime](../../anima/runtime.py), [UnifiedTrace](../../anima/diagnostics/unified_trace.py), [D1](../STAGES/D1_Runtime_Observability.md), [F1.0](../RESEARCH/ANIMA-F1-Readiness-Report-RU.md), [F1.1](../RESEARCH/ANIMA-F1.1-Baseline-Report-RU.md). Полный архитектурный аудит не повторялся.

| Потребитель | Зависимость | Совместимость/граница |
| --- | --- | --- |
| DiagnosticTrace.entries/lines | Порядок и отдельные copies двух полей timestamp/message | Формы записей/list и сигнатуры сохранены; доступна bounded tail, отдельный retention() описывает coverage |
| DiagnosticMetrics.timings/snapshot | Timings только успешно завершённых operations, name/duration_seconds; resources процесса | Поля не переименованы; добавлена retention. Нет прежних p50/p95/p99 полей, поэтому накопительные quantiles не подменяются window quantiles |
| Runtime.snapshot | metrics.snapshot и trace.entries, без статистического агрегирования | Старые поля/вызовы сохранены; добавлен trace_retention. Для неизвестного entries override/wrapper metadata=null, чтобы не приписать ему базовое coverage |
| UnifiedTrace | Наследует RAM trace; record/record_event дописывают persistent Stage6 causal store при bind | Старые сигнатуры/dispatch сохранены. deque/clear относятся только к RAM; store.list_events и persistent history не сокращаются. Целевые Stage6/recovery тесты и отдельный clear/store тест прошли |
| Stage5 smoke/benchmark и Stage6 deep smoke | Свежий trace на каждый finite scenario; benchmark ищет первую resolution запись и сохраняет trace | Добавлено trace_retention в export, чтобы усечённая история была явной. Existing fake-transport tests проверяют tools без LLM; новый тест проверяет coverage восьми benchmark cases |
| Memory/cognitive/choice/Sleep/internal-state tests | Поиск прошлых/последних сообщений, порядок/копии | Все найденные потребители включены в целевые suites; абсолютная полнота lifetime history больше не обещается. Для доказательств всей Stage6 последовательности используется существующий persistent store |
| F1.1 frozen one-off diagnostic observer | Предполагал N retained и traversed list/tuple | Исторический source/Evidence не менялись. Новый сопоставимый observer использует независимый tail oracle и deque-aware graph walker; старый probe не является контрактом бессрочного RAM retention |

Нового logging framework, resource governor, persistent counter store или автоматического экспорта на диск нет. В пределах поставленного владельцем bounded-window изменения совместимость обеспечена неизменными сигнатурами/типами данных и явным дополнительным coverage. Неизвестным overrides не передаются новые kwargs; используются прежние record/measure/entries/timings вызовы. Runtime поддерживает старый duck trace без retention, metadata=null. Inherited базовые методы сохраняют metadata; специализированный UnifiedTrace вызывает super без новых параметров. Старые тесты/ожидания не переписаны.

## 3. Retention, статистика, ошибки и clear epoch

Две независимые стандартные `deque(maxlen=512)`. Выбор512 задан владельцем как исходный ориентир и даёт ограниченное удобное окно; это не оптимум/SLO и не новая глобальная политика хранения. F1.1 показывал около274KiB graph для512 пар с реальными timestamp; текущие paired measurements с одинаковым timestamp имеют другой размер, сравниваются только со своим control.

`record(message)`/`measure(name, operation)` по-прежнему не меняют содержание/return value/исключения. `entries()`/`timings()` возвращают новые list и новые dict; `lines()` сохраняет прежний порядок/формат. Период ограничен последним clear и текущим process lifetime, counters не персистентны.

| Metadata retention() | Значение |
| --- | --- |
| limit |512 записей отдельно на коллекцию |
| epoch |0 при создании; каждый clear увеличивает на1, включая пустойclear |
| total_registered |Число успешных append в данной коллекции после clear |
| retained |Число доступных записей len(collection) |
| evicted |total_registered−retained, точное число вытеснений |
| first_sequence/last_sequence |1-based ordinals зарегистрированных записей внутри epoch; пустое окно →null/null |
| scope/sample_scope |since_clear / retained_window |

Clear освобождает ссылки на retained records, сбрасывает total/evicted/coverage и начинает новую epoch; не изменяет Raw/Memory/Knowledge/ledger, persistent UnifiedTrace, прочие экземпляры и process resource counters. Операция metrics, внутри которой вызван clear, при успешном завершении регистрируется в новой epoch (append time). Snapshot dictionaries/metadata независимы от внутреннего состояния.

Metrics по-прежнему не добавляет timing, когда operation возбуждает исключение; то же исключение передаётся вызывающему коду. Invalid name/noncallable/invalid trace message не меняют counters. `total_registered` timings означает **успешные timings**, не attempts/все ошибки. Отдельный error counter не введён. UnifiedTrace сохраняет прежнюю последовательность RAM append до persistent validation/write: ошибка unbound record_event или persistent write не отменяет уже зарегистрированное RAM сообщение. Поэтому trace total не является числом успешных durable writes. Эти различия проверены/не скрыты.

Новые consumer quantiles относятся только к доступным timings, а не всем операциям lifetime. В measurement tables quantiles snapshot latency описывают observer20samples, не значения накопленных timings. resources.cpu/max_rss остаются процессными cumulative/peak, clear их не сбрасывает. Streaming approximate quantiles не вводились. Одновременные mutation/clear/snapshot не получили нового atomic/thread-safety контракта; поддерживаемый основной Runtime синхронный, многопоточность требует отдельной проверки.

## 4. Размер записей и границы count cap

Trace entry содержит timestamp (обычно23символа) и непустой string message; timing — string name и float duration. Нет общего максимума длины message/name или дополнительных payload полей persistent UnifiedTrace. Целевой тест сохранил без обрезания message/name длиной1 048 576 Unicode-символов. Это тестовый размер, не установленный максимум. Наличие512слотов не гарантирует абсолютный предел RAM: произвольные строки, объекты внешних owners, allocator, snapshot copies и counters (разрядность растёт) остаются факторами. Ссылки, удерживаемые внешним snapshot consumer, находятся вне этого cap.

**Byte budget OPEN:** максимальные bytes/длина/политика truncation требуют отдельного контрактного решения; здесь ни сообщения, ни имена/контекст не обрезаются. Persistent trace.db не является автоматическим новым overflow sink: прежний optional Stage6 механизм не менялся. GAP-11 не закрывается полностью: остаются EventBus/aggregate load, другие histories/процессы и resource scheduling. Raw/Memory/Knowledge/Evidence вообще не являются объектом eviction.

## 5. Целевые проверки и точность oracle

| Проверка | Snapshot | Результат |
| --- | --- | --- |
| Первичная рабочая выборка |working tree доcommit |33PASS/1FAIL: новый тест ошибочно индексировал существующий Stage6TraceEvent dataclass какdict; исправлен доступ атрибута, runtime не изменялся ради этого результата; negative сохранён |
| Расширенная рабочая выборка |working tree |152PASS; дополнительные tool suites70PASS; финальные новые tests23PASS |
| f13a-targeted-20261204T192220Z |clean6d5b433 |**230PASS/0FAIL/ERROR/SKIP**, JUnit14.856s;23new retention cases включены |
| f13a-integrity-20261204T192220Z |clean6d5b433 |**154PASS/0FAIL/ERROR/SKIP**, JUnit5.784s; прежние недостающие F1.2 Event/Provenance/Knowledge/index/source/finalized-owner integrity suites |
| Отдельный R-08 вtargeted run |clean6d5b433 |FUNCTIONAL_GATE_PASS;128reports,0model calls, p95**7.807ms**<100, SELF RSS**34676KiB**<262144; Identity/reopen/index/source_links accounted |

Новые tests отдельно параметризуют обе коллекции на **0/1/128/511/512/513/2048/5120/51200**. Независимый oracle проверяет уникальные имена/сообщения последних512 в правильном порядке, counters/evicted/first-last, copy mutation, clear/refill/повторныйclear. Deterministic metrics clock проверяет durations без patch общей process time module. Проверены invalid input/callback exception identity, clear внутри operation, большой payload без truncation, Runtime noLLM metadata/legacy override/instance wrapper, UnifiedTrace persistent survival и прежний append-before-error. Дополнительный export test проверяет coverage реальных восьми synthetic Stage5 benchmark cases на fake transport.

Все42коротких native run (preflights, targeted,30matrix,6B,integrity,2byte observations) завершены exit0/A3 CONSISTENT/authoritative. Generic UNKNOWN native producer не переименовывается в автоматический PASS; инженером проверены первичные assertions/JUnit/JSON. Исходные отрицательные editing/fixture/registration попытки сохранены в Evidence: неверный ожидаемый83/84Raw count вregistrar исправлен по месту snapshot (до второго context exit), collision ключа snapshot latency/source binding разделён вregister-short-v3.py; первичные данные не менялись, испытания не повторялись.

## 6. Сравнительные diagnostic measurements

Матрица **128/512/2048/5120/51200 × baseline/candidate ×3fresh process/state =30cases**. NoRaw ingestion/LLM. Observer diagnostic-probe-v2.py: тот же corpus `probe-XXXXXX seed=131`, metrics.measure(no-op),20snapshots какF1.1; общий fixed timestamp устраняет format noise. Исходный F1.1 observer/исторические числа не переписаны; текущие bytes/CPU не сравниваются причинно с другим import/timestamp режимом F1.1.

Во всех matched pairs corpus hash/seed/params одинаковы. Candidate counters каждой коллекции =N, retained=min(N,512), evicted=max(0,N−512); порядок доказан тестовым oracle, trace tail также проверен observer. Times добавления — batched mean ns/record, затем median3independent repeats; это не per-operation percentile. Snapshot p50/p95/p99/max — nearest rank по20samples, поэтому p99=max при таком sample count; это не устойчивое описание редкого хвоста.

CPU work включает добавление/oracle/readback/20snapshots, исключает deep walker и error negative; SELF peak до/после walker раскрыт. Workload observer удерживает full corpus изNстрок, его вклад виден вRSS и не является product retention leak. Deep traversal учитывает dict/list/tuple/deque с id dedup, не весь allocator/глобалы функций/class objects. Owner graph дополнительно учитывает vars и counters; это оценка graph bytes, не абсолютная RAM.

### 6.1. Медианы [min;max], B→C

| N | records B→C в каждой | combined deep bytes B→C | snapshot p50 ms B→C | snapshot p95 ms B→C | CPU work s B→C | peak SELF KiB B→C |
| --- | --- | --- | --- | --- | --- | --- |
| 128 | 128→128 | 60665.0000 [60665.0000;60665.0000] → 62137.0000 [62137.0000;62137.0000] | 0.0197 [0.0193;0.0200] → 0.0216 [0.0209;0.0239] | 0.0314 [0.0307;0.0370] → 0.0442 [0.0400;0.0454] | 0.0006 [0.0006;0.0007] → 0.0007 [0.0007;0.0008] | 24616.0000 [24616.0000;24616.0000] → 24616.0000 [24616.0000;24616.0000] |
| 512 | 512→512 | 241273.0000 [241273.0000;241273.0000] → 242809.0000 [242809.0000;242809.0000] | 0.0943 [0.0769;0.1235] → 0.0786 [0.0784;0.0805] | 0.1470 [0.1035;0.1512] → 0.1049 [0.1014;0.1163] | 0.0045 [0.0030;0.0047] → 0.0030 [0.0030;0.0031] | 24744.0000 [24616.0000;24744.0000] → 24744.0000 [24744.0000;24744.0000] |
| 2048 | 2048→512 | 966649.0000 [966649.0000;966649.0000] → 242809.0000 [242809.0000;242809.0000] | 0.5535 [0.4036;0.6097] → 0.0840 [0.0796;0.1004] | 0.8746 [0.5438;1.3305] → 0.1145 [0.1071;0.1435] | 0.0145 [0.0120;0.0174] → 0.0044 [0.0041;0.0048] | 24744.0000 [24744.0000;24744.0000] → 24744.0000 [24744.0000;24744.0000] |
| 5120 | 5120→512 | 2408633.0000 [2408633.0000;2408633.0000] → 242809.0000 [242809.0000;242809.0000] | 1.2383 [1.1654;1.5177] → 0.0816 [0.0700;0.0846] | 2.2972 [2.0002;2.3874] → 0.1027 [0.1024;0.1044] | 0.0374 [0.0359;0.0425] → 0.0070 [0.0069;0.0080] | 27920.0000 [27908.0000;27920.0000] → 24744.0000 [24744.0000;24744.0000] |
| 51200 | 51200→512 | 24133945.0000 [24133945.0000;24133945.0000] → 242809.0000 [242809.0000;242809.0000] | 21.9968 [21.9800;23.5758] → 0.0873 [0.0793;0.1546] | 37.9556 [29.7560;40.8046] → 0.1310 [0.1268;0.1832] | 0.5258 [0.5128;0.5867] → 0.0496 [0.0482;0.0672] | 95080.0000 [94984.0000;95144.0000] → 24744.0000 [24744.0000;24744.0000] |

### 6.2. Все30независимых повторов

| N | B/C | repeat | retained trace/timings | total каждого | evicted каждого | deep/shallow bytes | snapshot p50/p95/p99/max ms | CPU s | SELF peak KiB |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 128 | B | 1 | 128/128 | 128 | 0 | 60665/2160 | 0.019717/0.036955/0.039562/0.039562 | 0.000641 | 24616 |
| 128 | B | 2 | 128/128 | 128 | 0 | 60665/2160 | 0.019329/0.030740/0.037994/0.037994 | 0.000621 | 24616 |
| 128 | B | 3 | 128/128 | 128 | 0 | 60665/2160 | 0.020037/0.031384/0.039222/0.039222 | 0.000654 | 24616 |
| 128 | C | 1 | 128/128 | 128 | 0 | 62137/3632 | 0.021650/0.045422/0.058663/0.058663 | 0.000704 | 24616 |
| 128 | C | 2 | 128/128 | 128 | 0 | 62137/3632 | 0.020944/0.040008/0.040983/0.040983 | 0.000701 | 24616 |
| 128 | C | 3 | 128/128 | 128 | 0 | 62137/3632 | 0.023930/0.044224/0.054273/0.054273 | 0.000840 | 24616 |
| 512 | B | 1 | 512/512 | 512 | 0 | 241273/8432 | 0.076887/0.103523/0.152781/0.152781 | 0.003023 | 24616 |
| 512 | B | 2 | 512/512 | 512 | 0 | 241273/8432 | 0.123529/0.151192/0.238017/0.238017 | 0.004463 | 24744 |
| 512 | B | 3 | 512/512 | 512 | 0 | 241273/8432 | 0.094306/0.147038/0.184381/0.184381 | 0.004732 | 24744 |
| 512 | C | 1 | 512/512 | 512 | 0 | 242809/9968 | 0.080466/0.101431/0.147768/0.147768 | 0.003107 | 24744 |
| 512 | C | 2 | 512/512 | 512 | 0 | 242809/9968 | 0.078559/0.104869/0.134192/0.134192 | 0.003045 | 24744 |
| 512 | C | 3 | 512/512 | 512 | 0 | 242809/9968 | 0.078403/0.116323/0.139745/0.139745 | 0.002960 | 24744 |
| 2048 | B | 1 | 2048/2048 | 2048 | 0 | 966649/36464 | 0.553510/0.874630/1.117438/1.117438 | 0.014500 | 24744 |
| 2048 | B | 2 | 2048/2048 | 2048 | 0 | 966649/36464 | 0.403648/0.543792/1.019244/1.019244 | 0.011963 | 24744 |
| 2048 | B | 3 | 2048/2048 | 2048 | 0 | 966649/36464 | 0.609700/1.330532/1.357214/1.357214 | 0.017448 | 24744 |
| 2048 | C | 1 | 512/512 | 2048 | 1536 | 242809/9968 | 0.079592/0.107146/0.142614/0.142614 | 0.004052 | 24744 |
| 2048 | C | 2 | 512/512 | 2048 | 1536 | 242809/9968 | 0.100382/0.143524/0.175706/0.175706 | 0.004773 | 24744 |
| 2048 | C | 3 | 512/512 | 2048 | 1536 | 242809/9968 | 0.084010/0.114521/0.149211/0.149211 | 0.004405 | 24744 |
| 5120 | B | 1 | 5120/5120 | 5120 | 0 | 2408633/83760 | 1.165412/2.387370/2.968976/2.968976 | 0.035862 | 27908 |
| 5120 | B | 2 | 5120/5120 | 5120 | 0 | 2408633/83760 | 1.238250/2.000250/3.981057/3.981057 | 0.037379 | 27920 |
| 5120 | B | 3 | 5120/5120 | 5120 | 0 | 2408633/83760 | 1.517690/2.297222/4.238799/4.238799 | 0.042451 | 27920 |
| 5120 | C | 1 | 512/512 | 5120 | 4608 | 242809/9968 | 0.084628/0.102670/0.167880/0.167880 | 0.006855 | 24744 |
| 5120 | C | 2 | 512/512 | 5120 | 4608 | 242809/9968 | 0.069971/0.104410/0.159095/0.159095 | 0.008008 | 24744 |
| 5120 | C | 3 | 512/512 | 5120 | 4608 | 242809/9968 | 0.081630/0.102428/0.163172/0.163172 | 0.006992 | 24744 |
| 51200 | B | 1 | 51200/51200 | 51200 | 0 | 24133945/888752 | 21.980022/40.804614/48.040148/48.040148 | 0.586688 | 94984 |
| 51200 | B | 2 | 51200/51200 | 51200 | 0 | 24133945/888752 | 23.575848/37.955635/38.973774/38.973774 | 0.525790 | 95080 |
| 51200 | B | 3 | 51200/51200 | 51200 | 0 | 24133945/888752 | 21.996776/29.755965/38.548208/38.548208 | 0.512760 | 95144 |
| 51200 | C | 1 | 512/512 | 51200 | 50688 | 242809/9968 | 0.154554/0.183200/0.260275/0.260275 | 0.067204 | 24744 |
| 51200 | C | 2 | 512/512 | 51200 | 50688 | 242809/9968 | 0.079263/0.131036/0.142275/0.142275 | 0.049567 | 24744 |
| 51200 | C | 3 | 512/512 | 51200 | 50688 | 242809/9968 | 0.087286/0.126848/0.170862/0.170862 | 0.048218 | 24744 |

### 6.3. Добавление и сохранение стоимости малого окна

Правило AC-06 записано **до реализации/candidate measurements** в decision-before-implementation.json: сравнить median трёх batched mean add costs и median snapshot p50 для128/512. Если baseline≥5µs, разрешён рост≤20%; при baseline<5µs — абсолютное увеличение≤1µs. Граница5µs делает20%=1µs; floor является заранее выбранным practical measurement tolerance, не аппаратным разрешением clock или serviceSLO. Relative/absolute/spread публикуются; правило не менялось после данных. В фактических точках все ratios также≤1.20, поэтому PASS не зависит от разрешённого floor.

| N | Метрика | B median ns | C median ns | delta ns | ratio | допустимое delta ns | verdict |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 128 | trace_add_ns_per_record | 335.805 | 371.812 | 36.008 | 1.107228 | 1000.000 | PASS |
| 128 | metrics_add_ns_per_record | 521.117 | 590.586 | 69.469 | 1.133307 | 1000.000 | PASS |
| 128 | p50_ms | 19717.000 | 21650.000 | 1933.000 | 1.098037 | 3943.400 | PASS |
| 512 | trace_add_ns_per_record | 531.564 | 335.377 | -196.188 | 0.630924 | 1000.000 | PASS |
| 512 | metrics_add_ns_per_record | 2449.992 | 1693.883 | -756.109 | 0.691383 | 1000.000 | PASS |
| 512 | p50_ms | 94306.000 | 78559.000 | -15747.000 | 0.833022 | 18861.200 | PASS |

AC-05: при одинаковом окне512 наN512/2048/5120/51200 combined candidate graph **242809B** во всех этих точках; owner graph в основных fresh-process измерениях **243901B**. Median snapshot0.078559/0.084010/0.081630/0.087286ms не растёт пропорционально100×N. Baseline graph241273→24133945B, snapshot0.094306→21.996776ms. Это конечное наблюдение bounded window, не математическое доказательство постоянного времени/RSS. Растущие cumulative integers, variable strings и observer/allocator остаются ограничениями.

Раздельные shallow/deep bytes дополнительно измерены native A2 object-bytes-b/c наfresh объектах во всех5размерах×3; один процесс на сторону переиспользуется, поэтому это **не** повторCPU/RSS/latency trial. Separate graphs считают shared keys отдельно и не должны суммироваться как deduplicated combined graph.

| N | B trace deep/shallow | B metrics deep/shallow | C trace deep/shallow | C metrics deep/shallow |
| --- | --- | --- | --- | --- |
| 128 | 32730/1080 | 27863/1080 | 33466/1816 | 28599/1816 |
| 512 | 130330/4216 | 110871/4216 | 131098/4984 | 111639/4984 |
| 2048 | 522202/18232 | 444375/18232 | 131098/4984 | 111639/4984 |
| 5120 | 1301562/41880 | 1106999/41880 | 131098/4984 | 111639/4984 |
| 51200 | 13039738/444376 | 11094135/444376 | 131098/4984 | 111639/4984 |

Полные3повтора/owner sizes каждой коллекции сохранены вper-collection-bytes.json. Distinct object __dict__ sharing/allocator даёт небольшие variations owner size, не скрытые records. Ошибочная measure операция распространяет то же исключение и не добавляет timing во всех матричных cases; error counter не синтезируется.

## 7. Интеграционный B без LLM

Переиспользован неизменный F1.1 probe-v3.py вmodebase:64sequential reports512chars +16prepared requests,1s idle, stop/context exit/reopen,3fresh baseline и3candidate процесса. Это producer с ожиданием ack, **не** независимый входной поток/open-loop burst/backpressure/endurance test. Все80ack IDs найдены безduplicate вRaw; identity/ledger согласованы,83Raw rows в snapshot послеreopen (до завершающего sleep), source dataизолированы. Trace195/timings65 измеряются после64reports, доprepared16; в этой короткой Bточке окно ещё не переполнено. Overflow вRuntime отдельно проверен600direct records безRaw.

| B/C | repeat | report p50/p95/p99/max ms | prepared16 p95 ms | exit sleep ms | reopen wake ms | CPU s | SELF peak KiB | trace/timings |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| B | 1 | 9.6732/14.7251/17.3403/17.3403 | 15.3171 | 6.8077 | 20.8540 | 0.679692 | 35616 | 195/65 |
| B | 2 | 8.8542/12.1612/14.5196/14.5196 | 19.5621 | 7.6211 | 21.2119 | 0.647180 | 35472 | 195/65 |
| B | 3 | 8.6737/12.0188/13.7537/13.7537 | 12.6870 | 11.4525 | 17.3969 | 0.630434 | 35416 | 195/65 |
| C | 1 | 7.9162/12.5213/15.5830/15.5830 | 13.9543 | 7.8454 | 20.4931 | 0.641113 | 35224 | 195/65 |
| C | 2 | 9.1163/11.8971/16.1335/16.1335 | 14.4726 | 7.6645 | 27.2561 | 0.674478 | 35396 | 195/65 |
| C | 3 | 8.5805/12.8589/14.1288/14.1288 | 16.7633 | 7.5624 | 27.9483 | 0.654131 | 35520 | 195/65 |

Median reportp95 B12.1612→C12.5213ms (+2.96%), CPU0.647180→0.654131s, peak35472→35396KiB; noLLM/identity/recovery assertions PASS. Это ограниченное сравнение B с существенной Raw составляющей, не пересмотр F1.2 ingestion gate и не повтор его полной18/36caseматрицы.

## 8. Изменённые компоненты и критерии приёмки

| Путь | Изменение |
| --- | --- |
| anima/diagnostics/trace.py | deque512, totals/epoch и retention metadata; entries/lines/order/validation сохранены |
| anima/diagnostics/metrics.py | deque512, totals/epoch, nullable metadata snapshot; successful-only timings/resources сохранены |
| anima/runtime.py | trace_retention рядом с прежним trace list; для неизвестного entries override metadata=null |
| scripts/run_stage5_smoke.py, benchmark_stage5_v2.py, run_stage6_deep_smoke.py | trace_retention в существующих exports; нового executor или LLM run нет |
| tests/test_f13a_diagnostic_retention.py |23 новых oracle/negative/override/clear/payload/persistent/export cases; прежние tests не изменены |

Критерии относятся к **F1.3a**. Его AC-03 проверяет counters и не является F1.2 AC-03 ingestion, который остаётся FAIL после scoped owner acceptance.

| ID | Статус | Основание |
| --- | --- | --- |
| AC-01 | PASS | На 5120/51200 каждая коллекция удерживает512 records; totals=N/evicted=N−512 подтверждены oracle и30 matrix cases |
| AC-02 | PASS | Последние512 уникальных records в правильном порядке; отдельные trace/metrics tests |
| AC-03 | PASS | Точные total/evictions/coverage/epoch и successful timings против независимого oracle; error semantics сохранены |
| AC-04 | PASS | Копии list/dict/metadata не изменяют коллекцию; clear/reset/refill/повторный clear проверены |
| AC-05 | PASS | На одинаковом512 окне graph242809B и snapshot0.0786…0.0873ms при N512…51200; пропорциональный рост поN в этой серии отсутствует. Это не абсолютная RAM гарантия |
| AC-06 | PASS | Правило зафиксировано до данных, все6 gates PASS; все наблюдаемые relative ratios также≤1.20; короткий B p95+2.96% |
| AC-07 | PASS | Static consumer inventory,230+154 targeted и полная регрессия: legacy overrides, Stage5/6 exports, Runtime/UnifiedTrace сохраняют работоспособность в заявленной области |
| AC-08 | PASS | Все3846 прежних test IDs сохранили исходы; Raw/Memory/Knowledge/agent/provenance/recovery/source/owner cases прошли. Отдельный R-08 PASS; F1.2_ACCEPTED_SCOPED и его отрицательный AC-03 не изменены |
| AC-09 | PASS | Точный6d5b433:3831PASS/0FAIL/0ERROR/38классифицированных headless SKIP;3846прежних IDs/исходов сохранены,23новых PASS,0удалённых |
| AC-10 | PASS | Точные SHA/tree/corpus/seed/params/A2/A3/primary manifests перепроверены; все43native runs подтверждены, отрицательные и исторические Evidence/решениеF1.2 сохранены |
| AC-11 | PASS | Только RAM diagnostics/coverage exports/tests/docs; нет Raw/Sleep/Governor/scheduler или других этапов |

## 9. Окончательная регистрация полной регрессии

Фактический входной HEAD/upstream этой регистрации — `3e028e8c14dbfde6a4805dd8dd6cb4bd819644a0`, ветка `codex/anima-f1-3a-diagnostic-retention`, CLEAN. Все implementation subtrees anima/labs/scripts/tests/config идентичны испытанному 6d5b433. Проверены primary `plan.json`, `terminal.json`, JUnit XML, stdout/stderr, A3 и source manifest. Snapshot SHA **6d5b433473ea1ec52bf864bb551a27d719c0e412**, tree **848ab6cbd7acb699832bb17d347dad7770f29ea3**; checkout before/after clean/exact. Plan SHA-256 **e1d2967cb1bdfecff56b2b1af596928f3d96f6714454a2ea0376ec62f7956b7c** совпал с подготовленным handoff.

Run `f13a-full-c-20261204T192220Z`: A2 **COMPLETED / PROCESS_EXIT / exit0**, signal=null, termination_reason=null; таймаута/ошибки исполнения нет. A3 **CONSISTENT / authoritative**, issues=[], source/artifact/log hashes согласованы. A3 check выполнен штатным механизмом без перезаписи primary Evidence. Детерминированные native statuses и инженерный verdict различаются: COMPLETED/UNKNOWN сами по себе не заменяют проверку JUnit и AC.

| Полная регрессия | Implementation SHA | PASS | FAIL | ERROR | SKIP | IDs | A2 wall s | JUnit suite s |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| F1.2 R1: f12r1-full-c-20261204T181305Z |debf47ea7d9105ee23d8f56f6c05aa2c8e7fb0bf |3808 |0 |0 |38 |3846 |422.7017 |421.797 |
| F1.3a: f13a-full-c-20261204T192220Z |6d5b433473ea1ec52bf864bb551a27d719c0e412 |3831 |0 |0 |38 |3869 |536.2175 |535.283 |

Все **3846 test IDs принятой реализации F1.2 сохранены**, удалённых 0; все их поимённые исходы совпали. Добавлены ровно **23 cases tests/test_f13a_diagnostic_retention.py**, все PASS. JUnit IDs включая unittest classes совпали с сохранённой collection.json. Новые тесты отдельно покрывают обе коллекции на 0/1/128/511/512/513/2048/5120/51200, независимые копии, clear/refill/epoch, ошибки, large payload, override/wrapper compatibility, persistent UnifiedTrace и export coverage. Существующие tests/ожидания не менялись. Отсутствие известных семантических/source/provenance/recovery/agent регрессий подтверждено этим набором, а не универсально для любых workloads.

### Классификация всех 38 SKIP

Поимённый набор, тип и причины **идентичны F1.2**:31 `desktop unavailable`,6 `Desktop unavailable`,1 `Tk display unavailable`. Все обусловлены недоступным desktop/Tk в headless окружении; новых пропусков 0, пропуски не объявляются PASS.

| Модуль tests/ | SKIP | Область ограничения |
| --- | --- | --- |
| test_dev_console_audit_refinement.py | 2 | desktop/Tk unavailable |
| test_dev_console_execution.py | 1 | desktop/Tk unavailable |
| test_dev_console_interactions.py | 1 | desktop/Tk unavailable |
| test_dev_console_native.py | 4 | desktop/Tk unavailable |
| test_dev_console_packaging.py | 2 | desktop/Tk unavailable |
| test_dev_console_popup_gesture.py | 2 | desktop/Tk unavailable |
| test_dev_console_reporting.py | 1 | desktop/Tk unavailable |
| test_dev_console_visual.py | 19 | desktop/Tk unavailable |
| test_dev_console_workflows.py | 6 | desktop/Tk unavailable |

Все 38 IDs/точные reasons и 23 добавления перечислены в Final Evidence/full-regression.json; там же suite durations и сравнение исходов. Primary stdout заканчивается 3831passed/38skipped за 535.38s; этот console interval не подменяет A2 wall536.2175s или JUnit535.283s.

### Длительность suite и границы вывода

JUnit suite выросла 421.797→535.283s (+113.486s, около 26.9%);23 новых cases суммарно 0.257s. Это разные исполнения в разные интервалы host; причина изменения длительности **не изолирована**. Наибольшие case deltas сохранены в full-regression.json, включая неизменённые Sleep large-source tests. Новая функциональная регрессия по исходам не обнаружена. Из длительности whole suite нельзя делать причинный вывод о стоимости diagnostic operation; она не является заранее утверждённым AC-06 matched gate. Наблюдение не скрыто, но новый gate/ослабление порога/повтор до желаемого времени не вводились. Возможность связанного performance-ограничения остаётся предметом дальнейшего наблюдения при отдельной работе.

## 10. Итоговое сопоставление, Evidence и технический статус

Повторно проверены все **43 native runs**:42 ранее выполненных коротких runs и текущая полная регрессия. Их точные SHA/checkout/inputs/artifacts/logs/A3 согласованы; повторов trials при регистрации нет. Все 30diagnostic rows совпали с primary artifacts, всеmedian/min/max/values и 6AC-06 gates независимо пересчитаны и совпали с зарегистрированными. Шесть B-прогонов и раздельные object-bytes observations также сопоставлены с primary JSON. R-08 повторно не запускался: сохранённый результат того же 6d5b433 FUNCTIONAL_GATE_PASS, p957.807ms, SELF RSS34676KiB, clean/exact SHA подтверждён.

Итоговые показатели из ранее завершённых сопоставимых измерений; B=8beffe6 (реализация debf47e), C=6d5b433. Данные не приписываются новому документационному коммиту.

| Ops | Retained на коллекцию B→C | Combined graph B→C bytes | median snapshot p50 B→C ms |
| --- | --- | --- | --- |
|128 |128→128 |60665→62137 |0.019717→0.021650 |
|512 |512→512 |241273→242809 |0.094306→0.078559 |
|2048 |2048→512 |966649→242809 |0.553510→0.084010 |
|5120 |5120→512 |2408633→242809 |1.238250→0.081630 |
|51200 |51200→512 |24133945→242809 |21.996776→0.087286 |

При 51200 total_registered=51200 иevicted=50688 отдельно дляtrace/metrics; first_sequence=50689,last_sequence=51200 вepoch0. На одинаковом 512 окне конечная серия не показывает пропорционального роста snapshot/удерживаемого graph поN. Add-cost малых точек: на 128 trace+36.0ns (+10.72%), metrics+69.5ns (+13.33%), snapshot+9.80%; на 512 все соответствующие медианы ниже control. Все actual ratios≤1.20; заранее заданный submicrosecond floor не менялся и не был необходим для PASS в этих точках. CPU/RSS, min/max, все повторы и отдельные размеры каждой коллекции остаются в §6/первичных файлах; эти данные не являются RAM cap/physical I/O или универсальным constant-cost доказательством. Короткий B p95 12.1612→12.5213ms (+2.96%), identity/reopen/ack/ledger assertions прошли.

**`F1.3a_READY_FOR_OWNER_REVIEW`**: все AC-01…AC-11 выполнены в заявленной headless/corpus области; обязательная доступная регрессия завершена с 0 FAIL/ERROR. Это техническая готовность к рассмотрению владельцем, **не** owner acceptance, stable release или независимый аудит. Прежний PARTIAL/NOT_RUN handoff на 3e028e8 сохранён в Git и исходных Evidence; завершённый run повторно не запускается, новой команды исполнения не требуется.

### Остаточные ограничения и GAP-11

**GAP-11 OPEN / частично адресован в RAM diagnostics.** Count cap не является byte cap/Resource Governor: длины message/name не ограничены и не обрезаются, consumer-held snapshots и другие очереди/процессы/persistent traces находятся вне cap. Не введены новый error counter, lifetime quantiles или mandatory persistent diagnostic counters. Неуспешные metric operations по-прежнему не попадают в timings; trace total считает RAM acceptance, а не успешные durable writes. Resources CPU/maxRSS остаются process lifetime/peak и clear их не сбрасывает.

Thread-safe/atomic concurrent snapshot, aggregate RSS/CPU, physical I/O, desktop/Tk coverage и длительная устойчивость 2h/24h не доказаны. Текст/данные произвольного размера, GC/allocator и вариации host остаются ограничениями. Увеличение wall time whole suite отмечено отдельно выше, причинный механизм не установлен. Полная persistent Stage6 causal history, Raw/Memory/Knowledge/ledger и исторические Evidence не сокращались.

### Источники и сохранность

Исходные Evidence §1–7: `/home/vanko/ANIMA-Evidence/development-sources/F1.3a-20261204T192220Z/`. Финальная регистрация отдельно: `/home/vanko/ANIMA-Evidence/development-sources/F1.3a-final-registration-20261204T222615Z/`. Во второй директории:

- register-results.py — анализ сохранённых источников, без запуска испытаний;
- full-regression.json — сводка 3869 cases/сравнение сF1.2/всеSKIP/счётчики/durations;
- A2-A3-verification.json —43run bindings, source/receipt validation;
- comparison-summary.json/AC06-verification.json — независимый пересчёт прежних повторов/неизменных gates;
- primary-manifest-before.json/preservation.json — контрольные суммы и проверка сохранности исходных данных, включая F1.2 owner-decision artifacts;
- acceptance.json — итоговые 11 PASS/технический статус/границы, без owner acceptance;
- documentation-checks.json/static-checks.json/delivery.json — короткие проверки, окончательный документационный SHA, идентичность implementation trees, чистота и доставка вorigin.

Первичные full run/старые preflight/matrix/negative/handoff Evidence не перезаписывались. F1.2_ACCEPTED_SCOPED, его AC-03 FAIL и GAP-13 OPEN / частично адресован сохранены; canonical report F1.2 совпал с принятым blob8beffe6. Повторная полная регрессия документационного commit не нужна: меняются только Markdown отчёт/индексы/актуальные статусы, все implementation subtrees совпадают с 6d5b433. Старые результаты остаются привязанными к исходным SHA.

Короткие проверки по [регламенту](../development.md#изменения-только-документации) пройдены: documentation tests —27 PASS/0FAIL/ERROR/SKIP, static/generated/diff checks —exit0. Точные команды/JUnit/exit codes и обязательные postcommit checks находятся в Final Evidence. В Git не добавляются журналы, синтетические экземпляры, архивы или личные настройки. Рабочая ветка `codex/anima-f1-3a-diagnostic-retention` отправляется вorigin без merge/stable/force-push/релиза. В этой регистрации runtime/tests/config/contracts и критерии не меняются. F1.3b, оптимизация Raw/Sleep, Governor/scheduler/Standby и направленияA/M/C не начаты. После фиксации/доставки работа остановлена; окончательная приёмка F1.3a остаётся за владельцем.

## 11. Решение владельца по F1.3a (05.12.2026)

**Итоговый статус приёмки: `F1.3a_ACCEPTED_SCOPED`.** Источник — явное сообщение владельца «ANIMA — решение владельца по F1.3a» в текущем задании. Владелец принимает F1.3a на implementation snapshot **`6d5b433473ea1ec52bf864bb551a27d719c0e412`**. Это решение владельца в проверенной области, отдельно от технического статуса F1.3a_READY_FOR_OWNER_REVIEW и независимого аудита. Технические результаты §1–10 и матрица критериев сохранены без изменения.

Основания:

- **AC-01…AC-11 — PASS**.
- Полная доступная регрессия принятого snapshot: **3831 PASS, 0 FAIL, 0 ERROR, 38 SKIP**; все прежние test IDs и их исходы сохранены.
- Ограниченность оперативных диагностических коллекций подтверждена; семантика counters, evictions, coverage, clear и snapshot сохранена.
- Совместимость существующих потребителей подтверждена в проверенной области.
- **R-08 — PASS**.

Приёмка не снимает ограничения:

- **GAP-11 — OPEN / частично адресован**.
- Count cap не является абсолютным ограничением bytes/RSS.
- Desktop/Tk, concurrency и длительная устойчивость не подтверждены;38 SKIP не превращаются в PASS.
- Причина увеличения продолжительности полной регрессии **не установлена**.

Наблюдение о длительности **421.797→535.283s по JUnit** и соответствующее сравнение §9 сохраняются для последующего анализа, **в частности при работе над Sleep**. Это не установленный механизм регрессии и не основание повторять завершённые испытания без новых оснований. Критерии и первичные результаты не пересматриваются ради PASS.

Эта запись меняет только документацию: реализация, counters/retention policy, runtime/tests/config и исторические Evidence неизменны. Регистрация результатов на `ee18d0dba8dc185295ff2a089178516ff4414ee7` сохраняется в истории; приёмка относится к6d5b433, а не к новому документационному коммиту. F1.2_ACCEPTED_SCOPED, его AC-03 FAIL и GAP-13 OPEN / частично адресован также сохранены.

Новая запись решения, короткие documentation/static checks и доставка: `/home/vanko/ANIMA-Evidence/development-sources/F1.3a-owner-acceptance-20261204T224355Z/` (`owner-decision.json`, `preflight.json`, `checks.json`, `delivery.json`). Предыдущие Evidence не перезаписываются. **F1.3b не начат и требует отдельного задания.** После фиксации решения и отправки ветки в origin работа остановлена.
