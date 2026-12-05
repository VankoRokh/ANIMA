# ANIMA — F1.3b.1: хранение промежуточного состояния Sleep

Дата: **05.12.2026**. Технический статус: **F1.3b.1_PARTIAL_AWAITING_OWNER_RUNS**. Короткая функциональная проверка завершена; полная сравнительная матрица, физические large cases и полная регрессия **NOT_RUN / PREPARED**. Приёмки реализации нет. GAP-12 **OPEN**.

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

Одна проверенная команда запуска (самостоятельный локальный процесс, не повторять при частично/полностью выполненной серии):

```bash
/home/vanko/Projects/ANIMA/.venv/bin/python -B /home/vanko/ANIMA-Evidence/development-sources/F1.3b.1-20261205T125328Z/run-owner-series.py --run
```

Stage-specific wrapper переиспользует существующий A2/A3 loop F1.2 R1: проверяет hashes/freshness/headroom, последовательно исполняет планы, проверяет A3 и B/C semantic/corpus equality, останавливается при nonzero/timeout/FAIL/mismatch. Не retries, не polling, не scheduler. После серии требуется отдельная регистрация всех AC, min/max/medians, SKIP/test IDs и verdict; COMPLETED не означает PASS или принятие владельцем.

## 7. Матрица AC-01–AC-11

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
