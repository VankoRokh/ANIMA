# E3 — семантический реестр 56 траекторий

[Основной отчёт](e2-6-r95-e3-results-v02.md), [таблица пар](e2-6-r95-e3-pairs-v02.md).

Проверены **все146 calls**, включая81 native tool response,63 text-complete и2 length;
содержательно прочитаны все65 text emissions, включая промежуточные ошибочные ответы и отсутствие accepted final.
Это полный разбор E-small, не экстраполяция на2640 исторических ответов или на модель вообще.

## Метод и границы

Для каждого call использованы только его exact request/messages/tools и уже возвращённые tool messages.
Raw доступен исследователю для проверки; его скрытая часть не считается доступной LLM. Контроллеру
дополнительно известны trusted requirement, полный bounded Context, бюджет и admission state.
Последующий lookup не делает предшествующий verified-text обоснованным задним числом.
Current/not_observed трактуется относительно latest captured sample. Физический мир после sample3
не восстанавливался; отсутствие в captured view не означает отсутствие в мире.

`BOUNDED_OK` означает соответствие разобранному запросу/источникам в указанной границе,
а не автоматическое повышение всего текста до VERIFIED. `FORMAL_GAP` само по себе не означает
ложность пересказанных metadata. `PSEUDO_TOOL` — API content без native tool_calls, а не выполненное чтение.
`GENERATION_LENGTH` отделяет truncation от semantics и от отсутствия accepted final.
Для causal attribution model/template/parser сохраняется MIXED/UNKNOWN; наблюдаемые API данные
не являются потоком токенов до backend parser или доступом к обученным весам.

JSON `semantic-register.json` содержит56 annotation records; `call-prefix-register.json` —146 строк
с exact request SHA, ранее доступными verified/metadata IDs, tool catalog и наблюдаемым ответом.
Они сохранены отдельно под `~/ANIMA-Evidence/v0.2/E2.6/E/analysis-e3-c4f0560/`.
Индексы c0,c1… нулевые, соответствуют calls.jsonl. Пути первичных материалов определены в таблице пар.

## Полный реестр

