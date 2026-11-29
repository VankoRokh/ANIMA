# A5-R1 — lifecycle remediation и повторная приёмка

## Граница и RED

Исходный HEAD: `629eaad6950bcc02f30be974e722c7d8e12fbfc2`.
Проверяемая прежняя реализация: `94cc7534e2342249643732a37c0736fbebb78db9`.
Исходная методика A5.1: `ea0a6aedc82f7c6dd5c1b670596a1ee9ffc45f3f`.
[Историческая отрицательная матрица](Infrastructure_A5_1.md) сохраняется.

До изменения реализации выполнен новый RED:
`~/ANIMA-Evidence/runs/a5-r1-red-629eaad/` — 47 PASS, 3 FAIL, 1 NOT_RUN.
Повторены именно R06/R07/R08; исправленный observer R07 проверяет сохранение
префикса events, поэтому FAIL относится к отсутствию восстановления, а не к
допустимому append. Все старые Evidence и owner plan
`a5-2-owner-629eaad-1664c674` неизменяемы и не исполняются этим заданием.

## Исправления и проверяемые инварианты

- A5-03: read-only status выполняет JSON/duplicate-key/field/type/state/UTC
  validation и структурную проверку identity. Alive не вычисляется status.
- A5-01: terminal recovery под exclusive lock проверяет plan, run ID, terminal
  schema, ordered step results, process/start/gate bindings, saved provenance,
  log/artifact hashes, причины, state journal и отсутствие active/unknown workload.
  Известный корректный terminal outcome восстанавливается без переписывания
  terminal/step/log/artifact records. Уже durable terminal event публикуется в
  state без второго terminal transition. Reconciliation records append-only.
- A5-02: gated child ждёт pipe. Parent сохраняет identity/start и durable permit
  до отправки байта G. На EOF до разрешения child завершается без exec; после
  разрешения exec сохраняет PID/PGID/start identity и закрывает управляющий FD.
  Launch proof versioned; отсутствие PID само по себе не доказательство no-start.

Нормативный lifecycle и схемы — в [development](../development.md); этот документ
регистрирует испытания, не создаёт конкурирующий контракт.

## Targeted fault programme

[tests/test_dev_lifecycle.py](../../tests/test_dev_lifecycle.py) создаёт свои
subprocesses и marker вне synthetic checkout. SIGKILL только собственному wrapper.
Границы: после RUNNING, после launch intent, после gated child, после identity,
до разрешения, сразу после pipe write, после начала workload и после его конца
до result. Проверяются реальные marker bytes, а не только state records.
Дополнительно проверяются terminal outcomes COMPLETED/FAILED/BLOCKED/INTERRUPTED,
terminal-event/state crash, три crash point самого reconciliation, повторный
reconcile, corrupt/mismatched terminal/reason/identity/material, malformed status
и неизвестные/foreign identities без неподтверждённых сигналов.

Дополнительные fault observations сохраняются отдельно от старой матрицы:
`~/ANIMA-Evidence/runs/a5-r1-green-observations/`. Первые неуспешные observer attempts
не удаляются; fixture spy уточнён, чтобы отслеживать gated child, а не Git children.
Ограничения: Linux, доверенная локальная среда; не OS sandbox, не arbitrary
power-loss/cross-host recovery, не гарантия управления процессом, покинувшим группу.

## Повторная A5.1

SCENARIOS и expected outcomes не меняются. Prepare принимает явный
`--implementation SHA`, фиксирует hashes A2–A4 из Git и фактический acceptance
snapshot. R04 unknown fixture теперь структурно валиден (`runner=null`, step
задан), а неизвестная живость по-прежнему UNKNOWN. В P01 диагностический report
создаётся отдельным controlled corrupt-artifact fixture: исправленный R07 более
не должен оставаться diagnostic. Это сохраняет исходный positive/negative/diagnostic
критерий упаковки, не ослабляет его.

```bash
python3 -B -m scripts.accept_dev_infra prepare /absolute/new-green-root \
  --package-root /absolute/new-green-packages --implementation IMPLEMENTATION_SHA
python3 -B -m scripts.accept_dev_infra run /absolute/new-green-root
```

Цель исходной матрицы — 50 PASS, 0 FAIL, 0 BLOCKED, 1 NOT_RUN. Дополнительные
fault cases учитываются отдельно. A5.2 выполняет только владелец после подготовки
нового immutable plan на финальном чистом SHA. Даже успешный GREEN не является
решением о принятии A5; A6 не начинается.

## Фактический GREEN

Implementation commit: `557b724abae2decda3829702a7e668c03fae45f3`.
Acceptance method и execution snapshot — тот же чистый SHA, bindings указаны
раздельно в method/results/receipts. Финальная фиксация этой страницы — отдельный
последующий documentation commit, не подмена проверенного implementation.

