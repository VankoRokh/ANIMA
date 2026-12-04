# ANIMA — F1: предлагаемый протокол технических испытаний

**Дата:** 04.12.2026. **Статус:** PROPOSED, не утверждённый gate. Подготовлено в F1.0; длительные сценарии **NOT_RUN**. [Диагностика](../RESEARCH/ANIMA-F1-Readiness-Report-RU.md) содержит выполненные короткие измерения, [план реализации](../ROADMAP/ANIMA-F1-Implementation-Plan-RU.md) — предложения. Ни этот текст, ни A2 COMPLETED не означают готовность F1 или подтверждение H01/H12/H13.

## 1. Объект и границы

Исходный SHA — `a9057af371a2174685ae337817ca863951f37c3e`; деревья реализации совпадают с испытанным F0 `d02f765d60830aecb796f13fd930436ce45c2007`. Будущий implementation candidate должен иметь собственный точный clean SHA/tree, идентичную спецификацию нагрузки и отдельные результаты. Full F0 3784/0/0/38 сохраняет свою привязку, не заменяет этот протокол.

Три разных composition profile фиксируются раздельно:

- **B:** существующий `anima.release_v01`, один writer, stdin JSONL, Runtime/Raw/Memory/state, без LLM и sleep_runtime. Обязательный минимум для предлагаемых испытаний: status/report/search_events/context/stop, сохранение Identity и восстановление подтверждённых записей.
- **S:** существующая opt-in SleepRuntimeIntegration с явным job/processor/store, chunk budget и checkpoint. Это дополнительная сборка, а не действующий фон B. Смешанный сценарий использует кооперативное чередование Runtime/Sleep на безопасных границах; независимые writers в один data-dir не допускаются.
- **T:** существующий sandbox Typed Core/endurance driver: keyed ingress/outbox/replay/restarts. Его доказательства не объявляются результатами B или реальных исполнительных инструментов.

Нет новых источников, LLM-исследований, GUI, GPU, Pi, распределения и обучения весов. Отсутствие optional LLM проверяет ограниченную функцию, не субъективность или смысловую полезность памяти. H12 требует других будущих задач и не проверяется throughput/counts.

## 2. Средства и необходимая подготовка

| Существующее средство | Пригодность и ограничение |
| --- | --- |
| pytest lifecycle/release/event_processing/event_retrieval/Sleep suites | Контракты, отказ на границах, restart, replay; 14 выбранных тестов уже исполнены в F1.0. F0 содержит SIGKILL case. Не длительное наблюдение |
| `labs.v02_h5_scaling_diagnostics` | Raw call counts и вложенные latency; counts 8…5000, streams 1…64, repeats 1…5. Instrumentation влияет на времена; streams=1 не проверяет межгрупповую семантику |
| `labs.v02_h5_performance` | Ingestion/recovery/index/context, отдельные temporary roots; synthetic Memory path, не весь service profile |
| [benchmark_stage1.py](../../scripts/benchmark_stage1.py) | Разные размеры Raw/index с прямым seed fixture; не измеряет обычное последовательное admission всех событий |
| [benchmark_stage3.py](../../scripts/benchmark_stage3.py) | Sleep/checkpoint/history-depth. Логический большой source и малая реальная sample не доказывают обработку физического GiB |
| [run_core_endurance_gate.py](../../scripts/run_core_endurance_gate.py) | T: episodes 24…1000, seed, restart-every, checkpoint-every, noise, backlog >64, independent readback. Не timed B/S; параметра duration нет |
| `labs.v02_h5_snapshot` | Manifest create/verify/restore остановленного экземпляра, overlap guards; не доказанный live backup |
| A2/A3 CLI | Snapshot binding, timeout/ownership, первичные логи и normalized JUnit/receipts. Generic criterion UNKNOWN сохраняется, scientific verdict не выводится |
| `/proc`, GNU time, pidstat/vmstat/iostat, ps | Доступны на текущем host. Учёт только owned PID/PGID; SELF ru_maxrss не aggregate. Наличие systemd-run/cgroup v2 не доказывает delegated rights |

