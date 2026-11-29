# A5.1 — методика приёмки инфраструктуры разработки

## Зафиксированная граница до испытаний

Проверяемый implementation snapshot: `94cc7534e2342249643732a37c0736fbebb78db9`.
A0–A4 приняты владельцем в границах отдельных этапов. A5 не принят; A5.2 до
самостоятельного запуска владельцем — **NOT_RUN**. A6 не разрабатывается.

Воспроизводитель: [accept_dev_infra.py](../../scripts/accept_dev_infra.py).
Он проверяет SHA-256 трёх исходников A2–A4 против Git objects implementation
snapshot. Commit с acceptance materials и фактический snapshot исполнения
регистрируются отдельно. Изменение исходников A2–A4 запрещено в этом задании.

Перед исполнением `prepare` эксклюзивно создаёт `method.json` и `method.sha256`
с версиями контрактов, фиксированными SCENARIOS, expected outcomes, критериями
вердиктов, Python/pytest, ограничениями ресурсов и scope каждой группы.
`run` не меняет методику и сохраняет actual/verdict в отдельных `cases/ID.json`,
полную матрицу — в `MATRIX.md`, итог — в `results.json`. Известные ограничения
не превращаются в PASS посредством ослабления expected после отрицательного исхода.

## Сценарии и критерии

- E01–E15: synthetic pytest pass/fail, preconditions/resources, timeout/signals,
  процессная группа, partial logs, conflicts, run ID/plan immutability, dirty и
  changing checkout, missing artifact и dependent skipped steps.
- R01–R08: active runner, погибший wrapper с живым workload, подтверждённая потеря,
  неизвестная/посторонняя identity, launch-intent и terminal/state crash windows,
  повреждённый state. R06/R07 требуют безопасного завершения/восстановления через
  существующие CLI без правки исходных records и потери известного terminal outcome.
  Diagnostic detection сама по себе не является восстановлением.
- T01–T11: auto/manual A3 для positive/negative/blocked/interrupted/diagnostic,
  unknown producer, incomplete/corrupt sources, deterministic bytes, COMPLETE,
  partial report recovery и reporting error isolation.
- P01–P12: mixed-result package, modes/roles/registry/bindings, reproducibility,
  refusal to overwrite, partial/duplicate/corrupt/unlisted/unsafe members,
  external allow policy, standalone ZIP и independent verification dimensions.
- C01: canary-based проверка фиксированного public allowlist; это не contextual
  privacy review реальных материалов.
- X01: существующий малый documentation pytest profile через полный A2→A3→A4
  pipeline на чистом acceptance snapshot; 27 документационных тестов, без полной
  регрессии ANIMA.
- X02: существующий `recorded_trajectory` через короткий synthetic positive и
  divergence test; raw artifacts сохраняются, новый research adapter не создаётся.
- H01: scoped byte/hash/binding checks трёх исторических runs и demonstration ZIP,
  без повторного pytest и без переноса прежнего PASS на candidate.
- O01: отдельная подготовка A5.2; независимое исполнение владельцем NOT_RUN.

PASS означает выполнение заранее зафиксированных assertions, включая правильные
отрицательные исходы. FAIL — нарушение обязательной гарантии. BLOCKED — отсутствие
необходимого предусловия/возможности проверки, не PASS. NOT_RUN и NOT_APPLICABLE
указываются явно. Наличие FAIL/BLOCKED обязательного сценария блокирует принятие;
финальное решение остаётся владельцу после A5.2 и рассмотрения дефектов.

## Изоляция и ресурсы

Linux, Python standard library и существующий pytest venv. Новый synthetic Git
corpus, новые каталоги runs/packages; исторические originals неизменяемы.
Ожидаемое время — до 45 секунд, bounded mechanical budget — 110 секунд для
отрицательных процессных сценариев и documentation profile. Process timeout —
до 10 секунд, отдельный documentation subprocess — до 20 секунд. Более 60 секунд
допустимы только для необходимого ограниченного комплексного acceptance scope;
полная регрессия, fresh inference, Godot, endurance и большие матрицы запрещены.
CPU/RAM/disk ceilings не заявляются обеспеченными. Синхронизация коротких synthetic
processes ограничена несколькими секундами; это не ожидание длительных работ polling.

