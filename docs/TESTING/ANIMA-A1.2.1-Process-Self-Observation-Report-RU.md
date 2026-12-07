# A1.2.1 · Ограниченное восприятие процессов и собственного состояния

**A1.2.1_PARTIAL_AWAITING_OWNER_RUNS**, 07.12.2026. Реализованы пакеты I-01–I-06. Целевые проверки и короткий preflight прошли. Полная квалификация, R-08 и регрессия подготовлены в 39 immutable plans и остаются NOT_RUN.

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
