Актуальная запись: [D ACCEPTED_SCOPED — техническая owner validation](e2-6-r95-d-cmin-v02.md#8-окончательная-техническая-приёмка-d).
Исторические PENDING/NOT_RUN ниже относятся к подготовке; E/F не начаты.

# Stage C — границы C1/C2 и дальнейшие вопросы

Текущий маршрут: [C3/C4](e2-6-r95-c3-capabilities-v02.md),
[C5 — анализ24 ответов](e2-6-r95-c5-final-analysis-v02.md),
[C6 — архитектурный синтез](e2-6-r95-c6-architecture-v02.md).
C1–C6 завершены в предусмотренных исследовательских областях;
[D разрешён владельцем; C-min реализован, owner validation PENDING](e2-6-r95-d-cmin-v02.md).
E/F не начаты.
Историческая граница C1/C2 и её NOT_RUN/UNKNOWN ниже относятся к исходной дате;
C5 подтвердил отдельную временную среду, не текущую постоянную конфигурацию ANIMA.

Рабочая основа — B2 docs `93a8bfe`, испытанный код `82f3fa8`;
B1/B2 ACCEPTED_SCOPED, R95-03 CLOSED_OWNER_VALIDATED. Владелец разрешил C,
но текущее задание — только чтение и документирование C1/C2. Ветка
`work/v02-e26-r95-c-characterization`. Исполняемый код, конфигурация, модель,
профили, Core и контроллер не менялись. Новых LLM calls, повторной матрицы,
дообучения, GUI или нового испытательного комплекса нет. Полная регрессия NOT_RUN
как неприменимая к docs-only; короткие documentation/static checks отдельно.

Результаты: [C1 — модель](e2-6-r95-c1-model-v02.md),
[C2 — runtime](e2-6-r95-c2-runtime-v02.md),
[реестр Evidence и C01–C14](e2-6-r95-c-evidence-v02.md).
Новые read-only observations находятся в `~/ANIMA-Evidence/v0.2/E2.6/C1-C2/`;
старые Evidence не исправлялись. Дата чтения: 2 декабря 2026 года.

Уровни утверждений: **LOCAL** — непосредственно прочитанный файл/header/source
или process inventory; **HISTORICAL** — сохранённый observation конкретного
запуска, не текущая конфигурация; **OFFICIAL** — документированная возможность
upstream, не локальная демонстрация; **HYPOTHESIS** — причинная интерпретация;
**UNKNOWN/NOT_ASSESSED** — нет достаточного наблюдения. Эти метки не заменяют
уровни Check/Experiment/independent audit в Verification.
Проверки этого docs-only этапа: documentation tests **27 passed /6,85 с**;
`git diff --check`, update_docs и check.sh — PASS, с повтором static checks
на окончательном documentation SHA. Полная регрессия и новые inference — NOT_RUN.

| Вопрос | Установлено | Не установлено |
| --- | --- | --- |
| Идентичность модели | LOCAL hash совпадает с историческим и official GGUF LFS object | Первоначальная команда скачивания, точный training/quantization lineage |
| Instructions | LOCAL template добавляет tool instructions; ANIMA добавляет свои system/task/tool contracts | Отсутствие ограничений в весах не доказано |
| Backend | LOCAL две разные сборки; живого llama-server при осмотре нет | Текущий loaded model, KV dtype, offload и активные defaults |
| R941b | LOCAL 2640 responses и canonical bindings; HISTORICAL Q/I baseline conclusions | Качество целых fresh trajectories или перенос на иной backend |
| R940 | 14 причин/17 collected tests; HISTORICAL synthetic воспроизведение | Универсальные недостатки самой LLM |
| R945c | Scientific completeness FAIL; baseline/candidate 0,821429/0,589286 | Отдельный causal вклад веса, template, IDs, controller |

Структура C сохраняется: C1 модель; C2 среда; C3 функциональные способности;
C4 исторические ошибки; C5 обоснованные изолированные опыты; C6 архитектурные выводы.
C1/C2 выполнены как документальное исследование доступных данных; UNKNOWN явно
сохранены. C3–C6 и D **не реализованы**; независимый аудит не выполнен.

## Вопросы для согласования C3/C4

1. Восстановить первичный MC-0: такого обозначения не найдено в tracked docs,
   доступных именах Evidence и Git commit subjects. Не переименовывать R940 в MC-0.
   Если у владельца есть иной документ, нужен его путь/идентичность перед attribution.
2. Разделить semantic answer quality, tool protocol, retrieval recall, requirement
   coverage и accepted final. C01–C14 — ограничения полного lab stack, не score модели.
3. Разбирать конкретные F01/F02 prefixes: какая информация была доступна до решения,
   были ли разрешённые missing-source paths и запас бюджета. Поздний result не
   объясняет раннее решение. Не использовать скрытый answer key в feedback.
4. Установить, влияет ли template/ID representation при равном содержании, и какие
   нарушения обусловлены post-training weights. Сейчас causal attribution отсутствует.
5. Различать исходный baseline, opt-in r942/r943/r945 и canonical Planner transports.
   Их budgets, structured output и sampling не взаимозаменяемы.

## Потенциальные C5 — только предложения, NOT_RUN

| Опыт | Почему может понадобиться | Минимальная граница |
| --- | --- | --- |
| Template A/B | Локальный и текущий upstream Jinja различаются | Одинаковые сообщения, локальная сериализация без inference сначала; model A/B лишь после отдельного плана |
| Native chat vs constrained completion | Backend accepting JSON option не доказывает enforcement | Frozen parser/schema positives и negatives, один явно выбранный build; не менять production |
| ID-only paired replay/fresh | В R941b менялся tool choice; в R945c propagated IDs confounded | Сначала existing prefix analysis; новый inference только если гипотеза не разрешается offline |
| Thinking/non-thinking и output cap | 256-token lab policy не характеризует long reasoning | Замороженные tasks/rubric/лимиты, обе ветви отдельно; не повторять всю 2640 matrix |
| Sampling ablation | ANIMA temperature=0 отличается от upstream рекомендаций | Не объявлять причину заранее; paired scope и строгие safety/coverage gates |

До этих опытов не рекомендовать смену весов, default policy, tuning или снятие
ограничений. R945c **DO NOT ADOPT r945/0.1 as stable** сохраняется. C6 выводы о
новой архитектуре сейчас не делаются.
