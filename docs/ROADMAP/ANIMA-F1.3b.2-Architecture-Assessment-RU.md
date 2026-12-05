# ANIMA — F1.3b.2: архитектурная оценка масштабирования Sleep

Дата: **05.12.2026**. Статус подготовки: **F1.3b.2_ARCHITECTURE_READY_FOR_OWNER_REVIEW**. Это ограниченная архитектурная оценка и предложение решения, не утверждение новой архитектуры и не приёмка C0/R1-A. Production, форматы, контракты, observer и AC-01–AC-11 не изменены. F1.4 и M1 не начаты.

## 1. Резюме и границы доказательств

**Подтверждённое ограничение:** codec2 устраняет повторное сохранение fragment prefixes, но перед каждым новым chunk и finalize C0/R1-A читают и проверяют весь committed prefix. При N chunks одинакового ограниченного размера это даёт N(N+1)/2 исторических row validations за обработку и финализацию. R1-A уменьшает постоянные затраты на validation, сохраняя этот порядок работы. Последний digest, refs и counters не доказывают неизменность старых bytes.

**Аналитический вывод:** одновременно сохранить нынешнее обнаружение произвольной ранней порчи перед каждой следующей операцией, разрешить изменение старых строк вне processor и отказаться от чтения этих строк нельзя без дополнительного доверенного механизма. Сегментация и cache сами по себе такого механизма не создают. Cold reopen после каждого chunk возвращает полную цену проверки даже при безопасном тёплом контексте.

**Рекомендация владельцу — вариант F:** сохранить F1.3a принятой основой, заморозить экспериментальные C0/R1-A и перенести фундаментальный выбор storage/trust/глобальной консолидации в отдельное решение на стыке F1 и подготовки M1. Это не закрывает GAP-12 и не завершает F1. Если эксплуатация с обязательным Sleep нужна до M1, сначала отдельно утвердить модель отказов и границы хранения варианта D; C/E рассматривать только после этого и доказательства точного глобального merge. Продолжение локальных оптимизаций A/B сейчас не рекомендуется: доказательств их достаточности для cold acceptance нет.

Метки ниже: **ФАКТ** — код или первичный результат; **ВЫВОД** — анализ при явно заданных предпосылках; **ГИПОТЕЗА** — непроверенная возможность будущего решения; **UNKNOWN** — данных недостаточно. Асимптотические оценки не заменяют измерения и не являются новым performance gate.

## 2. Исходное состояние и сохранённые решения

| Объект | Точная идентичность / статус |
| --- | --- |
| Входной documentation HEAD, чистое дерево, upstream совпадает | `d4557056cbdcc7f45a28dfd3b2564e0237f46be6` |
| Новая ветка от этого HEAD | `codex/anima-f1-3b-2-architecture-assessment` |
| C0 | `072464ebba0b74a0ad3e1d06b5fcaae0511809b5`; **F1.3b.1_PARTIAL_PERFORMANCE_GATE_FAILED**, AC-06 FAIL |
| R1-A implementation | `f36d35cf452d7f7213c9a1b2cf5f790d2fc854e7`; **F1.3b.1-R1_PARTIAL_PREFLIGHT_RESOURCE_EXCEEDED**, формальный AC-06 NOT_RUN |
| Принятая основа B | `7b36cacb4715e4a275c9efd9aea31ebab45c4e85`; implementation F1.3a `6d5b433473ea1ec52bf864bb551a27d719c0e412` |
| Observer V3 SHA-256, отдельный от implementation | `022adc13202d752a25eca82361963a6842adc79e59c3d24de69012737ade1d6f` |

Ни C0, ни R1-A не приняты владельцем. Сохраняются F0, приёмка F1.1, F1.2_ACCEPTED_SCOPED с AC-03 FAIL/GAP-13 OPEN и F1.3a_ACCEPTED_SCOPED/GAP-11 OPEN. GAP-12 OPEN. Исторические критерии, отрицательные Evidence, подготовленные/прерванные 8 MiB и UNKNOWN причины увеличения длительности регрессии F1.3a не пересматриваются.

Источники: [проект C0](ANIMA-F1.3b-Design-Report-RU.md), [подготовка R1](ANIMA-F1.3b.1-R1-Preparation-Report-RU.md), [отчёт C0](../TESTING/ANIMA-F1.3b-Sleep-Checkpoint-Storage-Report-RU.md), [отчёт R1](../TESTING/ANIMA-F1.3b.1-R1-Sleep-Validation-Report-RU.md), [неизменённый протокол AC](../TESTING/ANIMA-F1.3b-Verification-Plan-RU.md), [codec2](../system/sleep-text-checkpoint-codec-2.md), [Sleep/recovery](../system/sleep-and-recovery.md). Точные исполняемые обязательства сверены с [Store](../../anima/sleep/store.py), [adapter R1](../../anima/sleep/staged_text.py), [executor](../../anima/sleep/execution.py), [каноническим processor](../../anima/sleep/text_consolidation.py), [DerivedResult](../../anima/sleep/derived.py) и [effect recovery](../../anima/sleep/recovery.py).

