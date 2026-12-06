# F1.5 — подготовка испытаний длительной устойчивости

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
