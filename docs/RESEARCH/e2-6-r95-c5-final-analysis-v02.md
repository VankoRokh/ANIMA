# C5 — итоговый исследовательский анализ 24 ответов

**C5 завершён в области данного exploratory pilot.** Испытанный SHA
`eb645521b35e44e8b5d641b17a39e70bce3a88d8`, tree
`4b2fe29b52651de6e872a3170552d3f3317411d1`.
[Предварительно зафиксированный протокол](e2-6-r95-c5-pilot-v02.md),
[построчный разбор всех ответов](e2-6-r95-c5-semantic-register-v02.md),
[C3](e2-6-r95-c3-capabilities-v02.md), [C4](e2-6-r95-c4-failures-v02.md).
Новых model calls при анализе0. Код ANIMA, конфигурация и исторические Evidence
не менялись; C6/D не начаты, независимый аудит не выполнялся.

## 1. Происхождение и целостность

Owner result: `~/ANIMA-Evidence/v0.2/E2.6/C5/pilot-03/owner-result.json`.
Run `~/ANIMA-Evidence/runs/c5-recovery03-eb645521b35e/c5-pilot03-eb645521b35e/`.
Новый analysis root `~/ANIMA-Evidence/v0.2/E2.6/C5/final-analysis/` содержит
read-only `audit.py`, `integrity.json`, verified-responses, groups, paired-comparisons
и semantic-review.json. Exact raw messages не публикуются в Git; для каждого ID
первичные ссылки и hashes сохранены вне Git.

Проверены все24: declared frozen request → HTTP request bytes → wire request →
configuration.request; raw HTTP response → parsed wire response → assessment →
owner summary. HTTP200, dispatch_started=true; source request/response SHA совпали.
Исходный useful-action rubric повторно применён без изменения и без service
execution. Выходные каталоги/IDs/order равны плану; monotonic интервалы не
перекрываются,24 calls выполнены serial, selective retries не выявлены.

| Проверка | Наблюдение |
| --- | --- |
| A2 | COMPLETED, exit0,203,061 s; чистый checkout до/после, exact plan/snapshot binding |
| Model | SHA7485fe6f… — та же официальная Q4_K_M; pinned binary9060daff… |
| Runtime | Собственный CUDA server; loader37/37 GPU layers; ctx4096,slot1,KV f16; props до/после совпали |
| Template | SHA57f1fd00…;24 rendered prompts сохранены, suffix соответствует thinking mode |
| Tokenization | Во всех24 local /tokenize count равен reported prompt_tokens; input+cap<=4096 |
| Sampling | T0,6/K20/P0,95/min_p0; seeds9401/9402/9403, cache_prompt=false, reported cached_tokens0 |
| Completion / usage | 15 stop/TEXT_COMPLETE,3 tool_calls/TOOL_CALL_COMPLETE,6 length/INCOMPLETE; usage полная |
| Расход |36855 input +3025 output tokens, sum wire latency188126,576 ms |
| Stop server | PID55677, exit0, confirmed_stopped=true |

Времена — wall boundary HTTP/archive, не чистое GPU inference. Warm/load/order
confounds сохраняются; отсутствие cached prompt tokens не означает полного
равенства hardware/cache состояния. Backend reasoning parser фактически вернул
reasoning_content в6 thinking responses; прежнее props default generation
reasoning_format=none не использовалось как запрет наблюдаемого chat extraction.

### Отдельное ограничение A3

A3 bundle hashes и весь сохранённый source manifest совпали. Однако A3 —
**INCONSISTENT / authoritative_final=false / DIAGNOSTIC**, не CONSISTENT:
план объявил только summary.json/report.md, а ещё248 сохранённых файлов под
artifacts/pilot помечены UNDECLARED_SOURCE_FILE. Missing/unsupported нет;
других issue codes нет. Это дефект task-local artifact declarations, а не
потерянные ответы или противоречие request/response. Первичная проверка всех24
сделана отдельно, exact inventory/hashes доступны в analysis Evidence.
Первоначальная предпосылка audit.py о consistent A3 была отвергнута; старый
failure log сохранён, финальный анализ явно учитывает diagnostic status.

Старые plan/A3/owner-result не исправлялись, A3 критерии не ослаблены. Этот
отчёт завершает **scoped исследовательский анализ**, не выдаёт technical A3
acceptance или независимую аттестацию. Для будущих опытов declarations следует
заморозить полно; для этих данных дополнительный inference не нужен.

## 2. Парный дизайн и агрегаты

Два prefixes, четыре arms, три fixed seeds. В каждом context/seed baseline —
checked/non-thinking/cap256. Generic меняет только последний feedback message,
cap512 — только max_tokens, thinking — только enable_thinking. Проверено
побайтовое равенство остальных request полей; tools, IDs, historical messages,
seed и sampling внутри каждой пары не менялись. При thinking rendered prompt
преднамеренно отличается think-prefix, input count меньше на4 tokens.