### 2.1. Измеренные основания, без новых performance runs

| Full reopen, 256 chunks, один ordinary preflight repeat | B | C0 | R1-A |
| --- | ---: | ---: | ---: |
| SELF CPU, ms | 1141,225 | 3077,851 | 2300,048 |
| Chunk/resume p95, ms | 11,814 | 22,716 | 16,652 |
| Finalize, ms | 7,975 | 37,658 | 18,562 |
| Peak SELF RSS, KiB | 58160 | 62992 | 62204 |
| M, bytes | 6707880 | 288367 | 288367 |
| Audit: logical writes, bytes | 6745950 | 326437 | 326437 |
| Audit: SQL returned-value bytes | 13642779 | 34302461 | 34302461 |

Источник — 54 matched cases из отчёта R1, с раздельными timed/audit instances и одинаковым V3. Строки resource timings не смешиваются с audit CPU. Для 256 audit R1 strict CP decode 32896→0 против C0, batch decode остаётся 32896; initial/seed 33411→258. Read/write/M costs C0 и R1 совпадают; storage gain не обеспечил CPU/latency gate. Это один повтор, не формальная трёхповторная AC-06 оценка R1. C0 имеет отдельный исторический AC-06 FAIL. Причины остаточных затрат распределены между чтением, batch decode/normalization/hash и lifecycle; их независимые CPU-доли этим заданием не измерялись.

## 3. Что проверяется и чему можно доверять

### 3.1. Реальные границы существующей реализации

| Гарантия | Существующее обеспечение | Граница / что не следует из неё |
| --- | --- | --- |
| Согласованный commit chunk | `BEGIN IMMEDIATE`: INSERT checkpoint+local_result и UPDATE WorkItem ref в одной транзакции | Не подтверждает семантическую валидность JSON и неизменность старых строк после commit |
| Структурные ограничения | NOT NULL, UNIQUE IDs и (WorkItem, sequence), FK на соединениях Store, CHECK статусов/sequence | Не доказывают правильность source/binding/counters/digest, непрерывность всей истории или immutability |
| Один согласованный read | `checkpoint_read_snapshot`: query_only, BEGIN; WorkItem/ref и ordered cursor из одного snapshot | Проверенный read не является общей транзакцией с последующим process/commit или Raw/Memory |
| Согласованность prefix codec2 | R1 проходит все CP/batches, строит expected из seed; каждый batch строго проверяется, CP exact canonical либо strict fallback | Latest chain digest без пересчёта не свидетельствует о текущих bytes старых записей; совместная согласованная перезапись всей БД вне заявленной защиты |
| Resume | Latest/ref, sequence и status; committed sequence пропускаются; после последнего chunk выполняется finalize | Before-commit processor call может быть повторён; ноль повторных committed chunks не означает универсальный exactly-once при произвольной аварии |
| Final result | Derived repository проверяет identity/source и атомарно пишет результат, provenance и completed в SleepStore | SourceRegistry проверяет существование, SourceRef не content snapshot; нет общей транзакции с источником |
| Effects | Stable operation key, payload conflict checks, keyed receipts и отдельное recovery | Независимые Sleep/Memory commits не становятся одной атомарной транзакцией |

**ФАКТ:** Store открывает новые соединения для операций; его API не имеет доверенного неизменяемого поколения bytes. Ordered reader уже использует индекс и cursor; замена `fetchall` на iterator не устраняет существующую повторную проверку — prefix здесь и так читается последовательно. В generic Store нет codec-aware доказательства валидности или запрета SQL UPDATE старых payload. Публичные возвращаемые структуры и specialised processors нельзя молча заменить cache-предположениями.

`commit_final_result` отдельно получает только checkpoint public_id/sequence для полной transformation history, а не повторно декодирует все payload. Эта работа и сохранение provenance O(N) остаются полезной нагрузкой; её нельзя объявлять лишним квадратичным prefix scan.

### 3.2. Какие проверки локализуются, а какие — нет

**ВЫВОД при нынешнем контракте.** Для нового chunk можно локально проверить shape, source binding, нормализацию и его counters. В commit-транзакции можно локально проверить ожидаемый следующий sequence/status и атомарный ref. Один раз на read pass можно вычислить binding/seed; это уже сделано R1-A. На неизменном read snapshot можно переиспользовать уже проверенное значение только внутри этого pass.

