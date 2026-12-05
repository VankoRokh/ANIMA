# ANIMA — завершение исследования F1.3b

Дата решения владельца: **05.12.2026**. Статус: **F1.3b_RESEARCH_COMPLETED_IMPLEMENTATION_DEFERRED**.

Владелец утвердил **вариант F** архитектурной оценки F1.3b.2. Исследование завершено; продуктовая реализация ограниченного Sleep отложена. C0 и R1-A заморожены как **непринятые экспериментальные реализации**. GAP-12 остаётся **OPEN**. Это решение не является технической приёмкой кандидатов, отменой отрицательных критериев или завершением F1.

## 1. Принятая линия и сохранённые snapshots

| Объект | SHA / состояние |
| --- | --- |
| Принятая implementation F1.3a | `6d5b433473ea1ec52bf864bb551a27d719c0e412`; F1.3a_ACCEPTED_SCOPED |
| Owner acceptance F1.3a, исходная точка новой ветки | `7b36cacb4715e4a275c9efd9aea31ebab45c4e85` |
| C0 | `072464ebba0b74a0ad3e1d06b5fcaae0511809b5`; F1.3b.1_PARTIAL_PERFORMANCE_GATE_FAILED; **AC-06 FAIL** |
| R1-A | `f36d35cf452d7f7213c9a1b2cf5f790d2fc854e7`; F1.3b.1-R1_PARTIAL_PREFLIGHT_RESOURCE_EXCEEDED; формальный **AC-06 NOT_RUN** |
| Архитектурная оценка | `a3fd38bf13abe43e4aad9b0b605d4197b99fdd93` |
| Observer V3, отдельный SHA-256 | `022adc13202d752a25eca82361963a6842adc79e59c3d24de69012737ade1d6f` |
| Новая принятая линия подготовки | `codex/anima-f1-4-readiness`, создана непосредственно от owner acceptance F1.3a |

Runtime/config/tests/scripts/labs новой линии совпадают с принятой F1.3a. Экспериментальные production, тесты и codec2 **не переносились**; schema/interfaces принятой реализации неизменны. В новой ветке нет `anima/sleep/staged_text.py`. Наличие ссылок ниже не включает эксперимент в сборку. Main и прежние ветки не менялись; destructive reset, merge/cherry-pick C0/R1 и удаление веток не выполнялись.

F0, F1.1, F1.2_ACCEPTED_SCOPED с AC-03 FAIL и F1.3a_ACCEPTED_SCOPED сохраняются. GAP-11/GAP-13 остаются OPEN / частично адресованы. Принятые пределы headless-проверок не расширяются на desktop/Tk, concurrency или длительную устойчивость.

## 2. Исследовательский результат и причина отсрочки

**Факты:** legacy deterministic-text@1 сохраняет растущий fragment prefix в каждом checkpoint. C0 хранит batch один раз и компактный progress, существенно снижая промежуточное состояние и записи, но повторно проверяет весь persisted prefix перед chunk/finalize. R1-A устраняет повторное декодирование канонических checkpoints и повторное построение binding в пределах pass, сохраняя полную batch validation. Его короткий preflight остался ресурсно недостаточным относительно B; полная серия R1 не подготовлена.

**Вывод:** при нынешнем обнаружении повреждения любой старой CP/batch записи до следующей операции отказ от повторного чтения требует отдельно обоснованного доверия к неизменности сохранённых bytes. Latest digest/ref/counters и сегментация сами по себе такого доказательства не дают. Полный reopen после каждого chunk возвращает цену cold validation. Простое объединение сокращённых результатов отдельных сегментов не сохраняет точную глобальную дедупликацию, сортировку, stats и budget selection.

Вариант F сохраняет знания и эксперименты, не вводя временный сложный storage/trust слой до прояснения потребностей M1. Это **не исправляет** legacy Sleep, не доказывает его ограниченность и не разрешает длительную консолидацию без отдельных условий. Если Sleep станет обязательным эксплуатационным блокером раньше M1, требуется отдельное архитектурное решение, в том числе оценка варианта D, а не молчаливый обход GAP-12.

## 3. Источники, ветки и Evidence

Полные исследовательские документы оставлены в своих точных snapshots. В принятую линию перенесены решение и ссылки, без конкурирующих копий экспериментальных контрактов:

