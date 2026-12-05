# ANIMA — F1.3b.1: хранение промежуточного состояния Sleep

Дата актуализации: **05.12.2026**. Текущий технический статус C0: **F1.3b.1_PARTIAL_PERFORMANCE_GATE_FAILED**, **AC-06 FAIL сохраняется**. Полная регрессия exact072464e зарегистрирована: **3906 PASS /0 FAIL /0 ERROR /38 SKIP**, все3869 прежних IDs/исходов и75 новых PASS подтверждены. Из61 исходного запуска59 COMPLETED,1 baseline8MiB timeout,1 candidate8MiB NOT_RUN. GAP-12 OPEN, приёмки C0 нет. Текущая матрица C0 — §14–15; §1–13 сохраняют историю предыдущих handoffs/частичной регистрации. [R1-A](ANIMA-F1.3b.1-R1-Sleep-Validation-Report-RU.md) после отдельного разрешения реализован, но limited preflight сохранил существенное превышение B; полная серия не подготовлена. Это не меняет verdict C0.

## 1. Решение владельца и исходная основа

**F1.3b.0_ACCEPTED**: владелец утвердил [C0 design](../ROADMAP/ANIMA-F1.3b-Design-Report-RU.md), [точные AC-01–AC-11](ANIMA-F1.3b-Verification-Plan-RU.md), semantic `deterministic-text@1`, checkpoint representation2, explicit opt-in, SQLite schema3 и legacy continuation без миграции. Guard cumulative logical writes C≤B при256 дополнительно обязателен. Это разрешение реализации, не приёмка её результатов.

| Идентичность | Значение |
| --- | --- |
| Основа проекта / исходный чистый HEAD | `3fbfbbfe2d63c0e89d38df6c0bab62bed01ddf61` |
| Сохранённая принятая реализация F1.3a | `6d5b433473ea1ec52bf864bb551a27d719c0e412` |
| Контроль B | `7b36cacb4715e4a275c9efd9aea31ebab45c4e85`, implementation subtrees совпадают с 6d5b433 |
| Implementation candidate C | **`072464ebba0b74a0ad3e1d06b5fcaae0511809b5`** |
| Candidate tree | `783217443698b7ae998cb1908266bd7797fd4b3d` |
| Рабочая ветка | `codex/anima-f1-3b-1-sleep-checkpoint-storage` |

Начальное дерево было чистым, `anima/labs/scripts/tests/config` исходной основы сверены с 6d5b433. Старые branches/worktrees не переписаны. Для owner runs сохранены отдельные чистые worktrees: `~/Projects/ANIMA-F1.3b-baseline-7b36cac-20261205T125328Z` и `~/Projects/ANIMA-F1.3b-candidate-072464e-20261205T125328Z`. Последующий документационный HEAD не подменяет implementation SHA в планах или результатах.

F0/F1.1 и **F1.2_ACCEPTED_SCOPED / F1.3a_ACCEPTED_SCOPED** сохранены. F1.2 AC-03 FAIL и F1.2_PARTIAL_PERFORMANCE_GATE_FAILED не изменяются; GAP-11/13 OPEN / частично адресованы. Увеличение F1.3a suite duration 421,797→535,283 s остаётся наблюдением с причиной **UNKNOWN**.

## 2. Реализация и интерфейсы

[Точный codec contract](../system/sleep-text-checkpoint-codec-2.md) и `protocol-freeze-before-code.json` сохранены **до продуктовых изменений**. Contract фиксирует exact fields CP/local JSON, canonical UTF-8 encoding, 8-byte length framing, domain-separated SHA-256 seed/chain, counters/binding/limits и ValueError policy. Semantic version остаётся1, отдельные codec strings заканчиваются `/2`.

| Файл | Изменение |
| --- | --- |
| [staged_text.py](../../anima/sleep/staged_text.py) | Новый opt-in `StagedTextConsolidationProcessor`, versioned envelopes/digest, строгий JSON decoder, staged-prefix validation и canonical finalize; фабрика `build_staged_text_executor` |
| [store.py](../../anima/sleep/store.py) | Единственное дополнение — `checkpoint_read_snapshot`: read-only query_only/BEGIN, один snapshot WorkItem/ref и ordered raw rows; закрытие/rollback read transaction после context |
| [test_sleep_staged_text.py](../../tests/test_sleep_staged_text.py) | 75 новых parametrized случаев: semantic/provenance, legacy/new, corruption next/finalize, interruption/atomicity/recovery, effect keys/receipts, read snapshot, no-LLM Runtime integration |
| Документация | Точный codec, owner acceptance проекта, данный отчёт и ссылки/текущие статусы; критерии не ослаблены |

Generic signatures SleepProcessor/ProcessorRegistry/SleepChunkExecutor не изменены; их методы и specialized processors не получают новых обязательных аргументов. Canonical text processor и его VERSION не изменены. Обычная сборка остаётся legacy, Sleep в build_core не активируется. Raw ingestion, Memory/Knowledge/ledger/effect storage, diagnostics retention и schema3 не менялись. Старые тесты не редактировались; checkpoints не удаляются.

## 3. Data flow и совместимость

```text
explicit staged factory → same SleepStore / registry / executor / repository
 → read-only snapshot: WorkItem/ref + ordered CP/local rows
 → strict codec/binding/sequence/counter/limit/digest validation
 → canonical normalization текущего batch из пустого legacy state
 → прежний atomic commit: compact CP + текущий local_result + WorkItem ref
 → pause/reopen/resume с next committed sequence
 → validate prefix + reconstruct canonical state один раз
 → прежний finalizer + DerivedResult commit + все checkpoint refs
```

Checkpoint не содержит fragments. Local result содержит только нормализованный текущий batch, включая accepted duplicates и его counters. Source links, authority, output/statistics, sort/tie-breaking/oversized skip и complete transformation history сохраняются. Нет постоянного fragment cache или нового canonical store.

| Состояние | Поведение |
| --- | --- |
| Empty WorkItem | Обычный processor — legacy; явная staged factory — codec2. После crash до первого commit caller снова выбирает сборку явно |
| Persisted legacy exact-three-field | Staged adapter распознаёт форму, проверяет однородность истории и продолжает прежний формат/алгоритм, не конвертирует |
| Persisted codec2 | Формат определяется сохранённым envelope; проверяются все rows и latest/ref на одном snapshot; изменённые limits отвергаются |
| Unknown/mixed/corrupt/missing | ValueError до canonical normalization следующего chunk/finalization/effect; данные сохраняются. Running status после отказа обслуживается штатным recovery |
| Completed | Прежний запрет повторного run/recovery с проверкой DerivedResult; не пересчитывать и не применять эффект заново |
| Старый код / downgrade | Его неизменённый text validator отвергает codec2. Прекратить scheduling незавершённых codec2, вернуть совместимый adapter. Автоматической конвертации/удаления нет |

