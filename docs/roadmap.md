**F1.5,06.12.2026: F1.5_2H_READY_FOR_OWNER_REVIEW.** [Регистрация2ч и матрица](RESEARCH/ANIMA-F1.5-Endurance-Readiness-Report-RU.md). F15-AC01–09 PASS,240/240commands,0errors/uncertain,24eligiblep95≤100ms,firststatus112,350ms≤200.2чcompleted,не повторять старые launcher commands ниже;они исторические.24ч NOT_GRANTED/NOT_RUN,требует owner decision/observer review. Runtime/criteria unchanged,GAP-11–13 OPEN,F1.6 не начат.

**F1.5 launcher R1,06.12.2026:** [исправленная передача](RESEARCH/ANIMA-F1.5-Endurance-Readiness-Report-RU.md#93-исправленная-команда-владельцу). Убран mutating preflight до входа в A2;8targeted PASS,--check без outputs. Тот же Run ID/план PREPARED,7200с NOT_RUN. Runtime R2/A2/протокол неизменны;старый launcher сохранён,использовать новую команду.

**F1.5, 06.12.2026: F1.5_PILOT60_PASS_AWAITING_OWNER_2H_RUN.** [Протокол v2](TESTING/ANIMA-F1.5-Endurance-Verification-Plan-RU.md) утверждён владельцем до нового60с пилота;[результаты и одна команда2ч](RESEARCH/ANIMA-F1.5-Endurance-Readiness-Report-RU.md). Status109,341ms≤200/report39,399ms≤100;32startup+96service,pending0до30с,readback/reopen PASS,A3CONSISTENT.7200с plan PREPARED/NOT_RUN,24чпослеегоразбора. Предыдущие записи ниже исторические;R2 неизменён,GAP-11–13 OPEN,F1.6 не начат.

**F1.5, 06.12.2026 — подготовка, не запуск endurance.** [Отчёт](RESEARCH/ANIMA-F1.5-Endurance-Readiness-Report-RU.md) и [проект протокола](TESTING/ANIMA-F1.5-Endurance-Verification-Plan-RU.md): F1.5_PREPARATION_READY_FOR_OWNER_REVIEW. Два коротких v3 пилота/A3 CONSISTENT;T32startup+96service,7commands/readback/reopen PASS. Сохранено отрицательное наблюдение: busy status110,454ms против draft100ms. Допуск2ч NOT_GRANTED до утверждения протокола/решения по latency;2ч/24ч NOT_RUN. ПринятыйR2 неизменен,GAP-11–13 OPEN,F1.6 не начат.

**Решение владельца, 06.12.2026: [F1.4.1-R2_ACCEPTED_SCOPED](TESTING/ANIMA-F1.4-Service-Lifecycle-Report-RU.md#15-решение-владельца).** Принята реализация `d0ff3fae8beb7f1dd7d9004d668fec8b21bdb6f5` в утверждённой синтетической headless-области §6 R2, профили B/T. F14-AC01–12 PASS: 149 планов и восемь дополнительных замеров AC05. Записи ниже сохраняют историю до приёмки. Длительная устойчивость, desktop/Tk, произвольные нагрузки и универсальный предел размера разобранного JSON не приняты; GAP-11–13 OPEN. F1.5 и Sleep 8 МиБ требуют отдельного решения.

**AC05 supplement,06.12.2026:** [F1.4.1-R2_READY_FOR_OWNER_REVIEW](TESTING/ANIMA-F1.4-Service-Lifecycle-Report-RU.md).8new graph measurements наd0ff3fa закрыли только missing AC05 metric;все12AC PASS в утверждённой области.149series не повторялась, код/observer/критерии неизменны.Исторические PARTIAL/BLOCKED/FAIL сохранены;owner acceptance не объявлена,GAP-11–13 OPEN.

**Регистрация R2,06.12.2026:** [F1.4.1-R2_PARTIAL_EVIDENCE_GAP](TESTING/ANIMA-F1.4-Service-Lifecycle-Report-RU.md).149/149COMPLETED/A3consistent,3910PASS/0FAIL/0ERROR/38SKIP,R-08PASS; AC05BLOCKED из-за отсутствия отдельного parsed-JSON size measurement. Остальные11AC PASS в заявленной области; приёмка владельца не объявлена. Код/критерии/Evidence неизменны, GAP-11–13 OPEN. Исторические записи ниже сохраняют свои исходные статусы.

**F1.4.1-R2,06.12.2026:** [F1.4.1-R2_PARTIAL_AWAITING_OWNER_RUNS](TESTING/ANIMA-F1.4-Service-Lifecycle-Report-RU.md). Owner-approved background budget/first-byte→newline AC09; implementationd0ff3fa,149targeted PASS, short preflight positive.149plans checked (10COMPLETED reused/139NOT_RUN). Исторические36e2a7a/4440fe0 verdict и GAP-11–13 OPEN сохранены.

**F1.4.1-R1,06.12.2026:** [F1.4.1-R1_PARTIAL_CPU_LATENCY_CONFLICT](TESTING/ANIMA-F1.4-Service-Lifecycle-Report-RU.md). CPU/latency admission-only conflict по модели; CPU policy не менялась. Независимое AC09 исправление4440fe0:139targeted PASS, strict5s real-time FAIL. Полная квалификация не подготовлена; исходные AC04/07 FAIL, AC09 BLOCKED и GAP-11–13 OPEN сохранены в истории.

**Регистрация полной серии F1.4.1,06.12.2026:** [Отчёт F1.4.1](TESTING/ANIMA-F1.4-Service-Lifecycle-Report-RU.md) — **F1.4.1_PARTIAL_ACCEPTANCE_GATES_FAILED**. 145/145 исполнений,3888 PASS /0 FAIL /0 ERROR /38 SKIP, отдельный R-08 PASS; F14-AC04/07 FAIL, F14-AC09 BLOCKED. Приёмка владельца не объявлена. Записи ниже о handoff/NOT_RUN сохраняют исторический момент; текущая матрица — раздел10 отчёта. Runtime, tests, configs и критерии при регистрации не менялись; GAP-11–13 OPEN.

# Дорожная карта ANIMA — F/M/A/C

**Актуальность: 6 декабря 2026 года.** Владелец утвердил концептуальное направление rev2, стратегический roadmap и ближайший рабочий план. F0 окончательно принят владельцем в headless-области; F1.1 принят владельцем; F1.2 и F1.3a приняты scoped; исследование F1.3b завершено с отложенной реализацией, F1.4.1-R2 принят владельцем в синтетической headless-области §6 R2 (B/T); окончательная архитектура, модели, алгоритмы, контракты и количественные критерии дальнейших этапов не утверждены. Новая версия или релиз не назначены.

## Утверждённое направление

- [Оригинал концепции rev2](ARCHITECTURE/ANIMA-Concept-2026-12-03-RU-rev2.md) интегрирован как копия для чтения с нормализацией только конечных пробелов строк; неизменный original сохранён вне Git. Его внутренний статус «проект для согласования» исторический: направление утверждено владельцем **04.12.2026** настоящей записью. Это не утверждение окончательной технической архитектуры.
- [Оригинал утверждённого roadmap и рабочего плана](ROADMAP/ANIMA-Roadmap-and-Working-Plan-2026-12-04-RU.md) интегрирован с той же нормализацией форматирования; текст сохранён. Фразы «F0 ещё не начат» и инструкции перехода в новый чат относятся к моменту исходной фиксации; текущее состояние задаётся здесь и в [отчёте F0](TESTING/ANIMA-F0-Completion-Report-RU.md).
- Шесть решений владельца Q1–Q6 сохранены в §17.1 rev2: цифровая среда основная; ресурсная адаптация с отложенным Pi; разделение законов/предписаний/обязательств/потребностей; BALANCED/SERVICE/INDEPENDENT; самостоятельный эксперимент в допустимых границах; поэтапное преобразование и сокращение памяти. Открытые технические вопросы из той же таблицы остаются открытыми.

P01–P20 — утверждённые концептуальные принципы, H01–H14 — проверяемые гипотезы; [П]/[Г]/[О] rev2 сохраняют смысл. Реализованные механизмы описываются в [system](system/README.md), экспериментально подтверждённые свойства — только с профилем и SHA в [Verification](verification.md). Редакционное уточнение CON не устраняет runtime-дефект. CON-01…CON-24, GAP-01…GAP-27, Stage F F-01…F-13 и исторические F01/F02 — разные системы идентификаторов.

## Сквозное целевое требование ANIMA v1.0

Утверждено владельцем 04.12.2026:

> ANIMA должна обладать начальной способностью самостоятельно формировать, сохранять, пересматривать и выражать представления об окружающей действительности, собственном состоянии, опыте и деятельности. Эти представления должны возникать в результате взаимодействия компонентов системы, а не исключительно вследствие генерации языковой модели. Языковое выражение представлений не является условием их существования.

Ответы, функциональные мысли, выводы и цели должны отражать результаты взаимодействия компонентов ANIMA. LLM может участвовать в формировании и выражении содержания, но не должна быть его единственным источником или владельцем. Самоописание опирается на фактические внутренние представления и состояние. Правдоподобная имитация личности посредством промпта не реализует это требование. Функциональное самопознание не доказывает субъективного сознания.

Ориентиры будущих испытаний сохранены в §3 исходного roadmap: отключение и замена LLM, изменение внутреннего состояния, отложенная вербализация, происхождение инициативы, перезапуск, прослеживаемость оснований и различение факта/гипотезы/незнания. Это **предложения**, не выполненные проверки и не окончательные протоколы. F0 фиксирует требование; его реализация не производится. Обозначение v1.0 здесь — сквозной целевой ориентир, не объявление выпуска.

## Стратегический roadmap и граница ближайшей работы

| ID | Направление | Содержание |
| --- | --- | --- |
| F | Fundamental Architecture | Жизненный цикл, безопасность, ресурсы, восстановление, модульность |
| M | Memory & Experience | Потоки информации, знания, консолидация и приобретение опыта |
| A | Applied Assistant | Linux, восприятие, действия и взаимодействие с пользователем |
| C | Cognitive Research | Изолированные исследования языковых и специализированных компонентов |

Утверждённый ближайший план и зависимости сохранены целиком в §6–9 исходного roadmap. F0.1–F0.6 завершены: фиксация направления, сохранение наследия, обновление статусов, выбор snapshot, рабочая ветка и проверка исходной основы. F1.0 подготовил планы, F1.1 измерен/принят, F1.2 ограничен Raw association и принят scoped, F1.3a принят scoped, F1.3b завершён как исследование с отложенной реализацией; F1.4.0 подготовил предложения. F1.4.1 реализован opt-in и ожидает qualification; F1.5–F1.6, A1, M1, M2, A2, C1/C2 нового roadmap **не начаты**. Исторические A1–A7 инфраструктуры и B/C/D/E/F цикла R9.5 имеют другую номенклатуру.

Выбрана база `4d58e971b607518ff10ec98a962f9d45309a578f`, ветка `work/anima-f0-foundation`. Проверенный final — `d02f765d60830aecb796f13fd930436ce45c2007`; [отчёт F0](TESTING/ANIMA-F0-Completion-Report-RU.md) сохраняет выбор и историю отрицательных запусков. **F0_READY_FOR_OWNER_REVIEW:** после исправления организации обе полные headless регрессии дали по 3784 PASS/0 FAIL/0 ERROR/38 обоснованных desktop/Tk SKIP; 3822 поимённых исхода совпадают, A3 CONSISTENT/authoritative. AC-01…AC-15 PASS в заявленной области; raw UNKNOWN при skips сохранён. **Окончательная приёмка F0 владельцем выполнена 04.12.2026 в заявленной headless-области**, по явному указанию в задании F1.0; это не расширяет технические результаты или desktop coverage.

## F1.0 — диагностика и подготовка к рассмотрению

От принятого F0 documentation HEAD `a9057af371a2174685ae337817ca863951f37c3e` создана отдельная ветка `codex/anima-f1-0-readiness`. Деревья реализации совпадают с испытанным d02f765; полная регрессия на новый документационный SHA не переносится.

- [Диагностический отчёт](RESEARCH/ANIMA-F1-Readiness-Report-RU.md): код и GAP-11–13/H01/H12/H13, 14 коротких контрактных PASS, небольшие Raw/Sleep measurements; aggregate/длительность не подтверждены.
- [Предлагаемый протокол](TESTING/ANIMA-F1-Verification-Plan-RU.md): девять сценариев, предварительные пороги, independent readback, short→2h→24h, safety/Evidence. Timed mixed adapter пока отсутствует; длительные проверки NOT_RUN.
- [Предлагаемый план реализации](ROADMAP/ANIMA-F1-Implementation-Plan-RU.md): измерительный профиль, Raw scans, checkpoint/diagnostic growth, затем минимальная композиция обслуживания по данным. Решения и новые контракты не утверждены.

F1.0 завершил подготовку диагностики/предложений; по следующему заданию F1.1 разрешены исходные измерения, без оптимизации.

## F1.1 — baseline зарегистрирован

[Полный отчёт F1.1](RESEARCH/ANIMA-F1.1-Baseline-Report-RU.md): все18 Raw случаев128/512/2048 ×1/8 streams ×3 на clean23ccf241a490874b7a5d68c650b9610e881784b9 завершены exit0/без timeout/error, A3 CONSISTENT/authoritative; generic UNKNOWN сохранён. Ранее измеренные S12/diagnostics9/index9/B3 и19 contract tests не повторялись. Статус F1.1_BASELINE_COMPLETE_FOR_OWNER_REVIEW; GAP-11–13 OPEN.

Raw ingestion при2048 имеет median83.06/93.97s и1.24/1.25GB logical full-load bytes на1/8 streams; это инструментированные component measurements, не physical I/O/согласованный SLO. История H5.3–H5.5, H1.3 и многоуровневой памяти восстановлена без нового архитектурного проекта.

**Рекомендация F1.2 — узкая оптимизация повторной Raw materialization первой**, с reuse source/provenance/index и прежними integrity/recovery guards; затем отдельный retention diagnostics и bounded Sleep пакет. Это уточняет прежнее условное diagnostic-first предложение после получения полной матрицы. Пороги/алгоритм/контракты не утверждены. На момент F1.1 это было предложением; последующее отдельное owner решение и фактический scope F1.2 зафиксированы ниже. В самом F1.1 runtime/tests/config/contracts и историческое Evidence не менялись.

## F1.2 — принят владельцем с известным отклонением AC-03

**Решение владельца от 04.12.2026:** [F1.2_ACCEPTED_SCOPED](TESTING/ANIMA-F1.2-Raw-Optimization-Report-RU.md#15-решение-владельца-по-f12-04122026) на `debf47ea7d9105ee23d8f56f6c05aa2c8e7fb0bf` с известным AC-03 FAIL. AC-01, AC-02, AC-04…AC-11 PASS, технический статус F1.2_PARTIAL_PERFORMANCE_GATE_FAILED сохраняется в истории. Основания: ingestion −27,76%/−31,69%, устранение повторной материализации Raw в оптимизированном маршруте, семантическая эквивалентность и полная доступная регрессия. Приёмка не меняет отрицательный performance verdict и пороги.

Owner acceptance F1.1/допуск F1.2 подтверждены 04.12.2026 отдельно от технических статусов. [Отчёт F1.2-R1](TESTING/ANIMA-F1.2-Raw-Optimization-Report-RU.md): ветка codex/anima-f1-2-raw-association. Первый candidate `bc885b8ba4867c8dc761e7f7d16cf11beb6019c4` прошёл свои performance AC-02…AC-07, но дал 4 FAIL агентной интеграции; этот отрицательный результат сохранён.

Исправленный `debf47ea7d9105ee23d8f56f6c05aa2c8e7fb0bf` прошёл полную доступную регрессию: **3808 PASS / 0 FAIL / 0 ERROR / 38 headless SKIP**. Все 3840 прежних test IDs сохранены, 6 R1 добавлены; 4 прежние ошибки теперь PASS. Все 36 повторных B/R performance cases завершены, snapshot/A3/semantic bindings проверены; N+1 loaders и N−1 streaming SHA passes сохранены, logical bytes не уменьшены.

**Итог F1.2_PARTIAL_PERFORMANCE_GATE_FAILED:** AC-03 FAIL. На 2048/1 median ingestion 55.0977s > 70% свежего baseline 76.2701s (предел 53.38907s, ratio 0.722402). Исторический абсолютный target выполнен, но не заменяет matched gate. На 2048/8 ingestion ratio 0.683086 проходит; p95/CPU/small/tail/RSS gates и остальные AC PASS. На момент технической регистрации полный PASS/приёмка F1.2 не объявлялись; последующее scoped owner acceptance зафиксировано выше, AC-03 остаётся FAIL. Данные и критерии не изменялись ради PASS; повторных испытаний при регистрации нет.

GAP-13 OPEN / частично адресован: admission/full SHA/recovery/прочие Raw costs остаются. На момент фиксации F1.2 F1.3, retention/Sleep/Governor/scheduler и A/M/C не были начаты; последующие решения отражены ниже. Дальнейшая оптимизация Raw в F1.2 остановлена, повторов испытаний ради PASS нет. Вернуться к масштабированию Raw при более крупных информационных потоках или соответствующем блокере длительной эксплуатации. Тогда F1.3a требовал отдельного задания; позднейшая приёмка зафиксирована ниже. Эта запись меняла только документацию.

## F1.3a — принят владельцем в проверенной области

**Решение владельца от05.12.2026:** [F1.3a_ACCEPTED_SCOPED](TESTING/ANIMA-F1.3a-Diagnostic-Retention-Report-RU.md#11-решение-владельца-по-f13a-05122026) на implementation snapshot `6d5b433473ea1ec52bf864bb551a27d719c0e412`. Все AC-01…AC-11 PASS, полная доступная регрессия3831 PASS / 0 FAIL / 0 ERROR / 38 SKIP, прежние IDs/исходы сохранены; bounded histories/semantics/consumers и R-08 подтверждены в проверенной области. Техническая регистрация READY_FOR_OWNER_REVIEW сохраняется в истории отдельно от приёмки.

От принятой основы F1.2 `8beffe66f00b05dea95918a4f1f6b5ae08994844` создана ветка `codex/anima-f1-3a-diagnostic-retention`. [Отчёт F1.3a](TESTING/ANIMA-F1.3a-Diagnostic-Retention-Report-RU.md): implementation `6d5b433473ea1ec52bf864bb551a27d719c0e412`, separate trace/timings deque512, точные totals/evictions/coverage и clear epoch; совместимые Runtime/export metadata. Исходные record/measure signatures, успешные timings, persistent UnifiedTrace/Raw/Memory/Knowledge/ledger сохранены.

Целевые230+154 PASS, R-08 PASS;30paired diagnostic cases и6B cases зарегистрированы. При51200 operations retained512/512 и graph242809B, median snapshot0.0873ms в инструментированном probe; это не byte cap, aggregate RSS limit или математический constant-cost/SLO. Полная регрессия точного6d5b433 зарегистрирована: **3831PASS/0FAIL/0ERROR/38headlessSKIP**, все3846прежних IDs/исходов сохранены,23новыхPASS. Все AC-01…AC-11 PASS в заявленной области, статус **F1.3a_READY_FOR_OWNER_REVIEW**. Семантика/consumer compatibility/source/provenance/recovery подтверждены существующим набором; snapshot/A3/исторические Evidence проверены. Whole-suite duration535.283s против421.797s вF1.2 отмечена как наблюдение с неустановленной причиной, без замены matched AC-06 gates. Повторов trials и изменений критериев при регистрации нет; итоговая матрица и ограничения — в отчёте. GAP-11 OPEN / частично адресован.

F1.2_ACCEPTED_SCOPED с AC-03 FAIL/GAP-13 OPEN не пересматривается; Raw и Sleep/Resource Governor/scheduler не оптимизируются. Последующее решение об исследовании F1.3b и подготовке F1.4.0 приведено ниже; реализация F1.4 и последующие этапы не начаты. Приёмка F1.3a зафиксирована выше, её ограничения сохранены: count cap не абсолютный bytes/RSS cap, desktop/Tk/concurrency/endurance не подтверждены. Наблюдение о длительности полной регрессии сохранено для последующего анализа, в частности при работе над Sleep; причина не установлена. Испытания без новых оснований не повторяются.

## F1.3b — исследование завершено, реализация отложена

Владелец утвердил вариант F: **F1.3b_RESEARCH_COMPLETED_IMPLEMENTATION_DEFERRED**. Принятая implementation F1.3a `6d5b433473ea1ec52bf864bb551a27d719c0e412`, owner acceptance `7b36cacb4715e4a275c9efd9aea31ebab45c4e85` сохраняются. C0/R1-A заморожены на прежних ветках, в принятую линию не интегрированы. C0 AC-06 FAIL, R1 формальный AC-06 NOT_RUN/отрицательный preflight и незавершённые8MiB сохраняются; GAP-12 OPEN. [Заключение и закреплённые исследовательские источники](ROADMAP/ANIMA-F1.3b-Research-Conclusion-RU.md).

## F1.4.0 — подготовка минимального непрерывного обслуживания

Ветка `codex/anima-f1-4-readiness` создана непосредственно от принятой F1.3a, только с документационными изменениями. **F1.4.0_READY_FOR_OWNER_REVIEW**: [readiness и полная сводка GAP](RESEARCH/ANIMA-F1.4-Readiness-Report-RU.md), [предлагаемый план](ROADMAP/ANIMA-F1.4-Implementation-Plan-RU.md), [предлагаемый протокол](TESTING/ANIMA-F1.4-Verification-Plan-RU.md). Минимум предлагается без Sleep consolidation, без новых источников/полномочий и LLM: bounded outbox/lifecycle/control/wait. Это не утверждённая реализация. Обязательный Sleep сделал бы GAP-12 блокером, требующим отдельного решения D/storage/trust. F1.4/F1.5 и M/A/C implementation не начаты.

### Переданные требования будущему M1

[Каноническая трассировка T-M1-01…08](ROADMAP/ANIMA-F1.3b-Research-Conclusion-RU.md#4-передача-требований-в-будущий-m1) связывает результаты Sleep с ограниченным промежуточным состоянием, масштабированием, предотвращением квадратичных reads/writes, trust/corruption/recovery, provenance/effect identity, RAM/CPU/disk и точным global merge. Это передача требований, **не архитектура M1** и не ослабление integrity. M1 не начат; его будущая реализация требует отдельного задания.

## F1.4.1-R2 — принят владельцем в утверждённой области

**F1.4.1-R2_ACCEPTED_SCOPED**, решение владельца от 06.12.2026 на implementation `d0ff3fae8beb7f1dd7d9004d668fec8b21bdb6f5`, документационная основа `d1c1dc367a2a54727144659ed42ad39a65603e44`. [Отдельная запись решения](TESTING/ANIMA-F1.4-Service-Lifecycle-Report-RU.md#15-решение-владельца) связывает [матрицу F14-AC01–12](TESTING/ANIMA-F1.4-Service-Lifecycle-Report-RU.md#144-текущая-совокупная-матрица-r2), 149 планов и восемь дополнительных замеров AC05. Все 12 критериев PASS в испытанных B/T synthetic/headless профилях; технические результаты READY, R-08 PASS и регрессия 3910 PASS / 0 FAIL / 0 ERROR / 38 SKIP остаются привязаны к испытанному SHA.

Длительная устойчивость, desktop/Tk, произвольные нагрузки и универсальный предел размера разобранного JSON не входят в приёмку. GAP-11–13 OPEN, F1.3b_RESEARCH_COMPLETED_IMPLEMENTATION_DEFERRED и отрицательные результаты Sleep сохранены. F1.5 и Sleep 8 МиБ требуют отдельного решения; следующие этапы не начинаются.

## Исторический handoff F1.4.1 — до квалификации

**F1.4.1_PARTIAL_AWAITING_OWNER_RUNS**, [отчёт](TESTING/ANIMA-F1.4-Service-Lifecycle-Report-RU.md), [операционный контракт](system/service-lifecycle.md). Ветка `codex/anima-f1-4-service-lifecycle` отd0679af, corrected implementation **36e2a7aea390d2cd9677b1b2574256787a725f7f**. Один opt-in owner, bounded outbox, wait/control/CPU/resource budgets, normal stop и отдельный fatal path; без Sleep/Standby/LLM/tools/new sources.127PASS targeted,3869прежнихIDs+57new сохранены;145проверенных планов ещё NOT_RUN. Полный technical PASS и приёмка не объявлены. Параметры утверждены заданием F1.4.1, прежние предложения F1.4.0 выше исторические. C0/R1 остаются заморожены, GAP-11/12/13 OPEN, F1.5/M/A/C не начаты.

## Сохранённые результаты и ограничения

| Область | Текущее знание |
| --- | --- |
| R945c | Отрицательный научный результат: completeness **0,821429 → 0,589286**; stable adoption `r945/0.1` отклонён |
| E | Отрицательный научный результат: completeness **0,900000 → 0,650000**; adoption профиля отклонён |
| C-min | Положительный маршрут в E не активировался (0 attempts, все 28 candidate Context truncated); эффект дополнительного чтения не измерен |
| Причины регрессий | Не изолированы окончательно; profile-level FAIL не доказывает непригодность всех инженерных изменений |
| Приобретение опыта | Перенос приобретённых навыков и понятий на новые задачи после перезапуска не подтверждён |
| Desktop coverage | Полное подтверждение отсутствует; исторические 38 skips B2/D не PASS |
| Архитектурная сверка | Статическая; новых runtime-испытаний в ней не проводилось |
| Development Console | Заморожена, A7.4 не принята |
| Raspberry Pi / распределённая архитектура | Отложены |
| Обучение весов в ходе жизнедеятельности | Отложено |
| Самостоятельные программируемые инструменты | Отложены до подтверждения необходимых механизмов защиты |

Источники и hashes — [реестр наследия F0](RESEARCH/f0-foundation-sources-2026-12-04.md). Stage F завершён по переданным отчётам; внешняя организационная независимость и аттестация происхождения исторических данных не установлены. В F0 новый независимый аудит не проводится.

## Завершённая цель v0.1 и опубликованный RC1

ANIMA v0.1 Foundation принята 15.11.2026 в пределах [контракта R-01–R-10](versions/v0.1/contract.md). R-08 — ACCEPTED_SCOPED, R-09 — 1806 тестов на своём SHA и Python-матрице, R-10 — решение владельца; [карточка приёмки](versions/v0.1/acceptance.md) и [ресурсы](versions/v0.1/resources.md) сохраняются без изменения verdict. Тег `v0.1` указывает на `0c334a0cc51782eb460028f643ba7c2b83d5e821`.

RC `v0.2.0-rc.1` указывает на `1364e62634669ef553df0b2f2d7a1159d404383f`; [контракт](versions/v0.2/contract.md), [карточка RC1](versions/v0.2/acceptance.md) и [заметки](versions/v0.2/release-notes.md) восстановлены из постприёмочного snapshot `b77293744533271631389797632313ca81f09f6d`. RC не является stable v0.2, текущая исследовательская ветка не является релизным tree. В Git-копиях RC1 нормализованы только конечные пробелы строк, исходные blobs сохранены в Git истории; verdict неизменны. Remote Git refs сверены 04.12.2026; текущие GitHub Release flags в F0 заново не проверялись.

[История Stage](history/stages.md) и исторический `project.json` сохранены; их Stage 7 Planned не назначает текущую задачу. Исторические Evidence и freezes не переписываются. Полномочия и контракты памяти/жизненного цикла/безопасности F0 не меняет.