Для допуска следующей операции все прежние CP/batch payload и их порядок должны по-прежнему согласовываться с цепью. Проверки не только чтения latest, но и ранних CP, exact field types/normalization и refs входят в действующий codec2. Построенный ранее prefix context можно считать достоверным только после доказательства неизменности покрытых им bytes. При отсутствии доверенного свидетельства это означает повторное чтение prefix. Сканирование без JSON decode сокращает константу CPU, но не объём чтения и хеширования.

**Необходимое различение требований:** содержательная эквивалентность, source authority и атомарность progress действительно обязательны; требование повторной полной проверки каждой ранней записи — конкретная уже утверждённая политика обнаружения порчи. Изменять частоту её применения можно лишь отдельным решением, а не объявив старую проверку необязательной задним числом. Отсутствие активного внешнего writer не доказывает отсутствие повреждения файла.

### 3.3. Неизменный latest и нижняя граница работы

Рассмотрим две базы: все просмотренные алгоритмом значения, latest digest/ref/counters одинаковы, но непрочитанный старый batch или CP в одной базе изменён с нарушением codec. Допустимое неканоническое кодирование повреждением не считается. Алгоритм, не читающий эту область и не получающий доверенного сигнала её изменения, ведёт себя одинаково. Он не может гарантировать отказ только в повреждённом случае. При произвольном месте порчи в mutable prefix для такого обнаружения требуется охват всех защищаемых bytes: Ω(Pi) на границе i, суммарно Ω(ΣPi). Это условная нижняя граница для данной модели доступа, не запрет на другую storage architecture.

Не решают задачу сами по себе latest digest, row count, timestamps/mtime, ref, записанный в той же mutable БД receipt, hash сегмента или Merkle root. Proof выбранного leaf подтверждает выбранный leaf относительно доверенного root, но не доказывает, что непрочитанные bytes других leaves физически не изменились. Signed root также не проверяет нечитанные payload. Полная сверка payload всё равно нужна либо должен существовать отдельно обоснованный механизм целостности на границе storage. Root без независимой authority допускает и согласованную замену истории.

Контракт C0/R1 не обещает обнаружения любой атаки во все моменты времени: read snapshot закрывается до следующего commit; последовательный WorkItem — существующая предпосылка. Нельзя ни расширять это до доказанной concurrent security, ни пользоваться этим ограничением, чтобы перестать выявлять раннюю порчу уже в проверяемом snapshot.

## 4. Модель стоимости и сравнительная матрица A–F

Обозначения: N — chunks; di — bytes batch/CP на шаге i; Pi — bytes committed prefix; S — сумма необходимых fragment bytes; K — chunks активного сегмента/ограниченного WorkItem; H — число сегментов; U — число уникальных fragments. Формулы для равномерных bounded chunks предполагают di≈W; произвольный большой chunk этим не ограничивается. Метаданные counters растут с длиной чисел, потому «компактный» не означает буквально постоянные bytes при бесконечном N. SQLite allocation, logical bytes, RSS и физические записи — разные величины.

### 4.1. Чтение, проверка, запись и cold reopen