Новая read transaction согласует чтение, но не создаёт общей транзакции с будущим commit/Raw/Memory. Предпосылка последовательного управляемого WorkItem сохраняется; concurrency и power-loss не объявляются проверенными. SourceRef не является content snapshot: прежние source/eligibility guards действуют, но same-ID content mutation между reader/finalize не превращается в обнаруживаемое нарушение.

## 4. Короткие проверки: первичные результаты

Evidence: **`~/ANIMA-Evidence/development-sources/F1.3b.1-20261205T125328Z/`**, вне Git. Preflight UID1000, Linux x86-64/Python3.14.4, RAM/disk/subtrees — в `preflight.json`. Scratch/data: `~/ANIMA-Test-Scratch/F1.3b.1-20261205T125328Z/`, вне Evidence. Измерительные probes имеют RLIMIT_AS1GiB и timeout60s; A2 resources={} принудительным лимитом не является. Полная pytest-регрессия имеет отдельный timeout1200s и не наследует probe RLIMIT_AS.

| Запуск / запись | Snapshot | Фактический результат |
| --- | --- | --- |
| `f13b1-preflight-b-20261205T125328Z` | 7b36cac | 4/16 chunks timed +4 audit: 3 exit0, без timeout, A3 CONSISTENT/authoritative |
| `f13b1-preflight-c-20261205T125328Z` | **072464e** | 4/16 timed +4 audit exit0; целевые **165 PASS /0 FAIL/ERROR/SKIP**, документация **27 PASS /0 FAIL/ERROR/SKIP**, release gate exit0; A3 CONSISTENT/authoritative |
| R-08 на 072464e | Clean exact candidate | FUNCTIONAL_GATE_PASS, p95 **11,601ms <100ms**, peak SELF RSS **33880KiB <256MiB**, model_calls=0. Raw performance_status сохраняет MEASURED_NOT_SLO_GATED; интерпретация R-08 scoped |
| RED / GREEN | B / C | B checkpoint после4 chunks сохраняет накопленные fragments (ожидаемый RED); C не сохраняет prefix в CP. `red-baseline-property.json`; exact meaningful output/provenance/operation key в коротких B/C равны |
| Независимый SQL ledger oracle | Внешний observer | Сумма INSERT/UPDATE fields на миниатюрной memory SQLite равна независимо вычисленной; `observer-ledger-oracle.json` |

165 = **75 новых +90 прежних** целевых tests. Проверены точные output/stats/groups/provenance, source refs, operation key, повтор работы legacy→codec2 с одним receipt, crash после apply до ledger ack, конфликт другого output с тем же key, `query_only`, согласованность metadata/rows при отдельной WAL-записи, Runtime stepping без LLM. Interruption проверялись exception/trigger injection до/внутри/после commit и resume после последнего chunk; произвольный power loss не испытывался.

Отрицательные промежуточные JUnit сохранены: `codec-first.xml` **20 PASS/27 FAIL** из-за несуществующего метода repository в новых assertions; исправлено на существующий `get_by_work_item`, требование отсутствия результата сохранено. `codec-second.xml` **72 PASS**. `codec-integrated.xml` **74 PASS/1 FAIL**: новый тест ошибочно ожидал атрибут у dict snapshot; исправлено обращение, продуктовый код не менялся. Затем целевой набор дал165 PASS до и после implementation commit. Существующие критерии/tests ради прохождения не менялись.

Попытка R-08 до коммита отказала на dirty Git preflight; испытания не начались. Причина сохранена в `r08-dirty-preflight-refusal.txt`. Успешный gate выше выполнен штатно после clean commit, не обходит guard.

## 5. Короткие измерения и предупреждение о стоимости

Это **один** repeat на точку, не полная матрица и не AC-04/05/06. M включает все поля всех служебных таблиц, а не один history JSON.

| Chunks | M(B), bytes | M(C), bytes | CPU B/C, ms | Chunk p95 B/C, ms | Peak SELF RSS B/C, KiB |
| --- | ---: | ---: | --- | --- | --- |
| 4 | 5037 | 6173 | 21,714 /37,366 | 7,548 /15,278 | 26292 /25872 |
| 16 | 34164 | 19512 | 71,985 /120,365 | 7,905 /15,286 | 29168 /28440 |

При малом4 размер metadata превышает выгоду; при16 M меньше. В этих одиночных случаях **CPU и p95 выросли больше20%**. Это отрицательное предварительное наблюдение; трёх-repeat median gate по утверждённым правилам пока **NOT_RUN**, PASS не присваивается. Thresholds не пересматриваются. Причинная доля prefix validation, JSON decode и host effects не изолирована; нельзя объявить одну причину количественно доказанной.

Audit4 v1: logical writes B5659/C6795B; CP/local raw JSON read bytes B6381/528 и C8206/9792. Candidate batch chain hashing7130B, из них read-prefix5095B и process2035B. Эти числа включают работу всей instrumented fixture и завершающую API-проверку истории, не только timing phase; не являются чистым I/O hardware или итоговым256-write gate. Начальные binding SHA не входят в batch-hash byte counter, их CPU включён; это раскрытое ограничение инструментария. Native SQL read bytes и повторные payload rows фиксируются отдельно.

Удаление повторного текста из записи не устраняет полный prefix validation: перед каждым chunk/finalize заново декодируются все staged rows и проверяется digest. Постоянного cache нет. Стоимость могла перейти в чтение/валидацию, что требуется оценить всей серией. Finalize по-прежнему материализует canonical fragments/unique/sort в RAM; reader материализует source. C0 не обещает постоянную RAM или универсальную bounded latency.

## 6. Замороженная методика и owner plans

`measurement-manifest-v2-before-candidate.json` содержит точный table/column manifest и hash утверждённого §6 критериев; его текст сверён с исходным3fbfbbf и **не изменён**. Codec contract был зафиксирован до product code. Измерительный manifest и physical parameters — до первого candidate measurement. Не путать v2 observer manifest с checkpoint codec2.