Базовые конечные измерения готовы существующими CLI/API. Для девяти сценариев в полном объёме ещё нужны **согласованный profile fixture и тонкий workload/observer adapter к существующим исполнителям**: monotonic расписание, offered/acked ledger, owned process resource sampling, stop rules. В F1.0 они не создаются. Это явная зависимость перед timed gate; нельзя подменить её shell sleep и назвать цикл обслуживаемым. Новый комплекс автоматизации или универсальный Resource Governor не предлагается.

Пример реально доступной короткой диагностики из checkout (путь output должен быть новым; это пример команды, не автоматически утверждённый длинный запуск):

```bash
.venv/bin/python -B -m labs.v02_h5_scaling_diagnostics --events 32 128 --streams 1 --repeats 1 --timeout 30 --output /tmp/anima-f1-unique-scaling.json
```

В окончательном A2 плане output заменить уникальным `{run_dir}/artifacts/scaling.json`; pytest `--basetemp` задать абсолютным уникальным путём **вне Evidence**. Не переносить пример с постоянным именем в повторный запуск без нового ID. Большие defaults benchmark scripts не запускать автоматически. Наличие CLI не делает 2h/24h план готовым к запуску.

## 3. Общая методика и независимая проверка

До запуска зафиксировать: SHA/tree/clean, profile и все opt-in flags, source manifests, версии Python/SQLite/ядра, CPU/RAM/диск/cgroup facts, seed=131, payload corpus, расписание, ограничения и критерии. Отдельные fresh roots для repeat и candidate, один writer, одинаковые env/monitoring overhead. Черновые пороги ниже согласовать и заморозить до соответствующего gate; после отрицательного результата их не ослаблять. Пилот может выявить непригодность предложенного workload, но его изменение создаёт новый versioned план и новую серию.

Нагрузка — детерминированные синтетические сообщения с порядковым номером и checksum, без персональных данных. Размер в байтах UTF-8 и символах фиксировать отдельно. Для B ack — конкретный успешный ответ с Event ID, не факт отправки строки. Внешний producer хранит offered IDs/время, полученные ответы/Event IDs/время и неполученные ответы; он не доверяет одному внутреннему счётчику ANIMA.

После штатной остановки или recovery внешний read-only разбор Raw и SQLite сопоставляет **все acknowledged IDs** с уникальными Raw IDs, finalized ledger, Memory links и provenance; `PRAGMA integrity_check`/foreign_key_check, доступность state/Identity, index locator/digests проверяются на закрытой копии. Source hash сравнивать там, где операция не должна менять Raw. Использовать существующие readback/guard APIs; не писать repair/normalizer, скрывающий дефекты. Повтор обычного report после неизвестного ответа не является idempotent retry: unacked операции отдельно UNKNOWN. В T проверяется occurrence/effect key с ALREADY_SEEN, а не произвольный внешний эффект.

Метрики: offered/accepted/processed/rejected/pending, Raw/ledger counts и уникальность, backlog/drain latency, report/search/context p50/p95/p99/max и число samples/ошибок/timeouts; cold/warm startup, stop, safe-point pause/resume, повторно обработанные chunks; heap/collection counts, агрегат RSS owned processes, CPU seconds/wall, I/O bytes, fd/threads, peak, диск Raw/SQLite/index/log/checkpoint отдельно. Сумма RSS процессов дважды учитывает shared pages — это консервативный показатель, PSS при доступности публиковать отдельно. Sample interval 1 s, кратковременные пики могут быть пропущены. CPU% = сумма CPU seconds / wall seconds ×100, 100% = одно логическое ядро. Child peak надо измерять во времени, сумма отдельных SELF maxima не является общим одновременным peak.