| Вариант | Чтение/validation и совокупная работа | Запись и место | Cold reopen и ресурсные последствия |
| --- | --- | --- | --- |
| **A. Сохранить R1-A, ограниченно оптимизировать** | Θ(Pi) каждый pass; Θ(ΣPi), при bounded chunks Θ(N²W). Проекции/меньше allocations уменьшают константы | C0 staging O(S+метаданные N), логическая запись без accumulated prefixes; history не удаляется | Θ(Pi) проверка после reopen; process читает rows streaming, finalize собирает O(S) fragments и unique/sort. Время/RSS gate не доказан |
| **B. Bounded validated-prefix context** | Warm: прочитать и length-framed hash весь старый byte witness, decode только tail. Остаётся Θ(ΣPi) bytes; mismatch требует full validation в том же snapshot | Исходный codec2 без новых disk copies; RAM одного компактного context и digest, не всех fragments и не unbounded map | Context после reopen отсутствует: полный R1 pass Θ(Pi), значит full-reopen после каждого chunk остаётся Θ(N²W). Снижение warm CPU — гипотеза |
| **C. Активный сегмент и подтверждённые завершённые** | Без нового trust все закрытые payload нужно проверять снова: Θ(ΣPi). При доверенной immutability active scan O(KW), seal один раз O(KW); обход всех H manifests на каждом chunk добавит O(N²/K) metadata work | Каждый fragment один раз + manifests/seals O(H)+refs O(N); O(S) полезного staging. Точные global merge/dedup могут потребовать дополнительный O(S) disk и sort work | Без доверия cold Θ(Pi); чтение только manifest+active допустимо лишь с новой гарантией closed bytes. Финализация не становится O(K) сама собой |
| **D. Контролируемый writer/lifecycle и trust boundary** | Условно: проверять admitted tail и собственный atomic progress, итоговая проверка O(S); может убрать warm Θ(N²). Требуется доказанный token/generation/immutability, а не надежда на exclusive writer | Можно опереться на codec2 payload; durable generation/validation witness и ownership могут потребовать новый metadata format/schema. Пока только проект | Если холодное открытие требует full verification, один reopen O(Pi), а reopen на каждом chunk снова квадратичен. Сублинейный cold требует доверенной persistent integrity/immutability границы; она не существует сейчас |
| **E. Ограниченный WorkItem + точный глобальный merge** | При K chunks/item локальная полная проверка O(NKW); один global read O(S), сортировка O(U log U) сравнений. Но проверка всех ранее закрытых частей перед каждым глобальным шагом возвращает Θ(ΣPi) | Codec2 parts O(S+N metadata); legacy bounded parts могут писать O(NKW). Нужны parent progress/merge/provenance и сохранение всех полезных fragments, не только local outputs | Один bounded item O(KW); global resume требует parent и всех нужных частей. O(K) RAM возможно только с отдельно доказанным внешним точным merge, не с нынешним finalizer |
| **F. F1.3a как принятая основа, эксперименты заморозить** | Сохраняется legacy: копирование/валидация растущего prefix, квадратичная совокупная работа. Улучшения масштабирования нет | Legacy checkpoints дублируют prefixes: O(ΣPi); все C0/R1 evidence/ветки остаются | Latest legacy CP содержит O(S), resume его читает/декодирует; canonical finalize O(S) RAM и unique/sort. Нет обещания bounded Sleep или закрытия GAP-12 |

У A/B/C/D текущая семантическая финализация требует исходных нормализованных fragments, точного global dedup, сортировки и budget selection. O(U log U) — число сравнений; стоимость сравнения длинных строк и построения объектов отдельно учитывается. Provenance refs всех chunks O(N) сохраняются независимо от лимита output. Ни одна формула не обещает ресурсного SLO на 1/8 MiB без измерений.

### 4.2. Integrity, recovery, provenance и совместимость

| Вариант | Гарантии и восстановление | Форматы, schema, миграция, эффекты | Сложность / связь с M1 |
| --- | --- | --- | --- |
| A | Сохраняет полную проверку, committed skip, legacy/specialised dispatch и существующие границы | Нет обязательной смены codec2/schema3/semantic1; rollback codec2 только совместимым adapter | Низкая для следующего небольшого изменения, но недостаточность уже наблюдается; специфичен текущему processor |
| B | Context инвалидируется при binding/limits/DB generation смене, mismatch/ошибке/reopen; witness покрывает raw bytes, IDs/sequence/порядок. Fallback в том же snapshot | Возможно без schema/миграции, но новый lifecycle context требует совместимого интерфейса; effect identity неизменна | Средняя; усложнение warm path без решения cold gate, малая ценность как универсальной M1 архитектуры |
| C | Active+seal+parent ref требуют atomic publication и recovery orphan/unsealed parts; sealed не означает доверенный. Unknown/mixed/corrupt segment — fail closed | Новые manifest/segment representation; вероятны новые tables/schema или versioned metadata, выбор не сделан. Legacy читать отдельно, без silent conversion. Требуется rollback policy | Высокая; потенциально пригодны bounded jobs/lineage, но конкретные seals и merge могут быть заменены M1 |
| D | Нужны ownership, все writers/handles, epoch/change notification в согласованном snapshot, crash/reopen invalidation, rollback/WAL/backup/restore/relocation и модель silent faults | Даже при прежней SQLite schema меняется trust/lifecycle contract; persistent witness вероятно требует versioning. Ключ операции нельзя менять из-за storage optimization | Высокая; наиболее общий вопрос на стыке F1/M1, но не готовая реализация и не автоматическое разрешение resource governor/framework |
| E | Exact global oracle, cross-part duplicates/order/stats, durable parent frontier, no duplicate final effect, interruption последней части до global finalize | Имеющиеся WorkItem можно переиспользовать только после parent/range/source контрактов. SourceRef не range. Новый смысл parts без новой версии недопустим. Same-source partial results могут конфликтовать по прежнему effect key | Высокая; подходит как будущая bounded execution модель, но риск привязать M1 к временному текстовому merge |
| F | Сохраняет принятые legacy guarantees, не объявляет их равными новым codec2 guards. Эксперименты остаются доступны для диагностики и восстановления | В принятой ветке нет codec2 WorkItems для миграции; экспериментальные unfinished codec2 требуют C0/R1-compatible reader. Нельзя открывать их legacy writer ради rollback | Низкая сейчас, фундаментальная работа отложена. Максимум свободы M1, но сохраняется долг GAP-12 и ограничение допуска длительного Sleep |