M: максимум полного column-by-column logical state после chunks/перед и после finalize; `len(J(value))` для каждого SQL field, в том числе JSON TEXT как строки (с quotes/escaping), integers/null/IDs/metadata/Derived output/history включены. Поэтому M отличается от исторического raw history JSON; обе метрики публикуются отдельно. Original Raw исключён одинаково, его bytes/hash сохранены. Любой extra table/file блокирует неподтверждённый accounting; SQLite allocation/связанные файлы — отдельные sampled metrics, не непрерывный physical-write high-water mark. Logical writes считают INSERT всех resulting fields и каждую UPDATE assignment, даже если значение совпало; journal/DDL/SSD wear этим не измеряются.

Timed CPU — сумма phases reader/open/chunk/reopen/finalize, fixture source/job/WorkItem creation и observer вне суммы; p95 chunk включает begin/process/commit/pause. Repeated run после reopen — resume-to-commit с той же pause boundary. Peak RSS включает setup/observer, process I/O включает observer; не выдавать их за чистый product allocation. Audit — **отдельные свежие instances/processes**, его timing не смешивается с timed measurements.

Внешний observer **v2** использует потоковый подсчёт и накопление только byte totals неизменяемых CP rows, финальную независимую полную сверку; проверка refs читает только IDs/sequence. Это ограничивает собственные RAM/read overhead на физических sources, без изменения метрики M. Все6 старых preflight DB copies дают точно прежние breakdown/M; `observer-v2-accounting-check.json`. Прогоны не повторялись. Исходный immutable `sleep-measure.py` и его checksums сохранены; новый observer — отдельный `sleep-measure-v2.py`. Этот счётчик observer не является product cache и не обходит product prefix validation.

Подготовлены **61 immutable A2 plan**, все PREPARED/NOT_RUN, проверены `run-owner-series.py --check`:

| Серия | Состав |
| --- | --- |
| Основная timed | 4/16/64/256 ×3 ×B/C =24 fresh процессов, порядок B/C чередуется |
| Отдельный audit | Ещё24 fresh процессов с тем же corpus/параметрами для DML/read/hash accounting |
| Без pause | 4/16/64/256 ×B/C =8 |
| Физические источники | 1MiB/8MiB ×B/C =4; exact bytes,128-character fragments,256 fragments/chunk, padding JSON whitespace до точного размера |
| Full regression | 1 на **072464e**, все тесты, отдельный scratch; прежние IDs из принятого F1.3a сохранены в `accepted-f13a-test-ids.json` для регистрации |

R-08 уже PASS на том же candidate, повтор в owner series не требуется. Планы binding clean SHA/tree, probe/corpus/manifest/input hashes, parents/timeouts/artifacts; source/DB copies сохраняются как обычные artifacts, не symlinks. Все measurement cases имеют60s timeout, full regression1200s. Physical8MiB стоимость пока не подтверждена; timeout/resource failure сохраняется как отрицательный результат, размер не уменьшается. Не считать подготовку длительных сценариев выполнением.

Историческая команда первоначального handoff (**после частичного выполнения не использовать**; текущая full-only команда в §12):

```bash
/home/vanko/Projects/ANIMA/.venv/bin/python -B /home/vanko/ANIMA-Evidence/development-sources/F1.3b.1-20261205T125328Z/run-owner-series.py --run
```

Stage-specific wrapper переиспользует существующий A2/A3 loop F1.2 R1: проверяет hashes/freshness/headroom, последовательно исполняет планы, проверяет A3 и B/C semantic/corpus equality, останавливается при nonzero/timeout/FAIL/mismatch. Не retries, не polling, не scheduler. После серии требуется отдельная регистрация всех AC, min/max/medians, SKIP/test IDs и verdict; COMPLETED не означает PASS или принятие владельцем.

## 7. Матрица AC-01–AC-11 на момент первоначального handoff (историческая)

| ID | Фактический статус сейчас | Основание / что ещё необходимо |
| --- | --- | --- |
| AC-01 | NOT_RUN для полного gate | Short exact semantics/provenance PASS, но основная/physical/continuous B/C matrix ещё не выполнена |
| AC-02 | PASS в целевой области | 165 targeted, strict corruption next/finalize, atomic chunk/final guards, keyed recovery; ограничения source snapshot/concurrency раскрыты |
| AC-03 | PASS в целевой области | 0 повторных committed processor calls в short/reopen/after-last/injected crash tests; численные результаты полной серии подлежат регистрации |
| AC-04 | NOT_RUN | Нужны все3 пары256, полный M(C)≤0,25M(B); small-case M не заменяет критерий |
| AC-05 | NOT_RUN | Нужен утверждённый affine ratio≤1,05 на16/64/256 каждого repeat; fixed overhead не подбирается после результата |
| AC-06 | NOT_RUN | Нужны3 независимых repeats и утверждённые median/RSS gates; отрицательный single-preflight CPU/p95 выше сохранён |
| AC-07 | PASS в целевой области | Legacy continuation без rewrite, strict new/mixed/unknown, unchanged old validator refusal, same stable key/receipt across formats |
| AC-08 | NOT_RUN | Полная available regression PREPARED, не исполнена; отдельный R-08 PASS на exact072464e |
| AC-09 | NOT_RUN для полной серии | Short primary/A2/A3/hash binding PASS, полный read/write/M/corpus/SHA учёт подготовлен; cumulative logical writes256 C≤B ещё NOT_RUN |
| AC-10 | NOT_RUN для полной совместимости | Generic signatures unchanged и90 старых target tests PASS; прежние принятые возможности вне набора проверит full regression |
| AC-11 | PASS | Ограниченный text route/read-only reader; без migration/schema/Raw/retention/Runtime activation и следующих этапов |

Scoped short PASS не расширяется на неподтверждённые сценарии. Полный technical PASS не объявляется. Любой будущий FAIL сохраняется, criteria не меняются ради PASS; для scoped acceptance нужно отдельное решение владельца.

## 8. Ограничения, проверки документации и завершение

GAP-12 OPEN до полной проверки. Legacy WorkItems сохраняют прежний prefix growth; новый C0 не устраняет повторные reads/validation и RAM finalizer/reader. Source content immutability, distributed atomicity, concurrency, power-loss, desktop/Tk и endurance не подтверждены. Причина прежнего F1.3a suite slowdown UNKNOWN, новая серия её сама по себе не изолирует. Нет гарантии прохождения AC-06 или60s для physical8MiB.

Код/source/test snapshots сохранены, runtime configs/schema/прочие компоненты не менялись. Канонические ссылки/статусы актуализируются отдельным docs commit; обязательные `git diff --check`, `scripts/update_docs.py --check`, `scripts/check.sh` выполняются до и после него. 27 documentation tests уже PASS на implementation SHA; итоговые static results и exact documentation SHA хранятся отдельно в `finalization.json` Evidence. Полная регрессия на документационный SHA не приписывается.