Измерять schedule lag и service latency отдельно: producer, ожидающий ack перед следующей отправкой, скрывает накопление (coordinated omission). Для B использовать bounded external outstanding window и учитывать producer backlog. EventBus не объявлять заполненным, если backlog фактически находится в pipe/producer. Рост Raw закономерен; отдельно оценивать лишний рост checkpoints/diagnostics при фиксированном полезном output. Ошибочные операции включать в знаменатель, а не только successful timings.

## 4. Сценарии — предлагаемые workloads и оракулы

Все строки ниже **PROPOSED / NOT_RUN** как полный сценарий; короткие фактические подмножества перечислены в диагностическом отчёте. Числа нужны для воспроизводимости пилота, не являются достигнутыми SLO. Короткую серию предварительно оценивать по стоимости; >120 s и полные матрицы — самостоятельному процессу.

| № | Свойство / профиль и исходные условия | Точный предлагаемый workload | Метрики и объективный oracle | Предварительное условие успеха / смешивающие факторы |
| --- | --- | --- | --- | --- |
| 1. Покой | H01/GAP-11: B, новый root, wake без stdin EOF, один status до/после | Пилот 30 s, затем отдельно 5 min наблюдения; внешних reports=0, sampling=1 s | CPU/RSS/trace/timings, Raw/ledger до/после, открытый process и ответ на status | Нет самопроизвольных Raw report/effect; CPU ≤1% одного ядра за 5 min — кандидат. Открытый stdin без служебной работы не подтверждает автономную полезность |
| 2. Постоянный поток | GAP-11/13: B, fresh и отдельно прогретый root | По 30 s на 0.1/1/5 report/s, ASCII 512 B, seed=131, repeats=3, fresh repeat; окно outstanding ≤16, без отбрасывания producer backlog | offered/ack/readback, latency/lag, aggregate CPU/RSS, Raw reads | Все ack IDs восстановимы однократно, backlog после подачи дренируется ≤30 s; latency/resource кандидаты §5. Pipe throttling и инструментирование влияют на offered/accepted rate |
| 3. Всплеск | GAP-11: B; отдельно FIFO API path без смешения с B | 3 всплеска по16 requests, interval=5 s, payload512 B, окно16; FIFO fixture N=16/64/256 с unique IDs | Порядок/FIFO, backlog peak по месту, rejection/drop counters если доступны, drain/ack, external inventory | 0 необъяснённых drops/duplicates, корректный отказ либо последующая обработка всех ack. Неограниченная очередь статически остаётся OPEN даже при малом PASS; transport burst не доказывает internal concurrency |
| 4. Рост истории | GAP-12/13: одинаковый corpus и closed copies на размер | Memory profiler N=128/512/2048, streams=1 и8, repeats=3; cold/warm раздельно. Sleep: реальные chunks4/16/64/256 по128 chars при output cap256/2, по3 repeats | Raw calls/bytes, p95, startup/recovery; checkpoint row/payload/DB/RSS, output equality и Raw hashes | Инварианты0 errors; publish ratios, без выдуманного linearity PASS. Порог slope уточнить после baseline. Direct SQL seed, instrumented counts и logical size размечать разными методами |
| 5. Events + консолидация | H13/GAP-11/12: согласованный S с тем же B ingress, один owner | 64 сохранённых chunks; cycles wake→1 report512 B→sleep→1 committed chunk; 64 cycles, interrupt после chunks16 и32, reopen на32 | ack ledger/readback, output==uninterrupted reference, chunks/replay, per-chunk/safe-point latency, RSS/DB | Нет повторных keyed effects, output/provenance/Raw invariants; safe point ≤500 ms — кандидат. Это cooperative overlap, не threads. End-to-end scheduler/automatic job selection пока не реализованы |
| 6. Без LLM | H01: B без model backend/env weights; S/T отдельно | 16 reports,4 search,4 context,status, stop/reopen, повтор status/search; timeout каждого10 s | Внешние ответы, identity/session, Raw/Memory readback, отсутствие model child/calls по profile/trace | Базовый минимум работает, нет неожиданного LLM вызова. Optional FAST/DEEP fail/timeout — отдельная существующая fixture с stub, только после фиксации контракта; это не измерено отсутствием backend B |
| 7. Штатный перезапуск | H01/H13: B с acknowledged workload; S checkpoint separately | 3 cycles по16 reports, stop/EOF/reopen; S pause после16 из64 chunks, reopen/activate/resume | Identity та же, session новая, finalized IDs exact, checkpoint/effect keys и byte/source integrity | 0 ack loss/duplicate effect; stop ≤5 s/recovery ≤30 s при≤10k Raw — кандидаты. Реактивация Sleep job явная; автоматический service restart не обещается |
| 8. Авария процесса | H13: только owned disposable process group и остановленный source clone | Existing SIGKILL test + fault-boundary fixtures: после ack, Raw-before-Memory, Memory-before-state; по3 repeats/boundary. Для неопределённого in-flight отдельно offered/ack journal | Родительский ack journal + recovery/Raw/ledger independent readback и ключи effects; broken tail refusal | 0 ack loss/double keyed effect, integrity fail-closed. Unacked UNKNOWN не считать loss/PASS. Не power-loss, не внезапная потеря fs cache; не убивать desktop/user instance |
| 9. Длительность | H01/H13/GAP-11–13: утверждённый B, затем S в отдельном run; профиль не менять внутри | После пилотов 2h, затем24h:0.1 report/s512 B; search/context поочерёдно каждые30 s; burst16 reports каждые900 s. S отдельно1 chunk/30 s при sleeping по согласованному lifecycle | Time series1 s, ack/readback, latency quantiles по30min windows, aggregate resources/backlog, DB/log growth, cold recovery после завершения | Инварианты и §5 весь интервал, без необъяснённого устойчивого backlog/ресурсного роста. Для B reports=720+8×16=848 за2h,8640+96×16=10176 за24h при bursts t=900…T inclusive; boundary events фиксировать в manifest. Это будущий timed adapter; сейчас запуск NOT_RUN |