Для C/D/E **UNKNOWN** точная schema и миграционный бюджет: здесь не выбран новый production формат. До реализации нужны отдельные ADR, точные versioned representations и план preflight/backup/transactional migration/interrupt recovery/verification/downgrade. Представление в JSON без новой таблицы всё равно меняет формат и не освобождает от этого решения. Миграция пользовательских данных этим заданием не разрешена.

### 4.3. RAM и скрытая стоимость вспомогательного хранения

У A текущий process удерживает одну строку/декодированный batch и compact state: оценка O(max di) для этого reader, **не для всего процесса**. В B к этому добавляется один компактный witness/context; хранение всех fragments или contexts всех WorkItems не является bounded вариантом. У A/B finalize по-прежнему собирает O(S) fragments, unique map и sorted list; Derived history добавляет O(N) refs. Ресурсный предел всего Sleep этим не доказан.

У C возможна RAM активной области O(KW) плюс ограниченное окно manifests, если они действительно читаются порционно. Если загрузить все H manifests или fragments на finalize, RAM растёт O(H) или O(S). У D сам по себе lifecycle-контракт не уменьшает finalizer RAM; будущие tokens/receipts и соединения должны иметь явные лимиты и ownership. У E bounded WorkItem ограничивает только локальный prefix; существующий global finalizer вновь требует O(S) RAM. Внешний точный merge мог бы ограничить рабочую RAM окном чтения, но потребует дополнительного диска и учёта всех проходов сортировки, а не бесплатного объединения local outputs. У F сохраняются latest prefix O(S), global finalizer и legacy disk amplification.

Для C/D/E новые manifests, proof paths, parent state, sorting runs, receipts и backup/journal входят в полный M и logical I/O. Многоуровневый внешний merge может читать/писать данные несколько раз; оценка O(S) полезного staging в таблице не утверждает O(S) всех writes такого ещё не спроектированного алгоритма. Численные RAM/disk budgets и границы активного сегмента **UNKNOWN** до выбора workload и структуры; значения K без измерений не назначаются. Удержание read transaction или writer ownership дольше может увеличить блокировки и цену recovery, что тоже подлежит измерению.

## 5. Почему простое дробление не сохраняет глобальную семантику

**ФАКТ по коду:** finalizer нормализованные fragments дедуплицирует по (group,text), сортирует по casefold и исходным строкам, затем последовательно принимает элементы по max_items/max_chars, пропуская oversized. Stats считают все input, empty, unique, duplicates и dropped_budget, включая не попавшие в output. Это не независимый top-K по сегментам.

**Короткий проверенный контрпример:** max_items=2, max_chars=4. Часть A: `(a,aaaa)`, `(a,b)`; часть B: `(0,xxx)`. Локальный результат A оставляет `aaaa`, теряет `b`. Глобально сортировка начинает с `(0,xxx)`: `aaaa` уже не помещается, а `b` помещается. Правильный output — `xxx,b`; merge локальных outputs даёт только `xxx`. На принятом B и R1 получено точное совпадение этого контрпримера. Вычисление counters отдельно не возвращает утраченный текст. Cross-part duplicates также требуют глобального учёта уникальности, а не суммы local unique stats.

**ВЫВОД:** E жизнеспособен лишь как bounded staging исходных нужных fragments с одной точной глобальной операцией либо доказанным эквивалентным внешним алгоритмом. Нельзя подменять его самостоятельной публикацией двух сокращённых DerivedResults. При нынешнем `_logical_identity` effect key зависит от effect_kind/work_kind/упорядоченных sources/processor/version, **не от WorkItem UUID**: parts с тем же SourceRef и processor дают один key при разных payload; разные synthetic sources меняют source authority и key. Обе возможности требуют явного parent/effect протокола, а не переименования WorkItems.

Global merge должен сохранять все требуемые source refs и полную ordered transformation history. Уменьшение RAM итогового списка не равно снижению суммарного disk/state; учитывать staging, runs сортировки, manifests, receipts, parent progress и служебные БД.

## 6. Варианты доверия и восстановления для будущего решения

