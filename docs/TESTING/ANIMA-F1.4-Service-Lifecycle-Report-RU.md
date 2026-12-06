# ANIMA — F1.4.1: минимальное непрерывное обслуживание

**Решение владельца, 06.12.2026: [F1.4.1-R2_ACCEPTED_SCOPED](ANIMA-F1.4-Service-Lifecycle-Report-RU.md#15-решение-владельца).** Принята реализация `d0ff3fae8beb7f1dd7d9004d668fec8b21bdb6f5` в утверждённой синтетической headless-области §6 R2, профили B/T. F14-AC01–12 PASS: 149 планов и восемь дополнительных замеров AC05. Записи ниже сохраняют историю до приёмки. Длительная устойчивость, desktop/Tk, произвольные нагрузки и универсальный предел размера разобранного JSON не приняты; GAP-11–13 OPEN. F1.5 и Sleep 8 МиБ требуют отдельного решения.

**AC05 supplement,06.12.2026: F1.4.1-R2_READY_FOR_OWNER_REVIEW**. На неизменном d0ff3fa выполнены8отдельных graph measurements, AC05PASS; совокупно все12AC PASS в frozenR2 synthetic/headless области. Приёмка владельца не объявлена. Текущие результаты/матрица — section14; прежние PARTIAL/BLOCKED сохранены как история.

**Историческая регистрация R2 до AC05 supplement,06.12.2026: F1.4.1-R2_PARTIAL_EVIDENCE_GAP**. Все149запусков зарегистрированы; R-08 PASS,3910PASS/0FAIL/0ERROR/38SKIP. Численные gates проходят, но AC05 BLOCKED: не измерен отдельный materialized parsed JSON size. Текущая матрица — раздел13; owner acceptance не объявлена.

**Исторический handoff R2,06.12.2026: F1.4.1-R2_PARTIAL_AWAITING_OWNER_RUNS**. Owner revisionR2 зафиксирована до реализации. Exact d0ff3fa:149targeted PASS, positive burst/background/partial-frame preflight;139owner plans NOT_RUN. Текущая матрица и команда — раздел12; старые verdict не меняются.

**Исторический R1,06.12.2026: F1.4.1-R1_PARTIAL_CPU_LATENCY_CONFLICT**. CPU admission patch не реализован: модель не подтверждает совместимость AC04/AC07 при измеренной стоимости. Независимое исправление AC09 на4440fe0 проверено139targeted PASS, но strict real-time5s FAIL. Актуальные границы и матрица — раздел11; исходный verdict/отрицательные результаты раздела10 сохранены.

**Историческая регистрация исходного F1.4.1.** Дата актуализации: **06.12.2026**. Технический статус: **F1.4.1_PARTIAL_ACCEPTANCE_GATES_FAILED**. Все145исполнений зарегистрированы; F14-AC04/07 FAIL, F14-AC09 BLOCKED. Полная регрессия3888PASS/0FAIL/0ERROR/38SKIP, R-08 PASS не отменяют этих ограничений. Приёмки владельца нет. Актуальные результаты — раздел10.

**Исторический handoff:** Дата актуализации: **06.12.2026**. Статус: **F1.4.1_PARTIAL_AWAITING_OWNER_RUNS**. Реализация и короткие проверки завершены; полная квалификация, отдельный R-08/128 и full regression **NOT_RUN**. Технический PASS и owner acceptance не объявлены.

## 1. Решение, snapshots и scope

Владелец разрешил I-01–I-05 и утвердил точные F14-AC01–12/параметры [протокола](ANIMA-F1.4-Verification-Plan-RU.md), основанного на [плане](../ROADMAP/ANIMA-F1.4-Implementation-Plan-RU.md) и [readiness](../RESEARCH/ANIMA-F1.4-Readiness-Report-RU.md). Утверждение реализации не является приёмкой её результатов.

| Объект | Точная идентичность |
| --- | --- |
| Исходный documentation SHA | `d0679af724deb7463f6a87f88fb3a3632bbb30df` |
| Принятая основа/owner acceptance F1.3a | `7b36cacb4715e4a275c9efd9aea31ebab45c4e85` |
| Принятая implementation F1.3a | `6d5b433473ea1ec52bf864bb551a27d719c0e412` |
| Первый implementation candidate | `6c87b884e65117a599c5b945721e7e7d6121427a` |
| **Исправленный implementation** | **`36e2a7aea390d2cd9677b1b2574256787a725f7f`** |
| Рабочая ветка | `codex/anima-f1-4-service-lifecycle` |
| Документационный коммит | Отдельный последующий commit; SHA/подтверждение subtrees в `finalization.json` Evidence |

Ветка создана от d0679af на принятой линии. C0/R1 не переносились, experimental branches сохранены. F1.3b_RESEARCH_COMPLETED_IMPLEMENTATION_DEFERRED, C0 AC-06 FAIL, R1 AC-06 NOT_RUN/отрицательный preflight, незавершённые8MiB и GAP-12 OPEN неизменны. Config, Memory/Raw/Knowledge, diagnostics retention, Sleep/storage/effects contracts и generic processors не менялись. No F1.5/M/A/C, auto_core, tools, LLM или новых источников.

## 2. Реализация и совместимость

- [Runtime](../../anima/runtime.py): additive service_turn/status, successful-awake/owner-thread/reentrancy guards;1-event dispatcher units,8/turn,100ms safe-point deadline, stop/CPU callbacks; прежний dispatch override и counter reconciliation. Нет recovery polling. Bounded counters различают lifecycle/foreground dispatch attempts и service attempts, включая ошибки.
- [service.py](../../anima/service.py): явный однопоточный opt-in, existing cooperative lock/assembly/session handlers; FD control без readline, frame64KiB/5s, wait≤250ms, idle1Hz/busy≥100ms, process CPU allowance100ms/1s, admission RAM/disk probes, finite output. Fatal cleanup не повторяет ошибочную unit, normal sleep один раз; STOP_FAILED не маскируется STOPPED.
- [release_v01.py](../../anima/release_v01.py): выделен существующий session/context constructor; default serve/open_release и их обычный lifecycle сохранены. Новая service-композиция использует отдельный error path.
- Добавлены [57 тестов в трёх модулях](../../tests/test_service_runtime.py); [control](../../tests/test_service_control.py), [lifecycle](../../tests/test_service_lifecycle.py). Старые tests не изменялись. Ни один из3869 baseline IDs не потерян.

[Операционный контракт и opt-in команда](../system/service-lifecycle.md) описывают control, lifecycle, budgets, failure outcomes и ограничения. WAITING не новый persisted Standby. Без Core dispatcher — NOT_CONFIGURED; пустая работа не создаётся. Foreground search/context остаются явными пользовательскими операциями, heartbeat их не вызывает.

## 3. RED/GREEN, ошибки и функциональные результаты

| Проверка | Факт |
| --- | --- |
| RED до Runtime boundary |2 expected FAIL отсутствующих service API, red.xml сохранён |
| Первый Runtime/legacy GREEN |24 PASS |
| Расширенный exact первый candidate |123 PASS на6c87b88, A3 CONSISTENT; отдельный tiny release test на24events вошёл в набор |
| Обнаруженный input defect | JSON null смешивался с no-frame sentinel; исправлен явным INVALID_CONTROL для не-команд, без изменения бюджетов |
| Exact исправленный candidate |**127 PASS /0 FAIL/0 ERROR/0 SKIP**,19,088s;57 новых+70 прежних; A2 COMPLETED/exits0, A3 CONSISTENT/authoritative |
| Test ID collection |**3926**:3869baseline+57новых, missing0. Полные исходы candidate ещё NOT_RUN |

Проверены quota/deadline/CPU со своими clock/waiter, реальные FD partial/UTF8/EOF/oversized, специализированный dispatcher и independent metadata copies, reentrancy/owner thread, lock contention, capability refusal, append/projection/ack faults, recovery/save failures, SIGINT/SIGTERM в wait/partial/startup/внутри unit. Реальные сигнализируемые тестовые процессы принадлежат тестам; cleanup их не затрагивает чужие процессы. Native readback подтверждает ID/projection/receipt сохранность и отсутствие повторных effects в проверенных случаях.

Отрицательные результаты не удалены: первые in-process функциональные tests встретили реальный SELF_RSS guard уже тяжёлого pytest-host; для функциональной проверки выделен controlled resource probe, а реальные subprocess/resource thresholds проверяются отдельно. Production256MiB guard не ослаблялся. Один новый test сначала пытался менять frozen CoreAssembly; исправлена его сборка dispatcher. Tiny release gate на dirty tree корректно отказал; повтор выполнен только после clean commit. Прежние tests/ожидания не переписывались ради PASS.

## 4. Методика measurements и первичные Evidence

Новое Evidence: `~/ANIMA-Evidence/development-sources/F1.4.1-20261205T173545Z/`; native runs — `~/ANIMA-Evidence/runs/f141-*`. Scratch/data — `~/ANIMA-Test-Scratch/F1.4.1-20261205T173545Z/`, вне Evidence. Закрытые synthetic Raw/SQLite/state копируются в artifacts со checksums; данные пользователя не используются.

До изменений зафиксированы source protocol/criteria hash, seed131,128/512histories,1stream, backlog0/1/8/32/128, timing boundaries. Каждый case — fresh seeded instance, каждый measured actor — новый process. Seed/setup отдельный process, не часть SELF measured actor; total child CPU/RSS включают interpreter/observer. Startup измеряется от создания actor через lock/assembly/recovery/wake, shutdown и safe/lock/exit имеют отдельные markers. Число idle Raw/state writes проверяется hashes. Actual UUID/source IDs проверяются внутри case; cross-instance meaningful comparison исключает только технические UUID/timestamps, сохраняя content/status/importance/source links и disposition.

Корпус фиксированный синтетический, generated seed131/one stream, тексты history/commands с96-character filler и уникальным ordinal; точные corpus hashes в каждом artifact. Граница report4096chars/frame64KiB проверена функционально, performance всей области возможных максимальных payload не доказан. Sequential ack producer и finite multiplexed burst не называются independent timed arrivals.

Обычные measurements и audit-spies раздельны. Percentiles — прежний project nearest-rank `ceil(q*n)-1`, gate по неокруглённым значениям; min/max и raw samples сохраняются. Это уточнение метода до formal series, не изменение thresholds. Interim display estimates не используются как отдельный gate.

Observer развивался версиями только вне production. V2/V3 baseline пилоты остановились до measurement из-за import/baseline-helper несовместимости. V4 B worker завершился, но упаковка встретила уже созданный A2 parent directory. V5 T worker завершился, но независимый oracle ошибочно принимал immutable requests за pending, игнорируя receipts. Все native FAILED/INCOMPLETE сохранены; завершённые worker primary данные отдельно восстановлены read-only без повторения. Oracle исправлен на прежний LEFT JOIN receipt contract, path guards/allowlist не менялись. Предварительная gate-подготовка была отклонена A2 из-за DISPLAY в environment allowlist; headless scope теперь задаётся `env -u` только в owned gate child argv, без изменения runner.

Финальный **service observer V10**, SHA-256 `41c9b7852e0ee6ed878c0959be1e2e55aad77ee63069c0517cb8f01438593d27`, имеет отдельную идентичность в `measurement-v10-before-qualification.json` и `owner-series-v2.json`. Он добавляет один post-loop O(1) retention read. Sleep Observer V3 сохранён неизменным и не используется вместо service observer. Ранние source6c87b88/observerV5–V7 результаты остаются engineering pilots, не переносятся на36e2a7a как formal PASS.

## 5. Короткий preflight: фактические результаты

Все строки — независимые короткие cases, **не трёхповторные median gates**. Детальные raw samples/CPU/counts/snapshot hashes/receipts — artifacts и `short-results-v10.json`.

| Snapshot / observer | Случай | Результат |
| --- | --- | --- |
| B7b36/C6c87, V5 | B-profile commands128, initial history128 | P95 около17,5→19,6ms; предварительный matched предел20% не превышен; exact meaningful semantic comparison |
| B7b36/C6c87, V6 | Конечный burst128/history128 | P95 около1,58→1,72s включая очередь producer; это не per-op service latency |
| B7b36/C6c87, V7 | B-profile commands128/history512 | nearest-rank p95 **30,329→35,138ms**, ratio1,159; не результат final candidate |
| **B7b36/C36e2, V8** | **T-profile commands128/history128** | **p95 22,264→22,353ms**, ratio≈1,004; RSS45212→45292KiB; оба A3 CONSISTENT |
| **C36e2, V8** | **T backlog128/history512, ordinary** | **24,046s до empty**, pending0/128receipts, Raw642/finalized642; RSS44852KiB; startup1,481s, shutdown0,0255s |
| C36e2, V8 | B/history512,2s idle, real EOF | Raw/state неизменны, SELF idle≈0,1142% одного ядра, RSS35524KiB; safe stop≈0,037ms; не30s×3 |
| C36e2, V8 | JSON null, expected negative | Actor exit1/FAILED INVALID_CONTROL; no fake STOPPED, state/ledger readback согласованы; parent asserts expected failure |
| **C36e2, V9 audit** | **T backlog128/history128** | **13,058s**,97one-event helper calls,218CPU samples; каждая unit после fresh allowance, overshoot≤последней unit CPU в этом audit |
| **C36e2, V10 audit** | **T commands128/history512** | A3 CONSISTENT; **retained trace391/timings130**, totals391/130, evicted0, limit512; clear epoch0 |

Для ordinary T512 из128 pending32 обработаны существующим startup drain,96 — service;97 service calls включают финальную empty unit, всего99Runtime dispatcher attempts с shutdown. Максимальный turn≈137,595ms при cooperative100ms deadline; CPU overshoot≈43,853ms. Уже начатая unit не прерывалась. Это измеренный overshoot, а не hard100ms promise. Busy interval CPU не называется idle CPU или hard10% CPU cap. AuditT128 зарегистрировал max unit CPU≈24,337ms/max budget overshoot≈13,606ms и отсутствие admission после исчерпания.

Preflight **перспективен для owner series**; formal F14 gates из него не объявлены PASS. После null fix выполнены новые exact-SHA checks/отдельные matched controls; старые snapshots не смешаны. Все prepared formal cases используют один финальный V10 на B и C.

## 6. F14-AC01–12

PASS ниже ограничен указанными функциональными/короткими проверками; не означает принятия полного F1.4 или квалификации произвольной истории. Полная серия расширяет эти основания и проверяет количественные gates.

| ID | Фактический статус | Основание / оставшееся |
| --- | --- | --- |
| F14-AC01 | PASS, целевая область | Lock/lifecycle/reentrancy/normal stop/failure recovery и реальные signals; qualification repeats pending |
| F14-AC02 | PASS, целевая область |1/unit,8/turn, deadline/stop checks; audit97units с fresh allowance; lifecycle drains отдельно |
| F14-AC03 | NOT_RUN полный gate |2s positive idle, но обязательные3fresh×30s ещё не выполнены |
| F14-AC04 | PASS, целевая область | Fake crossing-window/foreground policy + actual audit218checks; cooperative overshoot раскрыт; full repetitions pending |
| F14-AC05 | NOT_RUN полный gate | Short peak<45MiB и retention391/130; все formal128/512 repeats ещё не выполнены |
| F14-AC06 | NOT_RUN полный gate | Short safe/startup/shutdown укладываются; formal p95/каждый repeated startup/shutdown pending |
| F14-AC07 | NOT_RUN | Final matched T128/one repeat и backlog51224,046s положительны; medians3/all groups pending |
| F14-AC08 | PASS, проверенная область | Actual per-ID ledger/Raw/receipt/provenance readback, B/C semantic match, append/projection/ack/recovery tests; нет exactly-once обещания для unacknowledged kill |
| F14-AC09 | PASS, целевая область | Bounded bytes/partial/UTF8/JSON/null/EOF/timeouts, finite failure/no drop/retry; qualification negative cases prepared |
| F14-AC10 | NOT_RUN полный gate | No LLM/Sleep/tools, legacy/specialised tests127PASS; tiny24 gate PASS не заменяет отдельный R-08/128 |
| F14-AC11 | NOT_RUN |3869IDs retained+57new=3926; full candidate results отсутствуют. Baseline38SKIP —37desktop/1Tk, не PASS |
| F14-AC12 | NOT_RUN полный gate | Exact short SHA/A2/A3/artifacts и frozen plans проверены; все primary owner results ещё не получены |

Все утверждённые F14 thresholds неизменны. Старые F1.3b AC-06 относятся к другой системе результатов и остаются соответственно FAIL/NOT_RUN.

## 7. Подготовленная самостоятельная серия

**143 qualification cases + отдельные R-08 и full regression, всего145 immutable plans. Все NOT_RUN.** Точные run IDs/specs/SHA/tree/inputs/plan hashes — `owner-series-v2.json`.143 предшествующих V9 qualification plans сохранены как superseded NOT_RUN; новая canonical series использует V10, отдельные observer-independent R-08/full plans повторно не создавались.

Состав:72 matched B/C idle/commands/burst (B/T,128/512,3repeats),30 ordinary T backlog cases0/1/8/32/128,6separate audit backlog cases,30real EOF/SIGINT/SIGTERM/partial-stop cases,5expected-negative controls. Startup/unit signal boundaries и faults дополнительно входят в57 новых tests полной regression. Idle formal —30s; short signal controls —0,2s, не подмена idle gate. B/C порядок чередуется, instances fresh.

Каждый probe timeout60s, guard/grace согласно протоколу; R-08 и full regression имеют штатные отдельные границы (full3500s step/3600s plan, как принятая regression). Scratch parents созданы/проверены. Child actor/seed принадлежат native A2 group, RLIMIT_AS1GiB для probe family; A2 resources={} не объявляется limiter. Headless gates очищают DISPLAY/WAYLAND_DISPLAY только у owned child, tests не deselected; desktop/Tk SKIP классифицировать по фактическому JUnit.

Кандидат закреплён в clean detached checkout `/home/vanko/Projects/ANIMA-F1.4-candidate-36e2a7a-20261205T173545Z`; baseline — отдельный7b36 checkout. Последующий docs HEAD не подменяет эти bindings.

Одна команда самостоятельного запуска:

```bash
/home/vanko/Projects/ANIMA/.venv/bin/python -B /home/vanko/ANIMA-Evidence/development-sources/F1.4.1-20261205T173545Z/run-owner-series-v2.py
```

`--check` проверяет планы без исполнения; этот режим выполнен. Runner не повторяет COMPLETED, останавливается на failed/incomplete native run, сохраняет registration и не принимает критерии по статусу COMPLETED. После серии требуется регистрация primary результатов/полной AC-матрицы, не автоматический merge/adoption. 8MiB Sleep,2h/24h и F1.5/M/A/C исключены.

## 8. Ограничения, Git и завершение

GAP-11 OPEN / частично адресован: один owner и budgets только данного profile, публичный EventBus/произвольные diagnostic bytes/aggregate host нагрузка не получили общего governor. GAP-12 OPEN / implementation deferred: Sleep не активирован. GAP-13 OPEN / частично адресован F1.2: full Raw guard/recovery/dispatcher costs растут с историей. Длительная устойчивость, desktop/Tk, concurrent writers, arbitrary payload/history и power-loss не подтверждены.

Сохраняются F0/F1.2/F1.3a owner decisions, F1.2 AC-03 FAIL и UNKNOWN причины старой длительности regression. Изменения F1.4 не являются scientific acquisition/самомоделью/переосмыслением памяти. Docs/static checks и final subtree/remote identity после отдельного docs commit фиксируются в новом Evidence `finalization.json`; длинные журналы остаются в native runs.

**Остановиться на F1.4.1_PARTIAL_AWAITING_OWNER_RUNS.** Окончательная приёмка остаётся за владельцем.

## 9. Документационные проверки

Короткие `tests/test_documentation.py`: **27 PASS /0 FAIL/0 ERROR/0 SKIP**, JUnit в новом Evidence. До коммита generated blocks,264pages/2023local links,510Python files/21Bash/3JSON проверены штатными средствами. После отдельного documentation commit static checks повторяются на его чистом SHA; implementation subtrees должны остаться exact36e2a7a. Run IDs несут origin даты подготовки, реальные UTC исполнения определяются native terminal/environment artifacts. Это не перенос runtime результатов на docs HEAD.

## 10. Регистрация полной серии — 06.12.2026

**Технический статус: F1.4.1_PARTIAL_ACCEPTANCE_GATES_FAILED.** Все145 запланированных исполнений завершены и A3 согласованы, но F14-AC04 и F14-AC07 — **FAIL**; точная временная граница F14-AC09 имеет **BLOCKED / UNKNOWN** по имеющейся наблюдаемости. READY_FOR_OWNER_REVIEW как выполненный набор обязательных критериев не объявляется. Приёмка владельца не вычислялась. Implementation, tests, configs и критерии при регистрации не изменены; повторных испытаний нет.

Разделы1–9 выше сохраняют **исторический handoff на399454e27aa2daf8a5ad270b1ce9e7c5655cd34e** и его NOT_RUN/целевые PASS. Они не являются текущим итогом полной серии. Ни этот, ни последующий документационный commit не получает runtime результаты вместо **36e2a7aea390d2cd9677b1b2574256787a725f7f**.

### 10.1. Inventory, binding и происхождение результатов

Проверены143 qualification cases, отдельный `f141-r08-c-20261205T173545Z` и `f141-full-c-20261205T173545Z`: **145/145**, unique IDs,145 plan hashes совпадают с `owner-series-v2.json`,145 A2 COMPLETED, все внешние step exits0, signal/termination_reason=null, без timeout. A3 повторно проверены штатным read-only `dev_report.generate(check=True)`: **145 CONSISTENT, authoritative_final=true; issues=[], missing=[], unsupported=[]**. Generic producer UNKNOWN сам по себе не PASS; ниже выполнен содержательный разбор artifacts. Пять ожидаемых negative cases имеют **actor exit1**, их parent assertion/step exit0; неожиданных actor errors не найдено.

Whole SHA/tree до/после каждого step совпали с frozen plans: B=`7b36cacb4715e4a275c9efd9aea31ebab45c4e85` / tree=`9b6e2a1569602bd1895a7087a388e50c75baf79a`, C=`36e2a7aea390d2cd9677b1b2574256787a725f7f` / tree=`9c380cd63b2be559000d767595fb370be5f4657c`; checkouts clean. Сверены inputs/plan/artifact/snapshot SHA-256,143 inventory физических снимков, corpus hashes (seed131, реальные размеры/параметры из manifest), observer V10=`41c9b7852e0ee6ed878c0959be1e2e55aad77ee63069c0517cb8f01438593d27`. Criteria section3 hash неизменен: `a5b5c56a913a661d1fd5b65e9369d18405d9031bd908eb3f27241bcf72e22c50`.

Среда исполнения: Linux7.0.0-44-generic x86-64, Python3.14.4, GL65-Leopard-10SDK, PYTHONHASHSEED=131. A2 duration суммы145 случаев2260,141s включает setup/packaging/gates, это не SELF CPU. Idle/commands/burst ordinary и шесть backlog audit-spies рассматриваются раздельно. Stage-specific V10 и старый Sleep Observer V3 сохраняют разные идентичности.

Новые производные материалы: `/home/vanko/ANIMA-Evidence/development-sources/F1.4.1-Registration-20261206T112335Z/`. `v2/inventory.json` содержит каждый полный Run ID, snapshot, hash, исходные отчёты и A3; `v2/measurements.json` — каждый повтор, все raw timing samples, отметки lifecycle, unit/CPU markers, ID accounting; `v2/command-raw-samples.csv` —6144 latency samples; `v2/case-metrics.csv`, `v2/case-ledger.md`, `v2/latency-groups.json`, `v2/aggregates.json`, `v2/regression-comparison.json` позволяют проверить таблицы без отбора длинных логов. Новые checksums фиксируются в registration manifest. Первые derived файлы анализа сохранены: начальная версия parser неверно ожидала structured candidate result от legacy baseline STOP_REQUESTED; v2 исправляет только анализатор, не primary Evidence и не испытания.

Для компактной трассировки таблиц ниже: `f141-qual10-{role}-{profile}-{case}-n{history}-b{backlog}-{ordinary|audit}-r{repeat}-{stop}{-partial|-invalidkind}-20261205T173545Z`. `role=b/c`, `profile=b/t` в ID (B/T в таблицах), repeat=r1/r2/r3; для ordinary control нет дополнительного suffix, для partial добавляется `-partial`, для negatives `-utf8/-truncated/-oversized/-timeout/-null`. Полное раскрытие каждого множества без wildcard — в case-ledger/inventory. Все ссылки на исходные Run IDs относятся к существующим native runs, а не к новым исполнениям.

### 10.2. Idle, lifecycle, ресурсы и control

Idle: три свежих30s повтора на каждую группу, ни одна ниже не заменена коротким signal-case. Hashes Raw/state между ready и stop неизменны; background не создавал wake/sleep/state saves.

| Profile/history | SELF CPU%, r1 / r2 / r3 | Turns за30s, r1/r2/r3 | Минимум end→next start, s | Предел |
| --- | --- | --- | ---: | --- |
| B/128 | 0.099 / 0.107 / 0.105 | 30 / 30 / 30 | 1.000056 | ≤1% CPU; poll≤1Hz |
| B/512 | 0.110 / 0.111 / 0.119 | 30 / 30 / 30 | 1.000082 | ≤1% CPU; poll≤1Hz |
| T/128 | 0.106 / 0.102 / 0.109 | 30 / 30 / 30 | 1.000043 | ≤1% CPU; poll≤1Hz |
| T/512 | 0.122 / 0.111 / 0.137 | 30 / 30 / 30 | 1.000052 | ≤1% CPU; poll≤1Hz |

Run sets: `c-{b|t}-idle-n{128|512}-b0-ordinary-r{1|2|3}-control`. У baseline idle CPU0,00022–0,00039% относится к блокирующему legacy input, а не к реализации фонового обслуживания. Отдельные max250ms wait arguments/отсутствие busy-loop подтверждены исполнившимися deterministic tests; wall jitter отдельного select не экспортировался как распределение.

В102 normal candidate случаях (96ordinary+6audit) каждый успешный startup/reopen имеет один wake, session=2 после seeded session1, identity неизменна. По первичным markers во всех102: safe→state_saved→lock_released→exit, worker exit0 и sleeping readback. Дубли пар shutdown/state_saved markers происходят от вложенных observer wrappers одной операции, а не от второго shutdown; wake_start один.

| Candidate cohort / metric | min | median | p95 | max | Предел / граница |
| --- | ---: | ---: | ---: | ---: | --- |
| ordinary96 / startup/reopen, s | 0.275756 | 0.384386 | 1.218897 | 1.659541 | каждый≤5s; spawn/assembly/recovery/wake |
| ordinary96 / shutdown/save, s | 0.006997 | 0.010780 | 0.022457 | 0.026077 | каждый≤5s; до state_saved |
| ordinary96 / request→safe, ms | 0.039166 | 0.082634 | 50.187982 | 52.377596 | p95≤500ms |
| ordinary96 / request→exit, ms | 24.900221 | 64.385278 | 108.451191 | 121.506486 | отдельный наблюдаемый исход |
| audit6 / startup/reopen, s | 0.748656 | 0.985498 | 1.221886 | 1.221886 | каждый≤5s; spawn/assembly/recovery/wake |
| audit6 / shutdown/save, s | 0.011520 | 0.014025 | 0.018525 | 0.018525 | каждый≤5s; до state_saved |
| audit6 / request→safe, ms | 0.060283 | 0.070326 | 0.077346 | 0.077346 | p95≤500ms |
| audit6 / request→exit, ms | 53.729390 | 63.708854 | 83.168657 | 83.168657 | отдельный наблюдаемый исход |

Каждый raw timing и run в case-metrics; ordinary96 и audit6 не объединяются в timing aggregates; эти descriptive p95 не подменяют профильные repeats. В каждой группе signal/control все individual safe samples также<500ms. Baseline normal startup0,277129–0,666626s/shutdown0,007121–0,022428s — отдельный legacy путь. Lock release/exit markers проверены отдельно, независимый process return не равен одному status STOPPED. Поля safe→saved, saved→lock и lock→exit по каждому run сохранены в aggregates.lifecycle.

Peak SELF RSS candidate во всей квалификации **46096KiB (45,016MiB)<256MiB**; input peak≤65536bytes, retained trace≤391/timings≤130 при лимите512. Предел65536 достигнут oversized negative; одновременное хранение одной незавершённой frame и отсутствие prefetch подтверждены исполненными boundary tests. Номинальные performance texts фиксированы; object bytes декодированного max-size JSON отдельно в ordinary series не измерялись. RSS не объявляется математическим cap любого payload, count cap не bytes/RSS cap. Seed/setup в отдельном процессе; SELF includes interpreter/observer, не всю память системы.

### 10.3. Service, outbox и CPU: факты и FAIL

Ordinary backlog — время **от ready**, ниже три независимых повтора и median/min/max; startup стоимость выше учитывается отдельно. Небольшие backlogs≤32 доставлены startup drain, а не service. Для128: startup32 + service96;97 service units включают одну empty unit; shutdown не доставляет дополнительных events.

| History/backlog | Ready→empty, s: r1 / r2 / r3 | median [min; max], s | Startup / service delivered | Service units, r1/r2/r3 |
| --- | --- | --- | --- | --- |
| 128/0 | 0.000 / 0.001 / 0.001 | 0.000506 [0.000370; 0.000763] | 0 / 0 | 1 / 1 / 1 |
| 128/1 | 0.001 / 0.000 / 0.001 | 0.000553 [0.000414; 0.000802] | 1 / 0 | 1 / 1 / 1 |
| 128/8 | 0.001 / 0.000 / 0.001 | 0.000521 [0.000444; 0.000556] | 8 / 0 | 1 / 1 / 1 |
| 128/32 | 0.000 / 0.001 / 0.001 | 0.000508 [0.000009; 0.000972] | 32 / 0 | 1 / 1 / 1 |
| 128/128 | 12.216 / 11.001 / 11.056 | 11.056248 [11.000783; 12.216428] | 32 / 96 | 97 / 97 / 97 |
| 512/0 | 0.000 / 0.000 / 0.001 | 0.000375 [0.000008; 0.000920] | 0 / 0 | 1 / 1 / 1 |
| 512/1 | 0.000 / 0.001 / 0.001 | 0.000539 [0.000208; 0.001001] | 1 / 0 | 1 / 1 / 1 |
| 512/8 | 0.000 / 0.001 / 0.001 | 0.000569 [0.000308; 0.000938] | 8 / 0 | 1 / 1 / 1 |
| 512/32 | 0.001 / 0.000 / 0.001 | 0.000547 [0.000014; 0.000698] | 32 / 0 | 1 / 1 / 1 |
| 512/128 | 23.092 / 25.203 / 22.035 | 23.091761 [22.035164; 25.202569] | 32 / 96 | 97 / 97 / 97 |

Run sets: `c-t-backlog-n{128|512}-b{0|1|8|32|128}-ordinary-r{1|2|3}-control`. Максимум ordinary128 —25,202612s≤30s, без новых requests. Нет вывода о independent arrivals или произвольной большой истории.

Audit отдельными6 runs `c-t-backlog-n{128|512}-b128-audit-r{1|2|3}-control`: фактический CoreDispatcher и Runtime helper учтены раздельно по фазам. В каждом startup1call/max32/32IDs; service97calls/max1/96IDs; shutdown1call/max32/0IDs, total99calls/128IDs. Лишние вызовы через polling recovery не найдены. Foreground accounting в ordinary commands/burst:128 прежних Runtime entries, startup1 и shutdown1 плюс наблюдаемое число service units; terminal dispatch attempted точно равен128+2+service_units. Это не97 событий service сверх startup.

| Audit history/repeat | Ready→empty, s | Max units/turn | Max turn, ms (instrumented) | Max CPU overshoot, ms | Max unit CPU, ms | Budget denials |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 128/r1 | 14.054018 | 8 | 123.587150 | 18.722746 | 32.518899 | 84 |
| 128/r2 | 12.090084 | 7 | 115.727851 | 18.317157 | 23.240681 | 72 |
| 128/r3 | 12.000747 | 7 | 116.874734 | 16.598450 | 22.346821 | 72 |
| 512/r1 | 23.000654 | 4 | 140.780223 | 34.310898 | 41.771004 | 138 |
| 512/r2 | 24.089125 | 5 | 140.053669 | 33.854524 | 46.088037 | 144 |
| 512/r3 | 22.041188 | 4 | 133.376225 | 29.336726 | 40.860287 | 132 |

Во всех582audit service units последний fresh allowed=true, max_events=1; начало unit после turn deadline100ms не найдено, turn≤8units, busy spacing≥100,095611ms. Max end-to-end turn marker140,780223ms включает observer overhead; внутренний max_turn140,746242ms. Это cooperative overshoot завершаемой unit, не нарушение hard timeout, которого контракт не обещает. Функциональные tests дополнительно покрывают stop/reentrancy и отсутствие admission после budget=false.

**F14-AC04 FAIL:** запрет admission новых service units после allowance соблюдается, однако его второе обязательное условие overshoot≤CPU последней операции не выполняется при непрерывных foreground commands. Во всех24candidate commands/burst cases peak overshoot687,819949–829,270169ms, хотя максимальная отдельная command CPU не более38,799ms. Самый наглядный run `f141-qual10-c-t-burst-n512-b0-ordinary-r1-control-20261205T173545Z`: overshoot**829,270169ms**, max отдельной outer command**35,764029ms**. В `f141-qual10-c-b-commands-n128-b0-ordinary-r1-control-20261205T173545Z`: **687,819949ms** против **18,067912ms**; здесь нет queue-inclusive burst смешения.

Причина по фактическому control flow: CpuWindow учитывает каждую foreground команду, но ServiceLoop продолжает принимать следующие команды при отрицательном allowance; только service admission заблокирован. Поэтому накопленный peak превышает стоимость одной непрерываемой операции. Markers command_start/end позволяют отделить outer ServiceLoop command от вложенного ReleaseSession observer; их CPU разности сохранены в measurements.commands_cpu. Это несоответствие утверждённому условию, а не доказательство неправильного счётчика или разрешение изменить приоритет control. Данные observer не являются profiling-free абсолютной CPU характеристикой; разница на порядок и более не скрывается округлением. Исправление/изменение scope требует отдельного решения; в регистрации код не меняется.

### 10.4. Matched latency и F14-AC07

Одинаковые corpus/seed/observer, fresh B/C processes, r2 порядок C/B; nearest-rank ceil(q*n)-1. Gate — **median трёх per-case p95**, как зафиксировано до серии в `measurement-v8-before-preflight.json`. Burst p95 включает ожидание в finite producer queue; это отдельный workload, не individual service-unit latency. Burst состоит из тех же128 report commands и не исключается из command latency gate после получения отрицательного результата.

| Workload/profile/history | B p95 r1/r2/r3, ms | C p95 r1/r2/r3, ms | median B→C, ms | C/B | Предел C, ms | Gate |
| --- | --- | --- | --- | ---: | ---: | --- |
| commands/B/128 | 16.037 / 18.772 / 13.389 | 16.088 / 18.371 / 14.633 | 16.036610→16.087833 | 1.003194129 | 19.243932 | PASS |
| burst/B/128 | 1361.142 / 1386.105 / 1376.363 | 1656.781 / 1450.856 / 1720.666 | 1376.363221→1656.780706 | 1.203737996 | 1651.635865 | FAIL |
| commands/B/512 | 27.578 / 28.121 / 29.361 | 29.852 / 27.208 / 27.789 | 28.121485→27.788629 | 0.988163641 | 33.745782 | PASS |
| burst/B/512 | 2455.582 / 2543.207 / 2723.140 | 2890.950 / 2623.997 / 3136.360 | 2543.206519→2890.950428 | 1.136734436 | 3051.847823 | PASS |
| commands/T/128 | 13.789 / 17.657 / 17.627 | 14.724 / 16.497 / 16.639 | 17.626611→16.497030 | 0.935916155 | 21.151933 | PASS |
| burst/T/128 | 1472.633 / 1578.117 / 1436.189 | 1430.441 / 1501.897 / 1517.433 | 1472.632668→1501.896965 | 1.019872095 | 1767.159202 | PASS |
| commands/T/512 | 28.042 / 31.447 / 33.956 | 33.749 / 32.123 / 30.233 | 31.446977→32.122924 | 1.021494817 | 37.736372 | PASS |
| burst/T/512 | 3382.803 / 3177.510 / 3091.621 | 3146.347 / 3165.052 / 2949.650 | 3177.510086→3146.346950 | 0.990192593 | 3813.012103 | PASS |

**F14-AC07 FAIL:** backlog conjunct проходит, но burst/B/history128 ratio**1,203737996>1,20**:1656,780706ms>1651,635865ms, превышение предела5,144841ms. Доля ухудшения20,373800%; малая величина превышения не отменяет frozen gate. C r1/r2/r3=1656,780706 /1450,855642 /1720,665815ms; spread и минимум не используются для выбора удачного repeat. Исходные runs: `f141-qual10-{b|c}-b-burst-n128-b0-ordinary-r{1|2|3}-control-20261205T173545Z`, шесть точных IDs в latency-groups/case-ledger. Доказанной причины burst ухудшения не установлено: **UNKNOWN**; host variation и framing overhead — гипотезы, не установленный root cause. Остальные7групп проходят median gate; результаты каждой пары также сохранены без исключения отрицательных repeats.

Полные per-case p50/p95/p99/max, min/max всех6144 raw samples, SELF CPU/RSS и latency всех повторов — case-ledger/measurements/command-raw-samples. Эти снимки не смешаны с прежними6c87b88/V5–V9 пилотами.

### 10.5. IDs, acknowledgement, provenance и остановка

В143 qualification случаях6144 offered report commands =6144 accepted IDs =6144 completed IDs;1782 отдельно заранее admitted Core IDs =1782 receipts, все disposition=forwarded. Pending=0, uncertain=0 для **этих завершённых контролируемых случаев**. Offered здесь локальный finite workload, не producer с независимым расписанием. Invalid frames не являются accepted Events. Каждый ID независимо найден ровно один раз в Raw и finalized done/skipped ledger, events_processed согласован с finalized, Memory source refs разрешаются к существующим Raw IDs. Snapshot memory.db/core_state.db quick_check=ok, physical Raw/SQLite/state readback побайтно/значимо согласован с artifact readback; старые источники не заменены summaries.

Содержимое Events, Memory status/content/importance/merge targets/source contents в24matched B/C report/burst парах совпало. Технические UUID/timestamps не сравниваются между независимыми instances, но проверены внутри каждого. Existing effects/recovery/agent/negative guards дополнительно подтверждены full regression; service profile не производит автономных Tool effects. Это не exactly-once гарантия для неподтверждённых requests при произвольном SIGKILL/power-loss.

30fresh EOF/SIGINT/SIGTERM случаев: profile B/T, history128, r1/r2/r3; partial отдельно. Ниже каждый safe stop sample, ms. State saved, lock released, exit0 и readback подтверждены во всех случаях; startup/unit signal boundaries и fault save/recovery дополнительно проверены57новыми тестами.

| Profile / stop / partial | request→safe r1/r2/r3, ms | request→exit r1/r2/r3, ms |
| --- | --- | --- |
| B/eof/False | 0.605 / 0.680 / 0.059 | 34.862 / 39.995 / 24.900 |
| B/sigint/False | 49.894 / 50.199 / 50.005 | 88.927 / 98.893 / 93.021 |
| B/sigint/True | 50.040 / 49.922 / 49.989 | 78.402 / 79.240 / 78.567 |
| B/sigterm/False | 49.985 / 49.985 / 50.007 | 81.964 / 85.934 / 78.374 |
| B/sigterm/True | 50.190 / 50.040 / 49.614 | 75.511 / 79.304 / 80.979 |
| T/eof/False | 0.064 / 0.103 / 0.067 | 46.403 / 59.995 / 59.958 |
| T/sigint/False | 49.485 / 50.011 / 50.215 | 100.264 / 99.586 / 96.239 |
| T/sigint/True | 49.950 / 52.378 / 49.494 | 101.050 / 115.814 / 96.296 |
| T/sigterm/False | 49.977 / 49.855 / 49.835 | 96.614 / 100.147 / 108.451 |
| T/sigterm/True | 50.146 / 50.188 / 49.995 | 118.616 / 106.154 / 114.493 |

Run sets: `c-{b|t}-idle-n128-b0-ordinary-r{1|2|3}-{eof|sigint|sigterm}{-partial}`; полный suffix и native paths в inventory. Short0,2s wait сигналов не считается30s idle measurement.

| Expected negative suffix | Actor phase/reason | Actor exit | input→failure, s | Peak input bytes | State saved |
| --- | --- | ---: | ---: | ---: | --- |
| utf8 | FAILED/INVALID_FRAME | 1 | 0.000445459 | 1 | нет, durable awake сохранён |
| truncated | FAILED/TRUNCATED_FRAME | 1 | 0.000430097 | 1 | нет, durable awake сохранён |
| oversized | FAILED/FRAME_TOO_LARGE | 1 | 0.064741923 | 65536 | нет, durable awake сохранён |
| timeout | FAILED/FRAME_TIMEOUT | 1 | 5.000866013 | 6 | нет, durable awake сохранён |
| null | FAILED/INVALID_CONTROL | 1 | 0.000514610 | 4 | нет, durable awake сохранён |

Эти5runs имеют prefix `f141-qual10-c-b-invalid-n128-b0-ordinary-r1-control-...-20261205T173545Z`. No fake STOPPED, no sleep/finally retry, данные/ledger/pending сохранены, lock release и ненулевой actor exit наблюдаемы. A2 parent success означает только совпадение ожидаемого negative outcome.

**F14-AC09 BLOCKED / UNKNOWN только для точного real-time assembly≤5s:** FRAME_TIMEOUT наблюдён через**5,000866013s** от parent input_sent до failure marker. Timestamp первого фактически прочитанного byte/FDControl.started не экспортирован, поэтому эту величину нельзя ни объявить exact assembly duration, ни округлить до5,000s и выдать за PASS. Исполненный fake-clock test подтверждает deadline/expiry policy в5s; остальные отказные сценарии/bounded buffer/finiteness проходят. Первичные данные не позволяют установить строгое wall-time выполнение всего conjunct≤5s. Порог не меняется, новый timing тест в регистрацию не добавляется. Это пробел наблюдаемости текущей серии, не установленная ошибка ledger/recovery.

### 10.6. Отдельный R-08 и полная регрессия

`f141-r08-c-20261205T173545Z`: A2 COMPLETED/exit0, A3 CONSISTENT/authoritative. `artifacts/r08.json` source_sha=36e2a7a, checkout_clean=true,128reports, model_calls0, identity_reopen=true, event_index_complete=true, source_links=ALL_ACCOUNTED, sandbox_effects1, FUNCTIONAL_GATE_PASS. Ресурсный вердикт R-08 **PASS в штатном ограниченном профиле**: p50**6,021ms**, p95**7,937ms<100ms**, p99**10,080ms**, peakRSS**34732KiB<262144KiB**, throughput165,02reports/s. A2 duration2,740709s; primary performance_status остаётся MEASURED_NOT_SLO_GATED, поле JSON не переписано. Sandbox/effect gate — отдельный прежний release маршрут, не включение Tools в service.

| Full regression | PASS | FAIL | ERROR | SKIP | Всего IDs | JUnit time, s |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Принятая F1.3a,6d5b433 (`f13a-full-c-20261204T192220Z`) |3831|0|0|38|3869|535,283|
| Candidate36e2a7a (`f141-full-c-20261205T173545Z`) |**3888**|**0**|**0**|**38**|**3926**|**523,050**|

Все3869 существовавших **исполненных** IDs/исходов/причин SKIP сохранены, missing0/changed0. Новых57, все PASS:22control+22lifecycle+13Runtime tests. Сравнение идёт по classname+parameterized name из JUnit; различия duration не считаются изменением исхода. Полный список57новых и38SKIP — regression-comparison.json. Не используется collection3926 вместо execution.

Пропуски:31 `desktop unavailable`,6 `Desktop unavailable`,1 `Tk display unavailable`. Это37desktop/1Tk headless ограничения с теми же ID и причинами baseline; **не PASS**. Owned headless gate запускается с очищенными DISPLAY/WAYLAND_DISPLAY, без deselection. pytest stdout и XML сверены: stdout `3888 passed, 38 skipped in 523.23s`, JUnit time523,050s; A2 total524,277081s включает runner overhead. Результат не характеризует2h/24h устойчивость или произвольную concurrency. Старое наблюдение F1.3a421,797→535,283s и его UNKNOWN root cause сохраняется: нынешняя длительность не устанавливает причину прошлой разницы.

### 10.7. Итоговая матрица F14-AC01–12

| ID | Статус | Исходные runs / факты | Предел и ограничения |
| --- | --- | --- | --- |
| F14-AC01 | PASS |102normal C,30signals/EOF,57new full tests; wake1/session2, safe→saved→lock→exit0, failure/save/lock/reentrancy tests PASS | Один owner/lifecycle, без доказательства произвольной concurrency/power-loss |
| F14-AC02 | PASS |6audit backlog128 + runtime tests;582service calls max_events1; turn≤8, late deadline admissions0, stop/failure guards | Cooperative100ms; max internal turn140,746ms, начатая unit завершена |
| F14-AC03 | PASS |12C idle30s,3/group B/T×128/512; CPU0,099006–0,136626%,30turns, gap≥1,000043s, Raw/state unchanged; wait-policy test PASS | CPU≤1%, idle≤1Hz; requested wait≤250ms; не endurance |
| F14-AC04 | **FAIL** | Все24C command/burst runs; конкретные B128commands-r1 и T512burst-r1 выше; overshoot687,820–829,270ms, individual command≤38,799ms | CPU100ms/1s, запрет новых service units соблюдён; conjunct overshoot≤последней операции не выполнен |
| F14-AC05 | PASS, квалифицированная область |107C including negatives; peak46096KiB, input≤65536, retained391/130; max-frame/no-prefetch tests PASS |≤256MiB,≤64KiB+overhead,1frame,512records; parsed JSON bytes отдельно не измерены, arbitrary payload не квалифицирован |
| F14-AC06 | PASS |102normal C, all groups safe max52,378ms, ordinary p95=50,187982ms, audit p95=0,077346ms; startup max1,659541s/shutdown0,026077s; lock/exit markers | p95safe≤500ms, каждый startup/shutdown≤5s; failure paths отдельно |
| F14-AC07 | **FAIL** |30ordinary backlog runs проходят≤30s; matched6B128burst runs median1656,780706>1651,635865ms, ratio1,203737996 |1,20×B приB≥5ms; burst не исключён; remaining7groups PASS |
| F14-AC08 | PASS, проверенная область |143physical readbacks,6144/6144reports,1782/1782receipts,pending0;24semantic matched pairs; full recovery/provenance/fault tests | Нет потери/дублирования accepted ID; не exactly-once unacknowledged kill |
| F14-AC09 | **BLOCKED** |5negative outcomes correct/finite, control/EOF/partial tests PASS; timeout5,000866013s input→failure, first-byte timestamp отсутствует | Exact wall-time assembly≤5s UNKNOWN; округление/новый slack не применены |
| F14-AC10 | PASS | Отдельный R-08/128 PASS7,937ms/34732KiB; full legacy/specialized/default tests PASS, noLLM/noSleep service composition | R-08 отдельный gate, не перенос на произвольный service workload |
| F14-AC11 | PASS | Full3926executed IDs:3888PASS/0FAIL/0ERROR/38SKIP;3869prior unchanged+57newPASS | Headless37desktop/1TkSKIP не PASS; experimental C0/R1 tests не baseline |
| F14-AC12 | PASS, заявленная область |145exact manifest entries, allplans/inputs/artifacts checked; A3 consistent/authoritative/issues0/missing0/unsupported0; allrepeats/raw retained | Недостаточная temporal coverage AC09 явно зарегистрирована; A2/A3 не semantic/performance verdict |

Каждый run/значение/ограничение раскрыты в таблицах10.2–10.6 и новом immutable derived inventory. Критерии не ослаблены; FAIL не заменён scoped PASS по собственной инициативе разработчика.

### 10.8. Ограничения, Git и передача владельцу

Серия завершена; **повторная команда запуска не требуется и не предлагается**. Для дальнейшей работы нужно отдельное решение владельца по несоответствию CPU overshoot, burst gate и недостаточной временной наблюдаемости. Нельзя исправлять их, менять thresholds или принимать реализацию в этой регистрации. Если будет дано scoped owner acceptance, нынешний технический verdict/FAIL/BLOCKED сохраняются как исторический факт.

GAP-11–13 OPEN, F1.3b_RESEARCH_COMPLETED_IMPLEMENTATION_DEFERRED, C0 AC-06 FAIL, R1 AC-06 NOT_RUN/negative preflight и незавершённые8MiB сохранены. No F1.5, Sleep8MiB, M/A/C, C0/R1 integration или повтор измерений. Desktop/Tk, endurance, произвольные источники/история/нагрузка и защита от обходящего cooperative lock кода не подтверждены.

Документационная регистрация выполняется в текущей ветке `codex/anima-f1-4-service-lifecycle`, без merge/main/переписывания истории. Implementation/tests/config/scripts/labs должны оставаться точным36e2a7a subtree; это и новый documentation SHA/remote/clean state фиксируются в новом `registration-finalization.json`. Short documentation/static checks относятся только к этому документационному изменению; результаты серии закреплены за исходными B/C, не за документационным SHA. Окончательная приёмка остаётся за владельцем.

### 10.9. Проверки документационной регистрации

`tests/test_documentation.py`: **27 PASS /0 FAIL /0 ERROR /0 SKIP**, JUnit8,317s (stdout8,32s), отдельный scratch вне Evidence. До commit: `git diff --check`, `scripts/update_docs.py --check`, `scripts/check.sh` — exit0;264страницы/2036local links,510Python/21Bash/3JSON, architecture refs valid. После commit эти три штатных static checks повторяются на чистом exact documentation SHA через A2/A3, с первичными логами в новом native run. Полная серия не повторяется: изменения ограничены README/docs, implementation subtrees идентичны испытанному36e2a7a. Финальные SHA и результаты post-commit checks — registration-finalization.json нового Evidence.

## 11. F1.4.1-R1 — совместимость бюджета/задержки и независимый AC09, 06.12.2026

**Текущий статус R1: F1.4.1-R1_PARTIAL_CPU_LATENCY_CONFLICT.** При измеренных затратах узкий admission-only путь к совместному AC04/AC07 не обоснован. CPU throttling foreground **не реализован**, новая полная квалификация/команда её запуска **не подготовлены**. Независимо исправлен дефект deadline FDControl и добавлена наблюдаемость, но строгая фактическая граница отказа5s в real-FD измерении дала **FAIL**, а не округлённый PASS. Дальнейшие изменения остановлены до решения владельца.

Исходный **F1.4.1_PARTIAL_ACCEPTANCE_GATES_FAILED**, AC04 FAIL, AC07 FAIL и AC09 BLOCKED на36e2a7a сохраняются в разделе10 без изменения. R1 не является его приёмкой. Успешные tests/старый R-08 не отменяют model conflict и отрицательный real-time result.

### 11.1. Snapshots, scope и Evidence

| Объект | Идентичность / область |
| --- | --- |
| Исходная ветка/документационный SHA | `codex/anima-f1-4-service-lifecycle` / `81cb37db9bb3f0544614a988967c50cd064d18fa`, исходное дерево чистое |
| Измеренный CPU/latency snapshot | `36e2a7aea390d2cd9677b1b2574256787a725f7f`; matched baseline `7b36cacb4715e4a275c9efd9aea31ebab45c4e85` |
| Новая ветка от81cb37d | `codex/anima-f1-4-1-r1`; исходная ветка/история сохранены |
| **Implementation R1, только AC09** | **`4440fe0c49199fa4c7f5f93cd5a8b9caaa3b14fb`** |
| Short exact run | `f141r1-targeted-20261206T121117Z` |
| Новое Evidence / scratch | `/home/vanko/ANIMA-Evidence/development-sources/F1.4.1-R1-20261206T120310Z/` / `/home/vanko/ANIMA-Test-Scratch/F1.4.1-R1-20261206T120310Z/`, scratch вне Evidence |

Все128команд/очередь/первичные профили/порог/median3 неизменны. Criteria section3 SHA-256 `a5b5c56a913a661d1fd5b65e9369d18405d9031bd908eb3f27241bcf72e22c50` проверен до изменений/измерений и после документационной актуализации. Старые145исполнений не повторялись. Старый observer V10 и Sleep Observer V3 не изменены; новый short observer `real-fd-v1.py` имеет отдельный SHA-256 `1aac60210d3f5fb416adcacac82094a947078198a69e258989ac1dcb1a26ed4e` в frozen plan/`measurement-freeze.json`.

### 11.2. Что восстановлено из первичных данных, а что является моделью

Исходные runs: `f141-qual10-c-b-burst-n128-b0-ordinary-r{1|2|3}-control-20261205T173545Z`, matched B с `qual10-b-b-burst`, все точные paths/hashes в `cpu-compatibility-v3.json`. В каждом128report operations;129-й outer marker относится к stop и не выдан за report. Использованы outer ServiceLoop command_start/end, вложенные ReleaseSession markers исключены из двойного CPU учёта. Каждый command CPU — разность process_time, execution wall — разность monotonic. Во всех384operations исходные CPU/latency/markers и порядок сохранены в `cpu-operations-v3.csv`/JSON.

**Измерено:** process CPU каждой команды и суммарная стоимость; исходная latency каждого ответа, peak CpuWindow overshoot; monotonic markers ready/start/end. CPU init лежит между startup_end и ready: ширина18,709 /16,277 /16,829µs по r1/r2/r3. В ordinary burst нет exported allowed() samples; точные промежуточные CPU-window values не называются измеренными.

**Восстановление с ограничением:** parent absolute offer/receipt timestamps не были экспортированы. Оценка offer=`outer_command_end − recorded_latency`, queue wait=`command_start − offer_est`. Transport/parent scheduling lag неизвестен; estimate может даже оказаться чуть раньше ready, это не реальная pre-ready подача. Поэтому exact waiting/window timeline из старых artifacts недоступна. Оценённый разброс offers0,247 /1,051 /1,970ms поддерживает сценарий быстро поставленного burst, но не является доказанным пределом parent lag. В модели исполнение не начинается до ready. Нового CPU-burst испытания не потребовалось для решения о продолжении: разрыв модели/gate на порядок больше этой временной неоднозначности; результат не объявляется доказательством невозможности для любой будущей архитектуры.

**Модель admission:** FIFO128 без отказов и сокращений, использует измеренные CPU costs/длительности и оценённые offers; до очередной операции проверяется used<100ms, при исчерпании ожидание следующего1s window, начатая операция заканчивается. Spanning operation консервативно заряжается в заканчивающееся окно, как текущий CpuWindow; queue waiting остаётся в latency. Setup/empty service/control/другая SELF работа отброшены в пользу выполнимости. Отдельная CPU-only модель убирает I/O/wall stalls и считает offers вt0; это **благоприятная оценка, не математическая нижняя граница latency**. Непрерывная оптимальность фазы не доказывается; дополнительно проверены100фаз с шагом10ms. Все эти значения — **MODEL_NOT_MEASUREMENT**, не candidate benchmark.

| Повтор | Измеренный CPU128, s | Max CPU одной команды, ms | Измеренный p95 C, ms | Max queue wait estimate, ms | Модель p95, ms | CPU-only p95, ms | Минимум100проверенных фаз CPU-only, ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| r1 | 1.438529223 | 17.741757 | 1656.780706 | 1730.262523 | 12106.047144 | 12091.675158 | 11182.165269 |
| r2 | 1.247513488 | 15.967969 | 1450.855642 | 1513.638042 | 11023.943473 | 11020.991520 | 10131.069753 |
| r3 | 1.491830671 | 21.163531 | 1720.665815 | 1788.359181 | 13075.250438 | 13061.421871 | 12140.521816 |

Frozen aggregation: nearest-rank `ceil(0,95×128)-1` (122-я порядковая статистика), затем **median трёх per-repeat p95**; не pooled quantile и не выбор лучшего повтора. Baseline median1376,363221ms, исходный C median1656,780706ms. GateAC07=**1651,635865ms**. Admission model median=**12106,047144ms**, favorable CPU-only median=**12091,675158ms** (в7,321раза выше gate). Даже минимум в100проверенных фазах по каждому повтору10,131–12,141s существенно выше1,652s. Нельзя спрятать этот разрыв исключением queue waiting или сокращением burst.

Модель не учитывает будущие изменения CPU cost, caching, I/O, планировщик ОС, новую обратную связь producer/backpressure или новую service композицию. Включение пропущенных расходов обычно удорожает исполнение, но формальный закон/универсальное impossibility proof не заявляется. Совместная выполнимость для нынешней стоимости не подтверждена; простое добавление ожидания allowance не является реалистичным исправлением обоих gates. Для другого решения нужен выбор владельца: сохранить требования с более существенным сокращением стоимости либо отдельно пересмотреть границу бюджетирования/workload/latency. Никакой из этих вариантов не утверждён этой работой; пороги/агрегация не менялись.

Пункт2 задания условный: совместный реалистичный путь не найден, поэтому CPU admission patch, runtime burst preflight, новые idle/backlog/stop-under-exhaustion measurements **NOT_RUN**. Это не их PASS и не испытание несуществующего CPU candidate. AC04 и AC07 сопоставлены на одном **исходном измеренном36e2a7a**; модель гипотетического throttling не получает SHA нового product candidate. Новая implementation4440fe0 ниже относится только к независимому AC09.

### 11.3. Независимое изменение FDControl и RED/GREEN

Обнаруженный по RED фактический дефект36e2a7a: expiry проверялся перед select и после него, но newline внутри4096-byte read quantum принимался без новой проверки deadline; затем started сбрасывался. При переводе управляемых часов на5,000/5,001s непосредственно в os.read(newline) прежний маршрут принимал кадр. Это не только отсутствующий timestamp.

В4440fe0 изменён только FDControl и добавлен `tests/test_service_frame_deadline.py` (12tests). `CpuWindow`, `ServiceLoop`, Runtime, session, budgets/dispatch/recovery и прочие определения service.py **AST-identical81cb37d**. Прежние tests/configs не менялись.

- Timestamp `read_at=clock()` снимается сразу после успешного os.read; первый byte задаёт first_byte_at/deadline_at=first+5. Одна и та же внедряемая monotonic clock используется для всех внутренних отметок.
- Expiry проверяется для каждого прочитанного byte/newline **до** buffer reset/JSON decode/принятия. При `read_at>=deadline_at` — FRAME_TIMEOUT; ровно на границе отказ. Нет нового epsilon/slack.
- `frame_status()` возвращает независимую копию O(1) metadata **только последнего** frame: first_byte_at, deadline_at, completed_at (newline), accepted_at (после decode), expired_at (логический срок), rejected_at (фактическая регистрация), outcome/reason. Не создаётся история/counter framework/экспорт на диск. Assembly completion и конец JSON decode различаются.
- Content/UTF8/JSON/size/error semantics сохранены; old constructor signature/ServiceLoop status не получили новых обязательных аргументов. FDControl subclasses/overrides в проекте не найдены. Default service/release, lock/stop handlers и input order не изменены.

RED: **12 FAIL**, XML/stdout сохранены; четыре failures демонстрируют принятие позднего newline, остальные относятся к отсутствующей новой metadata API. RED запуск использует исходную FDControl implementation с добавленными ещё незакоммиченными tests, не выдаётся за clean candidate measurement. Первый local GREEN69PASS сохранён отдельно; затем exact4440fe0 native GREEN: **139PASS /0FAIL/0ERROR/0SKIP**, JUnit12,627s. Это127прежних целевых tests+12новых, включая все57tests F1.4.1. New-module exact boundary before/at/after × within/between quantum, late detection5,2s, invalid UTF8/JSON/null, copy/latest-frame/blank input проходят.

Собрано3938IDs=3926предыдущих+12новых, missing0; новые12исполнены PASS в targeted. Collection не заменяет full regression: исходы всех3938на4440fe0 ещё **NOT_RUN**. Старые3888PASS/38SKIP и R-08 относятся к36e2a7a. Функциональная целевая проверка не объявляется performance/полной квалификацией новой ветки.

### 11.4. Реальные FD: expiry отдельно от регистрации отказа

Native A2 `f141r1-targeted-20261206T121117Z`, producer `real-fd-v1.py`, exact4440fe0. Четыре свежих owned child processes, обычные pipes, реальный time.monotonic; без Runtime/Raw/user data, AS1GiB, precheck RAM≥2GiB/free disk≥max(2GiB,20%), finite input/observer/cleanup, children наследуют A2 group. Internal times ниже сняты **внутри child FDControl**. Parent send time сохранён отдельно. Targeted+real-FD aggregate duration33,935059s, оба внешних step exit0; A3 CONSISTENT/authoritative/issues[],missing[],unsupported[].

Режимы «at/after» — запрошенное время отправки newline, не утверждение точного попадания ОС в boundary. В них control успел зарегистрировать timeout до чтения newline (completed_at=null); точный newline внутри одного quantum доказан отдельными controlled-clock тестами. До deadline accepted frame содержит неизменённый status request. Expected FRAME_TIMEOUT обработан измерительным child; его exit0 означает совпадение ожидаемого отказа, не service STOPPED и не PASS строгого wall gate.

| Case | first_byte_at | deadline_at (expired_at равен ему при timeout) | completed_at | rejected_at | first→completion/reject, s | parent send→registration, s | deadline→reject, ms | Строгий5s wall gate |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| before | 5642.881759909 | 5647.881759909 | 5647.781893137 | — | 4.900133228 | 4.900223097 | — | PASS |
| at | 5647.966975030 | 5652.966975030 | — | 5652.967076551 | 5.000101521 | 5.000140942 | 0.101521000 | FAIL |
| after | 5653.156110559 | 5658.156110559 | — | 5658.156392429 | 5.000281870 | 5.000326590 | 0.281870000 | FAIL |
| partial | 5658.353739737 | 5663.353739737 | — | 5663.354011633 | 5.000271896 | 5.000350520 | 0.271896000 | FAIL |

**R1 AC09 FAIL в строгой real-time области**: фактическая регистрация отказа произошла через5,000101521 /5,000281870 /5,000271896s от прочитанного первого byte. Это превышение0,101521–0,281870ms не округляется до PASS, не списывается на новый допуск. Expired_at=deadline — запланированная граница, **не свидетельство**, что процесс физически зарегистрировал отказ ровно в этот момент. Причина задержки между expiry и reject не разложена по wakeup/scheduling/interpreter (**UNKNOWN**). Защита от принятия позднего newline проходит; строгая граница всей реальной регистрации отказа — нет. Исторический AC09 BLOCKED на36e2a7a не заменён этим результатом: это новая измеренная область на4440fe0.

Если владелец определит требование как запрет **acceptance после deadline** с отдельно наблюдаемой registration latency, это будет отдельное решение. Настоящая работа не меняет ни текста5s, ни его прежней строгой трактовки; hard real-time обещание для Linux/Python не добавлено. Измерения не повторялись ради удачного исхода.

### 11.5. Матрица F14-AC01–12: исходное состояние отдельно от R1

| ID | История36e2a7a (не меняется) | R1/4440fe0, фактический статус | Область результата / остающееся |
| --- | --- | --- | --- |
| F14-AC01 | PASS | PASS, targeted | Lock/lifecycle/reentrancy/normal/failure/signal tests в139PASS; full timing qualification не повторялась |
| F14-AC02 | PASS | PASS, targeted | Существующие quota/deadline/unit tests проходят; CPU/service admission code не менялся; нового ordinary/audit backlog run нет |
| F14-AC03 | PASS | NOT_RUN полный gate | Idle policy test PASS; обязательные30s×3 на R1 не запускались |
| F14-AC04 | FAIL | BLOCKED совместная квалификация | CPU patch не выполнялся из-за модели; старый измеренный FAIL сохранён, численные результаты не переносятся на новый SHA |
| F14-AC05 | PASS | NOT_RUN полный gate | Buffer/no-prefetch/copy tests PASS, last-frame metadata O(1); весь RSS/retention128/512 workload на R1 не измерялся |
| F14-AC06 | PASS | NOT_RUN полный gate | Lifecycle tests PASS, новой серии safe-stop/startup/shutdown timing нет |
| F14-AC07 | FAIL | BLOCKED совместная квалификация | Модель median12,106s противgate1,652s; это model, не candidate timing; старый burst FAIL остаётся |
| F14-AC08 | PASS | PASS, targeted | Прежний event/agent/Memory/provenance/recovery target набор PASS; Raw/Memory/effects код не менялся; full R1 NOT_RUN |
| F14-AC09 | BLOCKED | **FAIL строгий wall gate** |12new deadline tests PASS;4real-FD functional outcomes expected; three actual timeout ages>5s; no late acceptance |
| F14-AC10 | PASS | NOT_RUN отдельный R-08 | Legacy/release/noLLM targeted PASS, tiny existing gate не заменяет отдельный R-08 для4440fe0 |
| F14-AC11 | PASS | NOT_RUN full regression |3938collected/missing0,139targetedPASS; старые3888PASS/38SKIP относятся только к36e2a7a |
| F14-AC12 | PASS | PASS, short scoped Evidence | Exact4440fe0, frozen criteria/observer/plan, A2/A3 short run,384primary-operation reconstruction/model and negatives retained; full plans intentionally absent |

PASS targeted не означает formal acceptance всех профилей. BLOCKED по совместной квалификации — остановка по отрицательной оценке, не отсутствие разрешения на уже выполненный независимый AC09. Для условных CPU changes критерии не проверялись на вымышленном candidate; все model/measurement/SHA явно разделены.

### 11.6. Передача владельцу, проверки и Git

Нужны отдельные решения по совместимости CPU/latency и по строгой границе реального отказа. Минимальная вставка ожидания CPU решает перерасход ценой многосекундной очереди; релаксация gate/исключение burst/отказы от команд/перенос начала timing не выполнены. Область большего сокращения CPU не открывается автоматически. По отрицательному результату **никакая полная owner series/команда её запуска не подготовлена**. Старая145series/R-08/full не повторяется; новая отдельная полная регрессия/R-08 не запускается до положительного preflight/решения.

Сохранены F1.3b_RESEARCH_COMPLETED_IMPLEMENTATION_DEFERRED, C0 AC-06 FAIL, R1 Sleep AC-06 NOT_RUN и его отрицательный preflight, все Evidence, GAP-11–13 OPEN. Нет F1.5/Sleep8MiB/M/A/C, изменений Raw/Memory/Sleep/diagnostic retention, новых потоков/полномочий/версий релиза.

Implementation commit4440fe0 включает только `anima/service.py`/новый `tests/test_service_frame_deadline.py`. Документационный SHA, соответствие subtrees, чистота и origin фиксируются после отдельного commit в новом Evidence `finalization.json`; короткие документационные/static checks повторяются на exact final docs SHA. Полная квалификация нового implementation не заявляется по успешным docs checks. Окончательная приёмка остаётся за владельцем.

Документационные проверки R1: **27 PASS /0 FAIL /0 ERROR /0 SKIP**, JUnit8.132s; до коммита штатные diff/generated/static checks exit0 (264pages/2049local links,511Python/21Bash/3JSON). После документационного commit три static checks повторяются через A2/A3 на чистом exact SHA; результаты и hash-манифест — в новом Evidence.

## 12. F1.4.1-R2 — решение владельца до реализации

06.12.2026 владелец явно утвердил раздельный background CPU budget100ms/1s и измерение AC09 first-byte→newline; delay фактической timeout registration публикуется отдельно. Решение **F1.4.1-R2_PROTOCOL_APPROVED**, effective section6 [протокола](ANIMA-F1.4-Verification-Plan-RU.md), hash `0c64f9fd909a94c1eb2c78194db5cfb7f857a967a98e8dfa6885e92726827113`. При записи этого решения implementation R2 ещё не начата. Основа85ee4c4/R1implementation4440fe0. Исторические F1.4.1_PARTIAL_ACCEPTANCE_GATES_FAILED, AC04/07FAIL/AC09BLOCKED и R1 CPU model/strict wall FAIL не пересматриваются.

### 12.1. Реализация и новые границы учёта

**Текущий технический статус: F1.4.1-R2_PARTIAL_AWAITING_OWNER_RUNS.** Short preflight положителен; полный набор gates ещё не выполнен и owner acceptance не объявлена. Это новая утверждённая редакция, не исправление исторических verdict путём пересчёта порогов после результатов.

| Объект | SHA / назначение |
| --- | --- |
| Исходный documentation/R1 | `85ee4c4a74bcf4b0aea203d54949acbe364c2622` / `4440fe0c49199fa4c7f5f93cd5a8b9caaa3b14fb` |
| Owner decision/protocol commit **до** реализации | `429487f31527594f24cc5e99ce3f54b433b2af03`; section6 [протокола](ANIMA-F1.4-Verification-Plan-RU.md), F1.4.1-R2_PROTOCOL_APPROVED |
| **Implementation R2** | **`d0ff3fae8beb7f1dd7d9004d668fec8b21bdb6f5`** |
| Рабочая ветка | `codex/anima-f1-4-1-r2` |
| Baseline B | `7b36cacb4715e4a275c9efd9aea31ebab45c4e85`, принятая F1.3a |
| Immutable candidate checkout | `/home/vanko/Projects/ANIMA-F1.4-R2-d0ff3fa-20261206T123056Z` |
| Новые Evidence / scratch | `/home/vanko/ANIMA-Evidence/development-sources/F1.4.1-R2-20261206T123056Z/` / `/home/vanko/ANIMA-Test-Scratch/F1.4.1-R2-20261206T123056Z/` |

ServiceLoop использует `BackgroundCpuWindow`, совместимое расширение прежнего CpuWindow. Прежний публичный CpuWindow/его SELF sampling test не переопределены скрытно; новый service budget явно имеет `cpu_accounting.scope=background_units`. Допуск каждой unit проверяется перед началом; полный CPU scope включает dispatcher/ack/reconciliation/result checks, empty и failed units тоже учитываются. При переходе окна полная стоимость начатой unit консервативно заряжается в ending window; следующая после исчерпания ждёт. До/после units stop/deadline и прежние квоты сохраняются.

Runtime.service_turn получил **необязательный** trusted local `unit_context`, default nullcontext. Generic dispatcher/processor signatures и JSON control не менялись; overrides drain и reconciliation сохранены. В проекте нет specialised service_turn overrides, которым передаётся новый обязательный аргумент. Runtime guards/failure propagation/ledger/Raw/provenance/recovery и транзакционные границы не изменены. В finally metering только CPU/metadata, без retry/sleep/ack. Все прежние service tests проходят.

Скалярный CPU accounting: background_seconds (полные unit scopes), commands_seconds (handle/control command + response, включая ошибки/stop), epoch_self_seconds, process_self_seconds и other_epoch_seconds. Framing/control-policy CPU и shutdown в epoch относятся к other; startup входит в process SELF и имеет отдельные markers. На промежуточном status незавершённый command scope ещё не включён в completed commands total; поэтому это моментальный снимок, не точная финальная разметка каждой инструкции. Whole SELF RUSAGE после worker отдельно включает последующий observer overhead. Ничего не вычитается из опубликованного SELF, 100ms не объявляется hard overall CPU cap.

FDControl R1 byte/newline guards и O(1) frame metadata сохранены. R2 измеряет assembly first-byte→newline; на deadline/после него отказ. Для incomplete frame FRAME_TIMEOUT и фактическая notice latency отдельно. Исторический R1 strict first-byte→reject FAIL не превращён задним числом в PASS. R1 CPU model также сохранена: её вывод относился к прежнему SELF budget, а не к R2 background-only scope.

### 12.2. Short RED/GREEN, binding и методика

До измерений frozen `before-implementation.json`/`measurement-freeze.json` фиксируют owner revision hash `0c64f9fd909a94c1eb2c78194db5cfb7f857a967a98e8dfa6885e92726827113`. Исходный section3/hash `a5b5c56a913a661d1fd5b65e9369d18405d9031bd908eb3f27241bcf72e22c50` не менялся. Новый observer **V11**, SHA-256 `a3258b2623677d754f893b2d3cef60cb426fc52fa182f3bdb828316cef44b273`, — versioned копия V10: те же workload/corpus/timing/semantic readback, добавлены R2 budget audit и partial-runtime case. Все свежие B/R2 пары используют один V11. Real-FD observer V2 имеет отдельный hash в frozen plan. V10/Sleep Observer V3, старые145cases и R1 модели/отрицательные Evidence не менялись.

RED нового CPU набора:5FAIL/1PASS на прежнем коде, сохранены XML/stdout. Затем75PASS service checks и10PASS нового CPU модуля. Exact d0ff3fa short run `f141r2-short-20261206T123056Z`: **149PASS /0FAIL/0ERROR/0SKIP**, JUnit18,043s, плюс4real-FD cases. A2 COMPLETED, оба steps exit0; A3 CONSISTENT/authoritative/issues[],missing[],unsupported[]. Проверены CPU без foreground charge, exhaustion, spanning/multi-window unit, failed unit charged once, stop/EOF/SIGINT/SIGTERM при исчерпанном background, все прежние default/specialised/lifecycle/agent/EventRetrieval/Memory/provenance/recovery targets.

Collected3948IDs=3938R1+10new, исходные test files не менялись. Collection не является full execution: полная регрессия3948 ещё **NOT_RUN**. Новые SourceRef/форматы/кэш/LLM/Sleep/tools не добавлены.

Каждый primary run новый, source/tree clean/exact, fresh synthetic instance/seed131, scratch вне Evidence, RAM/free-disk guards, AS1GiB в probe family. Primary stdout/JUnit/artifacts/физические SQLite/Raw/state snapshots и A2/A3 сохранены. `preflight-summary.json` содержит10case runs+short plan, source/hashes/CPU/ID data; каждый case имеет native receipt. Служебная первая попытка подготовить длинный partial-backlog ID была отклонена штатным80-character guard **до** исполнения; сокращён только label pback, guard/нагрузка/observer не менялись. Пустой scratch и запись подготовки сохранены, completed workload не перезапускался.

### 12.3. AC07: свежие matched burst B/R2

Все128report commands и producer queue wait сохранены. По3fresh repeats, порядок B/C,C/B,B/C, одинаковые corpus hashes и meaningful Event/Memory/provenance readback; technical UUID/timestamps между instances отдельно. Все6144samples старой серии сохраняются отдельно и не смешаны с768samples этих6runs.

| Repeat | B p95, ms | R2 p95, ms | B SELF CPU, s | R2 SELF CPU, s | R2 background / commands / other epoch CPU, s | R2 RSS, KiB |
| --- | ---: | ---: | ---: | ---: | --- | ---: |
| r1 | 1587.589615 | 1681.809843 | 1.740492 | 1.791729 | 0.001244365 / 1.426427094 / 0.028972488 | 36568 |
| r2 | 1666.993481 | 1591.385661 | 1.799939 | 1.694763 | 0.001690328 / 1.333560911 / 0.028103653 | 36196 |
| r3 | 1630.609158 | 1919.444492 | 1.783209 | 2.010619 | 0.002780927 / 1.645296012 / 0.032049618 | 36592 |

Nearest-rank ceil(q*n)-1, затем median3 отдельных p95: B=**1630,609158ms**, R2=**1681,809843ms**, ratio=**1,031399729**, пределR2=**1956,730990ms**. **PASS этой группы**; ухудшение3,139973%, а не прежние20,3738%. Это новые измерения другой редакции/контролей, не исправление old36e2a7a FAIL и не опровержение R1 модели. Min/max/p50/p99 каждого повторa, raw samples/IDs — `preflight-burst-results.json` и artifacts. Все повторы сохранены; baseline variation учитывается свежими matched controls. Остальные7command/burst groups ещё требуют квалификации.

Run IDs: `f141r2-pf-burst-{b|c}-b-burst-n128-b0-ordinary-r{1|2|3}-control-20261206T123056Z`; полные paths/hashes — `preflight-burst-plans.json` и per-run registrations. CPU audit не подмешан в ordinary p95.

### 12.4. Реальное обслуживание, фон и AC09

| Case (на d0ff3fa) | Итог / измерение | CPU background / commands / whole SELF, s | Pending / receipts | RSS, KiB |
| --- | --- | --- | --- | ---: |
| backlog/512/ordinary | ready→empty 23.066565s | 2.734513143 / 0.000009265 / 4.138177 | 0 / 128 | 46012 |
| backlog/128/audit | ready→empty 12.023656s | 1.341312056 / 0.000008088 / 2.078081 | 0 / 128 | 45972 |
| idle/512/ordinary | 2s idle, SELF 0.115922% | 0.001559527 / 0.000009372 / 0.380826 | 0 / 0 | 36048 |
| partial-backlog/128/audit | FRAME_TIMEOUT | 0.618221921 / 0.000000000 / 1.387896 | 42 / 86 | 45744 |

Native IDs: `f141r2-pf-runtime-c-b-idle-n512-b0-ordinary-r1-control-20261206T123056Z`; `f141r2-pf-backlog-c-t-backlog-n512-b128-ordinary-r1-control-20261206T123056Z`; `f141r2-pf-backlog-c-t-backlog-n128-b128-audit-r1-control-20261206T123056Z`; `f141r2-pf-pb-c-t-pback-n128-b128-audit-r1-control-partial-20261206T123056Z`.

Ordinary128/history512: startup доставил32, service96,97unit calls с одной empty, total99dispatcher calls с shutdown. Все128receipts/pending0;23,066565s≤30s от ready, startup1,481472s/shutdown0,018252s отдельно. PeakRSS46012KiB<256MiB, retained trace≤391/timings≤130. Short idle Raw/state hashes неизменны, CPU0,115922%≤1%; **не** обязательные30s×3. Max normal safe в shortcases0,520229ms, max ordinary turn133,493284ms при cooperative100ms; начатая unit не прерывалась. Это short observations, не полные p95 gates.

AC04: в representative audit подтверждён151service admission (97normal+54partial): до каждой unit fresh allowed=true, max_events1; каждый recorded overshoot=max(0,used−0,1)≤CPU соответствующей последней unit. Spanning/multi-window cases также явно покрыты управляемыми clocks. Ordinary backlog max background overshoot38,217288ms; audit backlog23,322327ms. Controller/foreground CPU не скрыты в другом budget и не выданы за background. Busy SELF не сравнивается с idle1% и не объявляется hard10% cap.

Partial-runtime: first byte7598,210098450, deadline7603,210098450, rejected7603,223184034, **notice delay13,085584ms**. Deadline попал внутрь уже выполняемой service unit (подтверждено independent helper start/end); unit закончилась согласованно, затем явный FRAME_TIMEOUT/actor exit1, без sleep/retry. Startup32+service54=86receipts;42оставшихся IDs сохранены pending, receipt/pending sets disjoint и вместе равны128admitted. Raw/finalized ledger/events_processed/provenance согласованы; никаких автоматических ack/drop для42не произошло. Это ожидаемый negative control, A2 parent exit0 не выдаётся за успешный normal shutdown.

Real-FD V2: до границы valid assembly<5s; at/after и incomplete дают FRAME_TIMEOUT, accepted_at=null; exact at5s/после5s newline внутри одного quantum дополнительно проверены controlled clocks. Фактические delays после deadline0,075460/0,268530/0,266259ms опубликованы в `artifacts/real-fd.json`, не округлены до нуля и не сравнены с новым выдуманным допуском. По R2 они отдельная метрика, не gate assembly. Runtime partial даёт дополнительный delay13,085584ms, также не скрыт. Ни один late-completed frame не принят. Исторический R1 strict wall FAIL остаётся исходным результатом.

### 12.5. Матрица F14-AC01–12, редакция R2

Все новые results ниже относятся только к **d0ff3fae8beb7f1dd7d9004d668fec8b21bdb6f5**, protocolR2 и V11/V2. Baseline performance сравнивается с7b36. Old36e2a7a/R1SHA4440fe0 не получают новых PASS; их матрицы разделов10/11 сохраняются.

| ID | Фактический статус R2 | Основание / область |
| --- | --- | --- |
| F14-AC01 | PASS targeted |149targeted, single owner/lock/reentrancy/lifecycle/failure/real signals; full repeated timing pending |
| F14-AC02 | PASS targeted/audit |1event/unit,8/turn,deadline guards;151independent audited units, max turn overshoot опубликован; full repeats pending |
| F14-AC03 | NOT_RUN полный gate |2s idle positive0,115922%, no Raw/state changes;12fresh30s cases остаются |
| F14-AC04 | PASS short scoped |10new CPU tests включая spanning/multi-window/fail/stop;151actual audited admissions и per-unit charge bound; formal146case series pending |
| F14-AC05 | NOT_RUN полный gate |ShortRSS≤46012KiB/trace391/timings130/frame cap tests PASS; все128/512repeats ещё не получены |
| F14-AC06 | NOT_RUN полный gate |Short startup/shutdown/safe укладываются, targetstop tests PASS; p95/full signals qualification pending |
| F14-AC07 | NOT_RUN весь gate |Burst/B128median3 PASS1,031399729; ordinary backlog128/history51223,066565s PASS одного repeat; remaining7groups/all backlog repeats pending |
| F14-AC08 | PASS targeted/short |149targets,3matched semantic pairs, physical readback IDs/ledger/receipts; partial42pending preserved; full compatibility pending |
| F14-AC09 | PASS short по R2 |12deadline tests controlled before/at/after;4real-FD и1Runtime partial expected timeout, notice delays отдельно; qualification repeats pending |
| F14-AC10 | NOT_RUN отдельный R-08 |Default/noLLM/specialised target checks PASS; exact R2 R-08 plan prepared, не исполнен |
| F14-AC11 | NOT_RUN full regression |3948collected=3938R1+10new, missing0;149targetedPASS не заменяют full JUnit/skip classification |
| F14-AC12 | NOT_RUN полный gate |Short exact SHA/observer/corpus/inputs/A2/A3 verified, immutable full plans checked; оставшиеся primary results NOT_RUN |

### 12.6. Самостоятельная квалификация и завершение

**149 immutable plans =146qualification +1completed targeted/real-FD plan +отдельные R-08/full.** Уже завершённые10планов reused:6fresh burst pairs, ordinary backlog512, audit backlog128, partial Runtime и shorttarget/realFD; они не запускаются повторно. **139PREPARED/NOT_RUN.** Short2s idle вне formal30s gate, не подмена. Manifest `owner-series.json` содержит каждый полный ID/SHA/tree/spec/plan hash; sameV11 на всех matched B/C, fresh independent instances,3repeats/чередование порядка. Новые кейсы не являются повтором old145series на36e2a7a.

Квалификация включает все72matched idle/commands/burst,30backlog0/1/8/32/128×hist128/512,6audit,30EOF/signals/partial-stop,5invalid,3partial-runtime; плюс completed real-FD/targets. R-08=`f141r2-r08-c-20261206T123056Z`; full=`f141r2-full-c-20261206T123056Z`. Full JUnit исполняет все3948, без deselection; headless child env очищает DISPLAY/WAYLAND_DISPLAY прежним способом. Будущие SKIP классифицируются по primary XML, не PASS; исходная headless область37desktop/1Tk остаётся ограничением, а не обещанием будущих counts.

Команда (режим `--check` уже выполнен, без исполнения оставшихся139):

```bash
/home/vanko/Projects/ANIMA/.venv/bin/python -B /home/vanko/ANIMA-Evidence/development-sources/F1.4.1-R2-20261206T123056Z/run-owner-series.py
```

Runner валидирует149plans/inputs/provenance/scratch parents, пропускает COMPLETED, регистрирует A2/A3, останавливается на unexpected failed/incomplete execution и не объявляет criteria PASS по COMPLETED/CONSISTENT. После исполнения требуется отдельная регистрация фактических gates; если p95/resource gate не пройдёт, сохранится FAIL. Owner acceptance не вычисляется.

Runtime/config/tests subtrees документационного HEAD должны остаться exactd0ff3fa; SHA/remote/clean state и посткоммитные static checks — новый `finalization.json`. Source tree/команда/tests не подменяются документационным SHA. Исторические F1.4.1_PARTIAL_ACCEPTANCE_GATES_FAILED, AC04/07FAIL/AC09BLOCKED, R1 CPU model/strict5s FAIL, F1.3b_RESEARCH_COMPLETED_IMPLEMENTATION_DEFERRED, C0 AC-06FAIL, SleepR1 AC-06NOT_RUN и незавершённые8MiB сохранены. GAP-11–13 OPEN. Нет F1.5/Sleep8MiB/M/A/C, main merge, новых полномочий или семантической памяти. Окончательная приёмка остаётся за владельцем.

Документационные проверки R2: **27 PASS /0 FAIL /0 ERROR /0 SKIP**, JUnit8,643s. Diff/generated/static до commit exit0:264pages/2064local links,512Python/21Bash/3JSON, architecture refs valid. Owner command `--check` проверил149immutable plans без исполнения. После commit три static checks повторяются на чистом final documentation SHA через A2/A3; `finalization.json` хранит source/subtree/remote identity.

## 13. F1.4.1-R2 — регистрация полной серии, 06.12.2026

**Технический вердикт: F1.4.1-R2_PARTIAL_EVIDENCE_GAP.** Все149планов исполнены и согласованы, численные CPU/latency/idle/backlog/stop/RSS gates проходят, R-08 PASS и full3910PASS/0FAIL/0ERROR/38SKIP. Однако **F14-AC05 BLOCKED**: утверждённый §6 отдельно требует измерить объём materialized parsed JSON, а первичные artifacts/observer не содержат такой метрики. READY_FOR_OWNER_REVIEW как выполненные обязательные критерии не объявляется. Приёмка владельца не вычислялась. Код, тесты, конфигурации и критерии не менялись; испытания не повторялись.

### 13.1. Источники, inventory и зачёт ранее выполненных

Источник: `/home/vanko/ANIMA-Evidence/development-sources/F1.4.1-R2-20261206T123056Z/owner-series.json`;149unique plans:146qualification,1short targeted/real-FD,отдельные R-08 и full. Frozen handoff bf4f990 имел10COMPLETED/139PREPARED; теперь149COMPLETED. `owner-registration-20261206T130524Z.json` содержит те же149unique IDs, all_finished=true. Зачтённые10 —9runtime cases+short plan — встречаются ровно один раз. Первичный journal каждого step имеет ровно один launch_released; всего150steps из-за двух steps short-плана, повторов запуска нет. Нет пропусков, прерываний, timeout, unexpected actor errors или расхождения inventory. Пустой scratch от прежнего отклонённого длинного ID не является ещё одним запуском.

Проверены plan/input/artifact/snapshot SHA-256, required artifacts, все before/after checkout SHA/tree/clean flags;149A2COMPLETED,внешние step exits0, signal/termination_reason=null. A3 повторно проверены штатным read-only `generate(check=True)`:149CONSISTENT/authoritative_final=true,issues=[],missing=[],unsupported=[]. Generic adapter UNKNOWN по ресурсам/adoption не принят за PASS: ниже отдельно рассчитаны gates. Восемь expected negative actors имеют exit1/FAILED (5invalid+3Runtime partial); их parent step exit0 означает ожидаемый отказ, не normal shutdown.

Runtime результаты закреплены за **R2 `d0ff3fae8beb7f1dd7d9004d668fec8b21bdb6f5`** и baseline **B `7b36cacb4715e4a275c9efd9aea31ebab45c4e85`**. Whole trees из manifest проверены, все inputs/corpus соответствует своим snapshots; seed131, свежие synthetic instances, histories128/512,1stream,128reports. SourceTree/CPU results не переносятся на документационный commit. Observer V11=`a3258b2623677d754f893b2d3cef60cb426fc52fa182f3bdb828316cef44b273`, real-FD V2 hash отдельно в short plan. Effective R2 section6 hash=`0c64f9fd909a94c1eb2c78194db5cfb7f857a967a98e8dfa6885e92726827113`, старый section3 hash=`a5b5c56a913a661d1fd5b65e9369d18405d9031bd908eb3f27241bcf72e22c50`; оба неизменны. Среда: Linux7.0.0-44-generic x86-64/Python3.14.4, headless gates; полный allowed environment в receipts.

Новая производная регистрация: `/home/vanko/ANIMA-Evidence/development-sources/F1.4.1-R2-Registration-20261206T134230Z/`. `inventory.json` содержит все149точных Run IDs/SHA/tree/plan hashes/receipts и признаки reused; `measurements.json` — все146повторов и6144latency samples, ID/readback/CPU/window/frame данные; `case-ledger.md`/`case-metrics.csv` — готовая выборка по каждому run; `raw-latency.csv`, `background-units.csv` — все6144samples/1832units; `latency-groups.json`, `aggregates.json`, `regression-comparison.json` — агрегаты и полный test-ID diff. Все146закрытых snapshots независимо прочитаны (read-only SQLite), memory.db/core_state.db quick_check=ok; Raw/ledger/state/Memory sources/receipts соответствуют producer readback. Corpus texts и hashes сверены с физическими Raw.

Run-ID pattern для новых formal cases: `f141r2-qual-{b|c}-{b|t}-{case}-n{128|512}-b{backlog}-{ordinary|audit}-r{1|2|3}-{stop}{-partial|-invalidkind}-20261206T123056Z`. Reused cases имеют frozen pf-burst/pf-backlog/pf-pb prefixes, short=`f141r2-short-20261206T123056Z`. Каждое множество таблиц раскрыто в inventory/case-ledger без wildcard, даже если его repeats имеют разные prefix.

### 13.2. Idle, lifecycle и ресурсы

| C profile/history | Idle SELF CPU%, r1/r2/r3 | Turns за30s | Минимум end→next start, s | Gate |
| --- | --- | --- | ---: | --- |
| B/128 | 0.110485 / 0.110881 / 0.102560 | 30 / 30 / 30 | 1.000037982 | PASS≤1%,poll≤1Hz |
| B/512 | 0.118862 / 0.114928 / 0.114150 | 30 / 30 / 30 | 1.000056095 | PASS≤1%,poll≤1Hz |
| T/128 | 0.106949 / 0.105625 / 0.106482 | 30 / 30 / 30 | 1.000063801 | PASS≤1%,poll≤1Hz |
| T/512 | 0.119251 / 0.110090 / 0.116161 | 30 / 30 / 30 | 1.000068658 | PASS≤1%,poll≤1Hz |

Все12fresh C idle cases30s имеют неизменные Raw/state hashes между ready и stop. Idle пустые drains не меняют processed count; штатный reconcile сохраняет state только при изменении count (код d0ff3fa), wake/sleep/state_saved markers в idle не добавлялись. Requested wait≤250ms подтверждён исполнившимися policy tests; распределение wall jitter select не объявляется самостоятельным hard bound.

102normal C=96ordinary+6audit, один startup wake/одна новая session, identity сохранена; safe→state_saved→lock_released→exit0 во всех случаях. Восемь expected failures сохраняют awake/pending, не вызывают save/shutdown retry и не выдаются за STOPPED. Ниже ordinary и audit **не объединены** в timing aggregates; каждый individual normal startup/shutdown<5s, все safe samples<500ms, поэтому профильные p95 также проходят.

| Cohort / metric | min | median | p95 | max | Предел |
| --- | ---: | ---: | ---: | ---: | --- |
| ordinary/96 / startup/reopen,s | 0.266717035 | 0.351412782 | 1.029372414 | 1.481471670 | каждый≤5s |
| ordinary/96 / shutdown/save,s | 0.006113408 | 0.009440792 | 0.017965602 | 0.043437359 | каждый≤5s |
| ordinary/96 / request→safe,ms | 0.043651000 | 0.071297000 | 50.043022000 | 50.538181000 | p95≤500ms |
| ordinary/96 / request→exit,ms | 25.395950999 | 49.258865000 | 94.289137000 | 127.604088000 | отдельный marker, не safe point |
| audit/6 / startup/reopen,s | 0.657733942 | 0.922989040 | 1.101441368 | 1.101441368 | каждый≤5s |
| audit/6 / shutdown/save,s | 0.009877288 | 0.013983336 | 0.018199618 | 0.018199618 | каждый≤5s |
| audit/6 / request→safe,ms | 0.065423001 | 0.073999000 | 0.108489001 | 0.108489001 | p95≤500ms |
| audit/6 / request→exit,ms | 47.538013001 | 57.267984500 | 72.972413000 | 72.972413000 | отдельный marker, не safe point |

Отдельные30EOF/SIGINT/SIGTERM/partial-stop cases (B/T,history128,r1/r2/r3) все normal/exit0; каждый safe/exit sample и полный ID — aggregates.stop/case-ledger. Startup/unit signal boundaries, failure/save/recovery/lock ownership также исполнились в full JUnit. Короткие0,2s signal waits не засчитаны вместо30s idle.

Численные части AC05 проходят: peak SELF RSS**46432KiB (45,344MiB)<262144KiB**, input peak**65536bytes**, retained trace**391**/timings**130**≤512. Одна incomplete frame/no-prefetch/max-size boundary подтверждены исполненными test IDs `tests.test_service_control::test_frame_boundary_and_no_prefetch_of_second_command` и oversized/partial cases. Но это не отдельное измерение retained parsed JSON object graph.

**AC05 BLOCKED:** в §6 буквально сохранено требование «Объём materialized parsed JSON измерить отдельно». Его не предусмотрели в подготовленном observer: есть input buffer bytes и process RSS, но нет decoded-object bytes. Длина encoded corpus/строки, граница64KiB, значение len(op) в boundary test и RSS не эквивалентны этой метрике. В JUnit нет соответствующего record_property/artifact, в V11/V2 и tests нет измерения shallow/deep decoded size. Это упущение подготовки измерений, а не установленная утечка/превышение RAM. Новые measurements/изменения observer запрещены задачей регистрации; отсутствие данных не заменено оценкой или PASS. Для закрытия нужен отдельный небольшой замер на exact implementation по согласованной границе учёта; повтор всей149series не обоснован.

### 13.3. AC04: все units, окна и раздельный CPU

Проверены **1832** recorded background units, включая **766** independent helper-spy intervals: phase/limit1, последний fresh allowed=true перед каждой audited unit. По всем1832 восстановлены previous/ending window, used_before<0,1, cost, used_after и overshoot≤CPU последней unit; расхождений0. Наблюдались580переходов окна между units; native unit, реально spanning границу, было0. Forced spanning и multi-window cases отдельно **PASS** на том же d0ff3fa в full JUnit (`test_spanning_unit_charged_in_full_to_ending_window`, `test_unit_crossing_multiple_windows_is_not_split_or_erased`). Отсутствие native spanning не названо его экспериментальным наблюдением.

Max unit CPU**48,249392ms**, max window used**138,217288ms**, max overshoot**38,217288ms**; каждый собственный overshoot ограничен соответствующей последней unit, а не сравнён произвольно с global max. Сумма всех unit charges точно совпадает с published background_seconds каждого case. Helper CPU interval целиком входит в measured unit context; dispatcher/reconciliation/result validation не вынесены в необъявленный cache/другой маршрут. Quota≤8/turn, late deadline admissions0 в audit; internal max turn133,601127ms — согласованное завершение начатой unit при cooperative100ms, не hard-timeout обещание.

CPU counters background/commands/other epoch и независимый whole RUSAGE SELF публикуются по каждому из146cases в case-ledger/measurements. Startup/shutdown и foreground dispatcher drains не приписаны service. Whole SELF включает interpreter/observer/другую работу; его не ограничивают background100ms и не выдают за background CPU. Введённая владельцем R2 семантика отличается от old SELF policy, что не меняет old AC04 FAIL.

| R2 group | BG CPU r1/r2/r3,s | Command CPU r1/r2/r3,s | Whole SELF CPU r1/r2/r3,s |
| --- | --- | --- | --- |
| commands/B/128 | 0.001252 / 0.001156 / 0.001152 | 1.145387 / 1.117286 / 1.171368 | 1.449215 / 1.419850 / 1.483290 |
| burst/B/128 | 0.001244 / 0.001690 / 0.002781 | 1.426427 / 1.333561 / 1.645296 | 1.791729 / 1.694763 / 2.010619 |
| commands/B/512 | 0.001871 / 0.001985 / 0.001796 | 2.225188 / 2.093182 / 2.124131 | 2.571232 / 2.445028 / 2.469423 |
| burst/B/512 | 0.001807 / 0.001835 / 0.002010 | 2.114660 / 2.270670 / 2.173048 | 2.455556 / 2.605882 / 2.506937 |
| commands/T/128 | 0.001143 / 0.001073 / 0.001504 | 1.119198 / 1.159894 / 1.159976 | 1.488442 / 1.531653 / 1.546540 |
| burst/T/128 | 0.001107 / 0.001180 / 0.001165 | 1.183907 / 1.136763 / 1.134360 | 1.570820 / 1.520954 / 1.501024 |
| commands/T/512 | 0.001826 / 0.001782 / 0.002190 | 2.076692 / 2.092610 / 2.232324 | 2.452727 / 2.499096 / 2.639902 |
| burst/T/512 | 0.002012 / 0.002134 / 0.002581 | 2.141702 / 2.196165 / 2.238472 | 2.544854 / 2.587879 / 2.645887 |

### 13.4. AC07: все matched-группы и backlog

Все8групп:3fresh matched B/R2 pairs, один V11, corpus одинаковый, order B/C,C/B,B/C. В каждой768operations across6runs, по128report commands/case; burst latency включает время очереди с момента offer. Применены unrounded nearest-rank ceil(q*n)-1 и **median трёх отдельных p95**. Ни один repeat не исключён.24meaningful semantic pairs совпали; UUID/timestamps исключены только cross-instance, actual IDs проверены в своём snapshot. Для8групп semantic_equal=true.

| Workload/profile/history | B p95 r1/r2/r3,ms | R2 p95 r1/r2/r3,ms | median B→R2,ms | C/B | Предел R2,ms | Gate |
| --- | --- | --- | --- | ---: | ---: | --- |
| commands/B/128 | 16.410221 / 13.718259 / 14.263874 | 13.358085 / 12.759880 / 14.169259 | 14.263874→13.358085 | 0.936497686 | 17.116649 | PASS |
| burst/B/128 | 1587.589615 / 1666.993481 / 1630.609158 | 1681.809843 / 1591.385661 / 1919.444492 | 1630.609158→1681.809843 | 1.031399729 | 1956.730990 | PASS |
| commands/B/512 | 28.192811 / 24.163965 / 25.403871 | 22.827082 / 21.001591 / 20.906118 | 25.403871→21.001591 | 0.826708300 | 30.484645 | PASS |
| burst/B/512 | 2345.534449 / 2313.136738 / 2357.951224 | 2320.488132 / 2472.650834 / 2361.921513 | 2345.534449→2361.921513 | 1.006986495 | 2814.641339 | PASS |
| commands/T/128 | 12.665940 / 16.060706 / 16.982822 | 13.121958 / 15.903003 / 13.487843 | 16.060706→13.487843 | 0.839803867 | 19.272847 | PASS |
| burst/T/128 | 1488.813086 / 1515.372219 / 1323.454893 | 1409.340825 / 1358.697695 / 1350.559501 | 1488.813086→1358.697695 | 0.912604616 | 1786.575703 | PASS |
| commands/T/512 | 26.690275 / 23.656830 / 23.465335 | 21.674898 / 22.397230 / 26.757126 | 23.656830→22.397230 | 0.946755335 | 28.388196 | PASS |
| burst/T/512 | 2321.480012 / 2336.465950 / 2514.799448 | 2350.723376 / 2388.976614 / 2429.133391 | 2336.465950→2388.976614 | 1.022474397 | 2803.759140 | PASS |

Все B median≥5ms, применяется1,20×B. Для burst/B/history128 все6reused preflight plans учтены единожды: ratio1,031399729, не заменены более удачными fresh reruns. Остальные7групп зарегистрированы теперь впервые. Per-repeat min/p50/p95/p99/max и sample spread — case-ledger/latency-groups, каждый из6144raw samples — raw-latency.csv. Pooled quantile не используется.

Backlog ordinary: от ready до empty, startup стоимость отдельно выше. В backlog≤32 все admitted доставлены startup drain, service выполняет одну empty unit; это не service delivery. При128 startup32+service96,97units с одной empty, shutdown0IDs, total99helper calls. Audit timing отдельный: для128 history128 r1/r2/r3=12,023656/9,075385/9,221850s, history512=20,055952/19,001169/19,000651s — не подмешаны в ordinary medians.

| History/backlog | Ready→empty r1/r2/r3,s | Median[min;max],s | Startup / service IDs |
| --- | --- | --- | --- |
| 128/0 | 0.000339 / 0.000389 / 0.000373 | 0.000373358[0.000338537;0.000389237] | 0 / 0 |
| 128/1 | 0.000339 / 0.000286 / 0.000275 | 0.000286092[0.000274590;0.000339164] | 1 / 0 |
| 128/8 | 0.000349 / 0.000276 / 0.000317 | 0.000317471[0.000275517;0.000348534] | 8 / 0 |
| 128/32 | 0.000309 / 0.000299 / 0.000315 | 0.000309165[0.000299418;0.000314995] | 32 / 0 |
| 128/128 | 9.060950 / 9.017718 / 9.202168 | 9.060949585[9.017717819;9.202168212] | 32 / 96 |
| 512/0 | 0.000210 / 0.000314 / 0.000295 | 0.000294676[0.000210481;0.000313984] | 0 / 0 |
| 512/1 | 0.000339 / 0.000313 / 0.000206 | 0.000313330[0.000205889;0.000338554] | 1 / 0 |
| 512/8 | 0.000321 / 0.000785 / 0.000550 | 0.000550142[0.000321026;0.000785201] | 8 / 0 |
| 512/32 | 0.000354 / 0.000448 / 0.000345 | 0.000354158[0.000344625;0.000447979] | 32 / 0 |
| 512/128 | 23.066565 / 19.053397 / 19.093972 | 19.093972323[19.053396903;23.066564837] | 32 / 96 |

Все30ordinary cases complete, pending0. Max pending128 drain23,066565s≤30s; все repeats проходят, без нового producer. Это fixed synthetic backlog, не независимый open-loop поток и не гарантия произвольной истории Raw.

### 13.5. AC08/AC09: IDs, timeout и readback

6144offered report commands=6144accepted IDs=6144completed;2166заранее admitted Core IDs=2062receipts+104pending.104pending относятся **только** к трём намеренно прерванным partial-frame cases, это не потеря: receipt/pending sets disjoint и их union равен исходным admitted. В остальных143cases pending0. Source links разрешаются в Raw, все Raw IDs уникальны и совпадают с finalized ledger, events_processed/identity/session согласованы; Memory meaningful content/status/importance/merge/source provenance совпадают в24matched pairs. Uncertain0 в этих контролируемых сценариях; arbitrary unacknowledged SIGKILL/power-loss exactly-once не заявляется.

Новая AC09 считает assembly **first read byte→newline**, при completed_at>=deadline отказ. Все observed accepted frames имеют completed_at<deadline. Exact controlled before4,999/at5,000/after5,001s × within/between quantum исполнились PASS в full/short JUnit; at/after не округлены. Real-FD before accepted, at/after и incomplete явные FRAME_TIMEOUT. Real scheduling «at» — requested send, не физическое точное попадание; точная граница доказана управляемыми clocks. Внутренние times из одного child FDControl monotonic, parent send отдельно.

| Real-FD | Assembly либо first→reject,s | Logical deadline→actual reject,ms | Outcome R2 |
| --- | ---: | ---: | --- |
| before | 4.900143104 | — | ACCEPTED, PASS |
| at | 5.000075460 | 0.075460001 | REJECTED, PASS |
| after | 5.000268530 | 0.268530000 | REJECTED, PASS |
| partial | 5.000266259 | 0.266259000 | REJECTED, PASS |

Три partial-frame Runtime cases — `...-pback-...-audit-r{1|2|3}-control-partial-20261206T123056Z` (r1prefixpf-pb,reused; r2/r3qual). После first byte система продолжала units; logical expiry и actual rejection публикуются отдельно, отказ в safe boundary текущей unit, no sleep/finally retry. Actor exit1/FAILED FRAME_TIMEOUT ожидаем; external A2 exit0 не normal STOPPED.

| Repeat | First byte | Deadline | Actual reject | Delay,ms | Receipts / pending | Startup / service IDs |
| --- | ---: | ---: | ---: | ---: | --- | --- |
| r1 | 7598.210098450 | 7603.210098450 | 7603.223184034 | 13.085584000 | 86 / 42 | 32 / 54 |
| r2 | 10406.593561624 | 10411.593561624 | 10411.617896601 | 24.334976999 | 97 / 31 | 32 / 65 |
| r3 | 10414.380723287 | 10419.380723287 | 10419.399769389 | 19.046101999 | 97 / 31 | 32 / 65 |

Deadline overlap с unit проверен по независимым start/end; timeline и полный ID sets в aggregates.partials/measurements. Полные SourceIDs каждого receipt/pending доступны, не только количества. Late acceptance0; explicit timeout на incomplete сохранён; registration delay не выдана за нулевую и не скрыта новым epsilon. По утверждённой R2 это отдельная метрика, поэтому AC09 PASS; old R1 strict first-byte→reject FAIL остаётся на4440fe0. Пять прежних invalid UTF8/JSON/null/truncated/oversized сценариев также имеют ровно ожидаемые причины/finite actor exit1, state awake/данные сохранены, buffer≤65536.

### 13.6. Отдельный R-08, исполненные JUnit и SKIP

`f141r2-r08-c-20261206T123056Z`: exactd0ff3fa/checkout_clean=true,128reports,FUNCTIONAL_GATE_PASS, identity_reopen=true,event_index_complete=true,source_links=ALL_ACCOUNTED,model_calls0,sandbox_effects1,goal completed. **R-08 PASS**: p50=5,052ms,p95=**6,758ms<100ms**,p99=6,969ms,peak SELF RSS=**35088KiB<262144KiB**,throughput196,14/s. A2 duration2,391810s. Primary performance_status остаётся MEASURED_NOT_SLO_GATED, JSON не переписан. Этот sandbox gate не активирует Tools в service/noLLM profile.

`f141r2-full-c-20261206T123056Z`: **3910PASS /0FAIL /0ERROR /38SKIP**, **3948реально исполненных IDs**. JUnit439,327s; stdout `3910 passed, 38 skipped in 439.43s`; A2 total440,133874s отдельно. Collection3948совпадает с execution ID set, но не заменяет его.

| Доступный primary набор | IDs / исходы | Сопоставление с full R2 |
| --- | --- | --- |
| F1.3a full6d5b433 |3869=3831PASS+38SKIP|Все IDs/исходы/skip reasons сохранены;79новыхPASS |
| F1.4.1 full36e2a7a |3926=3888PASS+38SKIP|Все сохранены;22новыхPASS=12frame deadline+10R2CPU |
| R1 targeted4440fe0 |139PASS|Все139исходов сохранены; полного primary3938R1 не было, он не выдуман |
| R2 targeted d0ff3fa |149PASS|Все149исходов сохранены в full; полная source qualification отдельно |

Missing0/changed outcomes0 по всем четырём доступным наборам; durations могут отличаться. Все57F1.4.1 tests,12R1frame,10R2CPU исполнены PASS. Полные перечни новых/отсутствующих/изменившихся IDs и every testcase — regression-comparison.json.

SKIP те же38IDs и те же причины:31`desktop unavailable`,6`Desktop unavailable`,1`Tk display unavailable` —37desktop/1Tk headless. Они не PASS. HEADLESS env очищен у owned child без deselection, тесты не переписаны. Нынешняя439,327s длительность не устанавливает причину прежнего F1.3a421,797→535,283s; UNKNOWN сохранён. Scientific/experience/endurance claims из числа тестов не выводятся.

### 13.7. Матрица критериев R2

Каждый статус относится к d0ff3fa/§6R2 и указанным native run sets; точные раскрытые Run IDs дополнительно в новом `ac-matrix.json`. Статусы36e2a7a и4440fe0не пересчитаны.

| ID | Статус | Значение и предел | Исходные Run IDs / ограничения |
| --- | --- | --- | --- |
| F14-AC01 | PASS |102normal C:one wake, safe→saved→lock→exit0;8expected failures конечны; owner/reentrancy guards PASS | Все Cnormal/negative + full; не arbitrary concurrency/power-loss |
| F14-AC02 | PASS |1832units,766independent:limit1,turn≤8,late admission0;max turn133,601ms cooperative100ms | Cunit cases/audit/полный Runtime target; не hard unit timeout |
| F14-AC03 | PASS |12C×30s;SELF idle0,102560–0,119251%≤1%;poll≤1Hz,wait args≤250ms,Raw/state unchanged | `c-{b|t}-idle-n{128|512}-...r1/r2/r3-control`; requested waits+policy/full tests |
| F14-AC04 | PASS |1832per-unit charges/admissions checked;580window rolls;overshoot≤lastunit;max38,217288ms | Все Cunits/766helper audit + full forced spanning/multi-window tests; actual native spanning0 disclosed |
| F14-AC05 | **BLOCKED** |RSS46432<262144KiB,buffer65536,trace391/timings130≤512 PASS;**parsed JSON bytes NOT_RECORDED** | Все Cresources/full boundary tests; отдельное требование §6 не измерено, encoded bytes/RSS не замена |
| F14-AC06 | PASS |Ordinary p95safe50,043022ms/audit0,108489ms≤500;каждый startup≤1,481472s/shutdown≤0,043437s<5s |102normal C и signal/fault full tests; failure paths отдельно |
| F14-AC07 | PASS |Все8median p95 groups≤1,20×B;burst B128ratio1,031399729;maxordinary128backlog23,066565s≤30 |48matched+30ordinary backlog;все128commands/queue/repeats retained; audit отдельно |
| F14-AC08 | PASS |6144reports completed;2166admitted=2062ack+104expected pending;24semantic pairs equal |146physical readbacks/full agent/recovery/provenance/R-08;104pending толькоpartial failures |
| F14-AC09 | PASS |Accepted completed<deadline5s;exact at/after rejected;partial FRAME_TIMEOUT;actual delays опубликованы |short realFD+full12boundary tests+3pback;oldR1strict wall FAIL не меняется |
| F14-AC10 | PASS |R-08functional/resources PASS6,758ms/35088KiB;noLLM/default/specialised tests PASS |`f141r2-r08-c-20261206T123056Z`+full;не activation Sleep/tools/auto_core |
| F14-AC11 | PASS |3910PASS/0FAIL/0ERROR/38SKIP,3948executed;allpriorIDs/outcomes preserved |`f141r2-full-c-20261206T123056Z`;38headlessSKIP не PASS |
| F14-AC12 | PASS, integrity/traceability |149unique/10reused once,150steps launch once,source/observer/corpus/hash/A2/A3 согласованы |Все149native receipts+new inventory; недостающая отдельная метрика честно зарегистрирована в AC05 |

### 13.8. Ограничения и завершение регистрации

Известных новых functional/integrity/recovery/provenance регрессий в заявленной области не обнаружено. **Полный READY не подтверждён из-за AC05 evidence gap**, а не из-за скрытого FAIL численных gates. Нужен отдельный ограниченный decoded-object size measurement с точной границей учёта наd0ff3fa либо отдельное решение владельца о scope; текущая регистрация не выполняет новые probes/полную серию и не ослабляет критерий. Невыполненное требование не стало NOT_APPLICABLE задним числом.

Серия завершена, команду повторного запуска не предоставлять. Исходные handoff/NOT_RUN/positive preflight в разделе12 сохраняют исторический момент bf4f990; новый verdict не является приёмкой владельца. Исторические F1.4.1/R1/SleepC0/R1-A verdict/model/negative evidence сохранены, F1.3b_RESEARCH_COMPLETED_IMPLEMENTATION_DEFERRED без изменения. GAP-11–13 OPEN,desktop/Tk/endurance/произвольная Raw история/источники/concurrency не подтверждены. F1.5/Sleep8MiB/M/A/C не начинались.

Эта работа меняет только README/docs. Новый documentation SHA/clean state/origin и совпадение anima/tests/config/scripts/labs с испытаннымd0ff3fa фиксируются в `registration-finalization.json` новой регистрации. Runtime результаты остаются при своих exact source SHA. Выполняются только короткие documentation/static checks, после commit — штатный повтор static на exact docs SHA; никаких функциональных испытаний заново. Окончательная приёмка остаётся за владельцем.

### 13.9. Документационные проверки регистрации

Первая docs-проверка получила0PASS/0FAIL/27ERROR/0SKIP **на fixture setup**: не существовал scratch parent. Тела тестов не исполнились; исходные documentation.xml/stdout сохранены. Подготовлен отдельный scratch вне Evidence и новый output: `documentation-v2.xml`, **27PASS/0FAIL/0ERROR/0SKIP**, JUnit7,832s. Это разрешённые documentation checks, не повтор R2 runtime series; продуктовые исходы3910/38 не смешиваются с этой инфраструктурной ошибкой подготовки.

После успешной docs-проверки diff/generated/static exit0:264pages/2077local links,512Python/21Bash/3JSON; architecture refs valid. После отдельного documentation commit эти3static checks повторяются через A2/A3 на чистом exact SHA. Никакой код/тест/config/criteria/source Evidence не изменён. Finalization и манифест новой регистрации фиксируют документационный SHA, origin/clean state и точное совпадение implementation subtrees. Дополнительно проверен порядок response IDs относительно физических Raw command IDs во всех48report/burst cases; environment platform/Python/host одинаковы во всех149receipts.

## 14. Дополнительный замер AC05 и завершение технической регистрации R2 — 06.12.2026

**Текущий технический статус: F1.4.1-R2_READY_FOR_OWNER_REVIEW.** AC05 теперь PASS: отдельно измерен граф decoded JSON на exactR2implementation, прежние RSS/buffer/retention gates остаются PASS на своих первичных данных. Все F14-AC01–12 PASS **в утверждённой synthetic/headless области §6**. Это не owner acceptance, не закрытие GAP-11–13 и не разрешение F1.5. Исторический F1.4.1-R2_PARTIAL_EVIDENCE_GAP/AC05BLOCKED в разделе13 сохраняет состояние **до** дополнительного замера; никакие прежние Evidence или verdict не переписаны.

### 14.1. Методика, зафиксированная до исполнения

Source implementation: **`d0ff3fae8beb7f1dd7d9004d668fec8b21bdb6f5`**; documentation base `3e147885d2997a8e71f1289d91f2dd3a4c88257c`. Чистый detached checkout `/home/vanko/Projects/ANIMA-F1.4-R2-d0ff3fa-20261206T123056Z`, целостность Git/source SHA/tree/clean before/after подтверждена A2. Продуктовый код/tests/configs и штатный V11 observer не изменялись. Внешний process-local адаптер `graph-probe-v1.py` и методика frozen **до запуска**: `methodology.md` SHA-256 `47d3df72bb9ef2fb84d9fb78fbb23dd1e25cf9701d4495949e08d7bfa4ad472f`, adapter SHA-256 `90ae376056100eba951e5a7063a3e9674d552323796ee80f603696798f73e3ab`, frozen cases/inputs/планы в `/home/vanko/ANIMA-Evidence/development-sources/F1.4.1-R2-AC05-20261206T153533Z/`. Каждый8случай имеет новый Run ID, новый Python process и настоящий os.pipe/FDControl; рабочий scratch `/home/vanko/ANIMA-Test-Scratch/F1.4.1-R2-AC05-20261206T153533Z/` вне Evidence. Нет Runtime, Raw ingestion/бизнес-handler, LLM, пользовательских данных или повторения149серии.

Граница измерения: wrapper вызывает **оригинальный stdlib json.loads** с теми же аргументами; сразу после возврата результата, **до возврата того же объекта в FDControl для type/op validation**, снимает RSS, обходит graph и возвращает original root identity без копирования/мутаций. В конце wrapper восстановлен. В каждом case decode_calls=1, same_root_identity_returned/content_equivalent=true, normal FDControl outcome=ACCEPTED и completed_at<deadline. Отдельно pure validators подтверждают существующую форму команды/лимиты, но handler не вызывается. Патч живёт только в процессе probe, не в source/штатном observer.

Метод размера — **sum(sys.getsizeof(obj))** по всем уникальным `id(obj)` достижимым из root. Для dict обходятся каждый key и value; для list/tuple — элементы; native JSON scalars — leaves. Включены root/контейнеры/ключи/значения и shallow allocation, сообщаемая интерпретатором. Каждый shared/interned объект, реально достижимый в этом root, учтён один раз. Не обходятся type/module/global/stack/allocator arenas; недостижимые decoder temporaries не включены. Метод проверен независимым явным8-object oracle с повторной ссылкой на один list: unique8 и duplicate1, сумма shallow sizes совпала. Breakdown типов и root size сохранены в каждом primary artifact.

Интерпретатор **CPython3.14.4**,64-bit, cache_tagcpython-314, Linux7.0.0-44-generic x86-64; полный sys.version/platform/UID/PID/PGID в artifacts. Размеры зависят от реализации/сборки Python и identity sharing, это не переносимые константы JSON. Input payload bytes **до newline**, wire bytes **включая newline**, reachable graph bytes и process RSS — отдельные поля. Current RSS=/proc/self/statm resident pages×SC_PAGE_SIZE; peak RSS=Linux resource.getrusage(RUSAGE_SELF).ru_maxrss KiB. RSS_at_decode снят перед graph traversal, RSS_after_walk отдельно; эти kernel counters/моменты выборки не эквивалентны sys.getsizeof и не используются как точная разность выделенных байт. RSS включает interpreter/imports/адаптер/producer/FD buffers/fixture, graph — только reachable root. Измерительные allocations могут использовать имеющиеся страницы; неизменный statm до/после walk не означает нулевую стоимость измерителя.

### 14.2. Корпус, фактические размеры и исходы

Report0000/0063/0127 — точные text/serialization представители R2seed131 corpus. Status/search_events/context/stop — существующие формы локального control. Максимальный payload — **65536bytes** до newline/**65537wire bytes**: допустимый report с4096символами text и legal trailing JSON whitespace до границы. Он валиден и по FDControl, и по pure command validators; не используется неизвестный op/лишнее поле/недопустимый длинный text. Пробелы не входят в decoded graph. Это верхняя **входная** граница, не утверждение о наибольшем графе любого64KiBJSON.

| Case | Payload bytes | Wire bytes | Reachable graph bytes | Root shallow bytes | Unique objects | RSS_at_decode bytes | Peak SELF RSS KiB | FDControl |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| report-000 | 146 | 147 | 481 | 184 | 5 | 34648064 | 33784 | ACCEPTED |
| report-063 | 146 | 147 | 481 | 184 | 5 | 34582528 | 33716 | ACCEPTED |
| report-127 | 146 | 147 | 481 | 184 | 5 | 34631680 | 33484 | ACCEPTED |
| status | 15 | 16 | 274 | 184 | 3 | 34615296 | 33676 | ACCEPTED |
| search-events | 44 | 45 | 379 | 184 | 5 | 34324480 | 33468 | ACCEPTED |
| context | 38 | 39 | 373 | 184 | 5 | 34381824 | 33416 | ACCEPTED |
| stop | 13 | 14 | 272 | 184 | 3 | 34684928 | 33736 | ACCEPTED |
| max-frame-report | 65536 | 65537 | 4456 | 184 | 5 | 34385920 | 33336 | ACCEPTED |

Триreport graphs по481bytes: dict184+4str297. Upper-frame graph4456bytes: dict184+4str4272. Status/stop —3unique objects, остальные —5. В каждом artifact — полный by_type/unique count, checksum input, buffer peak, frame timestamps, RSS_after_walk и oracle. Все8A2COMPLETED/step exit0/signal=null/termination_reason=null; A3CONSISTENT/authoritative_final=true/issues[],missing[],unsupported[]. Содержательная проверка выполнена отдельно: COMPLETED/CONSISTENT не приняты автоматически за измерительную корректность. Процессы/producer thread принадлежат probe и завершены; native timeout20s/case, AS1GiB и prechecks≥2GiBavailable/free disk≥max(2GiB,20%). Защиты FDControl не ослаблялись.

Точные Run IDs и первичные `artifacts/graph.json`:

- `f141r2-ac05-report-000-20261206T153533Z`
- `f141r2-ac05-report-063-20261206T153533Z`
- `f141r2-ac05-report-127-20261206T153533Z`
- `f141r2-ac05-status-20261206T153533Z`
- `f141r2-ac05-search-events-20261206T153533Z`
- `f141r2-ac05-context-20261206T153533Z`
- `f141r2-ac05-stop-20261206T153533Z`
- `f141r2-ac05-max-frame-report-20261206T153533Z`

Каждый исходный план/вход/методика/адаптер имеет SHA-256 в `run-manifest.json` и native A2 receipt; сводка без замены primary — `results.json`. Новый замер не используется для latency/RSS сравнения с обычной R2 работой: instrumentation и отсутствие Runtime меняют условия. Для production qualification RSS остаётся исходный Runtime measurement, а не меньший RSS probe.

### 14.3. Закрытие AC05 без нового порога

Применяется **исходный §6R2**, hash `0c64f9fd909a94c1eb2c78194db5cfb7f857a967a98e8dfa6885e92726827113`, старый section3 также неизменен. Новый численный предел для graph не введён: требовалось его отдельно измерить. Измерение теперь присутствует на том же d0ff3fa. Сводные основания:

| Часть AC05 | Первичное основание | Итог |
| --- | --- | --- |
| SELF peak RSS≤256MiB |149series,110C cases: max46432KiB<262144KiB; Run IDs в section13/inventory | PASS; это Runtime RSS, не RSS адаптера |
| Input buffer≤64KiB,1incomplete frame |149series/исполненные boundary/no-prefetch tests + supplement maxpayload65536 ACCEPTED, peakbuffer65536 | PASS; wire newline отдельно |
| Trace/timings≤512 |149series max391/130; прежние bounded diagnostic tests и full JUnit | PASS; count cap не bytes/RSS cap |
| Отдельный materialized parsed JSON graph |8newruns, actual standard decode boundary, identity-dedup getsizeof;481bytes corpus reports/4456upper input frame | PASS; не universal maximum/exclusive heap/allocator peak |

AC05 **PASS** в заявленной области. Нельзя превращать4456bytes в обязательный byte cap для произвольных unknown-field/nested/Unicode JSON или в доказательство абсолютной ограниченности RAM. Штатный parser, формат, input caps, семантика, source authority и budgets остались неизменными; дополнительный эксперимент закрывает только отсутствовавшую метрику.

### 14.4. Текущая совокупная матрица R2

Все результаты закреплены за **d0ff3fae8beb7f1dd7d9004d668fec8b21bdb6f5**. Для AC01–04/06–12 основания и все исходные Run IDs из section13/его ac-matrix.json остаются без изменения; AC05 добавляет8IDs выше. Сводная machine-readable матрица в новом `ac-matrix.json`, owner_acceptance=null.

| ID | Статус | Основание / область |
| --- | --- | --- |
| F14-AC01 | PASS |149series и full lifecycle/lock/reentrancy/failure tests; synthetic/headless |
| F14-AC02 | PASS |1832units,766audit;unit1/turn8/deadline/stop checks, cooperative overshoot раскрыт |
| F14-AC03 | PASS |12×30s Cidle,SELF≤0,119251%/poll≤1Hz/wait≤250ms/noidleRaw/state changes |
| F14-AC04 | PASS |1832per-unit checks/580window rolls +forced spanning/multi-window tests, background-only CPU |
| F14-AC05 | **PASS** |Прежние RSS/buffer/retention +новые8object-graph measurements, без нового graph threshold |
| F14-AC06 | PASS |Normal startup/shutdown<5s,safe p95<500ms;phase/lock/exit отдельно |
| F14-AC07 | PASS |8matched median3p95 groups проходят;128burst+queue сохранены;maxbacklog23,066565s≤30 |
| F14-AC08 | PASS |6144completed reports;2166admitted=2062ack+104expectedpending;provenance/readback/semantic/recovery |
| F14-AC09 | PASS |R2first-byte→newline strict at/after reject;partialFRAME_TIMEOUT,actual delay отдельно |
| F14-AC10 | PASS |Отдельный R-08p95=6,758ms/RSS35088KiB,functionalPASS;noLLM/default/specialised |
| F14-AC11 | PASS |3910PASS/0FAIL/0ERROR/38SKIP,3948executed IDs;prior outcomes/reasons сохранены |
| F14-AC12 | PASS |149original+8supplemental new plans,exact source/corpus/hash/A2/A3;history/model retained |

38SKIP остаются37desktop/1Tk, не PASS. Полная149series/R-08/full regression **не повторялась**. Пределы/агрегация/эффективный протокол не изменялись; прежний PARTIAL_EVIDENCE_GAP и BLOCKED не переписаны, а дополнены новой записью. Old36e2a7a/R1/AC04/07FAIL/AC09BLOCKED/strictwallFAIL и модельR1 остаются историческими результатами своих SHA/редакций.

### 14.5. Завершение и ограничения

**F1.4.1-R2_READY_FOR_OWNER_REVIEW**, приёмка остаётся за владельцем. Это не independent audit/owner acceptance и не универсальный resource guarantee. GAP-11–13 OPEN; count cap не bytes cap, desktop/Tk/endurance/arbitrary larger history/concurrency/power-loss не подтверждены. F1.3b_RESEARCH_COMPLETED_IMPLEMENTATION_DEFERRED, C0/R1Sleep negatives/непройденные8MiB сохраняются; F1.5/Sleep8MiB/M/A/C не начаты.

Рабочая ветка `codex/anima-f1-4-1-r2`. В Git меняются только README/docs; producer adapter/inputs/методика/первичные файлы вне репозитория по политике Evidence. Штатный V11 неизменен, implementation/tests/config/scripts/labs exact d0ff3fa; новые runtime results не приписываются последующему documentation SHA. После документационных/static checks commit/push без main merge; final SHA/remote/clean/hash preservation записываются в новом `finalization.json`. Никакой команды повторного запуска149series не требуется.

Документационные проверки AC05 supplement: **27PASS/0FAIL/0ERROR/0SKIP**, JUnit7.777s. Diff/generated/static exit0:264pages/2090local links,512Python/21Bash/3JSON; architecture refs valid. После отдельного documentation commit три static checks повторяются на чистом final SHA через A2/A3, результаты — post-commit-static.json/finalization.json нового Evidence.

## 15. Решение владельца

**06.12.2026 — F1.4.1-R2_ACCEPTED_SCOPED.** Основание — явное решение владельца в задании «ANIMA — зафиксировать решение владельца по F1.4.1-R2». Владелец принимает реализацию `d0ff3fae8beb7f1dd7d9004d668fec8b21bdb6f5` в утверждённой синтетической headless-области §6 протокола R2: испытанные профили B/T. Документационная основа решения — `d1c1dc367a2a54727144659ed42ad39a65603e44`; рабочая ветка — `codex/anima-f1-4-1-r2`. Это отдельное решение о приёмке, а не вычисленный результат тестов или независимый аудит.

Основания приёмки:

- [Совокупная матрица F14-AC01–12](#144-текущая-совокупная-матрица-r2): все 12 критериев PASS в указанной области; технический статус `F1.4.1-R2_READY_FOR_OWNER_REVIEW` сохранён в разделе 14.
- [Регистрация серии из 149 планов](#131-источники-inventory-и-зачёт-ранее-выполненных): immutable `owner-series.json` и первичные A2/A3 в `/home/vanko/ANIMA-Evidence/development-sources/F1.4.1-R2-20261206T123056Z/`; результаты сведены в `/home/vanko/ANIMA-Evidence/development-sources/F1.4.1-R2-Registration-20261206T134230Z/`. Десять ранее выполненных запусков зачтены по одному разу; серия не повторялась.
- [Восемь дополнительных замеров AC05](#142-корпус-фактические-размеры-и-исходы): методика, `run-manifest.json`, первичные результаты и A2/A3 в `/home/vanko/ANIMA-Evidence/development-sources/F1.4.1-R2-AC05-20261206T153533Z/`. Это измеренные графы конкретных разобранных JSON, а не универсальный предел для любых кадров.
- Отдельный R-08 PASS; полная доступная регрессия на указанной реализации: **3910 PASS / 0 FAIL / 0 ERROR / 38 SKIP**, 3948 исполненных IDs. Пропуски desktop/Tk не считаются PASS; результаты не приписываются новому документационному коммиту.

**Границы решения.** Длительная устойчивость, desktop/Tk, произвольные нагрузки и универсальный предел размера разобранного JSON остаются за пределами этой приёмки. Count cap не является абсолютным ограничением bytes/RSS. GAP-11, GAP-12 и GAP-13 остаются **OPEN**. Приёмка не расширяет возможности, полномочия или профиль по умолчанию.

Исторические вердикты исходной F1.4.1, R1 и промежуточных регистраций R2, модель R1 и все первичные Evidence сохраняются без пересчёта. Сохраняются F1.2_ACCEPTED_SCOPED с AC-03 FAIL, F1.3a_ACCEPTED_SCOPED, F1.3b_RESEARCH_COMPLETED_IMPLEMENTATION_DEFERRED, C0 AC-06 FAIL, R1-A Sleep AC-06 NOT_RUN и незавершённая проверка 8 МиБ. Экспериментальные реализации Sleep не интегрируются.

В настоящем задании меняется только документация. Реализация, тесты, конфигурации, observer и критерии неизменны; повторные испытания не проводятся. Документационные и статические проверки, исходный/итоговый SHA, идентичность implementation subtrees и сохранность исторических manifest фиксируются отдельно в новом Evidence решения владельца. Коммит отправляется в origin без merge в main. **После фиксации работа останавливается; F1.5 и Sleep 8 МиБ требуют отдельного решения владельца.**

Проверки фиксации решения: **27 PASS / 0 FAIL / 0 ERROR / 0 SKIP** документационных тестов (JUnit 9.456 с); diff, generated docs и static checks — exit 0. Проверены 264 страницы, 2109 локальных ссылок, архитектурные ссылки, синтаксис 512 Python / 21 Bash / 3 JSON файлов. Контрольные суммы 235 файлов шести прежних manifest совпали. Новые журналы и запись решения: `/home/vanko/ANIMA-Evidence/development-sources/F1.4.1-R2-Owner-Acceptance-20261206T160037Z/`. После коммита обязательные статические проверки повторяются на точном документационном SHA; итог сохраняется в новом finalization.json.
