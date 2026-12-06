# F1.5 — протокол длительной устойчивости headless-сервиса, редакция 2

Дата: 06.12.2026. **APPROVED_REVISION_2 / F1.5_PROTOCOL_V2_APPROVED.** Явным решением владельца утверждён протокол с уточнением latency до исполнения нового пилота. Разрешён 60-секундный пилот; при положительном исходе — подготовка и передача владельцу двухчасового плана, без его исполнения агентом. **2 ч и 24 ч — NOT_RUN**; суточный запуск требует отдельного решения после разбора двухчасового. [Отчёт подготовки](../RESEARCH/ANIMA-F1.5-Endurance-Readiness-Report-RU.md) содержит результаты пилота и идентичность средств измерения.

## 1. Основа и профиль

Документационная основа — 83a1a327e4a4705859cd556f62e3fab275060cfa, принятый runtime — d0ff3fae8beb7f1dd7d9004d668fec8b21bdb6f5, **F1.4.1-R2_ACCEPTED_SCOPED**. [§6 протокола R2](ANIMA-F1.4-Verification-Plan-RU.md) и [операционный контракт](../system/service-lifecycle.md) сохраняются; критерии ниже относятся к F1.5, а не пересчитывают приёмку R2. Связь с восстановлением и длительностью — в [общем плане F1](../ROADMAP/ANIMA-F1-Implementation-Plan-RU.md#7-пакет-восстановление-и-допуск-к-длительности).

Минимальный основной профиль **T**, тот же trusted fixture tests.test_core_p2c_runtime._registries / _event, который использовался в R2. Один однопоточный service owner, enable_event_retrieval=True, пустой goal_actions, без LLM, tools, auto_core и Sleep. Не регистрируются новые источники. Синтетические observations admitted **до** запуска измеряемого процесса; затем producer завершён. Обычные reports не являются Core источниками.

B — прежняя обычная no-LLM release-композиция, в которой outbox обычно пуст. Длительный B с одними reports/status подтвердил бы ожидание, команды, сохранение и reopen, но не активное фоновое обслуживание. Поэтому выбран T с backlog128. Это профиль принятого R2, а не смесь B с experimental Sleep C0/R1-A.

**Ограничение T:** outbox работает в начале прогона; дальнейшее ожидание пустой очереди не доказывает непрерывную доставку два часа. Startup drain, service и foreground/shutdown drains учитываются отдельно. Требуются ready_pending>0, service_processed>0 и независимые receipts. Если всё доставлено startup, сценарий не доказывает фоновую доставку и не проходит F15-AC02. Непрерывные новые поступления требуют отдельного controlled-ingress сценария, ownership и собственного oracle; здесь он не реализуется.

## 2. Данные и расписание двух часов

Fresh независимый экземпляр, seed131, один stream. Начальная Raw-история — 128 событий: wake,126 reports R2,sleep. Затем заранее admitted 128 T observations с уникальными occurrence IDs и прежними SourceRegistration/PropertyRule. Все параметры и фактические ID сохраняются до service startup. Корпус F1.5 — 192 детерминированных коротких reports; полный текст и hashes в Evidence. Лимиты report4096 chars/frame65536 bytes унаследованы из R2; фактические кадры намного меньше. Рабочие пользовательские данные не используются.

Нулевое время — получение ready родителем; native ready timestamp процесса также сохраняется. Горизонт — 7200 секунд **живого сервиса после ready**. Setup/startup/readback/reopen вне этого интервала, но их затраты публикуются отдельно.

| Каждые300с, блок k=0…23 | Действие |
| --- | --- |
| +5,+255с | status (2 команды) |
| +45,+75,+105,+135,+165,+195с | report (6 команд) |
| +225с | burst двух reports, обе offered без ожидания ответа |
| 7200с | control stop; затем independent readback и отдельный reopen/stop |

Итого **192 reports +48 status =240 рабочих команд**, затем один stop. Даже в burst сохраняются оба ID, due, начало/завершение записи и ответ. Если очередь не пуста в конце горизонта, фиксируется незавершённая работа/FAIL; stop не означает завершение оставшихся команд. Нельзя сдвигать due вслед за ack или исключать отставшие команды.

При штатном результате Raw:128+128 observations+192 reports+wake/sleep=**450**; после отдельного reopen/wake/sleep — **452**. Оба значения ниже512 начальных событий прежней квалификации, хотя это не доказывает монотонную performance-гарантию. GAP-13 остаётся OPEN; повышение темпа, текста или суточный прогон с прежним темпом требуют отдельного решения о росте истории.

## 3. Учёт и измерительные границы

- **Proposed** — frozen schedule; **offered** — наступившая due-команда; **written** — полностью записанный кадр; **accepted** — положительный ответ. Write не доказывает acceptance. **Completed** — accepted плюс подтверждённые после stop IDs/содержание/finalized ledger. Неотвеченные written IDs при отказе — uncertain. Stop и lifecycle отдельно.
- Latency due→ответ включает очередь/задержку producer; first-write→ответ публикуется отдельно. Schedule lag=first-write−due. FIFO связывает ответы с внешними request IDs без добавления полей в публичный JSON-протокол. Внешний request ID не Event ID.
- Окна300с от ready; все samples,n,p50/p95/p99/max,min/max. Percentile nearest-rank ceil(q*n)−1, как в R2. При10samples p95 равен максимуму и не оценивает редкий хвост. Пустое/неполное окно явно маркируется; нулевой latency из отсутствия данных запрещён. R2 matched median3p95 сохраняется своим историческим gate, а не заменяется F1.5.
- Child SELF CPU/RSS через /proc раз в1с; CLOCK_TCK фиксируется. Native status разделяет CPU background units, команд и прочий SELF; peak дополнительно ru_maxrss. Родитель, seed и reopen — отдельные процессы, не service SELF. Observer I/O входит в child стоимость.
- Observer пишет JSONL потоково, без полной истории в RAM. Никакого Runtime.snapshot/Raw scan/index sync ради heartbeat. Раз в5с parent делает read-only outbox read и file stat; DB snapshots только после завершения writer. Это измеренная композиция с observer, без утверждения нулевых overhead.
- Ready pending/receipt IDs, native service processed, terminal counters и все final pending/receipt/disposition IDs обязательны. Первые reports после30с допуска backlog; проверить, что очередь опустела до первого report. Иначе сохранить FAIL и реальную attribution, не приписывать foreground drain сервису.
- Live storage — все обычные файлы instance: Raw, SQLite/индексы/state/служебные файлы, WAL/SHM/journal при наличии. Measurement logs и закрытые snapshots — отдельные суммы. Logical bytes не равны allocation/write_bytes/износу SSD. Raw bytes/count и оконный рост storage публикуются; полезное накопление не объявляется утечкой.
- Retention trace/timings через native APIs при stop/reopen: limit512,counters,evictions. Count cap не bytes cap. Восемь AC05 замеров R2 не задают универсального graph limit произвольного JSON.

## 4. Утверждённые критерии, редакция 2

**Решение владельца от 06.12.2026:** F15-AC01–09 утверждены как протокол, а не как приёмка результатов. Исторический draft v1 и его hash сохранены в Git/Evidence. Изменён только latency-критерий F15-AC05; остальные численные пределы сохранены. Наблюдение прежнего пилота110,454180ms против прежних100ms остаётся отрицательным наблюдением того проекта и не пересчитывается в PASS. Новые protocol/criteria/corpus/schedule/adapter hashes фиксируются до нового исполнения.

| ID | Утверждённый критерий | Источник / обоснование |
| --- | --- | --- |
| F15-AC01 |7200с после ready; proposed/offered/written/accepted/completed240; unexpected errors0,uncertain0; stop отдельно | Новый duration/accounting gate; COMPLETED не заменяет фактический успех |
| F15-AC02 |Ready pending>0,service processed>0; initial128 исчерпаны≤30с после ready до первого report; final pending0,128receipts |30с из R2 на новом горизонте; startup работа отдельно |
| F15-AC03 |Unit≤1,turn≤8,deadline100ms,BG CPU100ms/1s; next admission запрещён при исчерпании, overshoot≤последней полной unit | R2 cooperative policy; CPU команд отдельно; текущая unit завершается согласованно |
| F15-AC04 |Idle10s окна без command/BG доставки: SELF≤1% ядра; каждое300s окно SELF≤2%; peak RSS≤256MiB; retained≤512 на коллекцию |1%/256MiB/512 из R2;10s/300s/2% — новые предложения. Sparse workload, не hard governor |
| F15-AC05 |Первая status с due=ready+5с: due→reply≤200ms. Для всех команд с due≥ready+30с: p95≤100ms в каждом300s окне. Каждая команда≤500ms; schedule lag≤250ms | Первое окно: отдельно p95 eligible-команд после границы30с и p95 всего окна, без исключения samples. Первый status не входит только в eligible p95; во всех последующих окнах учитываются все10команд. Это утверждённое решение до нового запуска, не изменение R2 |
| F15-AC06 |Каждый normal startup/reopen/shutdown≤5с, request→safe stop≤500ms; saved state,lock release,exit0 отдельно | Числа R2 на новом горизонте; один stop не p95 независимых повторов |
| F15-AC07 |Нет потерь/дубликатов accepted IDs; exact payload,finalized ledger,identity,authority,Memory sources; существующие данные неизменны после reopen | Семантика R2; expected+2 lifecycle events/session+1; uncertain не retry автоматически |
| F15-AC08 |Live growth≤32MiB,absolute≤64MiB; measurement logs≤32MiB; snapshots отдельно | Новые finite452-event safety/envelope предложения, не закон масштабирования |
| F15-AC09 |Полны тайминг,IDs,ошибки,sample gaps,process ownership,source/input/plan hashes,A2/A3; отрицательные результаты сохранены | Evidence contract; CONSISTENT не заменяет остальных gates |

CPU относится к одному процессу, не host в целом. Публиковать drift первых/последних nonempty окон, min/max,RSS/storage series. Не доказывать утечку или математическую ограниченность конечным наклоном RSS. Не менять gates после результатов ради PASS.

## 5. Остановка и частичные результаты

Перед запуском: существующий scratch parent вне Evidence,fresh instance; MemAvailable≥2GiB,diskfree≥max(2GiB,20%). Только эти data/scratch и новый run directory. A2 resources={} не ограничивает OS ресурсы. Существующие ResourceCheck/path/symlink guards сохраняются.

Утверждённый2ч envelope: seed≤20с; startup/reopen≤5с; живой горизонт7200с; stop/readback/reopen запас60с; A2 hard timeout **7300с,grace3с** для самостоятельного исполнения владельцем. Timeout не меняет startup/shutdown/command gates. При resource shortage, storage выше envelope, unexpected failure, потерянном ack/ID, command>500ms или lag>250ms прекратить допуск команд, записать stop и partial results. Недостаточная длительность — INTERRUPTED/FAIL.

Порядок остановки owned worker: control stop при доступном конечном канале; иначе SIGTERM сохранённому Popen PID,grace3с,затем SIGKILL только этому PID при необходимости. UID/PID/start ticks фиксируются; чужие процессы не затрагиваются. Request,safe point,saved state,lock release,terminal message,exit различаются. Forced termination не normal shutdown. Нельзя повторять known faulty unit через cleanup. Адаптер append/flush пишет journals/result в finally; A2 сохраняет stdout/stderr/terminal и при missing producer artifacts. Это не обещание power-loss/fsync durability всего набора.

До reopen после любой остановки: закрытый snapshot/hash inventory/readback. Partial/FAILED instance не переписывается; reopen отдельным этапом после сохранения предыдущего snapshot. Pending/uncertain отдельно. Нарушение integrity локализовать без исправления runtime в этом задании.

## 6. Допуск к двум часам и переход к суткам

**Утверждённый порядок:** выполнить новый60с пилот на fresh T history128/backlog128: status+5с, проверка pending0 к+30с,report+45с,stop+60с,independent readback/reopen. Ожидаются32startup receipts и96service deliveries. Для двух команд публиковать отдельные due/write/reply samples; formal300s windows NOT_RUN. При отрицательном результате остановиться, gates не менять. При положительном результате подготовить immutable7200с план со192reports/48status на свежем T, exact SHA и frozen inputs; проверить без исполнения и предоставить **одну команду владельцу**. Агент не запускает2ч. Для текущего пилота wall budget90с включает seed/imports/startup/60с/reopen; длительность60с прямо задана владельцем и обосновывает организационный диапазон60–120с регламента.

**Заранее предлагаемые условия допуска к24ч:**

1. Все первичные2ч результаты зарегистрированы; утверждённые F15-AC01–09 PASS,A2 exit0,A3 CONSISTENT/authoritative,no missing/unsupported; anomalies/sample gaps разобраны. Partial/FAIL не дают автоматического допуска.
2. Stop/reopen/identity/IDs/provenance/ledger/storage/retention подтверждены; нет неразобранного роста CPU/RSS/storage/pending. Оценены observer overhead и host interruptions.
3. Отдельное решение владельца и frozen план24ч. Минимальный предлагаемый вариант сохраняет **тот же суммарный192-report корпус/≤452Raw**, растягивая расписание в12раз. Это длительность при редких командах, не24ч прежнего темпа. Latency только для nonempty окон; пустое окно не PASS.
4. Прежние runtime caps; новый предлагаемый measurement-log budget≤384MiB (12×2ч), отдельный instance/Evidence/Run ID. Размер логов2ч должен подтвердить достаточность до утверждения.24ч при прежнем темпе2304reports требуют отдельной размерной оценки GAP-13 и критериев **до** запуска.

GAP-11–13 OPEN. F1.3b_RESEARCH_COMPLETED_IMPLEMENTATION_DEFERRED,C0 AC-06 FAIL,R1-A Sleep AC-06 NOT_RUN,Sleep8МиБ NOT_RUN сохраняются. Desktop/Tk,LLM,новые источники,рабочие данные,M/A/C,F1.6 вне scope.

## 7. Точное правило latency и пилотного checkpoint

Eligibility определяется frozen due относительно исходного ready, а не фактическим временем записи/ответа. В первом полном300s окне total n10,eligible n9; далее n10/n10. Первый status (due5с) отдельно≤200ms; первое eligible событие full schedule due45с. Percentile nearest-rank не изменён. Пилот60с не содержит полного300s окна, поэтому только два индивидуальных результата и NOT_RUN formal windows.

Pending0 к30с доказывается read-only проверкой после первого native IDLE и отдельным checkpoint вблизи границы, завершённым не позже ready+30с. Плановое начало checkpoint29,9с; публиковать фактические начало/конец, IDs/receipts. Это проверка «к30с», не подмена timestamp на ровно30с. При задержке checkpoint за границу сохранить фактическое отклонение; новые producer admissions после seed запрещены.

Артефакты учитываются одинаково для пилота и2ч: live instance отдельно; measurement files в artifacts кроме snapshot-* отдельно; runtime allocation/статистика storage берутся из samples и закрытых snapshots, а не объявляются непрерывным physical I/O measurement. Native phase CPU и /proc SELF имеют явные различные границы. Полный2ч gate исполняется и регистрируется только на самостоятельном запуске.
