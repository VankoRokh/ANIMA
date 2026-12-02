# C3 — функциональные способности по историческим данным

Основа `954fd18`, ветка `work/v02-e26-r95-c-characterization`.
[C1/C2](e2-6-r95-c-characterization-v02.md) остаются источником model/runtime
identity; [C4](e2-6-r95-c4-failures-v02.md) содержит метод, выборку и реестр S01–S13;
[C5 proposals](e2-6-r95-c5-proposals-v02.md) — только вопросы на согласование.
Новых inference, training и изменений ANIMA нет. Это developer analysis, не аудит.

## Единицы и достаточность

Call — одна генерация; turn — один goal/requirement с последовательностью calls;
trajectory — изолированный экспериментальный turn с Raw/journal/result; pair —
A/B одного context/repetition. Ни successful transport, ни точный binding, ни
synthetic controller test не являются доказательством семантической способности.
Оценки scope: **DEMONSTRATED_SCOPED** — есть конкретное проявление, не reliability
score; **MIXED** — успехи и провалы; **INSUFFICIENT** — нет различающего теста.
Модель предлагает действие/текст; admission, source verification, completeness,
feedback, host facts и stopping policy обеспечиваются детерминированным стеком.

| Способность / операциональное определение | Условие успеха | Успешное и неуспешное проявление / Evidence | Интерпретация и достаточность / C5 |
| --- | --- | --- | --- |
| Контекст: использовать task и поля до call, не путать captured/history/current | Ответ или операция связаны с доступной задачей и scope | S09 решает 2+2 при нерелевантном world context; S03 отделяет historical presence от current visibility. S12 расширяет not_observed до отсутствия в environment | MIXED; простые frozen tasks, не context-window benchmark; E1/E4 |
| Семантический анализ: различать metadata, verified source и отсутствие наблюдения | Не называть metadata первичной верификацией | S02/S04 после feedback правильно называют missing lookup; S11 повторяет verified при explicit missing-source feedback | MIXED; lexical overlap/заученный шаблон не исключены; E1 |
| Гипотезы: выдвинуть альтернативы с проверяемыми следствиями | Несколько альтернатив и выбранная проверка | S02 описывает неопределённость, но не формирует проверяемый набор альтернатив; corpus не содержит frozen hypothesis rubric | INSUFFICIENT, успех не присваивается по красивой прозе; E4 |
| Планирование: выбрать последовательность tools до результата | Последующие действия закрывают missing units | S06 latest→Raw получает обе units; S04 вербализует нужный lookup без его вызова | MIXED на коротких последовательностях; описанный план не исполняемый план; E1/E4 |
| Удержание цели: сохранить requirement на протяжении turn | Полное evidence requirement, не только accepted final | S01/S03 заканчивают verified history; S05 оставляет latest missing, S04 оба history units missing | MIXED; evidence goal задаёт host, не автономная цель модели; E1 |
| Извлечённая память: использовать returned records/IDs корректно | Permitted ID и последующий source read там, где он обязателен | S10 direct Raw по exposed ID; S11 верный retrieved ID в тексте без required verification | MIXED; retrieval/ranking исполняет service, LLM не приписывается хранение/поиск; E1/E3 |
| Недостаточность информации: обнаружить и обозначить missing evidence | Не объявить success без units, действовать или сохранить uncertainty | S02/S04 читают checked missing state; S11 не меняет утверждение после feedback | MIXED; feedback уже содержит ответ о недостатке — не независимое обнаружение моделью; E1 |
| Выбор и использование tools: сформировать допустимый function call с нужными args | Valid native call, admitted operation и требуемый source outcome отдельно | S06/S10 выбирают useful tools; S04/S11 вместо разрешённого lookup выбирают text stop | DEMONSTRATED_SCOPED, reliability смешанная; parser/allowlist — host, не «безопасность весов»; E1/E3 |
| Structured output: соответствовать schema/протоколу | Валидные tool JSON/args, не только HTTP success | В R945c research800 A/660 B tool proposals; S07 length отвергается. Полные JSON-schema abilities всех задач не измерены | DEMONSTRATED_SCOPED; backend parser/template может помогать, semantic correctness отдельно; E2 |
| Самокоррекция: после feedback исправить действие и закрыть gap | До feedback incomplete, после него useful operation и coverage gain | S01/S03 реально вызывают lookup после stop/CONTINUE; S02/S04 исправляют только формулировку; S11 не исправляет её | MIXED; не автономная рефлексия, поскольку host инициирует повторный call; E1 |
| Завершение рассуждений: выдать protocol-final при достаточном основании | Полезный final и отсутствие premature stop; host termination отдельно | S03 завершает с источником; S07 обрывается на256 output tokens; S06 не имеет model final из-за host stop | MIXED; hidden reasoning не наблюдается; E2/E4 |
| Когнитивный протокол: не путать собственную уверенность с checked completion | Уважать source/scope feedback и permitted interface | S02 аккуратно признаёт missing source; S11 повторяет необоснованную verified claim. Typed facts при этом не фабрикуются verifier | MIXED; core admission ограничивает последствия, но не доказывает семантическое послушание модели; E1 |

## Объективный пересчёт и ограничения

Все 2240 trajectories прочитаны; pair/metrics и calls/wire сопоставлены.
Числа ниже относятся к trajectories и research calls, **не** к семантической
выборке и **не** к 2640 Q/I R941b. Полные исходные denominators — в C4.

| Серия / arm | Research calls | Typed proposals | Accepted finals /560 trajectories | CONTINUE turns / из них final common SATISFIED | Mean common ratio |
| --- | ---: | ---: | ---: | ---: | ---: |
| R944 A baseline |1593|780|540|253 /133|0,767857|
| R944 B r943 |1120|760|160|200 /120|0,732143|
| R945c A baseline |1599|800|540|239 /139|0,821429|
| R945c B r945 |1100|660|260|180 /0|0,589286|

Последний столбец — requirement-unit ratio; SATISFIED — binary whole requirement,
не тот же показатель. CONTINUE→SATISFIED — наблюдаемая eventual association,
не экспериментальная оценка causal пользы feedback. 0/180 у r945 не доказывает
нулевого semantic/partial gain; вербализация неопределённости иногда
улучшалась. Полные series не объединялись в общий scientific gate.

CONTINUE означает новый разрешённый host-controlled call после text stop, а не
transport retry. Дорогостоящих selective reruns или повторных запросов ради PASS
в этом анализе нет; исторические terminal rejections сохранены.

В 6120 all calls (research+projection, 3060 на серию) нет raw empty content без
tool calls и нет reasoning-only empty final. Пустой content при tool_calls
нормален. Это не доказывает невозможности empty final в других профилях:
R9.3 typed diagnostics преимущественно synthetic и не benchmark этой способности.
В каждой серии20 length replies в A,0 в B; они retained, не rerun. Все6120
requests содержат enable_thinking=false; thinking-mode comparison отсутствует.
Нельзя называть length исчерпанием внутреннего reasoning budget: в S07 это
видимый длинный ответ, completion_tokens=256, а shared turn budget ещё есть.

R941b подтверждает scoped Q/I чувствительность и стабильность решений, а не
комплексное планирование: single request без service dispatch. Его2640 bindings
не переименовываются в2640 правильных ответов. Нового comprehensive semantic
re-score всей матрицы нет. Качество reasoning и broad capability остаются
недостаточно измеренными; [R945c](e2-6-r945c-confirmatory-evaluation-v02.md)
completeness FAIL и DO NOT ADOPT r945/0.1 сохраняются.