Для №9 base reports посылаются в t=10,20,…,T; последний burst в T требует отдельного drain-window ≤30 s, оно не входит в duration нагрузки. Queries в t=30,…,T:240/2880, чередование search/context даёт120/120 и1440/1440. S jobs должны иметь достаточно **физически сохранённого** материала для240/2880 chunks; seed time/storage и warmup сообщаются отдельно, provenance сохраняется. Если режим S не позволяет заданный cadence без конфликта, сначала согласовать его спецификацию; не скрывать это снижением offered count. Дополнительные T episodes не выдавать за часы: конечный endurance gate является отдельным техническим сценарием.

## 5. Предварительные пороги и недостающие исходные измерения

| Показатель | Предложение до утверждения | Обоснование / чего не хватает |
| --- | --- | --- |
| Корректность | 0 потерянных acknowledged IDs, повторных keyed effects, повреждений, необъяснённых failures/errors | Существующие atomic claim/recovery и source integrity contracts. Любое нарушение — FAIL; SKIP и unacked UNKNOWN отдельно |
| Latency | B report p95≤250 ms, p99≤1 s; safe-point≤500 ms; stop≤5 s | Предлагаемый интерактивный минимум, не уже достигнутый SLO. Micro profiler4–7 ms не полный B и не большой Raw; нужны3 repeats по размерам и monitoring overhead. p99 при<100 samples считать недостаточно устойчивым, публиковать max |
| Recovery | ≤30 s при≤10k Raw; при>10k отдельный размерный baseline | 30 s — предлагаемый operational budget. Нет cold filesystem/large checkpoint baseline; 24h включает10176 reports плюс lifecycle events, этот порог нельзя автоматически применять ко всему run |
| CPU | Idle≤1% одного ядра/5min; steady≤50% одного ядра; burst отдельно | Предлагаемый резерв для sleep/host, не multi-core ceiling. Нынешние0.25 s idle ничего не доказывают; нужен aggregate sampling и отдельная оценка нагрузки наблюдателя |
| RAM | Aggregate RSS≤512 MiB кандидат; hard stop≥768 MiB 10 consecutive1 s samples | Мягкая инженерная граница для этого host (~15 GiB/8 CPU), не целевой минимум Pi и не вывод из32MiB micro SELF. Нужны RSS/PSS baseline с историей, backend excluded и точный process ownership |
| Backlog | drain≤30 s после burst/окончания подачи; нет тренда роста lag при fixed offered rate | Число16 окна — bound генератора, не продуктовый EventBus cap. Требуется наблюдать место очереди и distinguish bottleneck producer/consumer |
| Рост | Raw/index рост по corpus; checkpoint/diagnostics slopes публиковать, окончательный slope gate пока UNDEFINED | Нужны ≥3 sizes/repeats, actual physical bytes, завершённые jobs/retention. Запрет заявлять bounded memory по ограниченному final output |