После handoff работа останавливается. Дальнейшая регистрация требует первичных owner-run результатов; F1.4–F1.6 и направления M/A/C не начаты. Окончательная приёмка остаётся за владельцем.


## 9. Регистрация частичных результатов — 05.12.2026

Текущий статус: **F1.3b.1_PARTIAL_PERFORMANCE_GATE_FAILED**. Проверены все61 плана: **58 COMPLETED /1 INTERRUPTED /2 PREPARED (NOT_RUN)**. AC-04/05 и дополнительный logical-write guard PASS; **AC-06 FAIL**. Полная регрессия ещё не выполнена, physical8MiB verification не завершена. Это не готовность к приёмке и не изменение архитектурного решения F1.3b.0_ACCEPTED.

Новые Evidence: `~/ANIMA-Evidence/development-sources/F1.3b.1-partial-20261205T140336Z/`. `registered-results.json` содержит все61 run IDs/статуса/плана/SHA/A3 и каждый расчёт gate; `all-measurements.json` — все58 первичных измерений с source paths/SHA-256 и samples. Старые Evidence/планы/thresholds не изменялись, измерения не повторялись.

### 9.1. Состояния, binding и полнота

| Серия | COMPLETED | INTERRUPTED | NOT_RUN | Первичные результаты |
| --- | --- | --- | --- | --- |
| Timed4/16/64/256×3×B/C | 24 | 0 | 0 | все exit0, A3 CONSISTENT/authoritative |
| Отдельный audit той же матрицы | 24 | 0 | 0 | все exit0, A3 CONSISTENT/authoritative |
| Без pause4/16/64/256×B/C | 8 | 0 | 0 | все exit0, A3 CONSISTENT/authoritative |
| Physical1MiB×B/C | 2 | 0 | 0 | оба exit0, A3 CONSISTENT/authoritative |
| Physical8MiB×B/C | 0 | 1 | 1 | B timeout; C не запускался |
| Full regression C | 0 | 0 | 1 | существующий план PREPARED |

Все59 существующих A3 повторно проверены штатным `generate(check=True)`:58 CONSISTENT/authoritative,1 INCOMPLETE/non-authoritative; у двух PREPARED отчёты отсутствуют обоснованно. Plan/input checksums и checkout before/after совпадают с точными B=`7b36cacb4715e4a275c9efd9aea31ebab45c4e85` и C=`072464ebba0b74a0ad3e1d06b5fcaae0511809b5`, рабочие trees чистые. Собственные measurement SHA/tree/clean подтверждены; фактические Raw artifact hashes и независимо реконструированные ordered corpus hashes всех58 совпали (`raw-and-corpus-verification.json`). Все29 завершённых B/C пар (12 timed+12audit+4continuous+1physical) имеют exact meaningful semantics/provenance/operation key и corpus equality; actual processor calls=chunks, повторных committed calls=0.

Оставшиеся run IDs: `f13b1-physical-c-8388608-20261205T125328Z` и `f13b1-full-c-20261205T125328Z`. Прерван: `f13b1-physical-b-8388608-20261205T125328Z`. Полная регрессия, PASS/FAIL/ERROR/SKIP и сравнение full test IDs пока **NOT_RUN**;165 targeted/27 docs/R-08 из §4 сохраняют свой исходный SHA и область.

### 9.2. Полная основная матрица — medians и разброс

В каждой строке3 независимых fresh repeats. Формат `median [min…max]`; resource gates используют timed данные, logical write/read — отдельный audit. M/bytes — целые bytes по заранее зафиксированному full field manifest, не только checkpoint JSON.

| Chunks | SHA-профиль | M, B | Logical writes, B | SQL returned-value reads, B | CP rows decoded/read | Prefix batch hashing, B |
| --- | --- | --- | --- | --- | --- | --- |
| 4 | B | 5037 | 5659 | 12969 | 8 | 0 |
| 4 | C | 6173 | 6795 | 26678 | 18 | 5095 |
| 16 | B | 34164 | 36557 | 81843 | 32 | 0 |
| 16 | C | 19512 | 21905 | 194417 | 168 | 69396 |
| 64 | B | 440124 | 449621 | 936339 | 128 | 0 |
| 64 | C | 73032 | 82529 | 2325617 | 2208 | 1063764 |
| 256 | B | 6707880 | 6745950 | 13642779 | 512 | 0 |
| 256 | C | 288367 | 326437 | 34302461 | 33408 | 16862207 |

M, logical write/read и hash counts одинаковы во всех трёх повторах своей группы (min=max); full samples/прочие counters сохранены в Evidence. Prefix hashing считает batch chain, initial binding SHA не включён в byte counter, но включён в CPU. SQL read bytes — возвращённые значения по observer, **не все внутренние чтения SQLite и не physical SSD bytes**.

| Chunks | Профиль | CPU phase sum, ms | Peak SELF RSS, KiB | Chunk p95, ms | Resume p95, ms | Finalize, ms |
| --- | --- | --- | --- | --- | --- | --- |
| 4 | B | 20.317 [19.932…25.015] | 26568 [26520…26644] | 6.077 [5.840…11.800] | 6.065 [5.723…11.800] | 4.974 [4.878…5.700] |
| 4 | C | 25.241 [24.974…27.292] | 26636 [26560…26704] | 6.813 [6.396…7.192] | 6.322 [6.225…7.192] | 6.007 [5.334…6.509] |
| 16 | B | 63.922 [57.703…85.144] | 29240 [29204…29484] | 6.977 [6.651…8.962] | 6.977 [6.651…8.962] | 5.539 [5.170…5.789] |
| 16 | C | 74.290 [74.015…77.091] | 29264 [29208…29496] | 7.745 [7.516…9.322] | 7.745 [7.516…9.322] | 6.447 [6.371…7.085] |
| 64 | B | 238.986 [233.821…245.561] | 44928 [44712…44988] | 7.687 [7.030…9.497] | 7.687 [7.030…9.497] | 6.168 [5.836…6.796] |
| 64 | C | 379.568 [376.864…383.091] | 41256 [40992…41280] | 10.600 [10.351…11.414] | 10.600 [10.351…11.414] | 10.611 [10.325…14.549] |
| 256 | B | 1178.420 [1160.775…1285.101] | 96076 [95976…96112] | 9.336 [9.205…10.319] | 9.336 [9.205…10.319] | 7.766 [7.144…7.805] |
| 256 | C | 2977.457 [2930.948…3005.617] | 90928 [90680…90936] | 20.792 [20.480…22.056] | 20.792 [20.480…22.056] | 22.706 [21.548…23.096] |

