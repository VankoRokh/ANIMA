# ANIMA — F1.3b: предлагаемый протокол проверки промежуточного состояния Sleep

Дата: **05.12.2026**. Статус **PROPOSED / OWNER_DECISION_REQUIRED**. Связан с [проектом C0](../ROADMAP/ANIMA-F1.3b-Design-Report-RU.md). Production candidate, форматы и критерии ещё не утверждены. Основная сравнительная матрица и full regression **NOT_RUN**; этот документ не команда допуска к реализации.

**Последующее решение владельца 05.12.2026 — F1.3b.0_ACCEPTED:** протокол и точные AC-01–AC-11 утверждены; дополнительный guard cumulative logical writes при256 C≤B обязателен. Утверждены C0/representation2, semantic processor@1, opt-in, schema3 и legacy continuation без миграции. Текст предложений ниже фиксирует исходную методику и не меняет thresholds; статус PROPOSED выше исторический. [Решение](../ROADMAP/ANIMA-F1.3b-Design-Report-RU.md), [точный codec contract](../system/sleep-text-checkpoint-codec-2.md). Приёмки candidate этим решением нет.

## 1. Идентичность и область

Baseline B: принятая основа `7b36cacb4715e4a275c9efd9aea31ebab45c4e85`, implementation subtrees `6d5b433473ea1ec52bf864bb551a27d719c0e412`. Фиксировать commit + tree и отдельно `anima/labs/scripts/tests/config` IDs. Future candidate C получает собственный чистый implementation SHA **до** испытаний. Последующий documentation SHA не наследует результаты без раскрытия tree identity. Исторический F1.1 `23ccf241a490874b7a5d68c650b9610e881784b9` — дополнительный ориентир, не замена свежему контролю B.

Проверяется детерминированная текстовая консолидация в изолированной opt-in сборке S, без LLM. Generic и specialized processors проверяются отдельно на совместимость; их checkpoint semantics не подгоняются под text codec. Base Runtime остаётся без Sleep. F1.2 Raw/AC-03 FAIL, F1.3a retention и GAP-11–13 сохраняются. R-08 проводится отдельным существующим gate.