Это **проект требований**, не изменение текущего контракта.

1. **Mutable local SQLite, нынешний adversarial old-row test.** Перед любой следующей обработкой/finalize повторно прочитать весь prefix. A и B могут сохранять эту гарантию; асимптотический выигрыш чтения не ожидается. Полный reopen остаётся полноценным cold pass.
2. **Контролируемые логические writers.** Можно доверять admission/atomic append только если запрещены обходные UPDATE/DELETE и доказаны владение файлами, connection lifecycle и invalidation. Один Python lock, SQL trigger или data_version с новых соединений не является доказательством. Сам token, прежние payload и proof должны относиться к одному поколению/snapshot. Требуется отдельно определить поведение при writer bypass и silent corruption.
3. **Неизменяемые завершённые части с доверенным storage.** Для локальной проверки active части storage должен обосновывать целостность закрытых bytes и достоверность generation/manifest, включая после reopen. Обычные SQLite constraints этого не обеспечивают. Если порча закрытой части проверяется лишь при чтении/finalize/периодическом scrub, это иная задержка обнаружения, которую владелец должен отдельно принять. «Проверим на finalize» не соответствует прежнему отказу перед следующим chunk.

Для D/C будущие сценарии: до/после durable append; seal до/после parent ref; неизвестный outcome commit; авария после последнего chunk до finalize; cold reopen/repeated resume; restore/relocation/truncate/early tamper при прежнем latest; два owners и ошибочное переиспользование token. После crash доверие нельзя восстановить из volatile context. Неполный или неподтверждённый state должен остаться для диагностики и отказать до нового эффекта. Полная проверка на cold — безопасный fallback, но её частота и объём входят в acceptance, не исключаются из учёта.

Ни M1, ни сегментирование не являются основанием ослабить Raw/Memory/Knowledge authority, keyed receipts или provenance. Future source version/content binding нужно спроектировать отдельно: нынешний SourceRef не является хешем содержимого. Техническое представление и semantic processor version — разные оси; сохранение deterministic-text@1 возможно только при доказанно прежнем результате, статистике и поведении effects, а не автоматически из-за прежнего имени класса.

## 7. Сверка с концепцией и roadmap F1/M1/M2

Источники: [концепция rev2 §6–7, §14–15](../ARCHITECTURE/ANIMA-Concept-2026-12-03-RU-rev2.md), [утверждённый roadmap §6–7](ANIMA-Roadmap-and-Working-Plan-2026-12-04-RU.md), [план F1, пакет Sleep](ANIMA-F1-Implementation-Plan-RU.md), [F1 readiness](../RESEARCH/ANIMA-F1-Readiness-Report-RU.md).

| Требование направления | Что следует для выбора | Что пока не утверждено |
| --- | --- | --- |
| F1, H01/H12/H13: ограниченная порционная работа, восстановление, измеренные ресурсы | Нужна ограниченность операции и измерение полного staging/reads/recovery; count/output cap недостаточен | Политика fault detection и готовая storage architecture из концепции не выводятся |
| M1: Raw → наблюдения → эпизоды → закономерности → гипотезы → проверка | Переиспользуемы source authority, versioned representations, WorkItem/progress, lineage и effects. Проверить Memory/Knowledge/Sleep до изменений | Не утверждены сегменты, конкретный merge, алгоритм переосмысления, формат episodic state или универсальный checkpoint framework |
| H05/H06: совместные представления и полезное переосмысление | Текстовый deterministic finalizer — существующий технический oracle, не модель всей будущей консолидации опыта | Compact codec2 не доказывает полезность опыта или открытие новых связей |
| H12: сокращение с сохранением полезности и доказательств | Техническое staging не удаляет исходные observations; semantic compression проверять на копиях и независимых будущих задачах | Не разрешены забывание, удаление старых checkpoints или замена source fragments summaries |
| M2: Persistent/Fresh/Ablation и перенос на новые задачи | Стабильная provenance/identity после restart необходима для воспроизводимости экспериментов | Снижение M/CPU не доказывает приобретения и применения опыта |

**Оценка риска временного механизма.** C с собственными seals, parent journal, external sort и совместимостью нескольких codecs может потребовать почти самостоятельный storage layer ради одного deterministic-text@1. M1 может выбрать другие границы эпизодов, revisable representations и reducers с другой algebra. Поэтому высокая стоимость C/E сейчас имеет риск двойной реализации. D затрагивает более общий ownership/recovery вопрос, но переносимость — гипотеза, не доказанная будущая совместимость. Замораживание C0/R1 сохраняет полученные знания о storage/read amplification без навязывания M1 конкретного формата.