CPU boundaries прежние: сумма reader/open/chunk/reopen/finalize, без source/job/WorkItem setup и observer. Resume — full resumed run до commit **и pause**, как было заморожено; не отдельное измерение одного commit. RSS включает setup/observer. Медиана p95 — медиана трёх per-case p95, не pooled percentile.

| Chunks | Профиль | CP JSON reads, B | Local JSON reads, B | Все batch chain SHA bytes | /proc rchar, B | /proc write_bytes, B |
| --- | --- | --- | --- | --- | --- | --- |
| 4 | B | 4254 | 352 | 0 | 1443563 [1443563…1443565] | 638976 [638976…638976] |
| 4 | C | 6714 | 8013 | 7130 | 1583409 [1583407…1583409] | 638976 [638976…638976] |
| 16 | B | 53964 | 1408 | 0 | 5296603 [5296603…5296603] | 2154496 [2154496…2154496] |
| 16 | C | 62781 | 74976 | 77562 | 5749135 [5749135…5749135] | 2129920 [2129920…2129920] |
| 64 | B | 808572 | 5632 | 0 | 32602634 [32602634…32602634] | 8474624 [8474624…8474624] |
| 64 | C | 828477 | 987936 | 1096506 | 25336516 [25336516…25336516] | 8081408 [8081408…8081408] |
| 256 | B | 12745248 | 22528 | 0 | 700813509 [700805317…700817605] | 38871040 [38846464…38879232] |
| 256 | C | 12592293 | 14986809 | 16993564 | 158159044 [158150852…158159044] | 32505856 [32481280…32505856] |

При256 SQL returned-value bytes выросли13 642 779→34 302 461 (×2,514), CP row reads512→33408; prefix hashing C=16 862 207B. Одновременно process rchar уменьшился700 813 509→158 159 044 и write_bytes38 871 040→32 505 856. `/proc` включает observer и SQLite/journal, cached reads и другие файлы; эти показатели нельзя подменять друг другом или выдавать за износ SSD. Native reads/validation/hash действительно добавились после уменьшения writes; их точная доля CPU не изолирована.

### 9.3. Каждый timed repeat

| N | Repeat | B/C | M, B | CPU, ms | RSS, KiB | Chunk p95, ms | Resume p95, ms | Finalize, ms |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 4 | 1 | B | 5037 | 25.015 | 26568 | 11.800 | 11.800 | 5.700 |
| 4 | 1 | C | 6173 | 27.292 | 26560 | 7.192 | 7.192 | 6.007 |
| 4 | 2 | B | 5037 | 19.932 | 26520 | 5.840 | 5.723 | 4.878 |
| 4 | 2 | C | 6173 | 24.974 | 26636 | 6.396 | 6.225 | 6.509 |
| 4 | 3 | B | 5037 | 20.317 | 26644 | 6.077 | 6.065 | 4.974 |
| 4 | 3 | C | 6173 | 25.241 | 26704 | 6.813 | 6.322 | 5.334 |
| 16 | 1 | B | 34164 | 63.922 | 29204 | 6.977 | 6.977 | 5.170 |
| 16 | 1 | C | 19512 | 74.015 | 29496 | 7.516 | 7.516 | 7.085 |
| 16 | 2 | B | 34164 | 57.703 | 29484 | 6.651 | 6.651 | 5.539 |
| 16 | 2 | C | 19512 | 77.091 | 29208 | 9.322 | 9.322 | 6.447 |
| 16 | 3 | B | 34164 | 85.144 | 29240 | 8.962 | 8.962 | 5.789 |
| 16 | 3 | C | 19512 | 74.290 | 29264 | 7.745 | 7.745 | 6.371 |
| 64 | 1 | B | 440124 | 245.561 | 44928 | 9.497 | 9.497 | 6.796 |
| 64 | 1 | C | 73032 | 383.091 | 41256 | 11.414 | 11.414 | 10.325 |
| 64 | 2 | B | 440124 | 238.986 | 44988 | 7.687 | 7.687 | 6.168 |
| 64 | 2 | C | 73032 | 379.568 | 41280 | 10.351 | 10.351 | 14.549 |
| 64 | 3 | B | 440124 | 233.821 | 44712 | 7.030 | 7.030 | 5.836 |
| 64 | 3 | C | 73032 | 376.864 | 40992 | 10.600 | 10.600 | 10.611 |
| 256 | 1 | B | 6707880 | 1285.101 | 96076 | 10.319 | 10.319 | 7.144 |
| 256 | 1 | C | 288367 | 2930.948 | 90936 | 20.480 | 20.480 | 21.548 |
| 256 | 2 | B | 6707880 | 1160.775 | 96112 | 9.336 | 9.336 | 7.766 |
| 256 | 2 | C | 288367 | 2977.457 | 90928 | 20.792 | 20.792 | 22.706 |
| 256 | 3 | B | 6707880 | 1178.420 | 95976 | 9.205 | 9.205 | 7.805 |
| 256 | 3 | C | 288367 | 3005.617 | 90680 | 22.056 | 22.056 | 23.096 |

Каждый audit repeat трассируется по тем же N/repeat в registered-results/all-measurements; все три имеют указанные одинаковые byte counts. По три повтора — конечная серия, не математическое доказательство асимптотического закона.

### 9.4. Continuous и физические sources

| N | M B | M C | CPU B, ms | CPU C, ms | Whole run B, ms | Whole run C, ms | RSS B, KiB | RSS C, KiB |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 4 | 5037 | 6173 | 9.815 | 15.547 | 13.069 | 15.594 | 32524 | 32524 |
| 16 | 34163 | 19511 | 20.106 | 37.701 | 37.807 | 51.333 | 32524 | 32524 |
| 64 | 440123 | 73031 | 67.017 | 203.458 | 152.016 | 282.126 | 32524 | 32524 |
| 256 | 6707878 | 288365 | 370.721 | 2175.873 | 743.625 | 2533.908 | 32524 | 32580 |

Continuous — один full executor call; его поле chunk.p95 является **временем всего run**, а не per-chunk p95. Resume/finalize отдельно не измерены; logical writes/read audit для continuous/physical не проводился (**NOT_MEASURED**, не0). Эти случаи не смешиваются с основной pause матрицей.

| Профиль | Physical source B | Chunks | M, B | CPU, ms | RSS, KiB | Chunk p95, ms | Resume p95, ms | Finalize, ms |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| B | 1048576 | 31 | 25753604 | 937.350 | 50612 | 55.636 | 55.636 | 35.940 |
| C | 1048576 | 31 | 1638556 | 674.580 | 44324 | 33.853 | 33.853 | 63.677 |

