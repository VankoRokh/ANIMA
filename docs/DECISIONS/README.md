# Существенные решения

ADR сохраняет причину, выбор, последствия и открытые вопросы. **Accepted** —
принцип; реализация подтверждается в [архитектуре](../ARCHITECTURE/README.md).
Новый ADR нужен при изменении архитектуры или долгосрочных правил. Draft —
обсуждение, Superseded — заменённое решение, Rejected — отклонённое.
Рутинные правки остаются в Git.

## ADR-000

**Superseded by ADR-004.** 2026-10-12, первая система документации.
Контекст был в чатах; проект должен восстанавливаться без памяти помощника.
Выбраны docs основного репозитория, Markdown/Mermaid, VS Code и дополнительный
Obsidian. Основу сохраняем; раздельные карты/реестры и страницы статуса
увеличили стоимость обновления.

## ADR-001

**Accepted.** 2026-10-12, переносимость данных экземпляра.
Общий код и опыт имеют разное назначение. Код/документация версионируются вместе;
identity/state/history/memory/settings резервируются отдельно и переносятся
между совместимыми компонентами. Clone восстанавливает проект, продолжение
экземпляра требует его данных. Backup проверяется restore.

«Личность» — сохраняемые идентичность, опыт, предпочтения и правила обновления.
Файлы не доказывают сознание или непрерывность субъективного переживания.
Замена модели требует версии/конфигурации; те же данные не гарантируют одинаковое
поведение. Копирование отличается от переноса: правила ветвления, конфликты,
миграции и hot-unplug ещё не утверждены. Сменный носитель — долгосрочное направление.
Практика — [резервирование/восстановление](../OPERATIONS/README.md#резервирование).

## ADR-002

**Accepted.** 2026-10-12; источник — обсуждения 2026-10-07.
Fast обслуживает оперативную реакцию, Deep — тщательную обработку. Требование
допускает самостоятельный переносимый Fast с последующим обменом опытом.
Первый стенд — ноутбук; долгосрочно — полноценные узлы со своим хранением.

Цена: offline journal, синхронизация, совместимость данных/моделей и питание.
Разные названия не дают обучения, точности или непрерывности. Модели, latency/RAM,
транспорт, конфликты, резерв и распределение нагрузки требуют проектирования.
Контуры и проверки — [в планах](../ROADMAP/Research.md#research-track-fast--deep--context).

## ADR-003

**Accepted.** 2026-10-12; источник — обсуждение «Может ли ИИ страдать».
Единая глобальная награда/наказание не используется как единственный регулятор
личности. Учитываются цели, внутренние оценки и проверка результата. Локальное
подкрепление допустимо исследовать для конкретной периферийной задачи;
его результат передаётся наверх как наблюдение.

Это не отказ от метрик и не доказательство превосходства эмоций над RL.
Сначала задача, baseline простого управления, метрика, бюджет и сравнение
[EXP-003](../ROADMAP/Research.md#exp-003). RL необязателен.

## ADR-004

**Accepted; уточнён 2026-10-24 по согласованной миграции.** Первоначально 2026-10-16.
Причина: Project_Status/Current_Stage/Stage-файлы/карточки дублировали живые данные,
а будущая архитектура смешивалась с рабочим кодом.

Один факт — одно каноническое место. Текущее положение и статусы вводятся в
[project.json](../project.json); сводки генерируются. Версия извлекается из кода,
индекс результатов — из метаданных отчётов, число тестов показывает pytest.
Критерии и идеи — в Roadmap, реализованное — в единой Architecture, причины —
здесь, процедуры — в Operations. Git заменяет changelog и сохраняет прежние версии.

Testing хранит показательные доказательства; обычный успешный прогон не создаёт
документ. Удалены AI_CONTEXT и compatibility Current_Stage. Человек и помощник
начинают с одного [входа](../README.md). Генератор меняет только отмеченные
AUTO-блоки, сохраняя ручной текст. Правила/команды —
[ведение документации](../OPERATIONS/README.md#ведение-документации).

## ADR-005

**Accepted.** 2026-10-26, архитектура Cognitive Memory для Stage 1.
Причина: Foundation сохраняет raw events и простую выбранную память, но не отделяет
подробную историю, компактный опыт и актуальное знание; без этого невозможно
проверяемо накапливать опыт, пересматривать выводы и строить ограниченный контекст
для будущих Fast/Deep без привязки к конкретной модели.

Выбрана трёхслойная долговременная модель: Event фиксирует произошедшее, Memory
хранит компактный смысл ограниченного эпизода, Knowledge — актуализированное
утверждение, выведенное из закрытого подтверждённого опыта. Entity является
устойчивым якорем, Relation — явной связью; Topic не хранится отдельной сущностью,
а формируется как временное представление связанной области данных.

Путь записи отделён от пути чтения. Memory Processor выполняет selection,
association, composition и knowledge evaluation; Context Builder через Retrieval
собирает ограниченный структурированный ContextBundle для конкретного consumer.
Оба слоя независимы от конкретной LLM. На Stage 1 используются deterministic
правила и объяснимые selection reasons; Deep/LLM, embeddings, vector/graph DB и
глубокая консолидация вводятся только после сравнения с baseline.

Raw Events остаются append-only в `events.jsonl`. Структурированные
Memories/Knowledge/Entities/Relations/History и состояние обработки хранятся в
локальном SQLite `memory.db`; FTS5 — baseline текстового retrieval. Одна универсальная
таблица relations предпочтительнее нескольких специализированных, пока benchmark
не покажет проблему производительности или целостности. Большие media-assets
хранятся отдельно и связываются references; полноценная media-обработка отложена.
Public IDs на Stage 1 используют type-prefix + UUIDv4: это сохраняет baseline
совместимым с Python 3.12+ без собственной реализации UUIDv7; порядок по времени
задаётся отдельными timestamp-полями, а не структурой ID.

Episodic Memory имеет lifecycle `OPEN/CLOSED/MERGED`: закрытый эпизод по умолчанию
не переписывается поздним опытом. Knowledge использует
`provisional/confirmed/challenged/superseded/rejected`; существенное противоречие
сначала переводит подтверждённое знание в `challenged`, а не молча заменяет его.
Происхождение должно проходить `Knowledge → Memory → Event`; существенные изменения
пишутся как компактная history/delta, а не как полные копии каждой версии.

Цена решения — более богатая схема данных, transactions, idempotent processing,
status transitions и необходимость контрольного corpus. Польза — независимость
памяти от моделей, объяснимый retrieval, сохранение истории противоречий и путь к
будущим Sleep/Fast/Deep без переписывания основы. Реализация и приёмка идут по
[Stage 1](../ROADMAP/README.md#stage-1); сознательно отложенные механизмы — в
[Research](../ROADMAP/Research.md#research-track-memory-и-данные).

## ADR-006

**Accepted.** 2026-10-26, цели и регулирующее внутреннее состояние для Stage 2.
Причина: память уже умеет сохранять опыт и возвращать ограниченный контекст, но
система пока не имеет отдельного объяснимого слоя, который учитывает длительность
работы, недостаток информации, повторные неудачи и подтверждённый прогресс при
сравнении вариантов. Единая reward-функция для этого не используется по ADR-003.

Internal State является регулирующим входом в оценку вариантов, а не самостоятельным
источником решений: он не создаёт Goals или Candidates и не может подменить цель.
Первый deterministic baseline содержит четыре ограниченных значения `0.0..1.0`:
`fatigue`, `uncertainty`, `frustration`, `satisfaction`. Другие состояния вводятся
только после сценария и проверки, показывающих отдельную полезную функцию.

`fatigue` отражает накопленную стоимость активности: растёт от времени в `awake`
относительно настраиваемого рабочего периода и дополнительно от workload, а при
Sleep/recovery снижается. `uncertainty` отражает нехватку надёжной информации,
изменяется с учётом важности ситуации и качества подтверждения и сама по времени
не исчезает. `frustration` служит прежде всего защитой от зацикливания: повторные
неудачи одной стратегии усиливают прирост до ограниченного потолка, прогресс или
смена стратегии его снижают, а со временем значение восстанавливается к baseline.
`satisfaction` возникает только от проверенного прогресса/успеха; его прирост
учитывает важность и уменьшается при повторении однотипных успешных ситуаций,
после чего значение постепенно затухает. Его влияние на Choice намеренно слабее.

Все изменения проходят через детерминированный Transition Engine. История хранит
`before/delta/after`, время, cause/source, rule, reason и при необходимости
importance, repetition factor, elapsed time, Goal и Candidate. Прямое изменение
значений из других компонентов запрещено. Время инъецируется в тестах; временные
эффекты вычисляются лениво по elapsed time, чтобы restart или частота цикла не
создавали скрытый drift или двойной decay.

Правила и коэффициенты отделяются от живых данных. Версионируемая конфигурация
описывает диапазоны, baseline, временное поведение, веса и ограничения; текущие
значения, история переходов и lifecycle целей хранятся отдельно в transactional
SQLite `internal_state.db`. Goal имеет стабильный ID, source, priority, status,
критерий результата и причину завершения/отмены. Минимальный lifecycle —
`ACTIVE/BLOCKED/COMPLETED/CANCELLED`; self-generated Goals на Stage 2 не требуются.

Choice сравнивает заранее заданные Candidates: сначала оценивается соответствие
цели и свойства варианта, затем применяются ограниченные state modifiers.
Fatigue штрафует стоимость/усилие, uncertainty повышает ценность information gain
и осторожность к необратимому риску, frustration снижает привлекательность
повторения неудачной стратегии и поддерживает альтернативу, satisfaction даёт
небольшой бонус подтверждённо успешному продолжению. Ни один modifier не получает
неограниченного веса. Expression является односторонним отображением состояния
в тон/голос/визуальные сигналы и сам по себе не изменяет Internal State.

Цена решения — отдельное хранилище, причинная история и необходимость калибровать
коэффициенты. Точные числовые веса, длительность рабочего периода и кривые
роста/восстановления не считаются архитектурой: они остаются конфигурацией и
настраиваются по тестам. Польза — воспроизводимый baseline мотивационного слоя,
который можно измерять и расширять без привязки к LLM. Порядок реализации,
сценарии и Definition of Done — [Stage 2](../ROADMAP/README.md#stage-2).

## ADR-007

**Accepted.** 2026-10-26, архитектура Sleep orchestration и консолидации для Stage 3.
Причина: после Cognitive Memory и Internal State системе нужен отдельный режим,
который перерабатывает накопленный опыт пакетно и прерываемо. Сегодня основной
материал — текстовые Events/Memories/Knowledge, но в будущем Sleep должен работать
с дневными отчётами, аудио, видео, internal telemetry и другими тяжёлыми источниками.
Привязка оркестратора к тексту заставила бы переписывать Stage 3 при появлении media.

Sleep поэтому работает не с конкретным payload, а с `SourceRef` и bounded `WorkItem`.
Исходные Event/Memory/Knowledge/Asset остаются владельцами данных; Sleep хранит
ссылку, тип работы, processor/version, priority/cost hint, status и checkpoint.
Большой payload не помещается в Job или `sleep.db`; media/assets хранятся отдельно
и читаются processor-адаптером по chunks. Первый large-data proof выполняется на
synthetic source без реального многогигабайтного файла.

Persistent orchestration хранится отдельно в transactional `sleep.db`. SleepJob
имеет lifecycle `queued/running/checkpointed/interrupted/completed/failed`;
WorkItems и checkpoints переживают restart. Chunk считается завершённым только
после фиксации checkpoint и соответствующего локального результата. Если работа
создаёт effect в `memory.db`, две БД не объявляются одной физической транзакцией:
согласованность достигается stable operation/output IDs, idempotency и recovery.

Sleep scheduler формирует deterministic bounded workload по явным eligibility,
priority, cost и resource budget. Фиксированное расписание 16/8 или 12/12 не
является архитектурой. Первый cost model может быть категориальным; CPU/RAM/time
метрики уточняют его после измерений. Запрос wake имеет приоритет над продолжением
batch work и останавливает Sleep на безопасной checkpoint-границе, а не посреди
неатомарного изменения.

Processor является заменяемым адаптером и отделён от orchestration. Общий контракт
должен допускать разные source/work kinds, chunk processing, checkpoint state и
finalize. Первый обязательный processor — deterministic text `CONSOLIDATE`:
фильтрация eligible источников, детерминированные grouping/sorting/deduplication и
bounded derived result/report. Он не удаляет raw Events, не переписывает CLOSED
Memory и не подтверждает Knowledge сам по себе; изменения Memory/Knowledge проходят
через уже существующие lifecycle/evidence rules.

Приоритетный baseline использует raw Events/observations, CLOSED Memories с валидным
provenance и CONFIRMED Knowledge с evidence. Derived Sleep output имеет явное
происхождение и processor/version и не получает authority исходного наблюдения или
подтверждённого Knowledge автоматически. Каждый существенный результат должен быть
прослеживаем к фактическим источникам; missing provenance является ошибкой, а не
поводом создать непроверяемую «истину».

Reflection старого опыта, replay/counterfactual simulation и generative dreaming
считаются совместимыми будущими типами Sleep-work, но не входят в обязательный
Stage 3. Сейчас недостаточно длительной истории и контрольных данных, чтобы честно
проверить их полезность и точность. Любой будущий hypothetical result обязан быть
явно отделён от observation/verified knowledge. Deep/LLM также вводится только как
сравниваемый processor после deterministic baseline, а не как условие Sleep.

Цена решения — отдельное orchestration storage, processor contracts, checkpoints,
recovery protocol и дополнительные тесты large-data readiness. Польза — Sleep можно
расширять новыми data types и cognitive processors без замены scheduler/lifecycle;
длинная работа становится прерываемой, а история преобразований остаётся проверяемой.
Порядок реализации, проверки и Definition of Done — [Stage 3](../ROADMAP/README.md#stage-3);
отложенные cognitive механизмы — [Research](../ROADMAP/Research.md#research-track-sleep-и-consolidation).

## ADR-008

**Stopped for further development; cognition-specific parts superseded by ADR-009.** 2026-10-29. Изначально Accepted 2026-10-27 для Stage 4.

Причина: после Cognitive Memory, Internal State и Sleep системе нужен первый
проверяемый контур действий во внешней среде. При этом подключение готового
LLM-agent framework как владельца plan/execute loop скрывало бы работу уже созданных
Goals, Choice, Memory и recovery-механизмов и не позволило бы понять источник ошибки.
Stage 4 поэтому строил собственный agent runtime, а языковая модель оставалась
заменяемым компонентом.

Tool system использует собственный версионируемый контракт ANIMA с JSON-Schema
входа/выхода и системной metadata о side effects, reversibility, idempotency,
timeout и sandbox scope. Контракт концептуально совместим с MCP, чтобы позднее
подключать внешние MCP tools через adapter, но MCP не является внутренним ядром
Agent и не определяет его lifecycle. Tool может быть выполнен только Executor через
Registry; Planner не вызывает implementation напрямую.

Stage 4 отделил планирование от исполнения через `PlannerAdapter`. Deterministic
planner, LLM planner, replay/test planner и будущие Fast/Deep planners должны были
возвращать единый `PlannerTurn` с `ActionProposal`. Именно трактовка FAST/DEEP как
вариантов Planner позднее признана неверной границей ответственности. Остальные
проверенные свойства Stage 4 — Tool/Executor/Observation/Verification/recovery —
остаются полезным исполнительным фундаментом и не отменяются ADR-009.

Agent использует пошаговый ReAct-подобный цикл `Goal → Context → Planner proposals →
validation/Candidates → Choice → Action → ExecutionReceipt → Observation → Goal
verification`. Этот цикл остаётся реализованным и покрытым тестами, но больше не
считается каноническим главным cognitive/runtime loop ANIMA.

Operational execution history и долговременная Memory разделены. Persistent
`agent.db` хранит run/step state, proposals/selection, receipts/observations,
verification и operation IDs для restart/interruption/idempotency. Значимые факты
поведения публикуются как `agent.*` Events и могут проходить обычный Memory pipeline.

Stage 4 дошёл до 4.12 LLM Planner Experiment. 4.13–4.15 остановлены после
архитектурного аудита. Реализованные результаты и Validation Reports сохраняются как
история эксперимента и источник кода для будущей Cognitive Integration.

## ADR-009

**Accepted.** 2026-10-29, возврат к исходной когнитивной архитектуре и Stage 5 FAST.

Причина: аудит ранних концептуальных документов показал, что исходная ANIMA не
предполагала LLM главным циклом или Planner. Постоянно существуют системные сервисы
событий, памяти, задач, рабочего контекста, проверки и исполнения; Fast/Deep —
сменяемые когнитивные механизмы, вызываемые для осмысления ситуации. Stage 4
сместил эту границу, сделав LLM генератором структурированных Planner/Tool proposals.
Эксперименты с Qwen подтвердили, что существенная часть model budget тратится на
служебный contract, а не на смысловую обработку.

Stage 5 возвращает исходное разделение ответственности. FAST — первый реальный
cognitive consumer ANIMA. Он получает текущий текстовый input и ограниченный
релевантный `ContextBundle` через ANIMA Cognitive Interface (ACI) и возвращает
когнитивный результат: ответ, смысловую интерпретацию/предложение для памяти либо
запрос дополнительного контекста. FAST не является владельцем EventLog, Memory,
Knowledge, Identity, Goals, Internal State, Sleep или executor state.

Cognitive Memory остаётся независимым системным владельцем опыта. Запись проходит
через существующий Event/Memory processing path; чтение — через Retrieval и
ContextBuilder. FAST не получает прямого SQL/file write к памяти. Его интерпретация
может стать входом для системного memory processor/adapter только с сохранением
source Event и provenance. Модель не может сама повысить собственный вывод до
подтверждённого Knowledge.

Первый Stage 5 baseline намеренно текстовый: `conversation.user` Events, существующая
Cognitive Memory, bounded context и одна локальная FAST LLM через сменяемый backend.
Internal State, Sleep, DEEP, Tools, AgentLoop и физическая периферия остаются
реализованными или запланированными подсистемами, но не участвуют в baseline. Это
позволяет проверить границу cognition↔memory без смешивания нескольких механизмов.

Первый основной критерий — cross-session recall без model chat history: информация
сохраняется ANIMA в одной сессии, модель/сеанс полностью меняется или перезапускается,
после чего новый запрос получает релевантный опыт только через
`memory.db → Retrieval → ContextBuilder → ACI → FAST`. Ответ и использованные
источники должны быть наблюдаемы и прослеживаемы до raw Event.

После read path FAST может участвовать в формировании памяти как semantic interpreter,
но не как storage authority. Новый текст может породить memory candidate, изменение
или противоречие; системный слой сохраняет историю и provenance и решает lifecycle.
Замена FAST-модели не должна требовать миграции личности или стирать накопленный
опыт.

Stage 4 код не удаляется: Tool contracts, Executor, Observation, Verification,
recovery и operational storage могут быть повторно подключены на последующем этапе
Cognitive Integration. Не переносится только архитектурное предположение, что
FAST/DEEP должны реализовывать `PlannerAdapter` и что Goal-driven AgentRun является
главным циклом ANIMA.

Цена решения — временно отложенная интеграция уже готовых Internal State/Sleep/Agent
подсистем и необходимость нового ACI/FAST contract. Польза — возвращение LLM к роли,
для которой она нужна: адаптивное reasoning над изменяющимися внутренними, внешними
и смысловыми данными, тогда как рутинные операции остаются детерминированными
сервисами ANIMA. Порядок реализации — [Stage 5](../ROADMAP/README.md#stage-5).

## ADR-010

**Accepted scoped / experimental D**, 3 декабря 2026 года, решение владельца
о C-min. [C6](../RESEARCH/e2-6-r95-c6-architecture-v02.md),
[реализация и приёмка D](../RESEARCH/e2-6-r95-d-cmin-v02.md).

Контекст: C4/C5 показывают разрыв между распознанным недостатком и предложением
допустимого чтения. Ни generic feedback, ни больший output cap не обоснованы
как универсальное исправление. Эффективность гибрида остаётся гипотезой.

Выбор: локальное opt-in расширение E25LabCognitiveCoordinator поверх baseline,
один controller-origin read после явно типизированного UNCERTAIN text stop,
trusted requirement и однозначного exposed source path. При отказе сохраняется
model stop; новых LLM calls, автоматических retry и semantic projection нет.
C-min не меняет Core, Knowledge, world effects, FAST/DEEP или модельные настройки.

Существующий NativeLabAdapter не имел машинного uncertainty discriminator.
Новый opt-in stop envelope отделяет UNCERTAIN / FINAL / SAFETY / CANCELLED;
обычная проза и malformed envelope не запускают continuation. Это declaration
модели, не proof её внутреннего состояния. Formal missing requirement и host
activity/source/resource checks всё равно обязательны. D1 ограничен этим
явным stop contract и структурированными before/after views; новая generic
prompt policy и отдельная A-ветвь не внедряются в C-min.

Происхождение: versioned cmin marker привязан к request/response, task text,
requirement, Context и journal. Реальная дополнительная попытка проходит общий
verified-read boundary и durable pre-dispatch admission. Abstention не создаёт
фиктивного tool step; её решение сохраняется в report/export. Model native
chain не подделывается. Hash controller decision исключает лишь названные clock
диагностики; outer artifact manifest сохраняет хеш всех bytes. Числа, лимиты,
причины, operation и source identity не исключаются из сравнения.

Цена: explicit typed stop меняет input protocol нового экспериментального
варианта, требует exporter/verifier/replay support; latency/input различия с
историческим baseline — confound. Trusted caller связывает requirement с task
и предоставляет activity guard; canonical persistent lifecycle не добавлен.
Никаких гарантий OS isolation, атомарной отмены или backend authenticity.
Ограничение одним read относится к прототипу, не ко всей будущей ANIMA.

Последствия: D реализуется и проверяется отдельно, owner acceptance ждёт полной
регрессии. E quality/cost thresholds **PROPOSED**, запуск E/F не разрешён.
R945c FAIL, запрет stable r945 и C5 A3 DIAGNOSTIC сохраняются. Это архитектурное
решение владельца, а не независимый аудит или production adoption.

## ADR-011

**Выбор основы F0, 04.12.2026; техническая готовность частичная.** Заданием владельца разрешён выбор snapshot по фактам; [сравнение и ограничения](../TESTING/ANIMA-F0-Completion-Report-RU.md). Выбран `4d58e971b607518ff10ec98a962f9d45309a578f`, новая ветка `work/anima-f0-foundation`.

Все четыре кандидата доступны. `1364e62` сохраняет RC-профиль, но откат потерял бы последующие termination/source-binding/admission fixes и A2/A3 tooling. `c4f0560`, `2772ad5`, `4d58e97` имеют одинаковые trees `anima/`, `labs/`, `scripts/`, `tests/`, `config/`; последние два добавляют результаты E3 и freeze-навигацию. Выбор сохраняет эти результаты и полезные исправления без cherry-pick. Экспериментальный код присутствует, но baseline `policy_profile="baseline", cmin=False`, CLI suite `variant=baseline`, `release_v01` без backend LLM. Adoption отклонённых профилей не производится.

Цена: объём исследовательского кода и замороженной Console остаётся в истории/checkout, известные ограничения сохраняются. На момент выбора основы короткие исходные проверки PASS, полная регрессия NOT_RUN. Последующая регистрация 04.12.2026: оба запуска на 4d58e97/d02f765 дали по 3633 PASS/138 FAIL/19 ERROR/32 SKIP, A3 не сформирован; F0_BLOCKED из-за ошибочного размещения scratch в плане. Новых поимённых регрессий не найдено, готовность не подтверждена. Последующее F0-R устраняет конфликт организацией новых планов с scratch вне Evidence: оба targeted preflight 20/20 PASS, A3 CONSISTENT/authoritative; полные повторы PREPARED/NOT_RUN. Окончательная регистрация 04.12.2026: оба исправленных full runs по 3784 PASS/0 FAIL/0 ERROR/38 классифицированных desktop/Tk SKIP, A3 CONSISTENT/authoritative, поимённые результаты совпадают; F0_READY_FOR_OWNER_REVIEW. Сырые UNKNOWN при skips и прежние отрицательные Evidence сохранены. Последующее отдельное решение владельца 04.12.2026: F0 окончательно принят в заявленной headless-области (задание F1.0; [запись приёмки](../TESTING/ANIMA-F0-Completion-Report-RU.md#13-окончательная-приёмка-владельцем)). Основа и code contracts не пересматриваются. Это инженерный выбор базы, не новый независимый аудит, release decision или разрешение следующего этапа.

### Сверка прежних инвариантов для GAP-23

| ADR | Решение F0 |
| --- | --- |
| ADR-001 | Data/code разделены; backup требует restore proof; copy не transfer; правила lineage не выдумываются |
| ADR-002 | FAST/DEEP сохраняются как сменяемые роли; Pi/распределение отложены, обязательная архитектура узлов не утверждена |
| ADR-003 | Единая глобальная reward не назначается; локальные методы остаются гипотезами |
| ADR-004 | Один канонический факт, существующая структура docs; `project.json` сохраняет исторические Stage согласно действующим правилам документации |
| ADR-005 | Существующие Memory/Raw/Knowledge ownership, provenance и guards не меняются; новая retention policy требует отдельного решения |
| ADR-006 | Контракты Internal State/Goal/Task не расширяются; новая мотивация не реализуется |
| ADR-007 | Существующие Sleep/recovery contracts сохраняются; непрерывность и ресурсы не объявлены подтверждёнными |
| ADR-008 | Stage 4 остаётся остановленным; execution/recovery наследие сохраняется |
| ADR-009 | LLM не получает ownership Core/памяти/целей; planner-first не возвращается |
| ADR-010 | Scoped D сохранён как история; E отрицателен, C-min не принят в рабочий профиль |

Лицензии/права на обучение не установлены F0. GAP-23 рассмотрен документально; это не доказательство закрытия всех связанных архитектурных вопросов.