**Сохранённый норматив:** [R-08 v0.1](../versions/v0.1/resources.md) для своего release128-events gate остаётся p95 report **строго<100ms**, SELF RSS **строго<256MiB**, со всеми integrity/clean criteria. Кандидаты250ms/512MiB здесь относятся к другому длительному/growing-history workload и aggregate метрике; ими нельзя объявить PASS прежнего gate или ослабить его критерии. При изменении реализации существующий норматив проверяется отдельно; конфликт с ним требует решения, не редакционной замены чисел.

Порогами отделяется приемлемость конкретного профиля от математической ограниченности: малый workload PASS не закрывает GAP-11–13 автоматически. В F1.0 предложенные численные критерии не утверждены; задача следующего согласования — принять/изменить их **до** запуска. Никакие CPU/RAM caps через поле A2 resources не выдумываются: в текущем контракте поддержано resources={}, hard ceilings UNSUPPORTED. Safety stop observer — тоже ещё не реализованная/непроверенная часть timed adapter. Если нужны enforceable caps, сперва проверить собственный delegated systemd unit/cgroup и полномочия; текущую desktop cgroup не изменять.

## 6. Остановка, сравнение и ограничения вывода

Остановить только принадлежащий run при нарушении integrity/acked invariants, повторном эффекте, неизвестной process ownership, неожиданном LLM/внешнем инструменте, timeout либо превышении согласованных safety limits. Дополнительно предложены host safety stop: MemAvailable<2 GiB или free disk<max(2 GiB,20% filesystem); оценить их до старта и согласовать. Сначала orderly stop с5 s grace, затем только owned group по текущему A2 контракту; если ownership UNKNOWN — сохранить проблему и не сигналить чужой PID. Abort/timeout и пропущенный хвост сохраняются, не считаются COMPLETED/PASS. Не удалять root до inventory и readback.

Baseline/candidate: одни данные/seed/profile/host/env/версии, fresh root для повтора, одинаковый observer. Сравнивать поимённые контракты и распределения по размерам/окнам; ≥3 pilot repeats, median и диапазон, не одна средняя. Предложенный сигнал регрессии: рост p95 или peak RSS >20% в≥2 из3 paired repeats **и** превышение baseline repeat spread; это screening, не автоматическая причинность. Абсолютные correctness criteria действуют независимо. Новые/отсутствующие testcase IDs и SKIP reasons явно классифицировать. Для 2h/24h одного run достаточно лишь инженерного наблюдения данного интервала; статистическую надёжность и 24/7 на других профилях не заявлять.

## 7. Evidence и порядок допуска