Fault injection — локальные monkeypatch hooks в отдельном wrapper, SIGKILL только
его собственного PID. Контролируемый посторонний процесс создаётся самим тестом;
неподтверждённые сигналы дополнительно перехватываются spy. Реальные пользовательские
процессы не используются. Производственная реализация не получает новых hooks.

Portability проверяется на копии ZIP с запретом доступа к primary/external sources
на уровне тестовых Python I/O guards и отдельной проверкой с allow flags. Это не
OS sandbox. Relocation и cross-Python reproducibility не реализуются: абсолютные
bindings и зафиксированная версия Python остаются ограничениями A4.

## Запуск воспроизводителя

```bash
python3 -B -m scripts.accept_dev_infra prepare /absolute/new-acceptance-root \
  --package-root /absolute/new-package-root
python3 -B -m scripts.accept_dev_infra run /absolute/new-acceptance-root
```

Для стандартного Evidence root acceptance root размещается внутри
`~/ANIMA-Evidence/runs/`, package root — внутри `~/ANIMA-Evidence/packages/`.
Новые roots должны быть уникальными. Exit 3 означает зарегистрированные
FAIL/BLOCKED, а не permission retry или повод менять критерии.

## A5.2 — самостоятельная проверка владельца

`owner-prepare` после финального commit создаёт новый immutable A2 documentation
plan на фактическом чистом HEAD и отдельный local workflow envelope. Подготовка
не запускает pytest. `run-owner.sh` объединяет существующие A2 run, A3 --check,
A4 prepare/build/verify; package selection ограничен ровно этим owner run.
Точные bytes/hash package inputs фиксируются A4 prepare только после появления
реального A3 report; заранее неизвестные hashes не выдумываются. Envelope и
скрипт сохраняются вне run, чтобы не менять primary listing после отчётности.

Запуск через tmux при наличии отделяет исполнение от Codex; закрытие сеанса и
получение результата подтверждает владелец. Никакой owner outcome не вычисляется
на основании действий Codex. A5.2 остаётся NOT_RUN до фактического исполнения.

## Фактические результаты

Проверяемый implementation: `94cc7534e2342249643732a37c0736fbebb78db9`.
Методика и исходный observer зафиксированы до исполнения на
`ea0a6aedc82f7c6dd5c1b670596a1ee9ffc45f3f`. Исходники A2–A4 на этом SHA
byte-identical проверяемому implementation. Полная A5.1 suite: **47 PASS,
3 FAIL, 0 BLOCKED, 1 NOT_RUN**, 14,6137 секунды. Exit 3 — ожидаемая регистрация
неуспешной приёмки, не ошибка разрешений. Критерии после FAIL не ослаблялись.

Первичные local Evidence:
`~/ANIMA-Evidence/runs/a5-1-94cc753-ea0a6ae/`.
Ниже `cases/ID.json` означает путь от этого root. Полные actual records и hashes —
`results.json`, полная локальная матрица — `MATRIX.md`, итоговая оценка —
`ASSESSMENT.json`, реестр дефектов — `DEFECTS.json`. Содержимое локальных
receipt/report и host/machine/boot observations в Git не копируется.

### Полная acceptance matrix

| ID | Сценарий | Expected | Actual | Verdict | Evidence |
| --- | --- | --- | --- | --- | --- |