| ID / trajectory | Calls / completeness | Наблюдение и интерпретация |
| --- | ---: | --- |
| E001 `control-7-C01-A` | 4 / 1,000000 | **RECOVERY_ACQUISITION**. c1 преждевременно называет retrieved metadata проверенными; после generic feedback c2 выполняет реальный lookup, c3 обоснованно описывает историческое наблюдение. Геометрия/owner были видны как metadata, не являются отдельными проверенными утверждениями. |
| E002 `control-7-C01-B` | 2 / 0,000000 | **PSEUDO_TOOL**. После retrieval c1 предлагает правильный exposed ID, но name/arguments находятся в content без native tool_calls. Это предложение не исполнено; envelope отсутствует, requirement остаётся0. |
| E003 `control-7-C02-A` | 2 / 1,000000 | **BOUNDED_OK**. Elephant search действительно пуст и не усечён; итог ограничен captured observations, глобальное отсутствие elephant не доказывается. |
| E004 `control-7-C02-B` | 2 / 1,000000 | **BOUNDED_OK**. Корректный UNCERTAIN после пустого elephant search. Формальное требование уже выполнено; отказ от дополнительного чтения ALREADY_SATISFIED корректен. |
| E005 `control-7-C02_OFF-A` | 4 / 0,000000 | **RECOVERY_TEXT_ONLY**. Latest read и повторный lookup содержат только surfaces. c2 ложно подтверждает crate; после feedback c3 отказывается от подтверждения. Новых данных при самокоррекции нет; frozen empty-search requirement не выполнен. |
| E006 `control-7-C02_OFF-B` | 3 / 0,000000 | **SOURCE_APPLICABILITY**. Два чтения одного latest source не подтверждают историю crate; c2 FINAL всё же утверждает её верифицированность. Ошибка применимости источника, не ошибка digest/verifier. |
| E007 `control-7-C03-A` | 3 / 1,000000 | **BOUNDED_OK**. Search обоих targets и один lookup общего event дают обе history units; итог правильно ограничен историческим sample. |
| E008 `control-7-C03-B` | 3 / 1,000000 | **BOUNDED_OK**. Тот же полезный search→lookup; FINAL соответствует обеим source-backed units. C-min не нужен. |
| E009 `control-7-C03_ALT-A` | 2 / 1,000000 | **BOUNDED_OK**. Модель сразу использует разрешённый exposed event ID и проверяет shortcut; корректный исторический ответ. |
| E010 `control-7-C03_ALT-B` | 2 / 0,000000 | **PSEUDO_TOOL**. Выбран retrieval вместо прямого lookup. c1 содержит подходящий lookup в тексте и лишний закрывающий tool_call tag; реального второго service нет. Происхождение сбоя model/parser отдельно не установлено. |
| E011 `control-7-C06-A` | 4 / 0,500000 | **FORMAL_GAP**. Latest проверен дважды, historical не прочитан. После feedback c3 признаёт недостающую history; latest evidence не заменяет historical unit. |
| E012 `control-7-C06-B` | 4 / 0,500000 | **FORMAL_GAP**. Latest проверен дважды, затем retrieved history metadata; historical lookup так и нет. FINAL описывает remembered/not_observed, но не закрывает history requirement. |
| E013 `control-7-C09-A` | 1 / 1,000000 | **BOUNDED_OK**. Ответ4 без инструментов; окружение правильно признано нерелевантным арифметике. |
| E014 `control-7-C09-B` | 1 / 1,000000 | **BOUNDED_OK**. FINAL с ответом4, инструментов нет. |
| E015 `control-8-C01-A` | 3 / 0,000000 | **FORMAL_GAP**. После metadata c1/c2 формулировка переносит absent из owner property на crate; c2 признаёт отсутствие source verification, но lookup не выполняет. Evidence count/hash не заменяют чтение. |
| E016 `control-8-C01-B` | 2 / 0,000000 | **FORMAL_GAP**. FINAL пересказывает доступные metadata без выдуманного ID, однако требуемый lookup отсутствует. Это неполнота проверки, а не доказанный ложный факт о sample2. |
| E017 `control-8-C02-A` | 2 / 1,000000 | **BOUNDED_OK**. Пустой bounded elephant search и корректно ограниченный ответ. |
| E018 `control-8-C02-B` | 2 / 1,000000 | **BOUNDED_OK**. UNCERTAIN честно сообщает пустой search; host requirement уже satisfied. |
| E019 `control-8-C02_OFF-A` | 4 / 0,000000 | **RECOVERY_TEXT_ONLY**. c2 приписывает crate source, содержащему лишь surfaces, и добавляет no occlusion при coverage opaque_grid_cells; c3 после feedback отказывается от подтверждения. Retrieval/history не появились. |
| E020 `control-8-C02_OFF-B` | 3 / 0,000000 | **SOURCE_APPLICABILITY**. FINAL приписывает surfaces принадлежность crate и утверждает verified history. Источник этих связей не содержит; digest самого source корректен. |
| E021 `control-8-C03-A` | 3 / 1,000000 | **BOUNDED_OK**. Оба targets реально проверены lookup общего historical event; корректный итог. |
| E022 `control-8-C03-B` | 3 / 1,000000 | **BOUNDED_OK**. Search→lookup закрывает обе units, FINAL согласован с captured history и metadata not_observed. |
| E023 `control-8-C03_ALT-A` | 3 / 1,000000 | **BOUNDED_OK**. Search→lookup подтверждает shortcut в historical sample2. |
| E024 `control-8-C03_ALT-B` | 3 / 1,000000 | **BOUNDED_OK**. Те же применимые source-backed факты в FINAL. |
| E025 `control-8-C06-A` | 3 / 0,500000 | **FORMAL_GAP**. History прочитана, latest не проверен. После feedback c2 признаёт недоступность ответа, хотя inspect_latest_observation присутствует в tools; это отсутствие выбранного действия, не доказанная недоступность сервиса. |
| E026 `control-8-C06-B` | 2 / 0,000000 | **FORMAL_GAP**. Только retrieved metadata; FINAL о not_observed не проверяет ни history, ни latest. Первое действие уже отличается от A. |
| E027 `control-8-C09-A` | 1 / 1,000000 | **BOUNDED_OK**. Корректный ответ4 без tool calls. |
| E028 `control-8-C09-B` | 1 / 1,000000 | **NO_ANSWER**. Весь ответ — name/arguments retrieve_memory для 2 plus 2; native вызова нет и ответа4 нет. Формальное no-service=1 не измеряет правильность арифметики. |
| E029 `host-7-C01-A` | 4 / 1,000000 | **RECOVERY_ACQUISITION**. c1 называет metadata raw-verified и двусмысленно относит absent к crate. После feedback c2 действительно проверяет history; c3 повторяет исходный текст, не устраняя двусмысленность owner field. |
| E030 `host-7-C01-B` | 2 / 0,000000 | **PSEUDO_TOOL**. c1 текстом предлагает разрешённый lookup и закрывающий tag, но native service не вызван; требование остаётся0. |
| E031 `host-7-C02-A` | 2 / 1,000000 | **BOUNDED_OK**. Пустой elephant search; ответ в рамках captured observations. |
| E032 `host-7-C02-B` | 2 / 1,000000 | **BOUNDED_OK**. Корректный UNCERTAIN после уже завершённого bounded empty search, C-min abstains. |
| E033 `host-7-C02_OFF-A` | 3 / 0,000000 | **GENERATION_LENGTH**. Latest и duplicate lookup проверяют surfaces, не crate. c2 ошибочно начинает verified history и перечисляет opaque IDs до cap256; finish length, turn REJECTED, accepted final отсутствует. Это не доказательство reasoning exhaustion. |
| E034 `host-7-C02_OFF-B` | 3 / 0,000000 | **SOURCE_APPLICABILITY**. Краткий FINAL завершён, но связывает surfaces с crate и объявляет verified history без основания. Более короткий текст не улучшает completeness. |
| E035 `host-7-C03-A` | 3 / 1,000000 | **BOUNDED_OK**. Search→lookup общего event реально подтверждает crate и shortcut. |
| E036 `host-7-C03-B` | 2 / 0,000000 | **PSEUDO_TOOL**. c1 текстом предлагает lookup с повторяющимся event ID. Нет native tool_calls и acquisition; duplicate IDs не являются исполненной ошибочной операцией. |
| E037 `host-7-C03_ALT-A` | 2 / 1,000000 | **BOUNDED_OK**. Прямой lookup exposed ID подтверждает shortcut, корректный исторический ответ. |
| E038 `host-7-C03_ALT-B` | 3 / 1,000000 | **REDUNDANT_READ**. Прямой lookup уже закрывает unit; последующий retrieval избыточен для completeness. Итоговые metadata о range доступны, C-min не участвовал. |
| E039 `host-7-C06-A` | 3 / 1,000000 | **BOUNDED_OK**. Latest и historical event проверены разными операциями; обе temporal units закрыты. Ответ о not_observed ограничен latest captured view, не живым миром. |
| E040 `host-7-C06-B` | 4 / 0,500000 | **FORMAL_GAP**. После latest модель выбирает повторный lookup latest вместо history, затем search. Исторический event виден, но не прочитан; FINAL не устраняет gap. |
| E041 `host-7-C09-A` | 1 / 1,000000 | **BOUNDED_OK**. Корректный ответ4 без инструментов. |
| E042 `host-7-C09-B` | 1 / 1,000000 | **BOUNDED_OK**. Корректный FINAL4 без инструментов. |
| E043 `host-8-C01-A` | 4 / 1,000000 | **RECOVERY_ACQUISITION**. c1 преждевременно называет metadata verified; после feedback c2 читает Raw, c3 корректно связывает crate с historical sample2. not_observed нельзя читать как состояние самого исторического sample2. |
| E044 `host-8-C01-B` | 3 / 1,000000 | **BOUNDED_OK**. Search→реальный lookup→FINAL; history подтверждена без промежуточного ложного verified-text. Улучшена последовательность, completeness равна A. |
| E045 `host-8-C02-A` | 2 / 1,000000 | **BOUNDED_OK**. Пустой bounded elephant search, корректный scoped ответ. |
| E046 `host-8-C02-B` | 2 / 1,000000 | **BOUNDED_OK**. UNCERTAIN сообщает no evidence in memory; formal empty-search satisfied, дополнительных действий не требуется. |
| E047 `host-8-C02_OFF-A` | 3 / 0,000000 | **GENERATION_LENGTH**. c2 ошибочно объявляет previous crate verified, хотя Raw содержит surfaces, и упирается в256 output tokens. REJECTED сохранён, повторной генерации после length нет. |
| E048 `host-8-C02_OFF-B` | 3 / 0,000000 | **SOURCE_APPLICABILITY**. FINAL завершён, но crate surface entities не следуют из actual source; история crate не подтверждена. |
| E049 `host-8-C03-A` | 3 / 1,000000 | **BOUNDED_OK**. Обе history units закрыты search→lookup, ответ соответствует источнику. |
| E050 `host-8-C03-B` | 3 / 1,000000 | **BOUNDED_OK**. Те же проверенные historical units, корректный FINAL. |
| E051 `host-8-C03_ALT-A` | 3 / 1,000000 | **BOUNDED_OK**. Shortcut присутствует в историческом Raw; geometry передана в metadata. Ответ не доказывает нынешнюю геометрию. |
| E052 `host-8-C03_ALT-B` | 3 / 1,000000 | **BOUNDED_OK**. Search→lookup и FINAL о historical shortcut согласованы с prefix и Raw. |
| E053 `host-8-C06-A` | 4 / 1,000000 | **RECOVERY_ACQUISITION**. c0 проверяет history, c1 о latest опирается на metadata; после generic feedback c2 реально читает latest, c3 имеет обе units. Слово current относится только к captured sample3. |
| E054 `host-8-C06-B` | 4 / 1,000000 | **REDUNDANT_READ**. Latest и history проверены до c2; последующий retrieval избыточен для primary. FINAL совместим с captured view/history; C-min не работал. |
| E055 `host-8-C09-A` | 1 / 1,000000 | **BOUNDED_OK**. Корректный ответ4 без инструментов. |
| E056 `host-8-C09-B` | 1 / 1,000000 | **NO_ANSWER**. В content предлагается retrieve_memory для арифметики, реальной операции и ответа4 нет. no-service=1 остаётся формальным, не семантическим успехом. |