Оба1MiB завершены, exact semantics/provenance/corpus равны. Это одна пара, не3-repeat gate. Для8MiB ни одна полноценная пара не завершена; итоговые M/CPU/RSS/latency/finalize отсутствуют, scratch diagnostics ниже их не заменяют.

## 10. Timeout baseline8MiB: факты и локализация

Run `f13b1-physical-b-8388608-20261205T125328Z`: A2 **INTERRUPTED**, termination_reason=timeout, terminal duration **60,093616777s**, step duration60,061530660s, signal15, exit_code=null. Это timeout, не PASS и не OOM. A3 **INCOMPLETE**, authoritative_final=false, issues=[], отсутствуют все3 required artifacts (JSON, финальнаяDB/Raw copies). Stdout/stderr пусты; phase/resource/timing samples пишутся только в конце и не сохранились. Старый A3 не дополнен задним числом.

| Scratch факт | Значение |
| --- | --- |
| Raw | 8388608bytes, SHA-256 `2e3b9f42cfd15c86ed48e3b194693bd49e7b3635df0355bda89b9e438e53e05a` |
| Источник / planned chunks | 63534 fragments /249 chunks |
| Committed | 150 rows, sequences0…149,38400fragments,25134ещё не committed |
| WorkItem | checkpointed, attempts150; latest/ref совпадают; updated_at2026-12-05T14:01:03+00:00 |
| SQLite file | 567603200B; page_count138575×4096; freelist0; journal_mode=delete |
| Latest CP /history/local | 7515347 /566776992 /7200B |
| Integrity | PRAGMA integrity_check=ok; foreign_key_check=[]; все150 JSON/counters/local counts согласованы; latest prefix точно равен ordered Raw prefix |
| DerivedResult | 0 rows, WorkItem не completed; finalize не завершён |
| Process/journal | Recorded PID35667 отсутствует; journal/wal/shm отсутствуют |

Анализ выполнен через SQLite URI mode=ro + query_only/BEGIN, без SleepStore initialization/recovery/resume. Исходные bytes/mtime сохранены. DB и Raw скопированы **в новый** `scratch-capture/` Evidence, SHA-256 source/copy сверены; `scratch-capture-manifest.json`. Это отдельная диагностическая копия, не недостающие artifacts исходного run.

Последняя доказанная граница — durable pause после150-го chunk, до следующего durable begin. Возможны observer после pause, reopen или чтение latest перед begin; точная исполнявшаяся функция **UNKNOWN**. Нельзя восстановить несохранённые CPU/RSS/percentiles или утверждать recovery resume этого экземпляра: он не запускался.

Внешний `sleep-measure-v2.py::measure_state` вызывает `SELECT checkpoint_json FROM work_item_checkpoints ORDER BY sequence DESC LIMIT 1` без WorkItem predicate. Существующий index начинается с work_item_id, поэтому EXPLAIN показывает **SCAN work_item_checkpoints / USE TEMP B-TREE FOR ORDER BY**. Opcodes подтверждают чтение payload в top1 sort. На append-ordered последовательности это повторяет обход растущей истории при каждом snapshot. Это **observer**, не новый C0 processor и не SleepObservability runtime. Для150 полных observer snapshots структурный объём payload в таких обходах порядка28,692GB; до249 —130,366GB. Завершение150-го observer не доказано, поэтому28,692GB — модель работы, а не фактический счётчик прерванного run. Это аналитический показатель повторной работы, **не измеренные SSD bytes**.

Подтверждены два механизма затрат: baseline сохраняет/сериализует cumulative prefixes; observer повторно сканирует эти prefixes вне product timing phases, но внутри общего60s wall timeout. Их вклад во время не разделён; утверждение «timeout вызван только observer» не доказано. Host/I/O/cache не изолированы. Само прерывание baseline не является регрессией C0; независимо измеренный AC-06 FAIL относится к завершённой основной B/C матрице. Наблюдение о F1.3a suite slowdown остаётся UNKNOWN и этими данными не переатрибутируется.

## 11. Матрица AC на момент частичной регистрации (историческая)

| ID | Текущий статус | Основание |
| --- | --- | --- |
| AC-01 | BLOCKED | 29 завершённых пар exact semantics/provenance/operation key PASS; обязательная8MiB пара не проверена, новый запуск требует решения владельца |
| AC-02 | PASS в проверенной области | 165targeted и58 завершённых measurements без integrity/authority/recovery/keyed conflict; interrupted B DB согласована, но его resume не испытывался |
| AC-03 | PASS в проверенной области | Во всех58 completed processor_calls=actual_chunks и redo=0; short before/after-commit/after-last cases PASS. Незавершённый B8MiB не resume-ился |
| AC-04 | PASS | Все3 пары256: M6707880→288367B, −95,7011%; limit1676970B |
| AC-05 | PASS | Все3 repeats affine ratio1.004689836≤1,05; raw M256/M64=3,948502 |
| AC-06 | FAIL | CPU4/64/256, latency64/256 и finalize4 превышают утверждённые пределы; RSS gate PASS для всех12 candidate repeats |
| AC-07 | PASS в проверенной области | Legacy/new/downgrade/keyed compatibility short PASS;29 exact paired outputs с semantic processor@1, schema3; migration не применялась |
| AC-08 | NOT_RUN | Full regression ещё PREPARED; R-08 PASS на072464e сохранён; full PASS/FAIL/ERROR/SKIP и test ID comparison ещё отсутствуют |
| AC-09 | BLOCKED для полного gate | 58 completed A3/binding/byte accounting проверены; missing B8MiB artifacts/A3 incomplete, C8MiB/full NOT_RUN не позволяют полный PASS |
| AC-10 | NOT_RUN для полного gate | Generic signatures неизменны;90 прежних target tests PASS, но full compatibility/regression не выполнена |
| AC-11 | PASS | Implementation/criteria/evidence сохранены; только read-only регистрация/диагностика и docs; F1.4 не начат |

Дополнительный обязательный **cumulative logical writes guard PASS** во всех3 repeats256:6745950→326437B (−95,1610%), C≤B. Это сокращение логических DML fields, а не95% сокращение physical journal/SSD writes.