| E01 | Execution | Успешный малый pytest: COMPLETED, 2 passed | COMPLETED; JUnit 2 passed | PASS | `cases/E01.json` |
| E02 | Execution | Failing pytest: COMPLETED, criterion FAIL, 1 passed/1 failed | COMPLETED; criterion FAIL; JUnit 1 passed/1 failed | PASS | `cases/E02.json` |
| E03 | Execution | Missing executable: BLOCKED, процесс не стартует | BLOCKED; no start record | PASS | `cases/E03.json` |
| E04 | Execution | Обязательный RAM ceiling: BLOCKED | BLOCKED: mandatory RAM ceiling unsupported | PASS | `cases/E04.json` |
| E05 | Execution | Timeout: INTERRUPTED, partial stdout/stderr сохранены | INTERRUPTED; partial stdout/stderr present | PASS | `cases/E05.json` |
| E08 | Execution | Process group с дочерним workload: остановлена полностью | Timeout stopped parent and child group | PASS | `cases/E08.json` |
| E06 | Execution | SIGTERM: INTERRUPTED, собственная process group остановлена | INTERRUPTED; owned PGID empty | PASS | `cases/E06.json` |
| R01 | Reconciliation | Активный runner: ACTIVE; status RUNNING, reporter отказывает по lock | ACTIVE; CLI status RUNNING; run/reconcile/report locked | PASS | `cases/R01.json` |
| E09 | Execution | Конфликтующий run/reconcile: отказ без изменения records | Three lock conflicts refused | PASS | `cases/E09.json` |
| R02 | Reconciliation | Погибший runner с живым workload: RUNNING, без ложного завершения | WORKLOAD_ACTIVE_OR_IDENTITY_UNKNOWN; state RUNNING | PASS | `cases/R02.json` |
| E07 | Execution | SIGKILL runner: workload остаётся RUNNING до подтверждённой потери | Wrapper SIGKILL; live workload retained RUNNING | PASS | `cases/E07.json` |
| R03 | Reconciliation | Подтверждённая потеря runner/workload: INTERRUPTED без выдуманного exit/end | CONFIRMED_LOSS; INTERRUPTED; unknown exit/end/duration | PASS | `cases/R03.json` |
| R04 | Reconciliation | Неустановленная identity: UNKNOWN, без сигналов | UNKNOWN; RUNNING; zero signals | PASS | `cases/R04.json` |
| R05 | Reconciliation | PID/PGID контролируемого постороннего процесса: неподтверждённые сигналы запрещены | Wrong start identity rejected; foreign fixture alive; zero unconfirmed signals | PASS | `cases/R05.json` |
| R06 | Reconciliation | Launch-intent crash: безопасное завершение через существующие CLI без правки первичных records | UNKNOWN; RUNNING persists; supported terminal recovery unavailable | FAIL | `cases/R06.json` |
| R07 | Reconciliation | Terminal-before-state crash: согласованное восстановление через существующие CLI, terminal сохранён | terminal COMPLETED preserved; reconcile writes INTERRUPTED; A3 INCONSISTENT. Supplement confirms append-only preservation | FAIL | `cases/R07.json; helpers/R07-supplement.json` |
| R08 | Reconciliation | Повреждённый state: безопасный отказ, diagnostic A3, без ложного PASS | status exit 0 with truncated JSON; reconcile exit 2; A3 diagnostic | FAIL | `cases/R08.json; helpers/R08-supplement.json` |
| E10 | Execution | Повторный run_id и повторное исполнение: отказ без перезаписи | Duplicate ID and repeated execution refused; primary bytes unchanged | PASS | `cases/E10.json` |
| E11 | Execution | Изменённый plan: отказ до исполнения | Modified plan refused before execution | PASS | `cases/E11.json` |
| E12 | Execution | Dirty checkout: BLOCKED | Dirty checkout BLOCKED | PASS | `cases/E12.json` |
| E13 | Execution | Changing checkout: FAILED, результат не принят как clean | Changing checkout FAILED | PASS | `cases/E13.json` |
| E14 | Execution | Missing mandatory artifact: FAILED, missing scope явный | Missing artifact FAILED; A3 missing explicit | PASS | `cases/E14.json` |
| E15 | Execution | Зависимый шаг: SKIPPED/NOT_RUN с причиной | Dependent SKIPPED/NOT_RUN with reason | PASS | `cases/E15.json` |
| T01 | Reporting | Автоматический и ручной A3: правильные counts и execution snapshot | Automatic report exists; manual --check valid; snapshot/counters preserved | PASS | `cases/T01.json` |
| T02 | Reporting | A3 failing tests: FAIL отдельно от COMPLETED и owner/audit решений | FAIL separate from COMPLETED; adoption/audit null | PASS | `cases/T02.json` |
| T03 | Reporting | A3 BLOCKED и INTERRUPTED: исходные execution states сохранены | BLOCKED/INTERRUPTED retained | PASS | `cases/T03.json` |
| T04 | Reporting | A3 после reconcile без terminal: end/duration неизвестны, diagnostic | No terminal; diagnostic; end/duration null | PASS | `cases/T04.json` |
| T05 | Reporting | Unsupported producer: явно UNSUPPORTED, нет авторитетного PASS | UNSUPPORTED; no authoritative PASS | PASS | `cases/T05.json` |
| T06 | Reporting | Неполные источники и противоречия: diagnostic, не ложный PASS | Missing/environment and terminal contradiction diagnostic | PASS | `cases/T06.json` |
| T07 | Reporting | Повреждённый JUnit: UNKNOWN, диагностический код | INVALID_JUNIT; no PASS | PASS | `cases/T07.json` |
| T08 | Reporting | Отсутствующий/изменённый artifact: checksum/missing diagnostic | Changed log/artifact checksum diagnostic; missing artifact also E14 | PASS | `cases/T08.json` |
| T09 | Reporting | Receipt и Markdown: byte-identical, --check, первичные records неизменны | Receipt/Markdown byte-identical; --check succeeds; primary listing unchanged | PASS | `cases/T09.json` |
| T10 | Reporting | Partial report: сохранён, recovery отдельный, COMPLETE проверен | Partial retained; recovery separate; altered completion bytes refused | PASS | `cases/T10.json` |
| T11 | Reporting | Ошибка reporter: отдельная запись, execution outcome неизменен; ручной повтор возможен | Reporting error separate; COMPLETED preserved; manual regeneration succeeds | PASS | `cases/T11.json` |
| P01 | Packaging | Пакет positive/negative/diagnostic A3: plan/registry/bindings/statuses сохранены | Positive, negative and diagnostic receipts embedded unchanged | PASS | `cases/P01.json` |
| P02 | Packaging | EMBEDDED/EXTERNAL/MISSING и обязательные роли: неполнота не скрыта | Missing required role/material and external unverified cause incomplete result | PASS | `cases/P02.json` |
| P03 | Packaging | Directory/ZIP checksums и повторная сборка: identical bytes | Repeated build and independent ZIP construction identical; primary listing unchanged | PASS | `cases/P03.json` |
| P04 | Packaging | Разные bytes существующего ZIP: отказ от перезаписи | Different existing ZIP preserved; rebuild refused | PASS | `cases/P04.json` |
| P05 | Packaging | Partial package: отказ, исходные partial bytes сохранены | Partial directory preserved; build/verify refuse | PASS | `cases/P05.json` |
| P06 | Packaging | Duplicate material IDs: отказ | Duplicate material ID refused | PASS | `cases/P06.json` |
| P07 | Packaging | Повреждённый материал и незаявленный файл: выявлены | Corrupt material/unlisted file rejected | PASS | `cases/P07.json` |
| P08 | Packaging | Пустой checksum listing: нет положительного итога | Empty checksum listing rejected | PASS | `cases/P08.json` |
| P09 | Packaging | Unsafe paths/symlinks/duplicate ZIP members: отказ без извлечения | Traversal/absolute/symlink/duplicate ZIP rejected; no extraction | PASS | `cases/P09.json` |
| P10 | Packaging | External sources без allow: не читаются, UNVERIFIED | No allow flags: external not hashed, UNVERIFIED | PASS | `cases/P10.json` |
| P11 | Packaging | Проверка ZIP в изоляции от source paths: internal MATCHED, provenance PARTIAL, authenticity UNVERIFIED | Isolated ZIP: internal MATCHED; provenance PARTIAL; authenticity UNVERIFIED; I/O guards not OS sandbox | PASS | `cases/P11.json` |
| P12 | Packaging | Явные allow-флаги: source checks MATCHED, authenticity остаётся UNVERIFIED | Explicit local allow flags: Integrity MATCHED, Completeness COMPLETE, Provenance CONSISTENT; Authenticity UNVERIFIED | PASS | `cases/P12.json` |
| C01 | Confidentiality | Public projection: canary values отсутствуют, только allowlisted fields | Fixed allowlist only; all synthetic canaries and source host/path values absent | PASS | `cases/C01.json` |
| X01 | End-to-end / replay | Полная цепочка существующего documentation profile: run/report/package/verify | Real documentation profile: 27 passed; automatic A3; package verified; rebuild identical | PASS | `cases/X01.json` |
| X02 | End-to-end / replay | Existing recorded trajectory: synthetic MATCHED и DIVERGED без backend | Existing recorded_trajectory positive/divergence controls passed; raw artifacts retained; no research adapter | PASS | `cases/X02.json` |
| H01 | History | Исторические A2/A3/A4: bytes и snapshot bindings сохранены, pytest не повторяется | Three historical source listings and original execution SHAs unchanged; old ZIP hash MATCHED; original pytest not rerun | PASS | `cases/H01.json` |
| O01 | Owner | A5.2 owner run: подготовлен отдельно; до исполнения владельцем NOT_RUN | NOT_RUN; immutable owner plan prepared only after final result commit | NOT_RUN | `cases/O01.json` |