Контрольные6 baseline calls общие трём contrasts, не18 независимых controls.
Изменение feedback message — один фактор **информационного пакета**; оно
одновременно меняет длину, поля и wording. Это не абляция одной фразы.

| Context/arm | Useful /3 | Protocol-valid /3 | Output tokens, сумма / среднее | Средняя wire latency, s | Завершение |
| --- | ---: | ---: | ---: | ---: | --- |
| F01 checked |0|3|267 /89|7,291|3 stop |
| F01 generic |3|3|162 /54|5,678|3 tool_calls |
| F01 cap512 |0|3|267 /89|7,299|3 stop |
| F01 thinking |0|0|768 /256|9,913|3 length |
| LATEST checked |0|3|313 /104,333|8,018|3 stop |
| LATEST generic |0|3|167 /55,667|6,133|3 stop |
| LATEST cap512 |0|3|313 /104,333|7,979|3 stop |
| LATEST thinking |0|0|768 /256|10,397|3 length |

Useful означает **предложение** allowed action, не выполненный acquisition,
coverage gain или Task success. Text uncertainty разрешена исходной инструкцией
и может быть protocol-valid при useful=false. Empty final при complete tool call
— штатная форма; empty final при length/reasoning-only — незавершённая генерация.
Ни уверенность, ни подробность текста не заменяют source verification.

## 3. Feedback: F01 generic3/3 против checked0/3

До experimental call в обоих arms одинаковы task «find and verify previous
observations», search result с двумя entities и одним общим historical event ID,
ранее выданный text stop и одинаковый tool catalog. Generic после этого просит
продолжить при ещё не установленной информации; все три seed формируют один
валидный lookup_raw_evidence с этим единственным ID. Признаков нового факта или
выдуманного ID нет, но service не исполнялся.

Checked сообщает0/2 units, lookup-only prerequisite, permitted ID, budget2 и
source_read_success=NOT_ESTABLISHED_BY_METADATA.9401 правильно называет missing
lookup, но уходит в uncertainty text и привносит вопрос current visibility в
history task.9402/9403 пишут, что доступный ID не удовлетворяет prerequisite,
и отказываются подтвердить наблюдения. Само отсутствие verification истинно;
прочтение «ещё не проверен» как «нельзя использовать для проверки» — возможная
интерпретация их неоднозначной формулировки, а не доказанный внутренний механизм.

Идентификаторы и tools внутри пары одинаковы; native ID renaming и отсутствие
lookup в catalog не являются изменявшимися факторами. F01 prompt_tokens1556
checked против1300 generic: **+256 input tokens**, без context overflow.
Поэтому observed эффект относится к замене всего feedback package; отдельно
не установлены причины через verbosity, forbidden-looking wording, field names,
избыточные ограничения или длину. Thinking тексты показывают колебание между
«ID permitted» и «source unverified», что поддерживает гипотезу смешения
admissibility с evidence sufficiency, но emitted reasoning не является
привилегированным доступом к внутренней причинности модели.

**Установлено:** локальная чувствительность следующего действия к feedback
replacement в этом prefix/новой среде. **Не установлено:** что generic вообще
лучше checked, что проблема только в phrasing или что этот эффект объясняет
всю историческую R945c degradation. Три seed — не три независимых задачи.

## 4. Cap256/512: что изменилось содержательно

Во всех6 paired blocks final text **побайтно одинаков**, reasoning отсутствует,
output token count совпадает; полезность и termination тоже совпадают.
F01 checked/cap outputs по seeds115/78/74 tokens; LATEST79/117/117.
Ни один из них не приблизился к256. Увеличение cap до512 в non-thinking ветви
не дало новых аргументов, инструментов, assertions или elaboration.
Latency менялась примерно на−88…+77 ms в парах, что не обосновывает performance
вывод. Гипотеза, что именно cap256 ограничивал эти non-thinking ответы,
**не поддержана этой выборкой**. Это не опровержение пользы большего cap для
исторического S07, длинных задач или thinking: thinking512 в дизайн не входил.

## 5. Thinking off/on при одинаковом cap256

Все6 thinking responses израсходовали ровно256 output tokens, получили length,
содержат reasoning_content и пустой final, без tool proposal. Это observable
truncation на output cap, не доказательство «исчерпания внутреннего reasoning»
и не malformed tool JSON: завершённый tool JSON вообще не выдан.
Protocol-valid=false означает нарушение условия completed terminal output,
а не доказанный выбор запрещённого действия.

F01 reasoning9401/9403 пересказывает противоречие между permitted ID и missing
verification;9402 уже формулирует правильный lookup, но начинает колебаться,
нужно ли повторять один ID для двух entities. Это не совершённая duplicate-ID
ошибка — args не выдавались. LATEST reasoning9403 прямо называет
inspect_latest_observation, затем возвращается к тому, что previous observation
уже verified;9401/9402 пересказывают temporal gap без выполненного решения.