1. Согласовать профиль/контракты scheduler/adapter и thresholds; зафиксировать clean implementation SHA и версию плана. Сначала короткий safety preflight того же workload/readback/observer, включая stop/recovery и integrity failure refusal.
2. Планировать новый A2 run ID на каждый profile/candidate/repeat. Постоянные primary stdout/stderr/JSON/JUnit, immutable plan/checksum, start/result/env/terminal, workload/ack manifests и time series — `~/ANIMA-Evidence/runs/<new-id>/`. Регистрационные summaries/commands/hash receipts — новый каталог `development-sources/F1/...`.
3. Pytest scratch — `~/ANIMA-Test-Scratch/F1/<new-id>/pytest`; ANIMA disposable data/work files — отдельные уникальные roots вне Evidence и checkout, например соседний `instances/`. Не подменять HOME, не помещать scratch/symlinks в A3 inventory, не обходить safe guards. План A2 не поддерживает произвольный TMPDIR env: использовать явные API/CLI paths и штатные isolated TemporaryDirectory.
4. Export только закрытых результатов/необходимого readback с checksums в artifacts, не live user DB/секреты. Отдельно пометить fixture, primary measurement, derived receipt. A3 generate/check после закрытия primary sources, CONSISTENT/authoritative и source hashes проверить. UNKNOWN generic не превращать в PASS. Если interpreter/monitor/source/output недоступен — NOT_RUN/BLOCKED, не нулевое значение.
5. Продолжительные процессы выполнять самостоятельно по [регламенту](../development.md#организация-испытаний). До handoff подготовить точную проверенную команду с новым ID, cwd/venv/inputs/timeouts/ожидаемыми outputs. В F1.0 такой 2h/24h handoff не готовится как исполняемый: адаптер и пороги пока предложения. Не ждать длительные процессы через polling.
6. Сохранить любые отрицательные/прерванные runs, исходный F0 и F1.0 diagnostics отдельно; сравнение/решение владельца — после первичных результатов. Runtime/test fixes требуют отдельной разрешённой задачи, full regression — когда обоснована implementation diff.

Нынешняя запись F1.0: только короткие проверки из диагностического отчёта и документационные проверки итогового tree. Все 2h/24h, системные OOM/starvation, live power-loss, GUI/Tk, реальные LLM и перенос worker **NOT_RUN**. Утверждение этого протокола не заменяет отдельного решения о реализации F1.


## 8. Уточнения по измерениям F1.1 от04.12.2026

[Baseline report](../RESEARCH/ANIMA-F1.1-Baseline-Report-RU.md) на23ccf241a490874b7a5d68c650b9610e881784b9 содержит12 Sleep/9 diagnostics/9 index/3 уточнённых B repeats. На момент первой передачи Raw был4 pilots/PREPARED; итоговая18-case серия теперь зарегистрирована на том же23ccf24 (см.§9 ниже). Это частичное выполнение измерительной части, не прохождение всей девятисценарной методики. Численные SLO §5 не утверждаются и R-08 не меняется.

- Raw full-load logical bytes и prefix-hash lengths доступны observers, но не равны physical disk-read I/O; учитывать caller/phase и overhead inspect/stat.
- EventRetrieval warm point reads/unchanged sync не вызвали full prefix hashing; append/reopen вызвали hash растущего prefix. Не убирать источник/locator/digest guards и не объявлять маршруты эквивалентными по скорости.
- Sleep измеряется с фактическим UTF-8 checkpoint JSON length из SQLite и отдельным allocated DB size; /proc self write_bytes относится к kernel storage accounting процесса/journals, не точному per-file wear/flush. При256 chunks history6372624B при output256chars; нужны intermediate/history metrics, final cap не ограничивает рабочее состояние.
- Частые pause per chunk добавляют resume/list traversal/SQLite boundary costs; отделять их от чистого processor cost. Полное output/provenance сравнивать с uninterrupted reference; record фазовый peak RSS до reference.
- Diagnostic API probe1trace+1timing/operation не равен B report. В B после64 reports trace195/timings65; count-cap не даёт byte-cap при arbitrary message length. Snapshot cost зависит от retained window.
- STOP_REQUESTED в release только выставляет флаг; latency handle(stop) не shutdown. Отдельно измерять context-exit/sleep/lock release и reopen/wake; same-process reopen не cold OS restart.
- p99 при20 point samples часто max;3 fresh repeats публиковать поимённо с median/min/max.1s idle/последовательный подготовленный список16 requests не заменяют5min idle или независимый timed producer.

Предложения будущей оптимизации (30% Raw gain,75% Sleep history reduction/≤4× growth64→256, diagnostic window512) изложены с ограничениями/обоснованием в baseline report и требуют отдельного утверждения. Ни один из этих критериев пока не выполнен/не является новым действующим контрактом.


## 9. Итоговая регистрация F1.1 от04.12.2026

Все18 Raw cases128/512/2048 ×1/8 streams ×3 завершены за594.555s: exit0,без timeout/error, A3 CONSISTENT/authoritative; normalized generic UNKNOWN сохранён. Snapshot23ccf241a490874b7a5d68c650b9610e881784b9, отдельный документационный commit не получает их автоматически. [Отчёт](../RESEARCH/ANIMA-F1.1-Baseline-Report-RU.md) содержит каждый повтор иmedian/min/max.

Уточнение observer:2N loader calls включают initial empty call; _require_raw_event=N, _best_candidate=N−1, один initial=empty. Logical full-load bytes включают первый recovery, но не3 later recovery samples; physical I/O ими не измеряется. Стоимость полного accepted prefix при sync учитывается отдельно от новых tail bytes; per-event index sync может сохранить растущую суммарную hash работу.

После полной матрицы первый рекомендуемый пакет — Raw association access при сохранении отдельного admission guard и всей fail-closed области. Новые предложения: при2048 median ingestion/p95≤70% baseline (1stream58.1410s/50.2470ms;8streams65.7805s/57.0350ms), CPU≤80%,128/512 иp99 не хуже20%, peak RSS≤1.2×baseline group max. Структурный load counter учитывать вместе со всеми prefix/batch/locator bytes/calls. Это цели к утверждению до реализации, не пройденный gate/R-08 замена.

H5.3c показал важность обоих stream profiles и A/B host variation; H1.3/H5.5 требуют сохранять middle-edit/Raw/source/recovery guarantees. Выбор semantic memory level не тождественен техническому point/source lookup; новая метапамять не проектируется. На момент этого предложения F1.1 F1.2 не был начат; последующий допуск — ниже.


## 10. Допуск и методика F1.2

После явной owner acceptance F1.1 заданием F1.2 утверждён ограниченный scope: association Raw materialization и критерии70% ingestion/p95,80% CPU на2048,≤20% small/tail regressions и1.2×group max RSS, прежний отдельный R-08/full regression. Это критерии данного пакета, не общий непрерывный service SLO §5 и не изменение концепции.

[Отчёт F1.2-R1](ANIMA-F1.2-Raw-Optimization-Report-RU.md) регистрирует обе завершённые 36-case серии с exact B=23cc/C=bc885b8/R=debf47e, общими observer/seed/corpus и полным semantic readback. Старый C: performance AC-02…AC-07 PASS, full regression 3798 PASS / 4 FAIL / 38 SKIP. Исправленный R: **3808 PASS / 0 FAIL/ERROR / 38 SKIP**, все прежние IDs сохранены; все 36 повторных performance cases зарегистрированы, семантическое содержимое совпало. Однако **AC-03 FAIL:** 2048/1 ingestion ratio R/freshB=0.722402 > 0.70; исторический абсолютный target проходит, но не подменяет fresh gate. Остальные AC PASS, технический итог F1.2_PARTIAL_PERFORMANCE_GATE_FAILED сохраняется. Последующее [решение владельца от 04.12.2026](ANIMA-F1.2-Raw-Optimization-Report-RU.md#15-решение-владельца-по-f12-04122026) принимает debf47e как F1.2_ACCEPTED_SCOPED с известным AC-03 FAIL и не меняет критерии или результат. Generic UNKNOWN/COMPLETED не считаются автоматическим PASS.

Новое accounting различает guard Python load, digest feed внутри уже прочитанного load, streaming full-source SHA вместо association reload, repeated recovery/auxiliary export reads, индексные prefix/batch/locator costs (здесь0/not used). Logical bytes остаются прежними, уменьшенный loader count не означает меньше I/O. Record normalized decisions/content/source links/provenance/ledger и classify UUID/wall timestamps; не только Memory count.

Одинаковый observer v2 применён к обоим source trees в каждой серии, собственный clean matched baseline не подменяет исторические F1.1 anchors. Все thresholds сохранены после регистрации. Расхождение historical PASS/fresh FAIL представлено владельцу без выбора удобного знаменателя и без повторного испытания до PASS. Parents scratch были проверены перед pytest; все 37 R1 plans теперь COMPLETED, прежний --check/команда остаются историей handoff и не должны повторно исполнять завершённые run IDs. Результаты относятся к точным implementation SHA; редакционный commit их не подменяет. F1.3 и другие пакеты этой методикой не допускаются.

Решением владельца дальнейшая оптимизация Raw в рамках F1.2 и повторы испытаний ради PASS прекращены. Возврат к масштабированию Raw — при исследовании более крупных информационных потоков или соответствующем блокере длительной эксплуатации. GAP-13 OPEN / частично адресован; F1.3a требует отдельного задания. Новых испытаний или изменений методики этой записью не вводится.

## 11. Ограниченный протокол F1.3a

[Отчёт](ANIMA-F1.3a-Diagnostic-Retention-Report-RU.md) фиксирует отдельный scope GAP-11: diagnostic RAM windows512, counters/evictions/coverage/clear, без Raw/Sleep/Governor. Размерные oracle tests отдельно trace/metrics:0/1/128/511/512/513/2048/5120/51200. Сопоставимый диагностический probe:128/512/2048/5120/51200×B/C×3fresh processes,20snapshot samples, deque-aware graph traversal; fixed timestamp/common corpus, noLLM/noRaw. Исторический F1.1 probe/results не переписаны. Ошибки остаются исключениями и не превращаются в successful timing; trace RAM acceptance и durable UnifiedTrace write различаются.

AC-06 правило зафиксировано до candidate measurements: median batched mean add costs и snapshot p50 для128/512; при baseline≥5µs допустимо+20%, ниже5µs —+1µs absolute, с публикацией относительных/абсолютных значений и разброса. Все измеренные ratios также≤1.20. Это practical tolerance, не service SLO/clock resolution. При одинаковом512окне на512…51200 исследуются bytes и snapshot distributions; конечная серия не доказывает математическую постоянную стоимость/RSS.

На implementation6d5b433 выполнены230+154 targeted/R-08,30diagnostic/6B cases и раздельные graph observations. Full regression6d5b433 завершена и зарегистрирована:3831PASS/0FAIL/0ERROR/38SKIP,3869IDs=3846прежних+23новых,0удалённых; прежние поимённые исходы/38desktop-Tkпропусков сохранены. Все F1.3a AC PASS в заявленной области. Whole-suite wall наблюдается отдельно от утверждённого matched AC-06; trials/критерии не пересматривались. Последующим [решением владельца от05.12.2026](ANIMA-F1.3a-Diagnostic-Retention-Report-RU.md#11-решение-владельца-по-f13a-05122026) F1.3a принят как F1.3a_ACCEPTED_SCOPED на6d5b433; критерии/результаты не изменены. GAP-11 OPEN / частично адресован, count cap не bytes/RSS cap, desktop/Tk/concurrency/endurance не подтверждены. Причина роста времени whole suite не установлена; наблюдение сохранено для последующего анализа, в частности Sleep. Испытания без новых оснований не повторяются, F1.3b требует отдельного задания. Исторический F1.2 AC-03 FAIL сохранён и не смешивается с новым AC-03 counters.