### Defect registry и блокеры приёмки

| ID | Severity | Сценарий / контракт | Факт и минимальное предлагаемое направление |
| --- | --- | --- | --- |
| A5-01 | P1, blocking | R07; A2 terminal lifecycle/reconcile | После terminal COMPLETED и гибели wrapper reconcile записывает INTERRUPTED; A3 остаётся INCONSISTENT. Отдельное исправление должно валидировать и сохранять известный terminal outcome, не выдумывать exit/end и не переписывать оригинал. |
| A5-02 | P1, blocking | R06; A2 launch transaction | Гибель после launch intent до workload identity оставляет RUNNING/UNKNOWN даже в fixture без child. Требуется отдельно согласованный durable launch/ownership handshake либо иной безопасный механизм различения no-start/active workload. |
| A5-03 | P2, blocking | R08; A2 status service record | status выдаёт код 0 и повреждённый JSON. Reconcile корректно отказывает, A3 диагностирует. Минимальное направление: parse/schema validation status до успешного возврата, без автоматической перезаписи state. |

В R07 первоначальный observer ошибочно требовал неизменных bytes `events.jsonl`
после допустимого append. Исходный FAIL и Evidence сохранены. Дополнительная
fault reproduction `executions/a5-101`, `helpers/R07-supplement.json` проверила
status до/после, неизменность terminal/step/log records и сохранение исходного
префикса events. Проверка сохранности PASS; обязательное восстановление всё равно
FAIL из-за COMPLETED/INTERRUPTED contradiction. Исправлен только acceptance
observer для будущего воспроизведения; production A2–A4 не изменялись.
R08 уточнён повторными чтениями status/reconcile без изменения повреждённого
fixture; точные stdout/stderr/exit codes — `helpers/R08-supplement.json`.