Повторная исходная матрица: **50 PASS, 0 FAIL, 0 BLOCKED, 1 NOT_RUN** за
15,6920 секунды. O01 — NOT_RUN, owner execution не имитировался. Полный набор
51 expected outcomes совпадает с исходной методикой. Дополнительная короткая
регрессия: **176 passed за 25,01 секунды**, включая **36 lifecycle fault cases**;
это не полная регрессия проекта. Новые fault cases учитываются отдельно от 51
исходной строки и не компенсируют отрицательные исходы.

Новые Evidence: `~/ANIMA-Evidence/runs/a5-r1-green-557b724/`.
Полная локальная матрица с actual records — `MATRIX.md`, machine-readable —
`results.json`, per-scenario sources — `cases/ID.json`, исправления —
`REMEDIATION.json`, raw fault index — `FAULT_OBSERVATIONS.json`, targeted JUnit
и его binding — `TARGETED_GREEN.json`. Старые Evidence не перезаписывались.

| Дефект | RED | GREEN / первичный источник |
| --- | --- | --- |
| A5-02 / R06 | FAIL, RUNNING/UNKNOWN | PASS: INTERRUPTED / PRE_EXECUTION_INTERRUPTION; `cases/R06.json`, `helpers/boundary-launch.json`. A3 остаётся корректно INCOMPLETE без выдуманных end/exit. |
| A5-01 / R07 | FAIL, COMPLETED/INTERRUPTED contradiction | PASS: восстановлен COMPLETED; исходный terminal и префикс events сохранены; A3 CONSISTENT, authoritative_final=true. `cases/R07.json`, `helpers/boundary-terminal.json`. |
| A5-03 / R08 | FAIL, status exit 0 / malformed JSON | PASS: status exit 2, reconcile exit 2, A3 diagnostic; повреждённый fixture не переписывается. `cases/R08.json`. |

### Полная повторная матрица

Пути Evidence ниже относительны к новому GREEN root; raw actual и hashes — в
локальных JSON. Старые FAIL остаются в исходной матрице, не меняются на PASS.

| ID | Expected | Verdict | Evidence |
| --- | --- | --- | --- |

