# Sleep text checkpoint representation 2

## Решение и область

05.12.2026 владелец утвердил **F1.3b.0_ACCEPTED**, проект C0 и [протокол AC-01–AC-11](../TESTING/ANIMA-F1.3b-Verification-Plan-RU.md), включая cumulative logical writes C≤B при 256. Утверждены semantic identity `deterministic-text@1`, explicit opt-in, SQLite schema 3, legacy continuation без миграции. Это архитектурное разрешение реализации, не приёмка candidate. Данный точный контракт фиксируется **до продуктового кода и candidate measurements**.

## JSON и canonical encoding

Все объекты имеют **ровно** перечисленные поля. Extra/missing fields, bool вместо int, negative counters, unknown codec, invalid digest, смешанные representations и неверный binding вызывают ValueError до следующей обработки/эффекта. JSON с duplicate keys и NaN/Infinity в staged rows отвергается. Кодирование `J(x)` = UTF-8 `json.dumps(x, ensure_ascii=False, allow_nan=False, sort_keys=True, separators=(',', ':'))`. Никакой Unicode normalization или casefold в encoding. `F(x)` = 8-byte unsigned big-endian длина J(x) в bytes, затем J(x).

Checkpoint fields:

| Поле | Тип / значение |
| --- | --- |
| codec | string `anima.sleep.text-checkpoint/2` |
| work_item_id | точный public ID WorkItem |
| source | точный `SourceRef.to_dict()` (kind/id) |
| last_sequence | int ≥−1; initial −1, persisted sequence row |
| input_fragments | int ≥0, cumulative |
| accepted_fragments | int ≥0, cumulative |
| dropped_empty | int ≥0, cumulative; input=accepted+empty |
| limits | exact object max_items/max_chars, nonnegative ints, как у processor |
| batch_digest | 64 lowercase hex characters, правила ниже |

Local result fields:

| Поле | Тип / значение |
| --- | --- |
| codec | string `anima.sleep.text-batch/2` |
| work_item_id / source | тот же binding |
| sequence | nonnegative int, равен row sequence |
| input_fragments / accepted_fragments / dropped_empty | nonnegative int, **только текущий batch**, input=accepted+empty |
| fragments | ordered list exact objects group/text, nonempty strings; group=group.strip(), text=' '.join(text.split()); accepted=len(fragments) |

Прежние batch counters input_fragments/accepted_fragments сохранены; добавлены поля нового codec. Не сохранять prefix в checkpoint/local_result/другом storage. Empty/duplicate fragments не меняют исходную нормализацию/дедупликацию finalizer: accepted duplicates остаются в batches; empty учитываются только counters.

## Digest

Binding object `B` имеет ровно work_item_id, source, limits. Initial digest:

`D0 = SHA256(b'ANIMA-SLEEP-TEXT-C0\x00\x02' + F(B)).hexdigest()`.

После batch L:

`Dnext = SHA256(b'ANIMA-SLEEP-TEXT-BATCH\x00\x02' + bytes.fromhex(Dprev) + F(L)).hexdigest()`.

Каждый persisted checkpoint обязан точно равняться вычисленному envelope после своего batch, включая все cumulative counters/sequence/binding/limits/digest. Начальное состояние при отсутствии rows равно initial envelope, counters=0. Это согласованность staging, не новое source-authority доказательство и не защита от согласованной перезаписи всей БД.

## Reader, resume и ошибки

Одна read-only SQLite transaction читает persisted WorkItem/ref и ordered rows из той же БД; latest checkpoint/ref и переданный state должны совпадать. Проверяются sequence от0 без gaps, все CP/local JSON, binding/limits/counters/нормализация/digest и metadata ref. Проверка повторяется перед каждым новым batch и finalize; постоянного cache нет. Проверка process не накапливает fragments; finalize собирает canonical legacy state один раз и использует прежний finalizer. Стоимость повторного prefix scan и full finalizer RAM измеряется отдельно.

Поддерживаемая сборка — явная специализированная фабрика `build_staged_text_executor`; она связывает reader/processor/executor/repository с одним SleepStore, не меняя generic signatures. Processor не получает новых обязательных параметров через generic executor. Никакого включения Sleep в базовый Runtime. Исходная sequential WorkItem предпосылка сохраняется; общей транзакции Raw/Memory/Sleep нет.

Для пустого WorkItem режим задаёт явно выбранная фабрика/processor: обычный deterministic processor по умолчанию legacy, staged factory — representation2. После первого commit persisted shape имеет приоритет: staged adapter продолжает legacy WorkItem прежним путём; mixed history отвергается. При crash до первого commit caller снова явно выбирает сборку. Legacy exact-three-field shape не конвертируется. Legacy continuation проверяет однородность всей истории, но не вводит новую текстовую семантику старых payload.

Checkpoint+batch+WorkItem ref используют **неизменный** atomic `commit_work_item_chunk`. Before-commit retry допустим, committed chunks не выполняются повторно, after-last resume делает только finalize. Unknown/invalid state сохраняется для диагностики; status может оставаться running до штатного recovery. Completed WorkItem не переигрывается.

## Совместимость и rollback

Сохраняется `deterministic-text@1`, алгоритм/DerivedResult/source refs/authority/all transformation refs и stable_operation_key. SQLite schema остаётся3. Старые данные читаются/возобновляются без миграции; completed результаты не пересчитываются. Старый processor должен отвергнуть codec2 до обработки chunk/finalize. Для rollback прекратить scheduling незавершённых codec2 и вернуть совместимый adapter; не удалять/переписывать rows. Исторические checkpoints и Evidence сохраняются.

SourceRef не content snapshot. Существующие Reader/Registry/Derived guards сохраняются, но same-ID source mutation между чтением и finalize не объявляется обнаруживаемой. Raw ingestion, retention, семантика памяти и generic processors этим codec не изменяются.