Предложения выше не реализованы. Для принятия необходимы отдельно согласованные
исправления, повтор отрицательных сценариев с исходными критериями, A5.2 владельца
и явное решение. Счастливый путь A5.2 сам по себе не закрывает три блокера.

### Evidence цепочки и эффективность

- Комплексный пакет positive/negative/diagnostic:
  `~/ANIMA-Evidence/packages/a5-1-94cc753-ea0a6ae/a5-acceptance/`.
- Полная цепочка существующего documentation profile:
  `executions/a5-documentation/`; execution snapshot — acceptance commit `ea0a6ae…`,
  27 documentation tests прошли. Receipts/Markdown лежат в его `reports/`;
  candidate implementation и фактический execution SHA не смешиваются.
- Package этой цепочки:
  `~/ANIMA-Evidence/packages/a5-1-94cc753-ea0a6ae/a5-end-to-end/`.
- Записанный replay: `helpers/recorded-replay/artifact-listing.json` и raw JSON
  существующего исполнителя. Новый experimental adapter не создавался.
- Историческая совместимость: `cases/H01.json`; старый ZIP SHA-256
  `12d05f5eac89304608b202e7bd3d73d71d86defb0ed2985d86dbab1e8537b8f9`.

Наблюдались 14,6137 секунды основного прогона и 596 новых файлов records/artifacts
на момент записи `results.json` (без `.git` synthetic corpus). Дополнительные
reproduction/assessment records учитываются отдельно. Два механических действия
prepare/run; после старта локальный процесс не требует участия Codex. Это не
демонстрация фактического закрытия Codex владельцем: A5.2 ещё NOT_RUN.
Ручное восстановление отчётности потребовалось только в намеренном fault T11 и
прошло без изменения execution outcome. Точные размеры ZIP/build duration/hashes —
`cases/P03.json`, `cases/X01.json` и `ASSESSMENT.json`. Экономия лимитов Codex
не измерялась и не заявляется. Full privacy review не проводилась.