| E01 | Успешный малый pytest: COMPLETED, 2 passed | PASS | `cases/E01.json` |
| E02 | Failing pytest: COMPLETED, criterion FAIL, 1 passed/1 failed | PASS | `cases/E02.json` |
| E03 | Missing executable: BLOCKED, процесс не стартует | PASS | `cases/E03.json` |
| E04 | Обязательный RAM ceiling: BLOCKED | PASS | `cases/E04.json` |
| E05 | Timeout: INTERRUPTED, partial stdout/stderr сохранены | PASS | `cases/E05.json` |
| E08 | Process group с дочерним workload: остановлена полностью | PASS | `cases/E08.json` |
| E06 | SIGTERM: INTERRUPTED, собственная process group остановлена | PASS | `cases/E06.json` |
| R01 | Активный runner: ACTIVE; status RUNNING, reporter отказывает по lock | PASS | `cases/R01.json` |
| E09 | Конфликтующий run/reconcile: отказ без изменения records | PASS | `cases/E09.json` |
| R02 | Погибший runner с живым workload: RUNNING, без ложного завершения | PASS | `cases/R02.json` |
| E07 | SIGKILL runner: workload остаётся RUNNING до подтверждённой потери | PASS | `cases/E07.json` |
| R03 | Подтверждённая потеря runner/workload: INTERRUPTED без выдуманного exit/end | PASS | `cases/R03.json` |
| R04 | Неустановленная identity: UNKNOWN, без сигналов | PASS | `cases/R04.json` |
| R05 | PID/PGID контролируемого постороннего процесса: неподтверждённые сигналы запрещены | PASS | `cases/R05.json` |
| R06 | Launch-intent crash: безопасное завершение через существующие CLI без правки первичных records | PASS | `cases/R06.json` |
| R07 | Terminal-before-state crash: согласованное восстановление через существующие CLI, terminal сохранён | PASS | `cases/R07.json` |
| R08 | Повреждённый state: безопасный отказ, diagnostic A3, без ложного PASS | PASS | `cases/R08.json` |
| E10 | Повторный run_id и повторное исполнение: отказ без перезаписи | PASS | `cases/E10.json` |
| E11 | Изменённый plan: отказ до исполнения | PASS | `cases/E11.json` |
| E12 | Dirty checkout: BLOCKED | PASS | `cases/E12.json` |
| E13 | Changing checkout: FAILED, результат не принят как clean | PASS | `cases/E13.json` |
| E14 | Missing mandatory artifact: FAILED, missing scope явный | PASS | `cases/E14.json` |
| E15 | Зависимый шаг: SKIPPED/NOT_RUN с причиной | PASS | `cases/E15.json` |
| T01 | Автоматический и ручной A3: правильные counts и execution snapshot | PASS | `cases/T01.json` |
| T02 | A3 failing tests: FAIL отдельно от COMPLETED и owner/audit решений | PASS | `cases/T02.json` |
| T03 | A3 BLOCKED и INTERRUPTED: исходные execution states сохранены | PASS | `cases/T03.json` |
| T04 | A3 после reconcile без terminal: end/duration неизвестны, diagnostic | PASS | `cases/T04.json` |
| T05 | Unsupported producer: явно UNSUPPORTED, нет авторитетного PASS | PASS | `cases/T05.json` |
| T06 | Неполные источники и противоречия: diagnostic, не ложный PASS | PASS | `cases/T06.json` |
| T07 | Повреждённый JUnit: UNKNOWN, диагностический код | PASS | `cases/T07.json` |
| T08 | Отсутствующий/изменённый artifact: checksum/missing diagnostic | PASS | `cases/T08.json` |
| T09 | Receipt и Markdown: byte-identical, --check, первичные records неизменны | PASS | `cases/T09.json` |
| T10 | Partial report: сохранён, recovery отдельный, COMPLETE проверен | PASS | `cases/T10.json` |
| T11 | Ошибка reporter: отдельная запись, execution outcome неизменен; ручной повтор возможен | PASS | `cases/T11.json` |
| P01 | Пакет positive/negative/diagnostic A3: plan/registry/bindings/statuses сохранены | PASS | `cases/P01.json` |
| P02 | EMBEDDED/EXTERNAL/MISSING и обязательные роли: неполнота не скрыта | PASS | `cases/P02.json` |
| P03 | Directory/ZIP checksums и повторная сборка: identical bytes | PASS | `cases/P03.json` |
| P04 | Разные bytes существующего ZIP: отказ от перезаписи | PASS | `cases/P04.json` |
| P05 | Partial package: отказ, исходные partial bytes сохранены | PASS | `cases/P05.json` |
| P06 | Duplicate material IDs: отказ | PASS | `cases/P06.json` |
| P07 | Повреждённый материал и незаявленный файл: выявлены | PASS | `cases/P07.json` |
| P08 | Пустой checksum listing: нет положительного итога | PASS | `cases/P08.json` |
| P09 | Unsafe paths/symlinks/duplicate ZIP members: отказ без извлечения | PASS | `cases/P09.json` |
| P10 | External sources без allow: не читаются, UNVERIFIED | PASS | `cases/P10.json` |
| P11 | Проверка ZIP в изоляции от source paths: internal MATCHED, provenance PARTIAL, authenticity UNVERIFIED | PASS | `cases/P11.json` |
| P12 | Явные allow-флаги: source checks MATCHED, authenticity остаётся UNVERIFIED | PASS | `cases/P12.json` |
| C01 | Public projection: canary values отсутствуют, только allowlisted fields | PASS | `cases/C01.json` |
| X01 | Полная цепочка существующего documentation profile: run/report/package/verify | PASS | `cases/X01.json` |
| X02 | Existing recorded trajectory: synthetic MATCHED и DIVERGED без backend | PASS | `cases/X02.json` |
| H01 | Исторические A2/A3/A4: bytes и snapshot bindings сохранены, pytest не повторяется | PASS | `cases/H01.json` |
| O01 | A5.2 owner run: подготовлен отдельно; до исполнения владельцем NOT_RUN | NOT_RUN | `cases/O01.json` |

### Совместимость и технический пакет

`~/ANIMA-Evidence/runs/a5-r1-compatibility/compatibility.json` фиксирует read-only
--check трёх исторических A3 reports в normalization 1, исходные execution SHAs,
точные receipt/Markdown hashes, старые ZIP и прежний owner run PREPARED без
terminal. Исходные A2–A4 plans/states/receipts/archives не переписываются.
A4 не изменялся: report schema /1 с normalization 2 поддерживается существующим
COMPLETE/source verification. Никаких новых research adapters нет.

Новый documentary package:
`~/ANIMA-Evidence/packages/a5-r1-green-557b724/a5-r1-remediation/`.
39 EMBEDDED, 2 EXTERNAL, 0 MISSING; ZIP 595118 bytes. Включены RED/GREEN,
материалы исправлений, 7 A3 reports (legacy v1 и lifecycle v2), targeted JUnit,
reproduction source и external refs на новые fault captures и старый failed ZIP.

