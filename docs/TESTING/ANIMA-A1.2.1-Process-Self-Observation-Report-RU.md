# A1.2.1 · Ограниченное восприятие процессов и собственного состояния

**Текущий технический статус: A1.2.1_PARTIAL_RESOURCE_GATE_FAILED.** Регистрация завершена: **A1.2.1_QUALIFICATION_READY_FOR_OWNER_REVIEW**; приёмка не объявлена. См. новую регистрацию ниже.

**Исторический handoff — A1.2.1_PARTIAL_AWAITING_OWNER_RUNS**, 07.12.2026. Реализованы пакеты I-01–I-06. Целевые проверки и короткий preflight прошли. Полная квалификация, R-08 и регрессия подготовлены в 39 immutable plans и остаются NOT_RUN.

Ветка codex/anima-a1-2-1-process-self-observation создана от cb4684ceb3476008cb2f630fbe95c21e6a313e31. Владелец утвердил **A1.2.0_ACCEPTED** и уточнения задания до реализации, запись в 0dd9e0b. Проверенный implementation SHA — **8a1b2c0fc06c87b64c47e8d581e919e94f1e4c33**. Baseline — принятый A1.1 ff78c49e8d08c2f01f236135749b4639c8b7abb4.

[Контракт](../ARCHITECTURE/ANIMA-A1.2-Process-Self-Observation-Contract-RU.md) · [План](../ROADMAP/ANIMA-A1.2.1-Implementation-Plan-RU.md) · [Утверждённый протокол и область P-06](ANIMA-A1.2-Verification-Plan-RU.md#утверждение-a120-и-уточнения-a121). Факт A1.1_ACCEPTED_SCOPED, его технический FAIL задержки, UNKNOWN причины, отрицательные результаты F1 и GAP-11–13 OPEN сохранены.

## Состав изменений

| Файл | Реализация |
| --- | --- |
| anima/process_observation.py | Доверенный pin, статический набор p0/p1/rt, incarnation, bounded stat parser, CPU/RSS, семь или одиннадцать новых PropertyRule, политика публикаций и clocks |
| anima/linux_observation.py | Выделена существующая пара source/property registry для повторного использования совместной сборкой. Прежняя observation_core использует тот же состав |
| anima/service.py | Дополнительный opt-in профиль, общий deadline и фоновой CPU allowance, read/admission/delivery accounting, независимый текущий pending_band и uncertain occurrence |
| tests/test_process_observation.py | 34 новых случая, включая counter/clock, source authority, pin и fd, совместный rate, reopen, фактический SIGKILL |

Новые схемы SQLite, формат Raw, processor/effect identity и семантика Memory не вводились. Core storage использует прежнюю schema3. Обычные сервис и Linux host profile сохраняют прежние входы. Обнаруженных подклассов ServiceLoop в репозитории нет; старые клиенты, core_factory и специализированные маршруты входят в целевые и будущие полные проверки. Комбинация нового профиля с произвольной core_factory диагностируется как INCOMPATIBLE_CORE_FACTORY.

## Команды и lifecycle

Создать pin одного явно выбранного долговременного процесса для экземпляра, пока instance lock свободен:

```bash
.venv/bin/python -B -m anima.process_observation --data-dir /private/anima-instance --pid 12345 --output /private/process-pin.json
```

PID в примере заменяется владельцем. Команда создаёт новый файл с mode600 и отказывает при существующем output. Существующий identity используется под штатным lock; при первом создании применяется прежний Identity. Pin содержит только schema и canonical identity, без comm, аргументов или окружения. Он привязан к логическому экземпляру. Чужой/повреждённый manifest, symlink, FIFO и небезопасные permissions отвергаются. Ручное разрешение нового процесса требует отдельного нового pin.

Запустить новый профиль:

```bash
.venv/bin/python -B -m anima.service --data-dir /private/anima-instance --process-observation --process-pin /private/process-pin.json
```

Без process-pin новый профиль наблюдает self и три runtime-свойства (семь пар). При наличии pin — self, один внешний процесс и runtime (одиннадцать пар). Linux host sources включаются в ту же композицию. Передавать pin без нового профиля нельзя.

Привязка удерживает ограниченные proc-dir descriptors. До использования проверяются boot/namespace/root context и PID/starttime. При несовпадении нет переключения на нового владельца PID. EACCES/ENOENT не обозначают present=false. ESRCH от ранее проверенного удерживаемого proc descriptor после успешной проверки контекста является свидетельством завершения прежнего процесса; остальные его свойства становятся unknown. Ошибка самой metadata-проверки означает IDENTITY_UNCERTAIN. Если при reopen прежний pin не удаётся присоединить, он остаётся unavailable до нового ручного запуска с доказанной привязкой.

Один stat read запрашивает максимум4096Б. Насытивший буфер результат консервативно отвергается как неполный; фактические нормальные записи значительно меньше. Comm остаётся только во временном буфере парсера. В DTO, события и diagnostic errors попадают разрешённые поля и фиксированные reason codes. Нового enumeration и чтения cmdline/environ/maps/exe/cwd/fd нет.

## Публикация, freshness и перегрузка

Период5с, общий hold60с после ready, минимум120с на новое свойство, age240с, freshness300с; CPU threshold500bp и RSS16МиБ. CPU одного ядра может превышать10000bp. Snapshot source и исходная CPU-пара имеют отдельные timestamps. После ошибок или смены identity нужен новый прогрев.

Максимум четыре новых admissions за rolling60с и один на poll. Совместно с прежней политикой двух host properties это максимум шесть событий за rolling60с. Хранятся максимум четыре monotonic timestamps, текущие samples и ограниченные last/waiting maps; очереди отсчётов нет. Старейшее eligible свойство выбирается первым, tie-break по slot/code. В P-06 первый полностью новый здоровый набор имеет слоты60/65/70/75,120/125/130/135,180/185/190. Все11 появились в детерминированном тесте к190с, укладываясь в210с.

При reopen ранее известных свойств минимум120с начинается заново после ready; это другой сценарий. При новой self incarnation возникают новые process subjects, прежний runtime subject сохраняется. Committed outbox старых subjects восстанавливается по сохранённому projection outcome до новых admissions. Время mixed/reopen coverage не выдаётся за initial210с.

При pending≥8 заблокированы все новые admissions, включая telemetry. Поле process_observation.pending_band в текущем service status читает bounded query limit8. Сохранённый runtime.pending_band имеет собственные observed_at и freshness. Его текущий sample пересчитывается перед admission; отложенный high не становится фактом после освобождения очереди. Unknown, last_known и stale читаются штатным Core API.

read, parsing/normalization, telemetry и admission учитываются в общем фоне с dispatcher. Процессное чтение вместе с вычислением публикуется как process_read, без отдельного микроинструментирования нормализатора. Статус linux_observation.phases содержит стоимости всех фаз совместного профиля. process_observation содержит отдельные counters, субъектов, текущую полосу и uncertain. При terminal failure cleanup освобождает descriptors и lock, committed IDs остаются для штатного recovery.

## Первичные Evidence коротких проверок

Каталог — ~/ANIMA-Evidence/development-sources/A1.2.1-20261207/. Все исполненные ниже A2 runs используют чистый implementation SHA. Их каталоги находятся в ~/ANIMA-Evidence/runs/. Для всех завершённых проверок A3 CONSISTENT, authoritative_final=true, issues=[], missing=[], unsupported=[].

| Run / проверка | Факт |
| --- | --- |
| Локальные целевые проверки до commit, target2.xml | 210 PASS, 0 FAIL/ERROR/SKIP, 15,66с. Испытанные продуктовые и тестовые файлы затем вошли без изменений в implementation commit |
| a121-target-20261207 | 34 новых tests, PASS на чистом SHA через A2/A3, 4,273с |
| a121-boundaries-20261207 | 7 дополнительных внешних детерминированных случаев, PASS. pending0/1/7/8/32, not_configured и unknown state |
| a121-live-20261207 | 80,5с после ready, два собственных синтетических процесса, 20 report и20 status, живые источники, readback |
| a121-preflight-old-1/2/3-20261207 и new-1/2/3 | Три свежих пары по8с, чередующийся порядок B/C. В каждом 20 report и20 status |

Первый локальный target0 имел23PASS/1FAIL из-за неверного ожидания уже опубликованного pending_band до его первого слота. Подготовка теста исправлена полным initial fill перед перегрузкой. Исходные log/XML сохранены. Это предварительный незакоммиченный результат, не квалификация окончательного SHA. Следующие прогоны175PASS и210PASS сохраняют собственные журналы.

Живой preflight потребовал более60с, чтобы пройти реальную startup pause и получить первые публикации. Это обоснованная короткая проверка длительностью до120с по регламенту. Qwen run states проверялись до старта и перед запланированными отправками; активная генерация не обнаружена. Внешний процесс создан и завершён только владельцем пробы. Worker использовал штатный FDControl и единственного service owner. Отправка40 законченных frames шла по фиксированным due отдельно от ожидания ответов; время очереди включено в latency. Множества предложений, ответов и сохранённых report IDs сверены.

## Результаты preflight

| Измерение живого audit | Значение |
| --- | ---: |
| Startup до ready | 334,938 мс |
| Stop от записи запроса до stopped | 11,970 мс |
| Peak SELF RSS | 35 148 КиБ |
| SELF CPU всего worker | 0,698283 с |
| Новые admitted A1.2 / host observations | 4 / 2 |
| Pending / uncertain / missed slots A1.2 | 0 / пусто / 0 |
| Максимальная наблюдаемая CPU-зарядка окна | 16,769 мс |

Опубликованы self.present, self.rss_bytes, self.state и pinned.present. Для них проверены source, producer, occurrence, точный payload, Belief evidence, Raw ID, ledger и receipt. Все6 Core events получили forwarded receipt. 34 process samples сопоставлены с отдельно разобранными разрешёнными числовыми полями исходного stat; comm не сохранялся. CPU вычисления дополнительно пересчитаны из ticks/HZ/monotonic pairs, RSS из страниц. Параметры parse/counters подтверждены fixtures. Живой preflight ещё не даёт полного coverage11 и ≥30 samples каждого объекта. Это вынесено в owner-reader210с.

| Фаза live audit | Вызовов | CPU / wall, мс |
| --- | ---: | ---: |
| Host read | 34 | 3,303 / 3,385 |
| Process read с parsing/normalization | 34 | 2,511 / 2,542 |
| Internal telemetry | 17 | 4,942 / 5,013 |
| Host admission/policy | 33 | 12,349 / 16,588 |
| Process admission | 4 | 5,844 / 11,797 |
| Dispatcher, включая пустые polls | 86 | 104,323 / 122,949 |

Для каждой instrumented unit проверены допуск и overshoot≤стоимости последней операции. Wall/CPU observer и ordinary timings публикуются раздельно. Все суммы относятся к конкретному80,5с worker; aggregate resources контроллера/синтетического target остаются отдельно от SELF service. Diagnostic retention наследует прежние классы с maxlen512; новых persisted diagnostic histories нет. Полная регрессия ещё должна подтвердить прежние диагностические consumers.

### Report и status отдельно

На повтор20 отсчётов каждого типа. p95 nearest rank, затем медиана трёх p95. Параметры corpus, seed131, history128, backlog0, observer mode и расписание одинаковы. Это короткий предварительный gate; он не заменяет шестигрупповую квалификацию с реальными дополнительными11 publications.

| Тип | B p95 по трём повторам, мс | C p95 по трём повторам, мс | Median B / C | Предел | Итог |
| --- | --- | --- | ---: | ---: | --- |
| report | 27,148 /17,660 /21,559 |15,848 /17,062 /19,127 |21,559 /17,062 |≤25,871мс |PASS |
| status |2,447 /2,643 /3,004 |3,764 /3,315 /3,364 |2,643 /3,364 |≤3,643мс |PASS |

До60с процессные публикации намеренно удерживаются. В коротких парах есть стоимость чтений/телеметрии, но нет нового Raw A1.2. Исторический FAIL A1.1 против F1 сохраняется. Новые цифры относятся к A1.2 candidate против принятой A1.1.

## Матрица P-01–P-11

| ID | Текущий статус | Фактическая область / оставшиеся проверки |
| --- | --- | --- |
| P-01 | PASS | Exact units, CPU>100%, interval boundaries, regression/invalid values, fixtures и живые samples |
| P-02 | PASS в целевой области | Pin mismatch, restricted descriptors, exit, permission/ENOENT/ESRCH, metadata failure, ручной reopen. PID reuse проверен несовпадением incarnation, без системного массового churn |
| P-03 | PASS | Source authority/identity negatives, ALREADY_SEEN, filtered/forwarded, unchanged IDs |
| P-04 | PASS в fixtures | Per-property/global/joint rate, clocks, age и freshness. Длительная матрица owner NOT_RUN |
| P-05 | PASS в fixtures | pending0/1/7/8/32, запрет telemetry admission, current band против last saved, отсутствие stale high публикации |
| P-06 | PASS в детерминированном сценарии | Initial11 к190с, bounded maps и fair order. Физический210с owner-reader NOT_RUN; reopen отдельно |
| P-07 | PASS в целевой области | Stop между чтениями, SIGKILL после commit, два ручных reopen и единственный Raw/receipt |
| P-08 | PASS в целевых проверках | Internal outbox NOT_CONFIGURED как known value, unknown state, bounded status, recovery старой incarnation |
| P-09 | PASS в целевой области | Strict read bound, fixed paths, mode600, symlink/FIFO/duplicate JSON, DTO без comm; full-regression ещё NOT_RUN |
| P-10 | NOT_RUN полностью | Короткие оба gates PASS, живыеCPU/RSS/stop PASS. Вся матрица128/512 ×0/8/32 ×3 пары, reader≥30 и фазовый разбор ещё впереди |
| P-11 | NOT_RUN полностью | Старые целевые клиенты и consumers прошли. Отдельные R-08 и полная регрессия ожидают исполнения |

## Самостоятельная серия

Одна команда владельца:

```bash
/home/vanko/Projects/ANIMA/.venv/bin/python -B /home/vanko/ANIMA-Evidence/development-sources/A1.2.1-20261207/owner.py
```

39 планов включают36 ordinary runs (history128/512, backlog0/8/32, три свежие пары B/C), отдельный instrumented reader210с с self/target и первичным заполнением11, R-08 и полную регрессию. Каждый обычный прогон210с,40 команд. Ожидаемая длительность всей серии около135–150мин с seed/startup и регрессией; это отдельные квалификационные случаи. Сумма верхних timeout планов16700с — защитный envelope, не оценка ожидаемого времени. Двухчасовое/суточное endurance в серию не включено.

Launcher --check прошёл на всех39 планах и не создал execution outputs. Точные baseline/candidate SHA/tree, protocol, seed, probe hashes и аргументы входят в immutable plans. Корпус данных изолирован; data и basetemp в ANIMA-Test-Scratch. При активной зарегистрированной генерации C1 launcher не допускает run; во время run дополнительный монитор запрашивает отмену собственного A2-процесса при появлении занятого слота. Новые запуск и результаты сохраняются раздельно от всех исторических Evidence.

probe.py SHA-256 d0a9044039f84cdfd79458701d4cbf5d67323adbd5e9a99ced3360f230c5fb41. owner.py SHA-256 9884461762fa3ff1a44a80eb458d437525a2fe845c57cd83c014679ad8056ec0. Реестр owner.json и его hash связаны через owner-policy.json. После серии launcher публикует поимённые повторы и report/status gate; окончательная регистрация обязана сверить все P-критерии, test IDs и SKIP с принятым A1.1 (3932PASS/38SKIP). COMPLETED/A3 не заменяют научный verdict.

## Ограничения и передача

Новая self incarnation создаёт новые process subject; логический runtime subject остаётся. Старые Core/Raw rows не удаляются. Исторический subject может не входить в текущий bounded registry и не обещается как текущий read_belief. При старом pin, недоступном на bootstrap, автоматическая перепривязка не выполняется.

Компоненты работают в обычном локальном procfs. PID namespaces/контейнеры, аппаратная переносимость, desktop/Tk, долгосрочный поток и power-loss не квалифицированы. RSS — OS estimate, self state отражает момент самого чтения. Count caps ограничивают коллекции, а CPU budget кооперативен. GAP-11–13 остаются OPEN. Новые источники, M/A/C, Sleep C0/R1 и оптимизация Raw не начаты. Приёмка остаётся за владельцем после регистрации owner-серии.

Документационные проверки дали27PASS. scripts/check.sh подтвердил278страниц,2252локальные ссылки, актуальность генерируемых блоков и синтаксис Python/JSON/Bash. git diff --check прошёл. Итоговая привязка документационного SHA к implementation, immutable plans и первичным артефактам хранится в handoff.json каталога A1.2.1.

## Регистрация квалификации владельца · 07.12.2026

Технический результат — **A1.2.1_PARTIAL_RESOURCE_GATE_FAILED**. Подготовка регистрации завершена: **A1.2.1_QUALIFICATION_READY_FOR_OWNER_REVIEW**. Это готовность материалов к решению владельца, а не PASS реализации и не приёмка. Испытания не повторялись; runtime, тесты, конфигурации, observer и утверждённые пороги не изменены. Начальный handoff выше сохранён как историческая запись.

Все 39 планов исполнены один раз:36 ordinary B/C, один instrumented reader, R-08 и full regression. Все A2 COMPLETED, exit0, без timeout/signal; все A3 CONSISTENT, authoritative_final=true, issues/missing/unsupported пусты. Успешное исполнение не отменяет три FAIL командного gate. AssertionError RESOURCE_GATE_FAILED на строке 106 owner.py — итог проверки этих gate после записи результатов, а не сбой отдельных A2.

### Идентичность и Evidence

| Основа | SHA / tree |
| --- | --- |
| Candidate | 8a1b2c0fc06c87b64c47e8d581e919e94f1e4c33 / 6cce73cb1c073c979587c58d8d74c63c9ea91d9d |
| Baseline A1.1 | ff78c49e8d08c2f01f236135749b4639c8b7abb4 / 416d94f3fb57b99e78526b9e6c0f1b05b0d2d6b0 |
| Документационная основа | d5cc9ab3087537b84664e3e730a8285b11c9c06a |

Первичные планы, probe и launcher: /home/vanko/ANIMA-Evidence/development-sources/A1.2.1-20261207/. Прогоны: /home/vanko/ANIMA-Evidence/runs/. Новая производная регистрация: /home/vanko/ANIMA-Evidence/development-sources/A1.2.1-Registration-20261207/. Это локальные Evidence, их приватные environment/pin/scratch данные в Git не публикуются.

Проверены 39 уникальных Run IDs, plan SHA-256 из owner.json, hashes owner-policy, inputs и каждого A3 source/artifact, clean checkout_before/after с точным SHA/tree, отсутствие missing/unsupported, штатный A3 check. Проверены сохранённые SQLite через read-only immutable соединения и Raw без изменения файлов; их содержимое совпало с result.json. Неизменяемый протокол SHA-256 fc13b9500427f371c7d27bbb6c447702daf5f9bed8dab81777c88a990174ea84, контракт e7931f4b900fb53a8d52acda329f0c43285445687eb3b64177fb9600745d6c85; hashes probe/owner приведены в исходном handoff. Seed131, Python 3.14.4, Linux 7.0.0-44-generic x86_64, glibc2.43. Baseline и candidate использовали один probe, service-probe-v11, одинаковые inputs, физическую длительность 210 с и расписание 40 команд после ready; профиль B здесь означает прежний A1.1, а не историческое обозначение сборки F1.

Машиночитаемая [сводка и реестр 39 запусков](ANIMA-A1.2.1-Qualification-Results.json) содержит SHA/tree, plan/receipt/artifact hashes, все 18 пар, точные значения и margins. В новом каталоге: inventory.json — полный первичный реестр с source hashes; commands.json/commands.csv — все 1517 записей 37×41, включая stop; runs.json — распределения и фазовые ресурсы; resource-comparison.csv — все 18 пар с абсолютными/относительными дельтами; gates.json —12 latency gates; reader.json — audit; source-and-timing.json — независимые вычисления и разложение времени; regression.json — все IDs/исходы/причины SKIP; handoff.json — финальная привязка документационного SHA. register.py, supplement.py и consolidate.py воспроизводят только офлайн-расчёт на сохранённых данных, не запускают workload.

Run IDs ordinary имеют форму a121-{old|new}-{128|512}-{0|8|32}-{1|2|3}-20261207. Во всех таблицах r — номер пары; B=old, C=new. Дополнительные IDs: a121-reader-20261207, a121-r08-20261207, a121-full-20261207. В таблицах не объединяются результаты других SHA.

### Все повторы команд и ресурсный gate

В каждом повторе 20 report и 20 status. p95 nearest rank —19-й из 20, затем медиана трёх отдельных p95, без pooling и исключения выбросов. Время due→reply включает ожидание и отправку. Числа ниже округлены только для чтения; gate рассчитан по исходным float.

| History | Backlog | r | Порядок | Report B, мс | Report C, мс | Status B, мс | Status C, мс |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 128 | 0 | 1 | B/C | 17.625 | 22.386 | 2.332 | 3.189 |
| 128 | 0 | 2 | C/B | 21.384 | 14.174 | 2.589 | 2.482 |
| 128 | 0 | 3 | B/C | 22.631 | 13.737 | 2.204 | 2.692 |
| 128 | 8 | 1 | B/C | 19.061 | 16.892 | 2.605 | 3.254 |
| 128 | 8 | 2 | C/B | 16.805 | 18.521 | 2.657 | 4.180 |
| 128 | 8 | 3 | B/C | 13.281 | 40.944 | 2.596 | 3.970 |
| 128 | 32 | 1 | B/C | 24.909 | 13.993 | 2.427 | 2.696 |
| 128 | 32 | 2 | C/B | 14.629 | 18.160 | 2.138 | 2.864 |
| 128 | 32 | 3 | B/C | 14.334 | 17.451 | 2.214 | 2.472 |
| 512 | 0 | 1 | B/C | 27.022 | 26.580 | 2.253 | 2.436 |
| 512 | 0 | 2 | C/B | 19.743 | 38.467 | 1.982 | 2.771 |
| 512 | 0 | 3 | B/C | 20.016 | 36.793 | 2.126 | 2.854 |
| 512 | 8 | 1 | B/C | 28.413 | 24.131 | 2.109 | 2.612 |
| 512 | 8 | 2 | C/B | 28.572 | 40.447 | 2.387 | 2.872 |
| 512 | 8 | 3 | B/C | 22.445 | 42.676 | 2.152 | 2.666 |
| 512 | 32 | 1 | B/C | 23.723 | 23.488 | 2.243 | 2.471 |
| 512 | 32 | 2 | C/B | 24.606 | 29.183 | 2.637 | 2.994 |
| 512 | 32 | 3 | B/C | 25.357 | 29.957 | 2.338 | 3.191 |

| History/backlog | Тип | Median B | Median C | Δ, мс | Δ/B, % | Предел, мс | Запас (+) / превышение (−), мс | Итог |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 128/0 | report | 21.384 | 14.174 | -7.210 | -33.717 | 25.661 | 11.487 | PASS |
| 128/0 | status | 2.332 | 2.692 | 0.360 | 15.449 | 3.332 | 0.640 | PASS |
| 128/8 | report | 16.805 | 18.521 | 1.716 | 10.213 | 20.166 | 1.645 | PASS |
| 128/8 | status | 2.605 | 3.970 | 1.365 | 52.408 | 3.605 | -0.365 | FAIL |
| 128/32 | report | 14.629 | 17.451 | 2.821 | 19.285 | 17.555 | 0.105 | PASS |
| 128/32 | status | 2.214 | 2.696 | 0.482 | 21.771 | 3.214 | 0.518 | PASS |
| 512/0 | report | 20.016 | 36.793 | 16.777 | 83.817 | 24.019 | -12.774 | FAIL |
| 512/0 | status | 2.126 | 2.771 | 0.646 | 30.369 | 3.126 | 0.354 | PASS |
| 512/8 | report | 28.413 | 40.447 | 12.034 | 42.354 | 34.095 | -6.351 | FAIL |
| 512/8 | status | 2.152 | 2.666 | 0.514 | 23.880 | 3.152 | 0.486 | PASS |
| 512/32 | report | 24.606 | 29.183 | 4.577 | 18.601 | 29.528 | 0.344 | PASS |
| 512/32 | status | 2.338 | 2.994 | 0.656 | 28.066 | 3.338 | 0.344 | PASS |

Все три причины AssertionError: status128/8 (+0,365234 мс над B+1), report512/0 (+12,773604 мс над 1,20B), report512/8 (+6,351437 мс над 1,20B). Остальные 9 latency gates PASS. Report 128/32 и 512/32 проходят с малым запасом 0,104574 и 0,344273 мс соответственно. Reader gates в AssertionError не внесли отрицательного слагаемого. Краткий preflight до новых публикаций не заменяет эту отрицательную квалификацию.

### CPU, RSS, startup, stop и рост хранилища по каждой паре

В ячейках B→C. CPU — фактический SELF worker, не CPU всего host; фон/команды — штатные раздельные counters. Startup включает создание процесса, recovery и wake. Stop — запись запроса→ответ STOPPED после state save и освобождения lock; это консервативная верхняя граница request→safe и shutdown. Phase-specific safe/exit есть только в audit. Рост — разность размеров файлов до startup и после exit, не накопительные logical writes и не SSD wear.

| H/Q/r | SELF CPU, мс | Фон CPU, мс | Команды CPU, мс | RSS, КиБ | Startup, мс | Stop upper, мс | Рост, Б |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 128/0/1 | 775.089→1057.862 | 235.938→396.476 | 179.356→197.659 | 34452.000→34832.000 | 274.671→372.444 | 8.673→9.838 | 22045.000→49089.000 |
| 128/0/2 | 807.033→1025.026 | 243.347→398.881 | 187.726→184.239 | 34244.000→34816.000 | 289.402→352.835 | 9.015→9.978 | 22808.000→49090.000 |
| 128/0/3 | 841.564→953.912 | 276.773→363.600 | 177.767→181.864 | 34444.000→34752.000 | 296.922→323.451 | 8.831→11.628 | 31765.000→48326.000 |
| 128/8/1 | 869.428→1062.060 | 270.681→400.276 | 198.296→213.036 | 34684.000→35096.000 | 334.431→376.488 | 9.623→11.575 | 45580.000→74432.000 |
| 128/8/2 | 884.020→1130.501 | 258.735→420.373 | 183.641→226.057 | 34448.000→34904.000 | 372.839→410.639 | 10.509→10.397 | 40721.000→75195.000 |
| 128/8/3 | 856.390→1095.827 | 243.272→431.727 | 171.165→219.483 | 34624.000→35132.000 | 374.243→361.944 | 9.658→13.522 | 39955.000→75195.000 |
| 128/32/1 | 1281.924→1134.340 | 295.865→349.521 | 226.470→189.467 | 34548.000→34984.000 | 743.532→576.167 | 9.923→12.046 | 62474.000→93125.000 |
| 128/32/2 | 977.061→1132.304 | 234.880→353.367 | 179.536→194.458 | 34652.000→35064.000 | 567.431→568.217 | 9.169→10.539 | 56086.000→93124.000 |
| 128/32/3 | 1000.521→1132.548 | 222.279→353.717 | 180.964→193.529 | 34640.000→35128.000 | 588.008→565.812 | 9.445→10.058 | 55321.000→93127.000 |
| 512/0/1 | 1007.235→1238.382 | 276.822→498.151 | 327.231→342.006 | 35300.000→35484.000 | 310.960→310.003 | 15.819→16.523 | 16419.000→41937.000 |
| 512/0/2 | 968.596→1252.015 | 272.136→490.615 | 299.586→342.850 | 35352.000→35592.000 | 305.292→319.074 | 14.406→16.792 | 20515.000→46033.000 |
| 512/0/3 | 955.558→1242.403 | 269.814→494.824 | 299.094→346.937 | 35240.000→35748.000 | 301.289→300.523 | 16.493→17.810 | 16419.000→41937.000 |
| 512/8/1 | 1171.411→1421.418 | 279.403→514.500 | 338.628→346.623 | 35376.000→35740.000 | 473.596→486.582 | 24.061→16.615 | 34331.000→76233.000 |
| 512/8/2 | 1342.907→1479.029 | 314.512→549.914 | 332.203→371.578 | 35088.000→35728.000 | 638.793→474.947 | 14.757→22.081 | 35092.000→65473.000 |
| 512/8/3 | 1163.040→1565.484 | 294.222→536.903 | 313.576→406.745 | 35216.000→35656.000 | 479.468→541.757 | 23.385→16.994 | 35095.000→73665.000 |
| 512/32/1 | 1712.945→2032.970 | 289.686→552.072 | 336.859→368.249 | 35364.000→35776.000 | 1070.799→1120.481 | 15.820→16.578 | 47129.000→97223.000 |
| 512/32/2 | 1829.837→2069.265 | 312.965→544.702 | 350.442→379.079 | 35364.000→35616.000 | 1150.898→1125.149 | 15.458→17.150 | 60183.000→93127.000 |
| 512/32/3 | 1792.407→2145.009 | 327.037→618.799 | 350.024→421.915 | 35256.000→35792.000 | 1104.142→1100.799 | 16.241→17.653 | 47895.000→91326.000 |

Полные min/median/p95/max report/status каждого повтора, файловый рост, фазовые CPU/wall/calls, абсолютные и относительные дельты остальных метрик находятся в машиночитаемой сводке и CSV. Для total CPU и размера хранилища отдельного относительного acceptance threshold протокол не устанавливает; увеличение публикуется, но не превращается в выдуманный FAIL или PASS. Разные полезные наблюдения означают различие фактической истории; одинаковый начальный 128/512 не означает одинаковое содержание к очередному report.

| Абсолютный gate | Max B | Max C | Δ | Δ/B, % | Предел | Запас C | Итог |
| --- | --- | --- | --- | --- | --- | --- | --- |
| startup_ms (ms) | 1150.898 | 1125.149 | -25.749 | -2.237 | 5000.000 | 3874.851 | PASS |
| stop_upper_ms (ms) | 24.061 | 22.081 | -1.980 | -8.227 | 500.000 | 477.919 | PASS |
| rss_KiB (KiB) | 35376.000 | 35792.000 | 416.000 | 1.176 | 262144.000 | 226352.000 | PASS |
| max_turn_ms (ms) | 48.535 | 73.829 | 25.295 | 52.117 | 100.000 | 26.171 | PASS |
| input_peak_bytes (bytes) | 50.000 | 50.000 | 0.000 | 0.000 | 65536.000 | 65486.000 | PASS |

Это максимумы 18 ordinary повторов каждой сборки, а не новый способ агрегации командного gate. Во всех ordinary CPU overshoot counter=0; max candidate turn73,829 мс<100. Наблюдаемый buffer peak50 Б не квалифицирует произвольный JSON. Retention≤512 подтверждается неизменёнными DiagnosticTrace/DiagnosticMetrics и их прошедшими тестами; owner probe не сохранял отдельный retained count на каждом отсчёте. Нет утверждения об абсолютном bytes/RSS cap из count cap.

### Reader, фоновые фазы и физический маршрут

| Объект | Отсчётов | Wall p95, мс | Предел / запас | CPU p95, мс | Предел / запас | Итог |
| --- | --- | --- | --- | --- | --- | --- |
| p0 | 42 | 0.174 | 5 / 4.826 | 0.172 | 2 / 1.828 | PASS |
| p1 | 42 | 0.074 | 5 / 4.926 | 0.073 | 2 / 1.927 | PASS |

По 42 отсчёта self/pinned, минимум 30 выполнен. Baseline этих новых readers не имеет: относительное изменение неприменимо. Фаза process_read включает read, parse, normalization и observer overhead; audit нельзя подставлять в ordinary matched latency.84 samples независимо сверены с числовыми stat-полями, CPU пересчитан по ticks/HZ/monotonic, RSS по страницам. Это общий OS kernel counter, не независимый аппаратный датчик. CLK_TCK100, page4096. Изменения counters/времени и недоступность отдельно проверены fixtures.

| Фаза audit | Calls | CPU, мс | Wall, мс |
| --- | --- | --- | --- |
| admission | 83 | 31.005 | 39.745 |
| delivery | 227 | 296.490 | 353.027 |
| process_admission | 11 | 14.912 | 30.001 |
| process_read | 84 | 6.238 | 6.325 |
| read | 84 | 7.969 | 8.072 |
| telemetry_read | 42 | 11.718 | 11.777 |

Audit: SELF CPU 975.014 мс, фон 368.332 мс, команды 196.059 мс; их сумма не обязана равняться SELF, включающему startup/shutdown/ожидание/служебную работу. Для 531 наблюдаемой фоновой операции проверены prior used<100 мс и overshoot≤стоимости последней операции, включая смену ключа окна. Максимум окна 21.649 мс, запас 78.351 мс, overshoot0. Max turn24.363 мс. Safe stop0.008 мс, shutdown→exit9.350 мс; это один instrumented случай, не p95 всей системы. У ordinary есть только агрегированные counters, а не 531-подобная трасса каждого случая.

Backlog0/8/32 был заранее admitted и полностью доставлен штатным startup/wake drain (лимит 32), до новых source publications; это не service delivery. Во всех 37 measurement cases после stop pending0, uncertain пуст, все Core IDs имеют forwarded receipt, Raw/ledger содержат согласованные IDs без дубликатов, identity совпадает с seed, state sleeping. В audit17 Core events/17 receipts:6 host и 11 A1.2. Проверены source_ref, producer_ref, occurrence_id, exact observation payload и Belief evidence/value/revision. Все 18 ordinary candidates также имеют coverage11; sender/ответы полностью совпадают:40 успешных команд+stop без пропуска/дубликата.

Физический initial fill в reader достиг 11 свойств за 200.012279 с при пределе 210 с (запас 9.987721 с). Слоты фактически 60,009/65,009/70,009/75,009/125,010/130,010/135,010/140,010/190,012/195,012/200,012 с. Метки received_at совмещены с ready через сохранённую пару UTC/monotonic, точность исходного tick порядка 1 мс.190 с из детерминированного теста не выдаётся за живое измерение: post-admit timestamps и дискретный poll сдвинули rolling-expiry на следующий poll. Это укладывается в утверждённые 210 с; reopen не подчиняется данному пределу. Проверены rolling4 new и 6 joint, один new за poll, отсутствие новых A1.2 admissions до конца hold; прежние host-свойства A1.1 сохраняют свою политику; публикации runtime.pending_band сверены с journal/receipts на момент admission. После снятия перегрузки старый high не выдаётся за текущий.

### Содержательная матрица P-01–P-11

PASS ниже ограничен явно описанными fixtures/сценариями, а не произвольной физической средой. Источники: полный a121-full-20261207 (включая 34 process tests), a121-reader-20261207, все 36 ordinary; ранее сохранённые a121-target-20261207 и a121-boundaries-20261207 — дополнительная целевая проверка, не новые прогоны регистрации.

| ID | Статус | Источник / границы |
| --- | --- | --- |
| P-01 | PASS | Exact arithmetic, ticks/pages, warmup, invalid intervals;84 физических samples и fixtures. >100% одного ядра не ошибочно ограничивается. |
| P-02 | PASS в целевой области | Pin/incarnation/metadata negatives, permission/ENOENT/ESRCH, живой descriptor, reopen; без автоматического следования PID. Массовый реальный PID churn не проводился. |
| P-03 | PASS | Authority/clock/identity negatives и replay; независимая сверка всех 37 конечных Raw/Belief/ledger/receipt наборов, без смены event ID. |
| P-04 | PASS в проверенных сценариях | Rolling4/6 и hold физически проверены;120/240/300 с, clock rollback и reopen — fixtures.210 с не квалифицируют длительный age240/freshness300 профиль. |
| P-05 | PASS в целевой области | Pending0/1/7/8/32 и no-admission≥8 — boundaries/fixtures; физический drain и pending0 после stop; publication bands сверены с journal. |
| P-06 | PASS в initial-сценарии | 11/11 физических свойств к 200,012 с≤210; fair order и bounded maps в fixtures. Иные reopen/mixed coverage отдельно, без обещания 210 с. |
| P-07 | PASS в целевой области | Все stop/state/lock/exit корректны; test_service_sigkill_preserves_committed_sources и reopen/old-incarnation tests PASS. Не утверждается произвольный power-loss или SIGKILL в каждой инструкции. |
| P-08 | PASS в целевой области | OS и telemetry различены; known/unknown/last_known/stale, NOT_CONFIGURED и pending band проверены существующими API/fixtures, без full snapshot на status. |
| P-09 | PASS в целевой области | Fixed paths/read≤4096 и payload≤1024, private pin/strict JSON/symlink/FIFO, privacy tests PASS. Исходные comm/cmdline/environ в новые материалы не переносились. |
| P-10 | FAIL | Reader2/2 PASS; абсолютные CPU/wall/RSS/startup/stop gates проходят в измеренной области; report/status9/12 PASS,3/12 FAIL. Пределы не пересмотрены. |
| P-11 | PASS | Отдельный R-08 PASS,3966PASS/0FAIL/0ERROR/38SKIP;3970 прежних IDs и исходы/причины SKIP сохранены,34 новых PASS. |

### R-08 и полная регрессия

Отдельный a121-r08-20261207: FUNCTIONAL_GATE_PASS, p50/p95/p99=6,492/9,079/11,318 мс, peak SELF RSS34404 КиБ, identity_reopen=true, event_index_complete=true, source_links=ALL_ACCOUNTED, model_calls0. R-08 p95<100 мс и RSS<256 МиБ выполнены с запасом 90,921 мс и 227740 КиБ. Поле native performance_status=MEASURED_NOT_SLO_GATED сохранено; интерпретация принятого R-08 порога не переписывает JSON runner.

Полный a121-full-20261207: **3966PASS /0FAIL /0ERROR /38SKIP**,4004 фактически исполненных testcase IDs, JUnit suite503,836 с. Принятый A1.1 a11-full-20261207T095322Z:3932PASS/38SKIP,3970 IDs,528,087 с. Не отсутствует ни один прежний ID; исходы и причины SKIP неизменны. Все 34 новых случая tests.test_process_observation — PASS, не только collected. Время не используется как отдельный сравнительный performance verdict.38SKIP:31 с причиной desktop unavailable,6 Desktop unavailable,1 Tk display unavailable. Headless-условия объясняют SKIP, они не считаются PASS и не квалифицируют desktop/Tk. Поимённые outcomes/durations/skip reasons сохранены в regression.json; новые IDs — также в машиночитаемой сводке.

### Что объяснено, что остаётся UNKNOWN

**Подтверждённые факты.** Reader p95 намного ниже своих пределов; простое чтение двух stat не является установленной причиной командного FAIL. Новые источники добавляют admissions, dispatcher/Raw processing и историю; стоимость фона и total SELF выросла, что показано по всем парам. _user_input вызывает _ensure_recovered, а тот выполняет bounded Core drain даже после первой recovery. _ensure_legacy_written в dispatcher и admission guard читают Raw; F1.2 устраняет повторную association materialization, но не все чтения и SHA-проверки. Это действующий механизм GAP-13, а не новый вывод об абсолютной причине каждого выброса.

Счётчики доказывают одну foreground delivery между соседними пустыми pending snapshots вокруг report 37 в a121-new-512-8-3-20261207: publications выросли на 1 больше service processed. Она входит в command CPU, не в background phases.delivery. Поэтому общий фоновой 100 мс gate не означает, что каждая доставка в foreground заряжена background budget. Startup/shutdown drains также отдельны. Число delivered вне service по конечным counters само по себе не отделяет foreground от shutdown.

Status 128/8: p95 write→reply B=1,053/1,030/1,013 мс, C=1,698/2,060/2,055; due→write B=1,721/1,724/1,659, C=1,606/1,720/1,991. Report512/0 write→reply B=26,076/18,704/19,014, C=25,581/37,506/35,873;512/8 B=27,343/27,468/21,453, C=22,957/39,397/41,621. Это отдельные marginal p95, их нельзя складывать или вычитать как точное разложение p95 общей задержки. Все raw времена отправки/ответа в commands.csv.

**Вероятные механизмы, но не установленная причинная доля.** Рост фактической Raw history и совпадение foreground report с доставкой источника способны увеличить CPU/wall; новое bounded pending/telemetry чтение может увеличить status cost. Данных о длительности конкретного метода, SQL и полных Raw reads на каждой команде нет. Дельта commands_seconds между соседними status включает предыдущий status+report, а для последнего report ещё stop; не выдаётся за чистый report CPU. Диагностический контроль одинакового фактического pre-report Raw/Memory в owner-серию не вошёл; raw_before_count/bytes восстановлены из положения report event, но не заменяют такой контроль.

**UNKNOWN.** Нельзя объявить GAP-13 либо самостоятельный дефект A1.2 единственной причиной всех трёх FAIL. Например, report 244,404 мс (new128/8/r3, due45,5 с) предшествует разрешению новых A1.2 publications на 60 с; его нельзя объяснять новой committed A1.2 записью. Он сохранён, а не исключён. Температура, CPU frequency/governor, host load, disk I/O wait и внешние незарегистрированные процессы во времени не измерялись. Между 39 интервалами и зарегистрированными c111 A2 inference intervals пересечений нет; это не доказательство отсутствия всей прочей host-нагрузки.

Порядок B/C в r1/r3 и C/B в r2 уменьшает один фиксированный bias, но не рандомизирует host drift. В 512/0 и 512/8 C первого повтора близок/быстрее B, C второго и третьего хуже, несмотря на разные позиции запуска. Это не подтверждает простую причину «второй запуск медленнее». Три повтора и разброс не позволяют установить статистическую/термальную причинность; ни один результат не отбрасывается. Полной per-operation wall-vs-CPU трассы ordinary нет, так что разницу wall и SELF нельзя автоматически назвать I/O либо ожиданием CPU.

### Варианты решения владельца

| Вариант | Ожидаемая польза | Риск / стоимость |
| --- | --- | --- |
| Ограниченная приёмка нынешнего SHA с сохранённым FAIL | Использование корректного CPU/RAM/process маршрута в испытанной области без изменения кода | Только решение владельца; три latency FAIL и малый запас других групп сохраняются. Расширение числа источников пока не обосновано |
| Узкая диагностика перед исправлением — рекомендуемый следующий технический шаг при требовании PASS | Короткие отдельно разрешённые замеры report/status, foreground dispatch, Raw/hash/SQL и контроль одинакового содержимого позволят проверить причинную гипотезу | Новое задание; инструментирование влияет на timing, поэтому не заменит ordinary qualification. Повтор одной matched группы:6×210 с≈21 мин плюс подготовка, не выполнять автоматически |
| Исправить локальную избыточную работу, если диагностика подтвердит её | Может уменьшить status или повторные чтения без пересмотра semantics | Пока нет подтверждённого дефекта/достаточного эффекта; нужна новая точная реализация, targeted tests, matched gate и regression, не только новый удачный повтор |
| Перенести вопрос масштабирования в отдельный GAP-13 пакет | Может устранить рост стоимости доставки/отчётов при больших потоках | Более широкий scope и integrity/recovery риск; архитектура/criteria требуют отдельного решения, не часть регистрации |
| Сохранить экспериментальный статус и отложить расширение | Нет новой стоимости и риска реализации | Практическая приёмка/расширение остаются блокированы до решения владельца |

Изменение расписания admissions/foreground drain имеет контрактные риски fairness, freshness, recovery и задержки очереди; не предлагается как автоматическая «оптимизация». Отсечение выбросов, пересмотр порогов либо повтор серии ради PASS исключены. Если владелец выберет изменение кода, стоимость полной сопоставимой матрицы остаётся порядка 135–150 мин плюс анализ; нельзя переносить старые PASS на новый SHA без обоснования области. В этом задании новые планы/испытания и оптимизация не начинались.

### Итог и ограничения регистрации

Критерии P-01–P-09 и P-11 подтверждена в описанной области; P-10 FAIL по трём latency gates, reader gates PASS. Никакого автоматического A1.2.1_ACCEPTED нет. Приёмка A1.1_ACCEPTED_SCOPED, его A1.1_PARTIAL_ACCEPTANCE_GATE_FAILED и UNKNOWN причины остаются неизменными. GAP-11–13 OPEN; результаты C0/R1, F1 и первичные Evidence сохраняются. Непроверенные области: долгосрочная устойчивость, произвольные процессы/нагрузки, namespace/контейнеры, desktop/Tk, аппаратная переносимость и произвольный power-loss. Универсальный предел RAM из retention/payload не выводится.

Проверки регистрации: 27 documentation tests PASS (9,53 с); scripts/check.sh PASS — 278 страниц, 2253 локальные ссылки, синтаксис 516 Python / 3 JSON / 21 Bash; update_docs.py --check и git diff --check PASS. Runtime/tests/scripts/config subtrees идентичны implementation SHA. Полная серия повторно не запускалась: изменения ограничены документацией и производными расчётами. После коммита обязательные статические проверки повторяются; их журналы и финальная Git-привязка сохраняются в handoff.json нового каталога Evidence. Коммит содержит только отчёт, машиночитаемую производную сводку и текущие статусные ссылки. Испытанная реализация остаётся 8a1b2c0; документационный SHA её не заменяет. После регистрации работа остановлена на READY_FOR_OWNER_REVIEW, без оптимизации и следующих этапов.

## Диагностика A1.2.1-D1

07.12.2026 подготовлен [отдельный отчёт D1](ANIMA-A1.2.1-D1-Resource-Diagnostics-Report-RU.md): **A1.2.1_D1_READY_FOR_OWNER_REVIEW**. Измерен вклад внешнего приёмника и отдельных компонентов; причины report tails полностью не установлены. Предложены16 новых физических планов, **NOT_RUN**, только после решения владельца. Исторический A1.2.1_PARTIAL_RESOURCE_GATE_FAILED, P-10 FAIL и GAP-11–13 OPEN неизменны. Реализация и утверждённые критерии не менялись.