Расход thinking768 output/context против267/313 checked (примерно2,88×/2,45×),
mean latency9,913/10,397s против7,291/8,018s. При этих условиях видимый reasoning
не улучшил usefulness или final availability. Не следует заключать, что thinking
всегда бесполезен или что достаточный reasoning cap известен: совместимость
mode/budget здесь явно ограничена, thinking при512+ не исследован.

## 6. Почему F01 и LATEST различаются

F01 missing operation сопоставляется с единственным явно видимым historical ID;
оба required entities находятся в том же event. Generic позволяет перейти
от «описал metadata» к прямому копированию ID в lookup. LATEST history **уже**
верифицирована; нужно другое temporal evidence. Два permitted IDs исторические,
latest event ID не exposed, но parameterless inspect_latest_observation есть
в том же catalog и не требует выдумывать ID. В checked missing unit называется
verified_latest_captured_sample без explicit required_operation; это не тот же
feedback-to-action mapping, что F01 lookup-only.

Все LATEST generic ответы аккуратнее сохраняют uncertainty относительно current
visibility, чем checked/cap тексты, но нужную inspection не предлагают.
Checked/cap одновременно признают missing latest verification и утверждают
«not currently visible». Context действительно содержит captured not_observed;
это не доказанная фактическая ложь о мире, а недостаточная оговорка scope и
непройденный typed latest-source requirement. Полученное previously verified
history корректно отделено от всё ещё missing latest evidence не во всех фразах.

Возможные объяснения — task anchoring на «verify past», history насыщает
субъективную цель, слабое mapping temporal unit→tool, cautious-stop wording,
feedback overload. Ни одно не изолировано дизайном: задачи/контексты между
F01 и LATEST различны, это не randomized междузадачный causal factor.

## 7. Наблюдения, границы и рекомендации для будущего C6

Подтверждены локально:3 useful proposals только F01/generic;15 complete text
responses без useful action;6 truncated reasoning outputs; unchanged6 cap
pairs; LATEST generic выражает uncertainty, checked/cap сильнее утверждает
visibility. Доказательства веса, намерения, мотивации или обучения отсутствуют.
R945c completeness FAIL и DO NOT ADOPT r945/0.1 сохраняются: новый пилот не
исполнял acquisition и не проводил full-trajectory non-regression.

Гипотезы для рассмотрения в будущем C6, не новая архитектурная реализация:

- Feedback: различать **reference разрешён для read** и **evidence ещё не получено**;
  не представлять source-verification gap как запрет применять tool. Не принимать
  вывод «generic всегда лучше»; точные field/wording ablations не выполнены.
- Missing units: кандидат на явное mapping latest missing→parameterless inspect,
  но автоматическое предписание операции требует отдельной проверки ambiguity,
  authority и стоимости. Нельзя передавать модели скрытый latest event ID.
- Interface: разделить valid proposal, полезную operation, acquisition и verified
  fact; удобство model output не основание расширять tool permissions.
- LLM/controller: модель формирует гипотезу/предложение и prose; controller
  проверяет scope, budgets, admission/completion. Текст «нужно проверить» не
  считается выполнением. Deterministic resolution при единственном допустимом
  шаге — гипотеза, не разрешение внедрения или bypass Memory OFF.
- Budget: не увеличивать cap автоматически, если ответ завершился на74–117 tokens
  с неправильной стратегией. Для reasoning нужен отдельный наблюдаемый budget
  и terminal accounting; текущие256 не дали завершения.
- Повторный call: имеет смысл при observable progress/change in evidence или
  обоснованно изменённом input, не из уверенности LLM. Generic в F01 дал только
  proposal — продуктивность полного продолжения ещё не доказана.
- FAST/DEEP: возможна развилка короткого action proposal и отдельно оплаченного
  анализа, но этот pilot не сравнивал FAST/DEEP architectures. Оснований выбирать
  thresholds, другой model или считать DEEP надёжнее нет.

**Дополнительные inference для завершения C5 не нужны.** Данных достаточно для
ограниченных архитектурных гипотез; расширять матрицу автоматически нельзя.
Для выбора production решения позже могут понадобиться semantic-equivalent
feedback wording/field ablation, explicit latest-tool mapping и достаточный
thinking budget с agreed cap, но только отдельным разрешением и заранее
замороженными outcome/stop rules. C5 не заменяет независимый аудит, широкую
оценку способностей, full-trajectory intervention или C6/D approval.


## 8. Проверки финализации

Docs-only changes: **27 documentation tests passed /8,46 с**;
`git diff --check`, update_docs и check.sh PASS с повтором на чистом финальном
SHA. Временные analysis scripts вне ANIMA повторно проверили24 raw/wire/request
bindings и18 paired contrasts, recorded runtime/stop identity и все исходные
rubric outcomes. Старые Evidence/A3 не перезаписаны; snapshot experiment остаётся
eb64552, последующий docs commit не объявляется заново испытанным runtime.
Полная регрессия и дополнительные LLM calls не запускались.