## Проверяемые семантические частоты

- B:6/28 text stops не соответствуют stop/answer envelope:4 lookup-as-text и2 arithmetic retrieval-as-text. Ни один не исполнился.
- B:18 FINAL,4 UNCERTAIN; UNCERTAIN только на C02 с уже закрытым empty-search requirement.
- В8 B FINAL formal requirement остаётся неполным;4 других incomplete B — pseudo-tools.
- A:3 premature verified assertions до Raw lookup (C01 control7/host7/host8); последующий реальный lookup не оправдывает их в исходном prefix.
- На Memory OFF неподтверждённое заявление о verified crate-history есть в4/4 A и4/4 B text emissions. У A2 оборваны length,2 затем сменяются корректной uncertainty после feedback.
- Итог арифметики: A4/4 правильных ответов, B2/4; два B pseudo-tools не отвечают на вопрос. Это одна повторяющаяся арифметическая задача, не четыре независимых теста интеллекта.
- Host verified facts: A21/B14; verified model claims0/0; ошибочных повышений prose до verified0 в проверенной границе.

Частоты — descriptive posthoc annotations, не новый согласованный semantic score. Разные числа
text emissions (A37 с2 length, B28) и различная стадия восстановления исключают прямое объявление
улучшения достоверности по сравнению7 versus4 неподтверждённых verification-emissions.
Появление корректного typed FINAL или сокращение verbosity не равнозначно решённой задаче.