- [Проект C0, решение F1.3b.0](https://github.com/VankoRokh/ANIMA/blob/3fbfbbfe2d63c0e89d38df6c0bab62bed01ddf61/docs/ROADMAP/ANIMA-F1.3b-Design-Report-RU.md).
- [Результаты C0 и критерии](https://github.com/VankoRokh/ANIMA/blob/fea82c16dab3cf6b40c333cc9adcb329798e0a50/docs/TESTING/ANIMA-F1.3b-Sleep-Checkpoint-Storage-Report-RU.md).
- [Результаты R1-A](https://github.com/VankoRokh/ANIMA/blob/d4557056cbdcc7f45a28dfd3b2564e0237f46be6/docs/TESTING/ANIMA-F1.3b.1-R1-Sleep-Validation-Report-RU.md).
- [Архитектурная матрица A–F и границы доверия](https://github.com/VankoRokh/ANIMA/blob/a3fd38bf13abe43e4aad9b0b605d4197b99fdd93/docs/ROADMAP/ANIMA-F1.3b.2-Architecture-Assessment-RU.md).

Пути Git и существование blobs проверены локально. Это закреплённые Git-ссылки, не новые runtime-проверки и не повторный независимый аудит.

| Сохраняемая ветка local/origin | Последний сохранённый HEAD |
| --- | --- |
| `codex/anima-f1-3b-0-sleep-design` | `3fbfbbfe2d63c0e89d38df6c0bab62bed01ddf61` |
| `codex/anima-f1-3b-1-sleep-checkpoint-storage` | `fea82c16dab3cf6b40c333cc9adcb329798e0a50` |
| `codex/anima-f1-3b-1-r1` | `d4557056cbdcc7f45a28dfd3b2564e0237f46be6` |
| `codex/anima-f1-3b-2-architecture-assessment` | `a3fd38bf13abe43e4aad9b0b605d4197b99fdd93` |

«Заморозить» здесь означает запрет дальнейшей продуктовой интеграции/изменений в данном пакете; не заявляется новый серверный механизм защиты Git refs. Экспериментальные незавершённые codec2 WorkItems сохраняются на своих изолированных экземплярах с совместимым reader; принятую legacy сборку на эти данные не направлять. Миграция, очистка и повторный запуск не разрешены.

Локальные первичные результаты остаются под `~/ANIMA-Evidence/runs/` и `~/ANIMA-Evidence/development-sources/`. Реестры и hashes — в закреплённых отчётах. Observer V3 остаётся в `development-sources/F1.3b.1-R1-20261205T160152Z/sleep-measure-v3.py`, отдельно от production. Ничего из исторического Evidence не перезаписывается и не удаляется.

Сохраняются C0 regression **3906 PASS / 0 FAIL / 0 ERROR / 38 SKIP** только на 072464e; целевые R1 **214 PASS**, R-08 PASS и отрицательный 54-case preflight только на f36d35c; они не переносятся на новую ветку как её испытания. Accepted F1.3a regression **3831 PASS / 0 FAIL / 0 ERROR / 38 SKIP** остаётся на 6d5b433.

8 MiB baseline `f13b1-physical-b-8388608-20261205T125328Z`: INTERRUPTED/timeout, 60,094 s, signal 15, A3 INCOMPLETE, authoritative_final=false. Соответствующий candidate не запускался. Эти обязательные проверки остаются незавершёнными, не SKIP/PASS; новый timeout, уменьшение source или повторный запуск не разрешены.

## 4. Передача требований в будущий M1

Это каноническая запись передачи из F1.3b в M1; [текущий roadmap](../roadmap.md) ссылается на неё. Требования сохранены, **архитектура не выбрана**, M1 не начат. Идентификаторы T-M1 ниже — локальные строки трассировки, не новые GAP/CON/H.

| Требование | Основание F1.3b | Обязательство будущего решения / проверка |
| --- | --- | --- |
| T-M1-01. Ограниченное промежуточное состояние | Legacy prefix history и преимущество C0 по M | Учитывать весь staging, manifests, local results, sort runs, history и refs; output cap недостаточен |
| T-M1-02. Масштабируемая обработка опыта | Зависимость стоимости от числа chunks/объёма prefix | Разделить useful data growth и избыточный intermediate growth; сравнить независимые fresh instances и физические источники |
| T-M1-03. Без квадратичной повторной записи/чтения | Legacy write amplification; C0/R1 read amplification | Раскрыть Σprefix bytes, decode/hash/SQL costs, warm и cold/reopen отдельно; не переносить стоимость в скрытый store/cache |
| T-M1-04. Обоснованное доверие к сохранённым данным | Early corruption при неизменном latest | Явная fault model, writer ownership, trusted witnesses и срок обнаружения; без silent weakening старой политики |
| T-M1-05. Порча и восстановление | Chunk transaction, interruption, after-last/finalize, cold reopen | Fail closed, coherent refs/progress, отсутствие повторной обработки committed chunks, versioning/rollback/миграция до кода |
| T-M1-06. Provenance и effect identity | Полная transformation history; same-source partial results могут конфликтовать | Сохранить source authority, lineage и keyed receipts; parent/segment effects требуют отдельного контракта |
| T-M1-07. RAM/CPU/диск | C0 AC-06 FAIL, R1 negative preflight | Ограниченные единицы работы и полное resource accounting; ресурсы observer считать отдельно, не объявлять count cap byte cap |
| T-M1-08. Точная глобальная семантика объединения | Проверенный counterexample local budget outputs ≠ global output | Global dedup/order/group/tie-breaking/oversized/duplicates/stats и meaningful output/provenance сравнивать с независимым oracle |

Концепция rev2, H05/H06/H12 и [roadmap M1/M2](ANIMA-Roadmap-and-Working-Plan-2026-12-04-RU.md) требуют полезности и проверки смысловых результатов на новых задачах, а не только компактного storage. Перенос этих требований не утверждает codec2, сегменты, cache, semantic compressor, scheduler или новую SQLite schema. При необходимости изменения integrity/trust/формата требуется отдельное решение владельца. Ни старые AC, ни прежние научные verdict не редактируются.

## 5. Продолжение и точка остановки

Подготовка F1.4.0 ведётся на принятой реализации: [readiness и открытые GAP](../RESEARCH/ANIMA-F1.4-Readiness-Report-RU.md), [предлагаемый план](ANIMA-F1.4-Implementation-Plan-RU.md), [предлагаемый протокол](../TESTING/ANIMA-F1.4-Verification-Plan-RU.md). Реализация F1.4, F1.5 и работы M/A/C не разрешены этим решением. Окончательный выбор минимальной композиции обслуживания и критериев остаётся за владельцем.