Использовать [регламент](../development.md#организация-испытаний), [Verification](../verification.md), существующие A2/A3, pytest, API/benchmarks Stage 3. Небольшой одноразовый observer допустим как внешний сохранённый probe; новый универсальный runner не нужен. Отдельные preflights короткие; основная матрица/full regression — самостоятельный локальный запуск владельца после утверждения/фиксации candidate. В F1.3b.0 длительная серия не подготавливается к исполнению на несуществующем candidate.

## 2. Основная матрица и corpus

| Параметр | Фиксируемое значение |
| --- | --- |
| Chunks | 4, 16, 64, 256 |
| Повторы | По 3 независимых свежих B и C на каждый размер: 12 B + 12 C |
| Seed | 131 |
| Текст | Один fragment из 128 characters на chunk: `f'{i:04d}' + 'x'*124` |
| Физический Raw | Event `conversation.user`, payload `text=первый`, `pieces=остальные`; source `f1.1.diagnostic`, session `f1.1-seed131`, timestamp `2026-12-04T00:00:00+00:00`, ID `ev_00000000-0000-4000-8000-{N:012x}` |
| Reader | Неизменённый TextSourceReader; `to_chunk().fragments` с его реальными group paths и порядком; каждый fragment — один chunk |
| Processor | max_chars=256, max_items=2; существующие defaults не менять |
| Pause | После каждого нового chunk, включая последний; следующий reopen/resume без новых chunks выполняет finalize |
| Исходное состояние | Отдельная новая DB/job/WorkItem/process/scratch каждого повтора. Raw bytes и corpus hash одинаковы в сопоставленной паре |
| Порядок | По размеру/повтору чередовать B,C и C,B; порядок/время/host load сохранить заранее |
| Инструментирование | Одинаковые версии observers и режим в паре. Измерение без per-chunk profiler отдельно от расширенного trace; не смешивать medians |

Сохранить исходный [F1.1 probe](../RESEARCH/ANIMA-F1.1-Baseline-Report-RU.md) и hash фактически использованного `probe-v3.py` из Evidence; не воспроизводить corpus по одному описанию без сверки bytes/hash. На новой реализации source builder и правила выделения fragments остаются прежними. Хешировать физический Raw и canonical ordered chunk list; открыть оба read-only для проверки equality. UUID job/WorkItem различны между свежими экземплярами, source identity в паре одна и та же.

Дополнительно по одному изолированному короткому примеру на 4/16/64/256 без pause; один длинный физический источник 1 MiB и затем 8 MiB с сохранёнными bytes/hash, структурой и измеренным числом chunks. Для физических large cases заранее фиксировать chunking, max single chunk/fragment и timeout после короткой оценки, не заменять физические bytes logical-size generator. Не выдавать эти две точки за крупномасштабную устойчивость. Runtime B-интеграция — короткий no-LLM stop/reopen/опциональный Sleep adapter fixture, без активации в build_core.

## 3. Oracle и сравнение содержания

Неизменённый B служит дополнительным oracle: сравнивать C с B и независимыми проверками последовательности/counters, а не только два вызова одного нового алгоритма.

Обязательное exact equality:

- DerivedResult output целиком: kind/source/groups, порядок group/items, text, limits, output_chars и все input/unique/output/empty/duplicate/budget stats;
- source kind/ID, work kind, processor/name/version, authority и supporting provenance; стабильный ключ логической операции при одинаковом SourceRef/semantic version;
- решения о duplicate/oversized/empty, нормализация whitespace, Unicode casefold, порядок `(group.casefold(), group, text.casefold(), text)`, tie-breaking и продолжение поиска после непоместившегося item;
- transformation history: все sequence в порядке, ровно один checkpoint ref каждого committed chunk, finalize и processor identity; сохранённые ссылки разрешаются;
- Raw hash до/после; Memory/Knowledge/source eligibility и отсутствие дополнительных внешних эффектов.

Допустимые технические различия только перечисленные заранее: UUID job/WorkItem/checkpoint/DerivedResult/output_ref между независимыми экземплярами и timestamps. Их сопоставлять биекцией по роли/sequence, проверять уникальность и referential integrity, сохранять исходные значения. **Не** нормализовать текст, stats, SourceRef, processor_version, operation key, потерянные/лишние steps или ошибки. Codec JSON обязан отличаться и проверяется собственным strict schema oracle, не объявляется semantic equality по одной длине результата.

## 4. Сценарии целевой проверки

| Группа | Воздействие | Независимая проверка / ожидаемое поведение |
| --- | --- | --- |
| Непрерывный / частые pause | Та же ordered матрица с pause и без | Exact output/provenance oracle; 0 повторно обработанных committed chunks |
| Restart | После первого, среднего, последнего chunk до finalize; close/open всех handles | Next sequence, счётчик фактических processor вызовов, цепочка всех refs; after-last resume обрабатывает 0 chunks |
| Crash commit | До tx, между insert/ref update, после commit до pause/ack; только принадлежащий fixture process | Row+local+ref атомарны; незакоммиченное может повториться, committed не повторяется. Никаких выдуманных exactly-once side effects |
| Повтор resume / completed | Повторный pause/resume, recovery completed, run completed | До завершения без duplicates; после — прежняя диагностика/refusal; не заменять её автоматическим успешным replay |
| Atomic finalization | До/после Derived transaction commit | Нет completed без согласованного DerivedResult; прежние recovery/conflict проверки |
| Batch identity/integrity | Missing/reordered/duplicate sequence, другая WorkItem/SourceRef, неверный digest/counters/limits, malformed JSON/shape/type, unknown/mixed codec | New codec fail closed до следующего process/effect; данные не перезаписываются. Согласованная перепись всей БД не считается предотвращённой одним hash |
| Legacy checkpoint integrity | Missing latest, несовпадающий ref, invalid exact shape, completed без result | Прежние guards B сохранены; не требовать несуществовавшей полной проверки всех legacy payload |
| Source | Удалён/повреждён Raw, source resolver false/exception, изменено содержимое при том же ID, ineligible Memory/Knowledge | Проверить границы Reader/Registry/DerivedRepository на B и C. Existence/shape failure должен сохраниться. SourceRef не content snapshot: допустимое baseline same-ID content change классифицировать как limitation, не выдавать за detected corruption |
| Порядок / группы / duplicates | Перестановки chunks, нечисловая сортировка `[10]`/`[100]`, Unicode/case, равные ключи, duplicate/empty, oversized skip, caps=0 | Точное meaningful output/stats B; per-chunk provenance сохраняет фактический порядок. Дубликаты остаются в staged input, даже если не вошли в output |
| Identity / effects | Коллизии result/output ID; повтор логической работы; crash между effect apply и ledger ack; тот же operation key с иным output | Прежние refusal/keyed receipt/recovery; semantic version нельзя менять ради нового key |
| Specialized / inheritance | synthetic-large, тестовые SleepProcessor subclasses, overridden process/finalize, custom registry | Generic signatures/вызываемые override methods/legacy payload не изменены. Text adapter не используется без явного opt-in |
| Legacy / new rollout | Старые queued/running/checkpointed/completed fixtures, fresh explicit codec2; нет reader/не тот store/limits mismatch | Без переписывания legacy rows; явный выбор empty WorkItem; typed rejection unknown/wrong assembly |
| Downgrade | Старый B читает legacy/completed; попытка продолжить codec2 на его копии | Refusal до chunk/effect; не удалять данные и не конвертировать автоматически |
| Migration (только если отдельно утверждена) | Прерывание каждого write/version phase, повторный запуск и rollback | Отдельный versioned backup/journal/hash/ref oracle и transaction proof. Для C0 без in-place migration NOT_APPLICABLE с явным основанием |

Целевой набор переиспользует `test_sleep_checkpoint_resume.py`, `test_sleep_text_consolidation.py`, `test_sleep_derived_results.py`, `test_sleep_recovery.py`, `test_sleep_large_data.py`, `test_sleep_runtime_integration.py`, `test_sleep_observability.py`, `test_stage6_sleep_lifecycle.py` и соответствующие Stage 3/6 validation. Точные selectors/tests фиксируются по будущему diff; не исключать неудобные старые проверки. Full regression сохраняет все прежние IDs/исходы и объясняет новые/отсутствующие/пропущенные.

## 5. Граница учёта и метрики

**M(N)** — максимальный одновременно сохранённый логический объём **всех относящихся к данному WorkItem служебных данных**, измеренный после каждого chunk, перед finalize и после его commit. Считать canonical UTF-8 bytes сохранённых значений, включая checkpoint **и local_result**, codec/index/ref/digest/identity metadata, отдельные staged/delta/cache tables/files, WorkItem/job/transition metadata, DerivedResult/output/transformation metadata и дополнительные effect/journal данные, если candidate их создаёт. Один физически сохранённый field считать один раз, одинаковый текст в двух разных хранилищах — дважды. Не суммировать одну и ту же SQLite page allocation с её логическими field bytes. Документировать точный table/column manifest observer до candidate, включая длины encoding чисел/null/strings и fixed-width UUID. Нельзя выбирать только выгодную часть JSON.

Исходные неизменяемые Raw/Memory/Knowledge отделены одинаково в B/C, показаны собственными bytes/hash. Если candidate делает копию источника или отдельный staging-файл, копия входит в M. Сумма заново прочитанных всех snapshots — read cost, а не resident M. Старые незатронутые данные экземпляра не добавлять для искусственного разбавления отношения; каждый independent repeat свежий.

| Метрика | Метод / ограничения |
| --- | --- |
| Latest / history / local / extra | UTF-8 BLOB length всех payload; row counts и metadata breakdown; отдельно newest envelope и весь prefix data; staged temporary high-water mark |
| M(N) | Указанная полная граница, peak по точкам. Если есть временные stores во время finalize, учитывать их пиковый объём, даже если затем удалены |
| SQLite allocation | Размер DB и связанных `-wal/-shm/-journal` в одинаковых границах; page_size/page_count/freelist и режим journal. Без VACUUM/смены прагм ради результата |
| Logical writes | Сумма payload/metadata при **каждой** фактической записи/UPDATE/rewrite. Одноразовое instrumentation считать отдельно от timing режима |
| Process I/O | `/proc/<pid>/io`: write_bytes/wchar/rchar/syscw и elapsed phases, включая дочерние процессы отдельно. Это не per-file attribution и не износ SSD; недоступное измерение NOT_AVAILABLE |
| CPU / RSS | SELF user+system deltas, peak SELF RSS, окружение/page cache/host load; RSS процесса не RAM всей системы |
| Latency | Полный chunk call (включая commit), отдельно process/commit при profiler; p50/p95/p99/max nearest-rank; reopen/start, resume-to-next-commit и finalize без нового chunk раздельно |
| Reads / redo | Число декодированных CP/local rows, prefix bytes/hashes, iterator reads, processor вызовы и committed sequence; учитывать всю перенесённую работу |
| Result | Exact output bytes/hash + нормализованный provenance oracle, все refs/rows/statuses, hash Raw |
| Migration | Если отдельно допущена — latency/bytes/RSS/changed rows, backup/journal, interruption recovery; для C0 не выполняется |

Обычный list API сам декодирует всю историю: observer не должен случайно включаться в измеряемый chunk/resume interval. Если read-only measurement queries/serialization повышают CPU/RSS, раскрыть отдельный instrumented run и timing boundaries. Одинаковый SQL observer B/C; JSON shape различается и не скрывается. Сохранять каждый repeat, min/max/median и range; percentile внутри case не подменять percentile по трём medians.

## 6. Предлагаемые критерии до реализации candidate

Это **предложение для утверждения**; после утверждения зафиксировать версию criteria + hash до первого candidate measurement. Не выбирать после результата более удобную метрику/границу/порог. Ни один gate ниже ещё не пройден future candidate.

| ID | Предлагаемый обязательный критерий | Обоснование |
| --- | --- | --- |
| AC-01 | Exact meaningful semantics и provenance по §3 во всех матрицах/контрпримерах | Bounded текст сам по себе недостаточен |
| AC-02 | Integrity/source authority/recovery/keyed effect contracts сохранены; новые codec errors fail closed | Storage optimization не даёт нового trust boundary |
| AC-03 | 0 повторных processor вызовов для уже committed chunks в поддерживаемых resume; source reads/skip отдельно | Не смешивать обработку и перечитывание, uncommitted retry допустим |
| AC-04 | При N=256 **M_C ≤ 0,25 × M_B** в каждой из 3 сопоставленных пар | ≥75% сокращения всего состояния, не только старого history JSON |
| AC-05 | Для каждого repeat affine slope ratio `((M256−M16)/240) / ((M64−M16)/48) ≤ 1,05` | Линейный вариант с компенсацией fixed overhead. 5% допускает digit/framing overhead; не квадратичный prefix growth. При неположительном знаменателе — NOT_EVALUABLE/решение владельца, не PASS |
| AC-06 | Для каждого N median CPU/case и median p95 chunk, resume-to-next-commit, finalize latency C ≤1,20×B, если соответствующий B≥5 ms; при B<5 ms абсолютная прибавка ≤1 ms. Каждый C repeat peak SELF RSS ≤1,20×max B RSS своей группы | 20% no-regression ориентир; 1 ms — заранее заданный практический допуск для малых фаз, не заявление о точности часов. Все сырые min/max/p99 раскрыть. CPU gate применяется в ms по той же границе |
| AC-07 | Legacy fixtures читаются/resume без конвертации; new/unknown codec и downgrade имеют предписанный результат; effect identity не меняется | Формат не нейтрален, совместимость должна быть явной |
| AC-08 | Полная доступная регрессия 0 FAIL/ERROR, все SKIP/ID changes классифицированы; отдельный R-08 PASS | Старые accepted результаты не автоматически относятся к новому SHA |
| AC-09 | Все bytes/rows/writes/reader costs из §5 раскрыты; fresh corpus/observer/SHA/tree/run binding и A3 consistency подтверждены | Исключить перенос prefixes в неучтённый storage |
| AC-10 | Generic/specialized processors, Raw/Memory/Knowledge, агентная интеграция, F1.2/F1.3a contracts не нарушены | Оптимизируется только определённый text path |
| AC-11 | Scope соблюдён; нет source policy/algorithm changes, pruning, Runtime activation, scheduler/Resource Governor или других этапов | Отдельное ограниченное инженерное решение |

Для AC-05 публиковать также **сырой** M256/M64 и все четыре размерные точки. Предложенный affine criterion — заранее выбранная линейная альтернатива исходному «≤4× с учётом fixed overhead», а не право выбрать после испытания между двумя порогами. Три repeats дают воспроизводимость на фиксированном corpus, но не доказывают асимптотический закон. Если поля растут сверх принятого допуска, регистрировать FAIL и анализировать, не менять slope criterion ради PASS.

75% относится к M, не к logical writes/SSD. Для cumulative logical writes предложить дополнительный guard **C≤B при 256** в каждом repeat; при новом полевом учёте его окончательный manifest утверждается до candidate, не после. Process write_bytes/SQLite allocation публикуются независимо и не используются для подмены этого guard. Неполная наблюдаемость временного storage блокирует AC-04/09, а не даёт PASS.

При размерной точке 4 percentile основан на малом числе chunks; сохранять samples и max. Не повторять завершённый отрицательный run ради лучшего median. Если host interference делает запуск недействительным, сохранить первоначальный результат и объективную причину, согласовать новый run; не исключать неудобные повторы молча.

## 7. Preflight, безопасность и остановка

До запуска фиксировать владельца PID/process group, версии Python/OS/SQLite, CPU/диск/MemAvailable, git clean/dirty, exact argv/cwd/environment/dependency versions, corpus/observer/plan hashes и expected oracle. Scratch parent должен существовать и быть реальным, не symlink. A2 artifacts/receipts — постоянные Evidence; **scratch и instance DB/Raw вне Evidence**. Runtime user data не использовать. Не ослаблять path/symlink/snapshot guards.

Короткий preflight: 4/16 chunks, один fresh B/C; codec/legacy/identity/digest negative case; interruption after-last; observer distinguishes full prefixes and staged batches; successful A3 generation/check; точное содержимое и provenance равны. До full matrix подтвердить корректность observer для local/extra fields и peak accounting. При ошибке preflight матрицу не запускать.

Предлагаемые начальные safety bounds для основной матрицы: UID владельца, ≥2 GiB MemAvailable и ≥max(2 GiB,20%) свободного диска, RLIMIT_AS=1 GiB если подтверждена совместимость interpreter/fixture; timeout **60 s/case**, grace 3 s, последовательные fresh processes. После короткого B preflight стоимость должна укладываться с запасом; если нет — сохранить результат и **до C** отдельно согласовать изменение лимита/матрицы. A2 resources={} лимитом не является. Для физических 1/8 MiB probes аналогичный preflight с сохранением фактической стоимости; при превышении не переходить молча на logical generator.

Стоп: mismatch output/provenance/source, повреждение/потеря batch/ref, duplicate committed processing, unowned process/data access, hard resource floor, timeout, unknown source/identity outcome. Остановить только принадлежащие run процессы штатным механизмом runner; сохранить частичные результаты. Не удалять старые checkpoints или первичные Evidence. Поддержка power-loss/fsync/произвольной concurrency не выводится из orderly reopen/процессного crash.

## 8. Evidence и последовательность решения

Новые уникальные run IDs на каждую серию/measurement; baseline и candidate в отдельных run/process/data, со связью paired-case manifest. Хранить A2 immutable plan/input hashes, environment/checkout before-after, stdout/stderr/exit/timeout, JUnit для pytest, все JSON/repeats/перцентили/raw timing samples/DB-query manifest, ordered corpus/hash, meaningful comparison с полной diff при отказе, A3 receipt/report/COMPLETE и проверку `--check`. Достаточную DB/source копию для воспроизведения сохранять по политике Evidence, без пользовательских данных; не делать symlink из artifacts в scratch.

После коротких gates: зафиксировать implementation candidate, сформировать проверенные планы A2, предоставить владельцу **одну** команду последовательного самостоятельного исполнения matrix/full regression/R-08 при необходимости; получить фактические результаты и только затем присвоить technical gate status. Registration docs commit — отдельный SHA. При FAIL thresholds не ослабляются; решение о scoped acceptance остаётся владельцу. Исторические F1.1/F1.2/F1.3a Evidence не переписываются.

На момент F1.3b.0 выполнены только две [baseline design probes](../ROADMAP/ANIMA-F1.3b-Design-Report-RU.md#8-короткие-проверки-и-ограничения-результата), а не этот future candidate protocol. Следующий шаг — решение владельца по проекту C0, codec/identity/rollout и данным критериям. Без него реализацию не начинать.