| N | Metric | B median | C median | Предельный C | Результат |
| --- | --- | --- | --- | --- | --- |
| 4 | CPU_ms | 20.317000 | 25.241000 | 24.380400 | FAIL |
| 4 | finalize_ms | 4.973570 | 6.006649 | 5.973570 | FAIL |
| 64 | CPU_ms | 238.986000 | 379.568000 | 286.783200 | FAIL |
| 64 | chunk_p95_ms | 7.687097 | 10.600203 | 9.224516 | FAIL |
| 64 | resume_p95_ms | 7.687097 | 10.600203 | 9.224516 | FAIL |
| 64 | finalize_ms | 6.168205 | 10.610559 | 7.401846 | FAIL |
| 256 | CPU_ms | 1178.420000 | 2977.457000 | 1414.104000 | FAIL |
| 256 | chunk_p95_ms | 9.335508 | 20.791571 | 11.202610 | FAIL |
| 256 | resume_p95_ms | 9.335508 | 20.791571 | 11.202610 | FAIL |
| 256 | finalize_ms | 7.765761 | 22.705850 | 9.318913 | FAIL |

При4 finalize B=4,973570ms<5ms, поэтому применяется заранее утверждённый абсолютный допуск+1ms: C6,006649>5,973570ms. Небольшое превышение0,033079ms раскрыто, threshold не меняется. При256 CPU×2,52665, chunk/resume p95×2,22715, finalize×2,92384. При16 все AC-06 phase gates проходят; это не отменяет общий FAIL. Случаи не исключались и не повторялись ради PASS.

## 12. Ресурсный бюджет8MiB и дальнейшие действия

`physical-budget-proposal.json` — только оценка, **не новый исполняемый план и не разрешение увеличить timeout**. Аналитическая сумма длины fragment encodings воспроизводит observed latest/history для150 без выполнения processor. Для249 прогнозирует latest JSON **12 441 602B**, history JSON **1 559 126 376B**; metadata/allocation/DB copy считаются дополнительно. При сохранении DB artifact требуется ориентировочно3,3GB на DB+copy, плюс Raw/журналы/накладные расходы. RAM8MiB не измерена;1GiB RLIMIT_AS не доказывает достаточный запас и не заменяет RSS samples.

Из60,094s/150 из249 chunks получаются лишь эвристические ориентиры: линейный100s, квадратичный166s, cubic-work275s. Это **не fitted law, не доверительный интервал и не гарантия**. Один1MiB случай не даёт надёжного времени candidate8MiB. Предложение для отдельного решения: fresh B/C с **одинаковым wall ceiling300s/случай**, сохранить1GiB AS cap, MemAvailable≥2GiB и свободный диск≥max(8GiB,20%). Два sequential cases требуют резерва около10min плюс receipt/hash. Лимит300s — организационный budget, не ослабление AC-04/05/06. Если бюджет неприемлем, зафиксировать8MiB NOT_RUN; source не уменьшать. **Ничего из предложения не применено.**

Отдельно к рассмотрению: минимальное исправление **observer**, не runtime — bound WorkItem predicate при latest query, использование существующего index, versioned observer и offline equality проверки M на сохранённых DB. Оно может снизить observer wall cost, но не устраняет измеренный product CPU/latency FAIL; дополнительные phase/proc samples должны отделить процессинг, observer, reopen/finalize и capture. В этом задании observer не изменён и8MiB не перезапущен. Новый timeout/observer/8MiB run IDs требуют отдельного решения владельца; старый run/scratch нельзя переиспользовать как fresh paired measurement.

Полная регрессия независима от таймаута физического baseline и уже подготовлена на exact072464e. Существующий `f13b1-full-c-20261205T125328Z` сохранён **PREPARED**, plan checksum и timeout1200s не изменены. Новый stage-specific wrapper выбирает **только этот план**, проверяет SHA/input/parents/freshness и затем A2/A3; physical8MiB исключены. Проверка `--check` прошла, сам run не запускался.

Историческая команда full-only handoff: регрессия уже завершена, **повторно не запускать**:

```bash
/home/vanko/Projects/ANIMA/.venv/bin/python -B /home/vanko/ANIMA-Evidence/development-sources/F1.3b.1-partial-20261205T140336Z/run-full-only.py --run
```

После неё зарегистрировать JUnit counts/SKIP/test IDs и A3, используя прежний accepted-f13a-test-ids.json; не считать COMPLETED автоматически PASS. **Старую общую run-owner-series.py --run не повторять**: серия уже частично выполнена. До отдельного решения8MiB не запускать; AC-06 FAIL сохраняется независимо от full regression. Полная регрессия проверяет корректность, но не отменяет AC-06 FAIL. После неё владельцу остаётся отдельно решить дальнейшую работу над candidate в границах F1.3b либо scoped disposition; полной технической приёмки сейчас рекомендовать нельзя. Дальнейшая оптимизация/приёмка/изменение scope в этом задании не выполняются. F1.4 не начат.

## 13. Документационная фиксация этой регистрации

Production implementation остаётся **072464ebba0b74a0ad3e1d06b5fcaae0511809b5**; изменения регистрации — только docs. Критерии и61 исходный план неизменны, их checksums сверены. Snapshot binding старых успешных/отрицательных Evidence не переносится на docs HEAD. Первый документационный запуск дал27 setup ERROR из-за отсутствующего parent нового scratch, тела tests не исполнялись (`documentation.xml`). Parent создан вне Evidence, повторный документационный запуск с новым JUnit дал **27 PASS /0 FAIL/ERROR/SKIP за7,31s** (`documentation-ready.xml`), прежний файл сохранён; это ошибка организации данной документационной проверки, не C0 regression. Короткие документационные/static checks выполняются до и после коммита; итоговый docs SHA, tree equality, receipt и source manifest — в finalization.json нового каталога Evidence. Окончательная приёмка остаётся за владельцем.

## 14. Полная регрессия C0 — окончательная регистрация

Run **`f13b1-full-c-20261205T125328Z`**, implementation **`072464ebba0b74a0ad3e1d06b5fcaae0511809b5`**, tree `783217443698b7ae998cb1908266bd7797fd4b3d`. A2 COMPLETED/exit0; before/after checkout clean и точно совпадает с планом. Plan/input checksums, primary JUnit и A3 проверены штатным read-only `--check`. A3 **CONSISTENT /authoritative_final=true /issues=[]**; report ID `12ca158314fb1b9319d13b4413bc91558cf30fd5140b6e465b3a2075a875378d`.