Откладывание всего GAP-12 до M1 тоже риск: roadmap ставит F1 перед длительной эксплуатацией и получением реальных потоков A1. Вариант F допустим как явная отсрочка необязательного Sleep, а не объявление устойчивого круглосуточного обслуживания памяти. Если Sleep становится обязательной функцией или выявлен эксплуатационный блокер, storage/trust решение следует вернуть в отдельный F1 пакет **до** допуска такой нагрузки; ждать M1 автоматически нельзя. Базовый Runtime Sleep этим заданием не активируется.

## 8. Рекомендация и решение, необходимое от владельца

**Предлагается F с сохранением архитектурного вопроса для отдельного совместимого с M1 проекта.** Основания: C0 уже показал большой storage gain ценой resource gate FAIL; R1 убрал часть избыточного decode, но не full-prefix lower bound; B не решает cold; C/D/E требуют нового контракта и значительной верификации. Сейчас нет доказательств, что ещё одна локальная оптимизация достаточна, или что выбранная сегментация будет нужна M1.

Предлагаемые действия после решения владельца:

- Зафиксировать F1.3a как продолжаемую принятую implementation основу; не считать нынешний assessment HEAD новой принятой реализацией. Новую инженерную ветку от принятой основы формировать отдельным заданием с переносом только нужной документации, без массового cherry-pick experiments.
- Логически архивировать C0/R1 как непринятые opt-in эксперименты: сохранить SHAs/ветки/WorkItems/совместимый reader/V2/V3/Evidence и отрицательные gates. «Архивировать» не означает удалить, переписать, мигрировать или автоматически переключить рабочий экземпляр. В этой работе этого действия не выполнялось.
- Уточнить обязательность Sleep для ближайшего эксплуатационного профиля и допустимую задержку обнаружения старой порчи. Если текущая per-operation политика обязательна, принять её полную стоимость либо спроектировать доверенное storage, а не отключать проверки.
- На входе M1 повторно использовать факты и recovery/provenance primitives. Если возникает Sleep блокер раньше, отдельно рассмотреть D как исследование ownership/immutability с полным cold fallback и явной оценкой частоты reopen. C/E — возможные последующие решения, не автоматический scope.

Владелец может предпочесть продолжение F1.3b сейчас. Для этого нужно отдельное архитектурное решение: какая модель изменения/порчи допускается, какие bytes и когда проверяются, какие доказательства переживают reopen, нужна ли новая schema/representation, и как сохранить точную глобальную семантику. Нынешнее задание не утверждает ответы. AC-01–AC-11 не меняются, старые FAIL не становятся PASS. Если будущая модель несовместима с ними, оформить новый явно утверждённый протокол с трассировкой отличий, сохранив нынешние verdicts; не корректировать старый gate задним числом.

## 9. Проект критериев проверки рекомендуемого направления

Ниже **предложения для утверждения**, не новые критерии приёмки C0/R1 и не исполняемый план. Для F критерии оценивают сохранение основы/доказательств; они не заявляют исправление GAP-12.

| ID | Предлагаемая проверка | Объективное основание и граница |
| --- | --- | --- |
| P-01 | Явно утвердить F либо другую архитектуру; назвать принятую implementation основу и исключённые экспериментальные маршруты | Решение владельца отдельно от technical verdict; не новый blanket acceptance Sleep |
| P-02 | Сохранить все исторические SHA, C0 AC-06 FAIL, R1 AC-06 NOT_RUN, 8 MiB INTERRUPTED/NOT_RUN и V3 hash | Реестр refs/artifact hashes; ноль перезаписанных Evidence, ноль миграций/удалений |
| P-03 | При будущей ветке от F1.3a implementation trees совпадают с принятой основой до отдельно разрешённых изменений | Git subtree equality; C0/R1 не активированы, user data не затронуты |
| P-04 | До эксплуатации определить разрешённый профиль без нового Sleep и отдельно незавершённые F1 обязательства | Manifest функций/нагрузки/ресурсов; отсутствие Sleep не выдавать за PASS его recovery/performance |
| P-05 | Перед будущим решением D/C/E сформулировать модель ошибок и момент обнаружения | Для каждой old-row mutation при прежних latest/ref/counters: прежний отказ до следующего chunk либо явно согласованное отличие. Модель противника/physical faults не смешивать |
| P-06 | Обосновать warm/cold complexity по полному учёту bytes, а не одному checkpoint или decode count | Считать все повторные payload/manifests/witness reads, hashes, writes, служебные stores. При полном reopen/chunk не скрывать ΣPi; потенциальное линейное решение должно иметь доказанную границу, а не только четыре точки |
| P-07 | Сохранить exact global semantics и effect identity | B oracle: meaningful output, все stats/limits/groups/order/ties/oversized/duplicates, source refs, transformation history, operation key и конфликт payload. Контрпример §5 обязателен |
| P-08 | Проверить interruption/reopen/parent/seal/recovery и legacy/downgrade, если они появятся | Ноль повторных processor calls для committed chunks в поддерживаемых сценариях; missing/mixed/reordered/corrupt state не ведёт к эффекту; atomic refs/rows, cold invalidation |
| P-09 | До candidate утвердить формат/миграцию и критерии, сохранив прежний AC ledger | Exact codecs/schema, rollback policy; backup/preflight/interrupt recovery/verification. Никакого silent upgrade или редактирования старых порогов после результата |
| P-10 | После отдельного допуска выполнить сопоставимые матрицы и регрессию | Старые AC-01–AC-11 и writes guard остаются исторической рамкой; B/candidate fresh, 4/16/64/256×3, full reopen/continuous отдельно, R-08/regression и immutable plans. Это NOT_PREPARED/NOT_RUN; 8 MiB и новый timeout отдельно не разрешены |

