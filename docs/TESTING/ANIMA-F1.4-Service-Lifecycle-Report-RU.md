# ANIMA — F1.4.1: минимальное непрерывное обслуживание

Дата актуализации: **06.12.2026**. Статус: **F1.4.1_PARTIAL_AWAITING_OWNER_RUNS**. Реализация и короткие проверки завершены; полная квалификация, отдельный R-08/128 и full regression **NOT_RUN**. Технический PASS и owner acceptance не объявлены.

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
