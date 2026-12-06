# F1.5 — подготовка испытаний длительной устойчивости

**Launcher R1,06.12.2026:** исправлена ошибка предварительного создания output directories;[правильная команда владельцу](#93-исправленная-команда-владельцу). Run f15-owner2h-t-20261206T164648Z и план сохранены,PREPARED/NOT_RUN;после --check artifacts/steps пусты. Исторический launcher раздела8.4 не использовать. Runtime/A2/protocol неизменны.

**Текущий статус, 06.12.2026: F1.5_PILOT60_PASS_AWAITING_OWNER_2H_RUN.** [Утверждённая редакция2 и пилот60с](#8-утверждённая-редакция-2-пилот-60-с-и-передача-7200-с--06122026). Status109,341ms≤200/report39,399ms≤100;32startup+96service,pending0до30с,A2/A3 CONSISTENT. План7200с проверен без исполнения;команда в разделе8.4. Записи ниже до раздела8 сохраняют прежний draft/отрицательное наблюдение,не текущий запрет передачи.2ч/24ч NOT_RUN.

Дата: 06.12.2026. **F1.5_PREPARATION_READY_FOR_OWNER_REVIEW** — подготовка и короткий пилот зарегистрированы; **допуск к2ч не предоставлен**. [Проект протокола](../TESTING/ANIMA-F1.5-Endurance-Verification-Plan-RU.md) требует утверждения и решения по latency-наблюдению. **2ч/24ч NOT_RUN**; длительная устойчивость не подтверждена.

## 1. Основа и профиль

Ветка codex/anima-f1-5-endurance-readiness создана от **83a1a327e4a4705859cd556f62e3fab275060cfa** без незакоммиченных изменений. Принят runtime **d0ff3fae8beb7f1dd7d9004d668fec8b21bdb6f5**, F1.4.1-R2_ACCEPTED_SCOPED. Subtrees anima/tests/config/scripts/labs исходной ветки и runtime совпали; пилоты выполнялись в чистом worktree /home/vanko/Projects/ANIMA-F1.4-R2-d0ff3fa-20261206T123056Z. Runtime результаты не приписываются документационному SHA.

Изучены AGENTS.md, [регламент](../development.md#организация-испытаний), [Verification](../verification.md), [план F1](../ROADMAP/ANIMA-F1-Implementation-Plan-RU.md), [service contract](../system/service-lifecycle.md), [§6 R2](../TESTING/ANIMA-F1.4-Verification-Plan-RU.md) и [приёмка R2](../TESTING/ANIMA-F1.4-Service-Lifecycle-Report-RU.md#15-решение-владельца). R2 критерии/149планов/восемь AC05 замеров/3910PASS и38SKIP сохранены, не пересчитаны и не повторены.

Минимальный **T** — прежние trusted registry/fixture, один owner, заранее admitted backlog128. B с пустым outbox проверил бы только ожидание/команды; T добавляет background delivery. В normal startup доставил32, service96, foreground/shutdown не получают credit за96. Outbox пуст после начального участка: последующее ожидание не доказывает непрерывных поступлений. Continuous-ingress требует отдельного согласуемого сценария/ownership, здесь он не реализуется.

## 2. Средства, методика и идентичность

scripts.run_core_endurance_gate проверяет последовательные Core door-goal episodes/restarts/noise/blocked scheduler, а не живой wall-clock FDControl service; другой goal/capability profile не заменяет F1.5. R2 service-probe-v11 поддерживает seed/короткие idle/commands/burst/backlog, но не timed endurance и накапливает marks в списке.

Переиспользованы A2/A3, exact service, trusted factory и **seed subprocess неизменного V11**. Внешний endurance-pilot-v2.py: существующий core_factory/observer hook, настоящий FDControl, bounded pipe I/O, FIFO IDs, потоковые JSONL, independent SQL/Raw readback и закрытые snapshots. Runtime/V11/config/tests не менялись; универсальный runner не создавался. Адаптер ограничен PILOT_ONLY и≤40с; готовой2h команды пока нет.

Evidence: **/home/vanko/ANIMA-Evidence/development-sources/F1.5-Readiness-20261206T160937Z/**. Scratch: /home/vanko/ANIMA-Test-Scratch/F1.5-Readiness-20261206T160937Z/, fresh instance на каждый повтор вне Evidence. CPython3.14.4/Linux,seed131; окружение/UID/PID/PGID/start ticks сохранены. RAM/disk preflight PASS, доступные bytes в preflight-state.json. Parent/seed/reopen не входят в service SELF. /proc sampling1с,outbox/file stat5с; стоимость observer включена в child. Heartbeat не вызывает Raw scans/Runtime.snapshot/index sync.

| Frozen материал | SHA256 |
| --- | --- |
| Рабочий adapter v2 |48a05c05a6742e98c1b44cf09bef0d2b444fb9178a864f3d285a2ba7e30cce4b |
| Методика v1 |5311233bea342727cb8d302ccc3193afcdf8f7c94c2c9e68f798c07fe4ff909b |
| Предварительные критерии v1 |0adfb934e2bf61fb0b46c53412fa8227576a2edebef1db3ff51a3cdae11017f8 |
| Расписание2ч |d1802c0aad418764343d27bc0d81d493bc8979676dc0ff156743fd2ebe332c41 |
| Корпус192reports |f452877061bc2a72b62417535a4c65071f55e000398d0461042c0c6e21472146 |
| V11 seed |a3258b2623677d754f893b2d3cef60cb426fc52fa182f3bdb828316cef44b273 |

Pilot-freeze.json и pilot-plan-revision-v2/v3.json фиксируют изменения/hash/configs/immutable plans до исполнения. Report120 UTF-8 bytes,wire146 bytes сLF. Предлагаемая2ч нагрузка:128Raw+128admitted+192reports+две lifecycle пары=452Raw после reopen. Это finite профиль, не гарантия произвольного роста.

## 3. Inventory и сохранённые отрицательные результаты

Все IDs ниже имеют суффикс **20261206T160937Z**; первичные данные в /home/vanko/ANIMA-Evidence/runs/RunID/. Предыдущие планы/результаты не переписаны.

| Run ID без суффикса | A2 /step exit | A3 | Результат |
| --- | --- | --- | --- |
| f15-pilot-normal |PREPARED/NOT_RUN |NOT_RUN | Замещён до исполнения |
| f15-pilot-partial-failure |COMPLETED/0 |INCONSISTENT,authoritative=false | Expected FRAME_TIMEOUT/actor1; readback/reopen PASS; не объявлены32producer files |
| f15-pilot-v2-normal |PREPARED/NOT_RUN |NOT_RUN | Не исполнялся, сохранён |
| f15-pilot-v2-partial-failure |FAILED/1 |INCOMPLETE,authoritative=false | Expected FRAME_TIMEOUT; adapter v1 отказал на пустом snapshot dir, заранее созданном A2; partial files сохранены |
| f15-pilot-v3-normal |COMPLETED/0 |CONSISTENT,authoritative=true |40с,7команд,readback/reopen PASS |
| f15-pilot-v3-partial-failure |COMPLETED/0 |CONSISTENT,authoritative=true |Expected FRAME_TIMEOUT/actor1;partial Evidence/readback/reopen PASS |

Последние два A3: issues/missing/unsupported пусты;40обязательных файлов+optional cleanup объявлены заранее. A3 не нормализует endurance acceptance. Producer PASS относится к короткому oracle, включая ожидаемый негативный исход.

Повтор6с negative понадобился для corrected artifact inventory, затем для минимального исправления **внешнего** copier: existing-empty разрешён,nonempty отказ. Отдельный selfcheck PASS до исполнения. Adapter v2 не меняет runtime/measurement boundaries/thresholds; v1 сохранён. Итого4исполнения/2NOT_RUN, без удаления отрицательных Evidence. Это ошибки подготовки инструмента, не регрессии R2.

## 4. Фактические результаты пилотов

| Метрика | Normal40с | Partial-failure |
| --- | ---: | ---: |
| Ready→terminal received,с |40,034349 |6,005240 |
| Proposed/offered/accepted/completed |7/7/7/7 |0/0/0/0 |
| Uncertain |0 |0 |
| Startup process→ready,с |0,907407 |0,496266 |
| Startup receipts/ready pending/service delivered |32/96/96 |0/0/0 |
| Backlog ready→первый IDLE,с |12,035492 |backlog0,не применимо |
| Final pending до reopen |0 |0 |
| BG/commands/other epoch CPU,с |1,333839/0,051817/0,047737 |0,004762/0/0,004366 |
| Полный SELF CPU с imports/startup,с |2,235722 |0,490892 |
| Peak SELF RSS,KiB |45448 |43796 |
| Quiet SELF CPU,10,045402с |0,099548% ядра |не квалифицировался |
| Request→safe stop,мс |0,328584 |не normal stop |
| Normal shutdown,мс |11,407219 |actor1/FAILED,shutdown не выполнялся |
| Request→lock release,мс |11,852925 |failure отдельно в marks |
| Native reopen startup/shutdown,мс |34,603735/11,223168 |23,999397/9,144719 |
| Raw до/после reopen |262/264 |129/131 |
| Trace/timings retained |147/6 |3/1 |
| Live bytes seed→после reopen |805163→946611 |600363→605075 |
| JSONL logs/closed snapshot bytes |161891/1892811 |8963/1209736 |
| /proc samples/max gap,с |41/1,019026 |7/1,023546 |

Native reopen исключает imports; это не process→ready. /proc CPU/ru_maxrss имеют разные границы/разрешение. Normal40с с initial backlog не формальный300s CPU window. Retention ниже512 в коротком пилоте не заменяет прежние размерные доказательства или endurance.

Readback до/после reopen: identity unchanged,session+1; prior Raw exact,finalized count=state.events_processed; SQLite integrity/foreign-key checks PASS. Normal128 Core rows совпали с Raw source/producer/occurrence/kind/full payload,128receipts forwarded;130 Memory source links разрешены к126исходным+4новым conversation.user Events. Memory/Knowledge/source rows после reopen неизменны, добавлены только два lifecycle Events. Negative126links,state перед reopen awake (не ложный STOPPED),после sleeping. Power-loss/unacknowledged requests не проверялись.

Partial послан околоready+1с,parent-write→failure **5,000480с**. Это внешний интервал, не новое доказательство intrinsic FDControl first-byte deadline. At/after5s guards приняты в R2; здесь проверены observable FRAME_TIMEOUT,actor1,partial files и штатный ручной reopen. Ошибка не считается normal shutdown.

## 5. Latency: сохранённое отрицательное наблюдение

Все семь normal samples, due→reply включает ожидание/producer lag:

| ID | Schedule lag,мс | Due→reply,мс | First-write→reply,мс |
| --- | ---: | ---: | ---: |
| status-000 |9,633294 |110,454180 |100,820886 |
| status-001 |15,692564 |15,996926 |0,304362 |
| report-000 |20,390255 |34,446106 |14,055851 |
| report-001 |18,699858 |38,721001 |20,021143 |
| report-002 |23,690669 |37,867585 |14,176916 |
| report-003 |38,014855 |51,772732 |13,757877 |
| status-002 |6,500195 |7,954924 |1,454729 |

Nearest-rank p95/max **110,454180мс**,p50 **37,867585мс**. Предварительный draft100ms **превышен**; исходный threshold/hash не изменён. Formal2h F15-AC05 NOT_RUN; это наблюдение не скрывается за functional pilot PASS.

Первая status записана во время turn: native turn_start20309,851049094,first_write20309,861361737,turn_end20309,961763958,command_start20309,961936064,command_end20309,962100837 (host monotonic seconds). Измеренное written→command_start **100,574327мс**,command execution0,164773мс. Turn завершился DEADLINE после7units,wall110,714864мс. Это измеренное ожидание текущего turn, не доказательство деградации от длительности или нарушения cooperative R2. Max unit wall58,215639мс/CPU23,125540мс этой пробы не универсальные bounds.

**Рекомендация допуска:** не запускать2ч по этому draft без решения владельца о latency-критерии/сценарии. Можно оставить100ms с известным риском FAIL. Для обсуждения — отдельно предложить начальной backlog-фазе200ms,сохранив100ms steady-state; это **не применённая редакция**, не гарантированный PASS и не разрешение исключить sample. Иной путь — оставить100ms и согласовать отдельный scope изучения responsiveness, без runtime изменений сейчас. Одна40с проба не доказывает невозможность100ms во всех запусках и не оправдывает повторы ради PASS.

## 6. Матрица готовности и длительных критериев

| Подготовительное обязательство | Статус / основание |
| --- | --- |
| Exact source/accepted R2 |PASS;чистыйd0ff3fa,subtrees identity,docs83a1a32 |
| Минимальный профиль и outbox область |PASS;T32startup+96service,нет новых sources |
| Corpus/schedule/criteria до пилота |PASS как проект;hashes/freeze,не owner approval |
| Normal timing/log/readback/stop/reopen |PASS в короткой области;7/7,identity/provenance exact |
| Partial Evidence при отказе |PASS v3;actor1/FRAME_TIMEOUT,snapshot/reopen;старые A3 errors сохранены |
| Первоначальное100ms предложение |**FAIL наблюдения**,110,454180ms;formal2h NOT_RUN |
| Допуск2ч |**NOT_GRANTED**;утверждение протокола и latency-решение обязательны |
| Допуск24ч |**NOT_RUN**;после регистрации/разбора2ч и отдельного решения |

| Будущий критерий | Статус | Короткое основание / недостающая область |
| --- | --- | --- |
| F15-AC01 |NOT_RUN |7commands,не240/7200с |
| F15-AC02 |NOT_RUN |12,035492с initial backlog/96service;нет длительного профиля |
| F15-AC03 |NOT_RUN |Exact принятыйR2,native counters;не duration proof |
| F15-AC04 |NOT_RUN |45448KiB/quiet0,099548%/retention147/6;нет300s/drift |
| F15-AC05 |NOT_RUN |Draft100ms exceeded;formal300s windows отсутствуют |
| F15-AC06 |NOT_RUN |Один короткий normal stop/reopen,не2ч |
| F15-AC07 |NOT_RUN |Exact readback пилотов;полный192-report corpus не исполнялся |
| F15-AC08 |NOT_RUN |946611live bytes пилота;нет полной серии |
| F15-AC09 |NOT_RUN |Дваv3 A3CONSISTENT;ошибки подготовки сохранены;длинный frozen plan не утверждён |

## 7. Передача и ограничения

Владельцу предлагается рассмотреть [протокол](../TESTING/ANIMA-F1.5-Endurance-Verification-Plan-RU.md), особенно F15-AC05/первый busy status, resource envelopes и минимальную24ч нагрузку с прежним суммарным числом reports. После утверждения/отдельного допуска подготовить approved versioned adapter и immutable2h план с полной описью artifacts; затем предоставить одну проверенную команду. Текущий CLI ограничен40с и не выдаётся за готовый2h runner.

Пилот показывает работоспособность измерительного пути в проверенной области. Ограничения: host scheduling/clock effects,small-n p95,observer overhead,частый stat/read-only SQL,дискретные RSS samples. Native callbacks не audit-spies. Все R2 guards заново не доказывались; ранее принятые результаты остаются на своих SHA. Предлагаемый2ч ресурсный envelope и draft latency требуют решения до длительного запуска.

Сохраняются F1.2_ACCEPTED_SCOPED с AC-03 FAIL,F1.3a_ACCEPTED_SCOPED,F1.3b_RESEARCH_COMPLETED_IMPLEMENTATION_DEFERRED,C0 AC-06 FAIL,R1-A Sleep AC-06 NOT_RUN и незавершённый8МиБ. GAP-11–13 OPEN. Runtime/config/tests/scripts/labs неизменны; только docs в Git,adapter/corpus/logs/snapshots вне Git.2ч/24ч,Sleep8МиБ,LLM,desktop/Tk,рабочие данные,новые источники,F1.6,M/A/C не запускались.

После docs/static checks — документационный commit и рабочая ветка в origin без main merge. Final SHA,post-commit checks,source identity и hashes Evidence в новом finalization.json. **Остановиться до решения владельца; приёмка/допуск автоматически не вычисляются.**

Документационные проверки подготовки: **27 PASS /0 FAIL /0 ERROR /0 SKIP**; diff/generated/static exit0,266страниц/2129локальных ссылок,архитектурные ссылки valid,512Python/21Bash/3JSON syntax. После документационного commit три static checks повторяются на точном чистом SHA через A2/A3. Семь исторических manifest, включая owner acceptance R2, проверены без изменений; подробности — verification.json.

## 8. Утверждённая редакция 2, пилот 60 с и передача 7200 с — 06.12.2026

**F1.5_PILOT60_PASS_AWAITING_OWNER_2H_RUN.** Владелец утвердил протокол с уточнением latency и прямо разрешил новый60с пилот. При положительном результате разрешены подготовка/проверка двухчасового плана и передача владельцу; агент не исполняет2ч. Суточный прогон рассматривается только после регистрации/разбора2ч. Это не приёмка длительной устойчивости.

### 8.1. Решение до исполнения

Основа415913dbb93370c262ca71abd8e1383781f47156, неизменный R2 d0ff3fae8beb7f1dd7d9004d668fec8b21bdb6f5. [Протокол, редакция2](../TESTING/ANIMA-F1.5-Endurance-Verification-Plan-RU.md) зафиксирован **до пилота отдельным коммитом112917663032baafa0929327ebb82a8f89abb4ba**. Первая status с due5с≤200ms; для due≥30с eligible p95≤100ms в каждом полном300s окне. Первое окно: публикуются оба p95 — eligible9команд и все10; далее все10 eligible. Каждая команда≤500ms,lag≤250ms,pending0 к30с. Старое наблюдение110,454180ms против draft100ms в разделе5/прежнем Evidence не переименовано в PASS. R2 критерии не менялись.

Пилот60с содержит status5/report45/stop60; формальные300s окна **NOT_RUN**. В отличие от старого40с пилота это новый frozen workload, отдельные fresh T data и Run ID; предыдущие испытания не повторялись как та же серия ради PASS.

### 8.2. Frozen inputs и границы

Новый Evidence: **/home/vanko/ANIMA-Evidence/development-sources/F1.5-Pilot60-20261206T164648Z/**. Scratch: /home/vanko/ANIMA-Test-Scratch/F1.5-Pilot60-20261206T164648Z/, раздельные pilot60/owner2h parents. Принятый worktree d0ff3fa чистый, все пять implementation subtrees идентичны принятой основе. Только synthetic trusted T registry,128исходныхRaw и128заранее admitted observations,никаких новых producers/LLM/tools/Sleep. Seed V11 неизменён.

| Frozen материал | SHA256 |
| --- | --- |
| External endurance-adapter-v3.py |5a773ba3cceab870b1fd0782d7f2c5345ed4e69dd9f77a42c1278aaf2b0c42b8 |
| Полный protocol-v2.md |1b3ec6edd5bda5983b3920c9636caf9da8ec7b1ca474b6c0252ee37962cb68a1 |
| Approved criteria v2 |9f8dff6edef1f658938118ae1637e138888996643830183bcf41e2aa2f4177b2 |
| Corpus192reports,неизменный |f452877061bc2a72b62417535a4c65071f55e000398d0461042c0c6e21472146 |
| Pilot60 schedule |47c32fb421be22829629af907f16b4371b71d6d7591ecb5dfe452cb92b6e0ec1 |
| Pilot A2 plan |448dfbd49348a6b3820d2a34fb90627311ea1f5e968486dd345f092a7667a384 |

V3 переиспользует V2 seed/readback/worker и тот же production FDControl через service. Добавлены поддержка60/7200с, явный30с checkpoint, утверждённые gates/окна, точный measurement-file accounting и parent signal cleanup. Worker не отсоединяется от принадлежащей A2 process group; parent управляет только своим Popen PID, A2 сохраняет финальное владение группой. Нового framework/product cache нет.

Selfchecks до исполнения: syntax,nearest-rank,eligible9 против total10 первого окна,сохранение total p95,partial-window NOT_RUN,accounting self-file/snapshot exclusion. После пилота офлайн проверены все24окна/240команд полного расписания; это тест логики агрегирования, не выполненная квалификация.

Observer потоковый; стоимость включена в child. Parent/proc sampling1с,outbox/storage5с; read-only query после первого IDLE и отдельный checkpoint с плановым началом29,9с. Deadline строго≤30с без допуска; ниже фактические timestamps. CPU300s считается консервативно по enclosing samples+2CLK_TCK ticks, без интерполяции; native internal CPU и observer-bracketed CPU публикуются отдельно. Parent хранит конечный набор samples/corpus вне service SELF; его ресурсы также зарегистрированы. Measurement-files boundary — direct artifacts,включая result/readback/qualification/self-accounting; snapshots и A2 bookkeeping отдельно. Live storage — sampled files/closed snapshots,не непрерывный physical-I/O peak.

### 8.3. Первичный результат пилота

**Run ID: f15-pilot60-t-20261206T164648Z.** A2 COMPLETED,step exit0,termination_reason=null,63,910867с вместе с setup/readback/reopen. A3 **CONSISTENT,authoritative_final=true**,issues/missing/unsupported пусты; проверка receipt повторена без изменения primary artifacts.44artifact specifications:43обязательных,один optional cleanup.90с timeout обоснован прямо разрешёнными60с плюс подготовка/закрытие, а не изменением runtime timeout.

| Команда | Due от ready,с | Начало записи,с | Полная запись,с | Ответ,с | Due→reply,мс | Lag,мс | Предел |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| status-first |5 |5,024656 |5,024665 |5,109341 |109,340874 |24,656454 |≤200ms, PASS |
| report-000 |45 |45,023454 |45,023465 |45,039399 |39,399369 |23,453625 |индивидуальный≤100ms, PASS;formal window NOT_RUN |

Обе команды≤500ms,lag≤250ms. Proposed/offered/written/accepted/completed **2/2/2/2/2**,uncertain0. Event ID report: ev_3b08ca0b-b8fa-4401-835e-ef41fb4902db. Queue delay и producer lag не исключались. Отдельные два samples не объявлены квалификацией300s p95.

| Свойство | Результат |
| --- | --- |
| Startup receipts /ready pending /service delivered |**32/96/96**, не смешаны с foreground |
| Checkpoint start/finish относительно ready |29,924992/29,925507с, оба≤30с |
| Pending/receipts checkpoint |**0/128**; first IDLE тоже проверен read-only до30с |
| Total observed background units |145,включая empty polls;delivered96;budget issues0 |
| Max observed BG overshoot |12,372346ms,≤соответствующей последней полной unit |
| Native BG/commands/other epoch CPU |1,289191477/0,013648185/0,055548343с |
| Полный worker SELF CPU /peak RSS |2,051197с /46140KiB |
| Parent SELF CPU /peak RSS |0,277754386с /32296KiB,отдельно от worker |
| Quiet10s conservative CPU bounds |0,3%/0,3%/0,511970% одного ядра;300s CPU NOT_RUN |
| Trace/timings retained /input peak |138/3 приlimit512;145bytes |
| Stop request /terminal received от ready |60,010293/60,022100с |
| Request→safe /normal shutdown /lock release |0,342844/11,149550/11,656335ms;actor exit0 |
| Startup launch-return→ready |0,812760с;полный startup upper bound с seed3,134783с |
| Reopen native startup/shutdown |36,567738/10,610504ms,imports вне native boundary;process→ready≤5с проверяется source assertion |
| Raw до/после reopen |**259/261**,ровно expected lifecycle+2 |
| Live final/sampled peak storage |945603bytes,seed805163bytes |
| Measurement files,включая accounting самого себя |686753bytes,snapshots отдельно |

Independent SQL/Raw readback до/после reopen: identity unchanged,session+1; prior events/ledger entries/Memory/Knowledge/source rows exact; все128canonical Core observations совпали с Raw source/producer/occurrence/kind/full payload,все receipts forwarded; report Event присутствует ровно один раз, source links разрешены к полным Raw Events. SQLite integrity/foreign keys и finalized count/state.events_processed согласованы. Это readback отдельным путём, не независимый аудит. Общая power-loss/crash durability здесь не проверялась.

### 8.4. Готовый план самостоятельного запуска

**Run ID: f15-owner2h-t-20261206T164648Z — PREPARED / NOT_RUN.** Snapshot exact d0ff3fa,тот же adapter v3/protocol/corpus; новый fresh instance ещё не создан.7200с от ready,192reports+48status,затем stop/readback/reopen;expected450Raw после stop/452послеreopen. Timeout7300с/grace3с,без24ч/LLM/Sleep8МиБ/F1.6.

Plan SHA256 **972901117a905537fae1f60f1eb21de14dea6330159092b425e7ed243bc94858**. Launcher SHA256 **6e8388d815ee7c20c16a48a1160f29ddf64e34b32df307c9a7647c54d90d4bf3**. Owner2h-handoff.json содержит все bindings/hashes. Native validate/preflight PASS:source SHA/tree/clean,inputs hashes,executable,scratch parent,empty output paths;44artifact specifications. Launcher --check PASS без workload. Он отказывается от повторного запуска начатого Run ID. Native A2 resources={} не hard OS limit; существующие guards сохраняются.

Одна команда владельца:

~~~bash
/home/vanko/Projects/ANIMA/.venv/bin/python -B /home/vanko/ANIMA-Evidence/development-sources/F1.5-Pilot60-20261206T164648Z/run-owner-2h.py
~~~

Launcher вызывает существующие A2/A3, сохраняет primary outputs в run directory и печатает итог, требующий отдельной регистрации результатов. COMPLETED/CONSISTENT не означает приёмку владельца. Не повторять Run ID; при отклонении сохранить данные и разобрать причину. Условия допуска24ч в протоколе сохранены: после регистрации/разбора2ч и отдельного решения, не автоматически после exit0.

### 8.5. Матрица и границы передачи

| Область | Фактический статус |
| --- | --- |
| Протокол/owner decision до запуска |PASS,коммит1129176/frozen hashes |
| 60с pilot и две latency точки |PASS в утверждённой пилотной области |
| Startup32/service96/pending0 к30с |PASS,первичные IDs/readback |
| Stop/readback/reopen/identity/provenance |PASS в коротком сценарии |
| Immutable7200с plan/one-command check |PASS подготовки,execution NOT_RUN |
| Formal300s windows /7200с F15-AC01–09 |**NOT_RUN**,полного длительного gate ещё нет |
| 24ч |**NOT_RUN**,допуск после разбора2ч |

Прежние разделы1–7 фиксируют историческую подготовку до решения владельца. Наблюдение110,454180ms/old100ms и все отрицательные Evidence сохранены; оно не пересчитывается по новой редакции. F1.4.1-R2_ACCEPTED_SCOPED/F1.2 scoped сAC-03FAIL/F1.3a/F1.3b research deferred не пересматриваются. GAP-11–13 OPEN. Runtime/tests/config/scripts/labs неизменны; в Git только docs. Длительные прогоны,Sleep8МиБ,оптимизации,F1.6,M/A/C не выполнялись. После docs/static checks и push ветки работа останавливается на передаче владельцу.

Проверки передачи: **27 PASS /0 FAIL /0 ERROR /0 SKIP** documentation tests;diff/generated/static exit0,266pages/2141local links,architecture refs valid,512Python/21Bash/3JSON syntax. Статические проверки протокольного commit1129176 выполнены до пилота. После финального документационного commit checks повторяются на точном чистом SHA через A2/A3. Сохранность281файла восьми исторических manifest подтверждена;owner7200с run остаётся PREPARED,instance отсутствует. Итоговые SHA/remote/clean и hashes в новом finalization.json/manifest.json,без изменения старых Evidence.

## 9. Ремонт launcher без запуска нагрузки — 06.12.2026

**F1.5_LAUNCHER_R1_READY / owner7200с NOT_RUN.** После передачи раздела8 владелец получил Existing execution outputs до начала испытания. Причина — ошибка launcher: main безусловно вызывал dev_runner.preflight(plan,step,run) перед dev_runner.execute(run), в том числе в --check. Native preflight создаёт p.parent.mkdir для expected artifacts; затем A2._execute отклоняет эти каталоги на входном empty-output gate. Поэтому удаление пустых каталогов перед старым launcher не помогало: он создавал их снова. Прежние проверки --check доказали binding, но не отсутствие этого побочного действия. Исторические записи раздела8 сохранены с данным уточнением.

Run **f15-owner2h-t-20261206T164648Z** проверен под штатным lock: PREPARED,нет execution.json/terminal.json,steps пуст; journal содержит только исходный PREPARED. Нулевой run.lock от неуспешной попытки сохранён. Снята инвентаризация, затем через rmdir удалены **только два подтверждённо пустых** snapshot-before-reopen/snapshot-after-reopen. Непустые каталоги/файлы не удалялись. Run ID,plan.json,plan.sha256,state/events/lifecycle сохранены; SHA256 плана остаётся **972901117a905537fae1f60f1eb21de14dea6330159092b425e7ed243bc94858**. Испытание не начиналось.

### 9.1. Версии и минимальное исправление

Исходный launcher сохранён на прежнем месте без изменения: SHA256 **6e8388d815ee7c20c16a48a1160f29ddf64e34b32df307c9a7647c54d90d4bf3**. Его копия и прежний handoff зарегистрированы в новом Evidence **/home/vanko/ANIMA-Evidence/development-sources/F1.5-Launcher-R1-20261206T171250Z/**. Старый manifest не переписан.

Новая versioned копия **run-owner-2h-v2.py**, SHA256 **ebff43927f6f043078a7fc642db49a049fc01c05a0197abc3c010ae113ebe729**. Вместо создающего каталоги preflight выполняются read-only checks: native load/lifecycle/provenance/safe,plan/launcher/input hashes/bytes,SHA/tree/clean,preconditions/executable,resources и существующие output paths. Дополнительно явно отклоняются execution.json,terminal.json и любые entries в steps/artifacts. Никакого mkdir до execute. Каталоги expected artifacts создаёт **только A2 внутри _execute после проверки пустого output**. Нет автоматической очистки при каждом запуске.

A2,runtime d0ff3fae8beb7f1dd7d9004d668fec8b21bdb6f5,adapter v3,approved protocol/criteria/corpus/schedule и immutable7200с план не менялись. Новый handoff относится к тому же Run ID/плану; расходящиеся execution records привели бы к отказу с сохранением материалов.

### 9.2. Проверки без нагрузки

**8 PASS /0 FAIL /0 ERROR.** Два настоящих --check с file-hash инвентаризацией до/после; default path до execute с sentinel в отдельном тестовом процессе; воспроизведение старого mkdir только на dummy scratch; read-only validation; отказ при bad input hash,bad plan hash,missing precondition,symlink output. Sentinel не вызывал настоящий execute/_execute и не запускал workload; A2 source не менялся. Результаты и исходник тестов — launcher-tests.json/test-launcher-repair.py нового Evidence.

После --check: **artifacts/ пуст,steps/ пуст,execution.json/terminal.json отсутствуют,PREPARED**. Все существовавшие файлы Run ID имеют прежние hashes; удалены только два пустых каталога. Fresh instance по-прежнему не создан. Старый110,454ms negative,60с pilot PASS и первичные Evidence сохранены; никаких дополнительных runtime проб нет.

### 9.3. Исправленная команда владельцу

Команда раздела8.4 остаётся исторической; для этого Run ID использовать **только новую версию**:

~~~bash
/home/vanko/Projects/ANIMA/.venv/bin/python -B /home/vanko/ANIMA-Evidence/development-sources/F1.5-Launcher-R1-20261206T171250Z/run-owner-2h-v2.py
~~~

Агент7200с не запускал. После начала запуска этот Run ID нельзя повторять; результаты сначала зарегистрировать и разобрать.24ч,Sleep8МиБ,F1.6 вне ремонта,GAP-11–13 OPEN. Исправление не является приёмкой длительной устойчивости. Итоговые hashes/checks/branch SHA и состояние Run ID фиксируются в новом finalization.json/manifest.json.

Проверки ремонта:8targeted PASS и27documentation PASS,0FAIL/ERROR;diff/generated/static exit0,266страниц/2143local links,architecture refs valid,512Python/21Bash/3JSON syntax. Исходный Evidence manifest полностью проверен;все его файлы неизменны. После документационного commit static checks повторяются на точном SHA;новые результаты вне исходного Run ID.