Численные CPU/latency/RSS thresholds здесь не пересматриваются. Сценарии будущего проекта не являются командой к запуску. Для выбранного F измерять новую production candidate нечего, поскольку реализация не меняется; при возврате к разработке действуют отдельно утверждённые планы.

## 10. Короткие проверки, Evidence и ограничения оценки

Новые материалы вне Git: `~/ANIMA-Evidence/development-sources/F1.3b.2-20261205T164128Z/`; synthetic scratch вне Evidence: `~/ANIMA-Test-Scratch/F1.3b.2-20261205T164128Z/`. `architecture-model-v2.py`, source hash, snapshot binding и `model-registration-v2.json` сохраняют точную методику. Это маленькие контрпримеры, не performance benchmark и не prototype candidate.

| Проверка | Фактический результат |
| --- | --- |
| Глобальная финализация против merge local outputs | B и R1 дают одинаковый контрпример §5; local merge неэквивалентен |
| Effect key при разных WorkItem UUID, одинаковых sources/processor | На B и R1 одинаковый key при разных partial payload; требуется parent/effect решение для E |
| Порча раннего CP, latest/ref/counters/digest неизменны | R1 отказал до нового commit; rows осталось 2; SQLite `integrity_check` — `ok` |
| Порча раннего batch при том же latest | Такой же диагностируемый отказ; структурная целостность SQLite не заменила codec validation |
| A2/A3 коротких успешных моделей | Отдельные exact B/R1 plans, оба exit 0, COMPLETED, A3 CONSISTENT/authoritative_final=true |
| Аналитические counts | N=16/64/256: 136/2080/32896 исторических row validations; это формула и прежние наблюдения, не новые timing измерения |

Первая версия составного A2 плана была заблокирована **до исполнения**: cwd разных snapshots в одном плане. Затем B probe завершился с ошибкой типа: передал FinalizeResult в API, требующий DerivedResult. Эти отрицательные планы/логи сохранены; в новой versioned модели и отдельных планах исправлены только probe/type/binding. Product и guards не менялись. Никакое завершённое performance испытание не повторялось.

Ограничения: не выполнены новые performance runs, full regression R1, физические 8 MiB, concurrency, длительная устойчивость, migration или prototype D/C/E. Не измерены будущие CPU/RSS и цена нового trusted storage. Модели не доказывают приемлемость новой trust boundary и не определяют окончательный закон масштабирования произвольных Sleep processors. Наблюдение о прежней длительности регрессии остаётся UNKNOWN.

`tests/test_documentation.py`: **27 PASS / 0 FAIL / 0 ERROR / 0 SKIP**, 7,94 с; JUnit сохранён в новом Evidence. До коммита штатные проверки generated blocks, локальных ссылок и синтаксиса прошли. Документационные и static checks выполняются до и после коммита по [регламенту](../development.md#изменения-только-документации); точные команды, результаты, итоговый SHA, равенство implementation subtrees входному HEAD и origin binding сохраняются в `finalization.json` нового Evidence. Полная регрессия не нужна для этой оценки: изменяются только Markdown и навигационные ссылки, существующие исполнения и контракты сохранены. Итоговый documentation SHA не наследует результаты старых runtime runs.

**Точка остановки:** F1.3b.2_ARCHITECTURE_READY_FOR_OWNER_REVIEW. Требуется архитектурное решение владельца. Вариант F рекомендован, но не принят и не применён; C0/R1 остаются непринятыми, GAP-12 OPEN.