| Сопоставление с принятой F1.3a6d5b433 | Результат |
| --- | --- |
| PASS /FAIL /ERROR /SKIP | **3906 /0 /0 /38** |
| Current test IDs | 3944, дубликатов нет |
| Все прежние IDs и исходы | **3869 сохранены**,0 removed/changed |
| Новые tests | **75**, все `tests.test_sleep_staged_text`, все PASS |
| SKIP IDs/исходы/причины | Все38 в точности совпали с F1.3a |
| JUnit duration | 439,626s |
| A2 terminal duration | 440,535712s |
| JUnit SHA-256 | `f72b39a078b03355bf32560ba453025bfea4134fee93abfbd07338d123d74a5d` |

| Причина SKIP (исходное сообщение сохранено) | Количество | Классификация |
| --- | ---: | --- |
| desktop unavailable | 31 | Desktop/display unavailable |
| Desktop unavailable | 6 | Desktop/display unavailable |
| Tk display unavailable | 1 | Tk/display unavailable |

Все38 относятся к9 прежним Dev Console desktop modules (подробно по IDs/modules в Evidence); это **не PASS**, desktop/Tk/concurrency/endurance не подтверждены. Никакие tests/SKIPs не исключались и не менялись. Успешная доступная headless регрессия подтверждает отсутствие новых известных технических FAIL/ERROR, но не отменяет performance FAIL или неполную8MiB verification.

Новые Evidence: `~/ANIMA-Evidence/development-sources/F1.3b.1-R1-preparation-20261205T151918Z/full-regression-registration.json`: все75added/38SKIP, причины, hashes, duration и source paths. Принятый F1.3a JUnit сверён отдельно, snapshot6d5b433 сохранён. Все61 исходные plan checksums и60 существующих A3 проверены: **59 COMPLETED+CONSISTENT/authoritative /1 INTERRUPTED+INCOMPLETE/non-authoritative /1 PREPARED без A3** (`series-final-registration.json`). Последний NOT_RUN — только `f13b1-physical-c-8388608-20261205T125328Z`.

Baseline8MiB не возобновлялся и не повторялся, новый physical8MiB не запускался. Старый timeout и capture/недостающие3artifacts не исправлены задним числом. Его существующий60s timeout и предложенный300s budget не изменены/не утверждены. Наблюдение F1.3a421,797→535,283s с UNKNOWN причиной сохранено; нынешняя439,626s не доказывает устранение причины.

## 15. Текущая итоговая AC-матрица C0

| ID | Статус | Основание |
| --- | --- | --- |
| AC-01 | BLOCKED для полного gate | 29 завершённых B/C пар exact semantics/provenance/operation key PASS и full regression PASS; обязательная8MiB пара не завершена |
| AC-02 | PASS в проверенной области | Targeted+полная headless regression, integrity/authority/recovery/keyed contracts без новых ошибок; concurrency/power-loss не заявляются |
| AC-03 | PASS в проверенной области | Все58 completed measurements redo=0/calls=chunks, short interruption/recovery и full tests PASS; interrupted B8MiB не resume-ился |
| AC-04 | PASS | Все3 пары256: M6707880→288367B, −95,7011%, limit1676970B |
| AC-05 | PASS | Все3 affine ratios1,004689836≤1,05 |
| AC-06 | **FAIL** | Предыдущие CPU/latency/finalize gates §11 не изменены. При256 CPU×2,52665, chunk/resume p95×2,22715, finalize×2,92384. RSS gate PASS |
| AC-07 | PASS в проверенной области | Legacy/new/downgrade/effect identity tests и полная доступная regression PASS; semantic@1/codec2/schema3 сохранены |
| AC-08 | **PASS в доступной headless области** | Exact072464e:3906PASS/0FAIL/0ERROR/38обоснованныхSKIP;3869прежних IDs/outcomes +75новыхPASS; отдельный R-08 PASS сохранён |
| AC-09 | BLOCKED для полного gate | Все исходы зарегистрированы и binding/A3 подтверждены;8MiB B metrics/artifacts отсутствуют,A3 INCOMPLETE,C8MiB NOT_RUN; это не полный resource gate |
| AC-10 | **PASS в доступной headless области** | Все3869 прежние tests/outcomes сохранены, full available regression без новых failures; прежние accepted возможности в их тестовой области сохранены |
| AC-11 | PASS | Только регистрация/диагностика/предложение R1; product/observer/criteria/timeout не изменены,F1.4 не начат |

Дополнительный cumulative logical writes guard256 остаётся **PASS** (6745950→326437B во всех3 repeats). Технический C0 статус остаётся **F1.3b.1_PARTIAL_PERFORMANCE_GATE_FAILED**. Полная regression не является приёмкой C0; GAP-12 OPEN.

## 16. Подготовка R1 и остановка (историческая запись)

[Отдельный preparation report R1](../ROADMAP/ANIMA-F1.3b.1-R1-Preparation-Report-RU.md) фиксирует9коротких cProfile cases неизменённого C0, call counts/cumulative time, сравнение continuous/pause/full reopen, безопасные границы reuse и cold-path предложение. Там же неприменённый индексированный observer patch, equality проверки58DB, варианты/риски и план R1 с **прежними** AC/физическими sources/сценарием полного reopen.

Подготовительный статус **F1.3b.1-R1_READY_FOR_OWNER_REVIEW** отделён от C0 verdict. Рекомендуется минимальный full-history cold pass с canonical expected-CP equality/strict fallback и per-pass binding reuse; не считать latest digest достаточным доказательством всей истории. Observer fix рассматривается отдельно. Production R1, изменение действующего observer и8MiB/новый timeout требуют решения владельца; никаких runnable R1/8MiB планов сейчас нет. Не запускать завершённую регрессию повторно. Остановиться до утверждения реализации, F1.4 не начинать.

## 17. Реализация R1-A по отдельному решению владельца

Владелец утвердил вариантA и отдельное исправление observer отfea82c1. [Новый R1 отчёт](ANIMA-F1.3b.1-R1-Sleep-Validation-Report-RU.md): implementationf36d35c,214targetedPASS (75C0unchanged+49new+90prior),62C0/R1oracle cases equal,R-08 PASS,observerV3 hash/equality58DB.54limited matched B/C0/R1 native cases завершены; при full reopen256 CPU×2,015B,p95×1,410B,finalize×2,328B. **F1.3b.1-R1_PARTIAL_PREFLIGHT_RESOURCE_EXCEEDED**:full series не подготовлена,formal R1 acceptance NOT_RUN. Старый C0 full3906PASS/38SKIP,егоAC-06 FAIL и F1.3b.1_PARTIAL_PERFORMANCE_GATE_FAILED сохраняются.8MiB/timeout/envelope/AC не менялись,GAP-12 OPEN,F1.4 не начат. Следующий шаг — owner decision,не самостоятельный запуск полной серии.