ZIP SHA-256:
`049aed2b8cfe344ce0b3b2f0e38b38a9a9a7e3b2274b58fe5a9e59e56264ae4a`.
Raw fault archive SHA-256:
`b36fc511cde3799b89a1a9cdcab63c8ed2dda241021c87d1abf34efbf62a5e19`.
Повторная сборка и независимое восстановление ZIP byte-identical; primary sources
неизменны. С явными локальными allow sources/runs: Integrity MATCHED,
Completeness COMPLETE, Provenance CONSISTENT, Authenticity UNVERIFIED.
Без доступа к источникам полный provenance не заявляется. Проверки —
`FINAL_PACKAGE.json`. Пакет LOCAL_ONLY, не independent audit verdict.

### Принятие и A5.2

Три дефекта имеют GREEN только в проверенной области. A5 не принят до нового
самостоятельного A5.2 и явного решения владельца. Прежний
`a5-2-owner-629eaad-1664c674` остаётся PREPARED, не исполняется и не изменяется.
После финального documentation commit существующий `owner-prepare` создаёт новый
уникальный immutable plan на фактическом чистом HEAD и local workflow
Run → Automatic Report → Report Check → Package Build → ZIP Verification.
Точные пути выдаются владельцу после подготовки; Codex этот run не запускает.
При отсутствии tmux используется прежний вариант nohup, без новых dependencies.

Ограничения: Linux/local ownership, нет управления покинувшими группу процессами,
CPU/RAM/disk ceilings unsupported, нет универсальной relocation/cross-Python ZIP
reproducibility. Повреждённые/противоречивые записи не переписываются автоматически;
UNKNOWN сохраняется при недостаточных доказательствах. Не проверялись arbitrary
power-loss/hostile filesystem writers, полная регрессия ANIMA, fresh inference,
Godot, endurance и большие матрицы. A6 и исправления R9.5 не выполнялись.

### Дополнительная граница durable proof

После первого GREEN дополнительно проверены fsync directory entries metadata и
консервативный UNKNOWN при boot change до permit. Это усиление того же A5-02,
не новое средство исполнения. Первые GREEN и пакеты сохраняются; окончательный
повтор на обновлённом implementation регистрируется отдельно ниже. Промежуточный
owner plan на 463f284 не исполнялся и не будет выдан как финальный A5.2.

## Окончательный повтор после durable-proof guard

Финальный implementation и snapshot метода/исполнения:
`379c239b45ed8a50b4c5d9068d7bfc9ee58a4b71`.
Предыдущий GREEN на 557b724 и его пакет сохраняются отдельной итерацией.
На финальном implementation исходная матрица вновь дала **50 PASS, 0 FAIL,
0 BLOCKED, 1 NOT_RUN** за **17,1250 секунды**; **178 targeted tests passed за
27,55 секунды**, включая **38 отдельных lifecycle cases**. Их primary captures
зафиксированы read-only, при необходимости после завершения test fixture; все
38 точных identities и durations — в `targeted-junit.xml`.

Final Evidence root: `~/ANIMA-Evidence/runs/a5-r1-final-379c239/`.
`results.json`/`MATRIX.md` содержат всю матрицу и per-case bindings;
`REMEDIATION.json` сопоставляет прежние FAIL с final GREEN без изменения критериев;
`FAULT_OBSERVATIONS.json` и `primary-fault-observations.zip` сохраняют все 38 captures.
R06/R07/R08 и остальные строки имеют те же expected outcomes, что таблица выше;
все required строки PASS, только O01 NOT_RUN. Final `COMPATIBILITY.json`
подтверждает frozen v1 reports, старые ZIP и неисполнение прежнего owner plan.

Окончательный пакет:
`~/ANIMA-Evidence/packages/a5-r1-final-379c239/a5-r1-final-remediation/`.
39 EMBEDDED, 2 EXTERNAL, 0 MISSING; ZIP **580957 bytes**.
ZIP SHA-256:
`ded46ef1370757d139582b2112fe940f4c36867f5d8820f82abbd3dafc6e5300`.
Primary fault archive SHA-256:
`e9112600ae934be652f6c460a0150f8f0e2a0debf824930c5a688802e74dac85`.
Повторная сборка и независимое payload/ZIP восстановление byte-identical.
С явными allow sources/runs Integrity MATCHED, Completeness COMPLETE,
Provenance CONSISTENT, Authenticity UNVERIFIED. Подробности — `FINAL_PACKAGE.json`.
Исторический failed ZIP и первоначальные отрицательные Evidence неизменны.

После отдельного финального results commit создаётся новый owner plan на его
фактическом чистом SHA. Ни прежний629-owner, ни промежуточный463-owner не
исполнялись и не изменяются. Владелец получает только последний prepared run.
A5.2 и решение о принятии A5 остаются NOT_RUN / NOT_COMPUTED; A6 не начинается.

[Итоговая приёмка A5.3 и отдельное owner observation](Infrastructure_A5_3.md) зарегистрированы позднее; исторические матрицы этой страницы не изменяются.