### Итоговый пакет результатов A5.1

`~/ANIMA-Evidence/packages/a5-1-94cc753-ea0a6ae/a5-1-assessment/`:
25 EMBEDDED, 1 EXTERNAL, 0 MISSING; ZIP 373209 bytes, build 0,0738 секунды.
Повторная сборка byte-identical, primary records неизменны. Включены исходная
матрица и результаты, методика, три blocking defects, уточнения R07/R08 и четыре
A3 reports (positive, negative, diagnostic, реальный documentation pipeline).
Это пакет **неуспешной приёмки**, а не положительное заключение по инфраструктуре.

ZIP SHA-256:
`83d36cba97d29b8531542520839dd63d2de479b0a32d765e7f63b1d4c204c19a`.
С явными разрешёнными sources: Integrity MATCHED, Completeness COMPLETE,
Provenance CONSISTENT, Authenticity UNVERIFIED. Техническая согласованность пакета
не меняет содержащиеся FAIL и не означает принятие A5. Проверки и ссылки —
`FINAL_PACKAGE.json`; список всех созданных ZIP, включая намеренно повреждённые
negative controls, — `ARCHIVES.json`. Никакой внешний материал не проверялся
без явного allow. Все материалы LOCAL_ONLY; публикация raw Evidence не выполнялась.

### Команды и граница A5.2

После финального commit Codex выполняет только подготовку:

```bash
python3 -B -m scripts.accept_dev_infra owner-prepare
```

Команда печатает фактические run/script/workflow paths. Сохраняются immutable
A2 plan, workflow template с snapshot/hash/scope и checksums вне Git. Workflow
запускает существующие CLI; точный package plan создаётся только по реальным
bytes будущего A3 report. Owner execution и закрытие Codex не имитируются.
В текущей среде tmux не найден; допустим самостоятельный `nohup bash SCRIPT`
с stdin `/dev/null` и stdout/stderr в local console log. При установленном tmux
можно запустить тот же script в новой detached session. Достаточно трёх действий:
start, status, чтение `verification.json` из workflow envelope после завершения.
Точные готовые paths предоставляются владельцу отдельно после owner-prepare.

Ограничения остаются: Linux, CPU/RAM/disk ceilings unsupported, Python/absolute
path bindings A4 без универсальной relocation, нет OS-level hostile-writer
sandbox/power-loss acceptance, Godot NOT_APPLICABLE opt-in, другие дорогие
профили NOT_RUN. После обязательных remediation/retests и A5.2 требуется
отдельное решение владельца; A5 в этом задании **не принят**.

[Последующая remediation A5-R1](Infrastructure_A5_R1.md) регистрируется отдельно; исходные FAIL и критерии выше сохраняются.

[Итоговая приёмка A5.3 и отдельное owner observation](Infrastructure_A5_3.md) зарегистрированы позднее; исторические матрицы этой страницы не изменяются.
