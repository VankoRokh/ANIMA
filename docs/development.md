**Решение владельца, 06.12.2026: [F1.4.1-R2_ACCEPTED_SCOPED](TESTING/ANIMA-F1.4-Service-Lifecycle-Report-RU.md#15-решение-владельца).** Принята реализация `d0ff3fae8beb7f1dd7d9004d668fec8b21bdb6f5` в утверждённой синтетической headless-области §6 R2, профили B/T. F14-AC01–12 PASS: 149 планов и восемь дополнительных замеров AC05. Записи ниже сохраняют историю до приёмки. Длительная устойчивость, desktop/Tk, произвольные нагрузки и универсальный предел размера разобранного JSON не приняты; GAP-11–13 OPEN. F1.5 и Sleep 8 МиБ требуют отдельного решения.

**AC05 supplement,06.12.2026:** [F1.4.1-R2_READY_FOR_OWNER_REVIEW](TESTING/ANIMA-F1.4-Service-Lifecycle-Report-RU.md).8new graph measurements наd0ff3fa закрыли только missing AC05 metric;все12AC PASS в утверждённой области.149series не повторялась, код/observer/критерии неизменны.Исторические PARTIAL/BLOCKED/FAIL сохранены;owner acceptance не объявлена,GAP-11–13 OPEN.

**Регистрация R2,06.12.2026:** [F1.4.1-R2_PARTIAL_EVIDENCE_GAP](TESTING/ANIMA-F1.4-Service-Lifecycle-Report-RU.md).149/149COMPLETED/A3consistent,3910PASS/0FAIL/0ERROR/38SKIP,R-08PASS; AC05BLOCKED из-за отсутствия отдельного parsed-JSON size measurement. Остальные11AC PASS в заявленной области; приёмка владельца не объявлена. Код/критерии/Evidence неизменны, GAP-11–13 OPEN. Исторические записи ниже сохраняют свои исходные статусы.

**F1.4.1-R2,06.12.2026:** [F1.4.1-R2_PARTIAL_AWAITING_OWNER_RUNS](TESTING/ANIMA-F1.4-Service-Lifecycle-Report-RU.md). Owner-approved background budget/first-byte→newline AC09; implementationd0ff3fa,149targeted PASS, short preflight positive.149plans checked (10COMPLETED reused/139NOT_RUN). Исторические36e2a7a/4440fe0 verdict и GAP-11–13 OPEN сохранены.

**F1.4.1-R1,06.12.2026:** [F1.4.1-R1_PARTIAL_CPU_LATENCY_CONFLICT](TESTING/ANIMA-F1.4-Service-Lifecycle-Report-RU.md). CPU/latency admission-only conflict по модели; CPU policy не менялась. Независимое AC09 исправление4440fe0:139targeted PASS, strict5s real-time FAIL. Полная квалификация не подготовлена; исходные AC04/07 FAIL, AC09 BLOCKED и GAP-11–13 OPEN сохранены в истории.

**Регистрация полной серии F1.4.1,06.12.2026:** [Отчёт F1.4.1](TESTING/ANIMA-F1.4-Service-Lifecycle-Report-RU.md) — **F1.4.1_PARTIAL_ACCEPTANCE_GATES_FAILED**. 145/145 исполнений,3888 PASS /0 FAIL /0 ERROR /38 SKIP, отдельный R-08 PASS; F14-AC04/07 FAIL, F14-AC09 BLOCKED. Приёмка владельца не объявлена. Записи ниже о handoff/NOT_RUN сохраняют исторический момент; текущая матрица — раздел10 отчёта. Runtime, tests, configs и критерии при регистрации не менялись; GAP-11–13 OPEN.

**06.12.2026 — [F1.4.1_PARTIAL_AWAITING_OWNER_RUNS](TESTING/ANIMA-F1.4-Service-Lifecycle-Report-RU.md).** Явный [service lifecycle](system/service-lifecycle.md) реализован на36e2a7a;127targeted PASS,3869baselineIDs+57new сохранены.145планов owner series проверены, но NOT_RUN; technical PASS/owner acceptance не объявлены. F1.3b_RESEARCH_COMPLETED_IMPLEMENTATION_DEFERRED и GAP-11–13 OPEN сохраняются; C0/R1 не интегрированы.

**Историческая запись подготовки05.12.2026:** [F1.3b_RESEARCH_COMPLETED_IMPLEMENTATION_DEFERRED](ROADMAP/ANIMA-F1.3b-Research-Conclusion-RU.md); C0/R1 заморожены без интеграции. Принятая основа — F1.3a. [Подготовка F1.4.0](RESEARCH/ANIMA-F1.4-Readiness-Report-RU.md) имеет статус **F1.4.0_READY_FOR_OWNER_REVIEW**; реализация не начата, GAP-12 OPEN, M1 не начат.

**Текущее направление,05.12.2026:** [F1.3a](TESTING/ANIMA-F1.3a-Diagnostic-Retention-Report-RU.md#11-решение-владельца-по-f13a-05122026) — **F1.3a_ACCEPTED_SCOPED** владельцем на6d5b433. Все AC PASS в проверенной области;3831 PASS / 0 FAIL / 0 ERROR / 38 SKIP. GAP-11 OPEN / частично адресован, count cap не bytes/RSS cap; desktop/Tk/concurrency/endurance не подтверждены. Причина роста длительности suite не установлена, наблюдение сохранено для дальнейшего анализа, в частности Sleep. Эта запись docs-only, испытания не повторяются без новых оснований. F1.2 scoped/AC-03 FAIL сохранён; Результат F1.3b зафиксирован в заключении исследования, R9.5/Console заморожены.

# Регламент разработки и инфраструктуры ANIMA

## Статус и область действия

**Решение владельца от 30 ноября 2026 года:** Development Console заморожена.
A7.4 не прошёл owner acceptance по отзывчивости и удобству. Зарегистрированы
запуск и переключение разделов более 10 секунд, дублирование представлений,
недостаточно очевидное отображение запуска. Причина задержек **UNKNOWN**;
гипотезы ниже не являются установленным root cause. A7.5/A6.5, cancellation
и observability отложены. GUI не исправляется, новые инфраструктурные компоненты
не создаются. A2–A5 и A7.1–A7.3 сохраняются для практического использования через
CLI в пределах их действующих контрактов. Исторические результаты и scoped
приёмка A7.3 сохраняются; они не означают приёмку A7.4.

B1 и B2 завершены в области scoped owner validation; C1–C6 завершены как ограниченные исследования; D принят технически; E/E3 завершён с отрицательным результатом. Переданные отчёты Stage F и архитектурная сверка зарегистрированы в [реестре источников](RESEARCH/f0-foundation-sources-2026-12-04.md). Эффективность C-min, полный desktop coverage и перенос приобретённого опыта не подтверждены. Development Console остаётся замороженной. Новые этапы roadmap требуют отдельной границы работ.

Это единый норматив организации разработки, локального исполнения, регистрации
результатов и подготовки Evidence. Краткие обязательные правила агентов находятся
в корневом `AGENTS.md`. [Verification](verification.md) сохраняет классификацию
проверок и требования к доказательствам, [documentation](documentation.md) — правила
редактирования, [workspace](workspace.md) — правила Git и локальных данных.
[Release acceptance](versions/v0.1/acceptance.md) и
[релизный контракт](versions/v0.1/contract.md) не ослабляются этим регламентом.

A1 принят; A2 реализует локальное исполнение через `python3 -m scripts.dev_runner`
на Python standard library для Linux. Фактический интерфейс описан в разделе A2
ниже. A3 реализует локальную детерминированную техническую отчётность.
A4 реализует локальный Audit Package Builder. A5 принят владельцем в проверенной области — [A5.3](TESTING/Infrastructure_A5_3.md).
A6.0 фиксирует проект Development Console; A6.1 реализует базовую оболочку.
A6.2 реализует Execution Management; A6.3 реализует History/Reports и UX refinement; A6.4 реализует Audit Management; A6.5 **не реализован**.
A6.1 принят владельцем в проверенной области; оставшиеся ручные проверки — A6.5.
A6.4-R1 реализован; его пользовательская приёмка приостановлена владельцем при
пересмотре целевого workflow. [A7.0](#a7--автоматизированный-workflow-проект-a70)
фиксирует архитектурную основу; [A7.1](#a71--audit-package-profiles) реализует profile resolver.
[A7.2](#a72--autonomous-workflow-coordinator) реализует конечный coordinator;
[A7.3](#a73--deterministic-result-summary) реализует CLI summary;
[A7.4](#a74--automated-workflow-gui-integration) реализован, но не принят владельцем
и заморожен; A7.5/A6.5 отложены.
Инфраструктурные этапы ниже не меняли runtime, существующие executors/gates,
когнитивные и экспериментальные профили, permissions, historical fixtures и Evidence.
B1 отдельно разрешает исправление offline comparator R95-02; остальные findings
R9.5 и roadmap релиза вне scope, независимый аудит не выполняется.

Исходный snapshot A1: `42d5dbbd6543a952d2aa88f42321f51104038b2f`;
ветка: `work/v02-development-infrastructure`. Подготовка R9.5:
`6f66c641d7ea8e2d48557943593d44f175c0e1a6`, отдельная от этой основы.
A0 завершён 29 ноября 2026 года. Оригинал предоставлен владельцем:
`/home/vanko/Загрузки/Отчет A0.md`, SHA-256
`84cc83878d47653dc0bb7eb13221aa80b2ef74a5e17fb4ecfb56ebff8e210155`.
Точная локальная копия и `binding.json` сохранены вне Git:
`~/ANIMA-Evidence/development-sources/A0/2026-11-29/`.
Исследованный HEAD A0 — `6f66c641d7ea8e2d48557943593d44f175c0e1a6`,
проверенная исходная основа — `42d5dbbd6543a952d2aa88f42321f51104038b2f`.
Применимость к A2: существующие executors и pytest/JUnit сохраняются, добавляются
stdlib process lifecycle и первичный ledger; повторная полная инвентаризация не
проводится. A0 не переносит результаты испытаний на A2. Содержимое оригинала не
разрешено к публикации и в Git не включено.

## Роли и последовательность работы

| Роль | Ответственность |
| --- | --- |
| Владелец | Утверждает цель, scope, критерии, планы дорогих испытаний; принимает adoption decision и границу следующего этапа |
| Codex | Изучает реализацию, вносит ограниченные изменения, выполняет короткие проверки, фиксирует snapshot и готовит точный локальный запуск |
| Локальные исполнители | Самостоятельно выполняют утверждённый план и сохраняют первичные наблюдения независимо от активного сеанса Codex |
| Механизмы отчётности | Детерминированно нормализуют наблюдения и регистрируют пропуски, не принимают инженерных решений |
| Независимый аудитор | Сам определяет независимую методику и выносит собственный verdict; разработчик не составляет ему техническое задание от своего имени |

Один цикл имеет одну определённую цель; расширение scope требует согласования.
Порядок обязателен:

1. Утверждение задачи, observable criteria, scope и ограничений.
2. Реализация с изучением и переиспользованием существующих механизмов.
3. Короткие целевые проверки, включая релевантные отрицательные случаи.
4. Фиксация проверяемого Git snapshot и идентичности дерева.
5. Подготовка versioned плана продолжительных испытаний.
6. Самостоятельное локальное исполнение утверждённого плана.
7. Регистрация первичных результатов, включая отрицательные и частичные.
8. Детерминированное формирование receipt и технического отчёта (после реализации A3; до неё — явная регистрация без заявления автоматизации).
9. Отдельный анализ результатов без пересмотра критериев ради PASS.
10. Решение владельца о следующем этапе.
11. При необходимости независимый аудит с отдельно зарегистрированным verdict.

Неприменимые шаги обозначаются с причиной, не имитируются. Owner validation не
является independent audit. Технический PASS не означает принятие, а приёмка
документации A1 не доказывает реализацию инфраструктуры.

## Организация испытаний

Сохраняются уровни 0–5 из [Verification](verification.md#уровни-проверки) и категории
Check / Feature test / Stage validation / Experiment из
[TESTING](TESTING/README.md#уровни-и-критерии). Время определяет способ организации,
а не категорию доказательства:

| Ожидаемая длительность | Организация |
| --- | --- |
| До 60 секунд включительно | Короткая целевая проверка в подготовительном задании |
| Более 60, до 120 секунд включительно | Допустимо при обоснованной необходимости, с указанием причины |
| Более 120 секунд | Предпочтительно самостоятельное локальное исполнение |
| Полная регрессия | По умолчанию самостоятельное исполнение |
| Fresh inference, endurance, дорогостоящая экспериментальная матрица | Отдельный утверждённый план |

Это организационные пороги, **не принудительные timeout** процессов. До запуска
составного shell gate изучить всю цепочку команд и транзитивных проверок, оценить
их суммарную стоимость, inference/Godot и побочные artifacts. Например,
`scripts/run_e26b_cognitive_suite.sh` сначала запускает pytest, а затем suite;
`scripts/run_e25c_integration_gate.sh` вызывает и вложенный Stage 6 gate. Короткое
имя команды не означает короткую проверку. A1 существующие gates не меняет.

Продолжительные механические операции не удерживают сеанс Codex регулярным
polling. Codex подготавливает проверенный argv, cwd, окружение, предусловия,
новый output path и способ получения результата. Если дальнейшая работа зависит
от результата, подготовительное задание завершается точной командой локального
запуска и статусом NOT_RUN. Допустим обычный Linux CLI в самостоятельном `tmux`.
Запуск следующего этапа требует согласованной границы, а не только готовой команды.

### Изменения только документации

Обязательны `git diff --check`, `python3 scripts/update_docs.py --check` и
`bash scripts/check.sh`; после документационного commit эти static checks
повторяются на финальном SHA. При изменении проверяемых контрактов обязательны
релевантные короткие documentation tests, в частности
`.venv/bin/python -B -m pytest -q -p no:cacheprovider tests/test_documentation.py`.
При изменении исполняемых примеров, схем или fixtures добавляются соответствующие
проверки поведения/схемы; произвольная фраза «docs-only» их не отменяет.

При доказанном отсутствии релевантных implementation changes полная регрессия
не обязательна для редакционного commit: проверить diff по путям и содержимому,
транзитивные связи и записать обоснование выбранного scope. Результат прежнего
запуска упоминается только с исходным SHA, областью и обоснованием применимости;
PASS автоматически на новый SHA не переносится. Требования точного релизного
snapshot, Python-матрицы и gates при release acceptance остаются обязательными.

## A2 — автономный локальный запуск

### План и каталог запуска

Общий CLI должен быть тонким слоем над существующими исполнителями, а не их
заменой. Обычный Linux CLI, самостоятельный запуск, например из `tmux`; daemon,
распределённая система и сложный scheduler не требуются. CLI `python3 -m scripts.dev_runner` и формат `anima.dev-run/1` реализуют
приведённый обязательный контракт. Runner — доверенный инструмент разработчика,
не sandbox для недоверенного кода.

Persistent root по умолчанию `~/ANIMA-Evidence/runs/`, путь настраиваемый.
Каждый запуск получает новый уникальный `run_id` и эксклюзивно создаваемый каталог.
Коллизия или существующий output — отказ от перезаписи, включая terminal outputs.
Исторические Evidence не перемещаются. Предлагаемые роли файлов внутри запуска:
неизменяемый `plan.json`, отдельное состояние исполнения, первичные логи,
producer artifacts и производные receipt/Markdown. Производные файлы не подменяют
оригиналы. Безопасные относительные artifact paths не выходят за run directory;
внешние входы регистрируются отдельно с контрольными суммами.

Versioned run plan содержит:

| Поля | Требование |
| --- | --- |
| `protocol_version`, `plan_version`, `stage`, `run_id` | Версия протокола и схемы плана, этап и идентичность запуска |
| `steps` | Стабильные step IDs, команды как argv arrays без неявного shell parsing, абсолютный cwd, порядок и зависимости |
| `snapshot` | Полный commit SHA, Git tree ID, clean/dirty, фактический checkout, проверяемые tracked/untracked изменения |
| `inputs` | Пути, bytes, SHA-256 входных планов, конфигураций, схем и fixtures в заявленной области |
| `expected_artifacts` | Producer, путь, роль, обязательность, формат/версия и проверка целостности |
| `preconditions` | Наличие входов, executables, зависимостей, модели/сервера при необходимости, допустимость профиля |
| `timeout`, `resources` | Per-step и общий предел времени, grace period остановки, CPU/RAM/disk/process ограничения и способ их обеспечения |
| `environment` | Явный allowlist разрешённых переменных и версий; секреты и полный process environment не сохранять |

Необеспечиваемый обязательный resource limit — BLOCKED; неподдержанное измерение
обозначается `unsupported`. До старта сохранить canonical plan и его SHA-256.
После начала исполнения исходный план неизменяем; исправление — новый план и
новый run_id, со ссылкой на предыдущий запуск. До и после исполнения проверяются
SHA, tree и checkout cleanliness; изменения во время работы регистрируются и
блокируют утверждение результата как проверки чистого snapshot. В первой версии
допускается отказ от dirty checkout. Изменившийся checkout не исправляется reset.

### Состояние исполнения и исходы критериев

Состояние хранится отдельно от criterion outcomes:

| Execution state | Точная семантика |
| --- | --- |
| `PREPARED` | Каталог и неизменяемый план зарегистрированы, ни один step не стартовал |
| `RUNNING` | Запуск начат; состояние активно до подтверждённой терминализации, включая остановку process group |
| `COMPLETED` | Все предусмотренные шаги штатно завершились и обязательные результаты зарегистрированы; критерии могут быть отрицательными |
| `FAILED` | Подтверждён сбой инфраструктуры/протокола: spawn/I/O error, неожиданный process outcome, утрата/повреждение обязательного artifact либо изменение checkout |
| `INTERRUPTED` | План не завершён из-за timeout, SIGTERM, отмены или подтверждённой потери процесса; сохраняются причина и частичные данные |
| `BLOCKED` | Старт запрещён невыполненным предусловием; также зависимый ещё не начатый step после отказа предусловия, без подмены уже исполненных исходов |

Переходы: PREPARED → RUNNING или BLOCKED; RUNNING → COMPLETED, FAILED,
INTERRUPTED либо BLOCKED при отказе предусловия следующего шага. Терминальное
состояние не возвращается в RUNNING. Исправление или повтор — новый run_id.
Step outcomes сохраняются независимо от итогового run state; зависимые пропущенные
шаги имеют явную причину. Если совпало несколько событий, зафиксировать все,
выбрав подтверждённую первичную причину прекращения; неизвестную причину не угадывать.

Штатный failing test — `COMPLETED` с отрицательным criterion result, **не** ошибка
инфраструктуры. План/producer protocol задаёт ожидаемые значения exit codes:
например, pytest exit 1 с валидным JUnit и failed tests отличается от ошибки
сбора тестов. Критерии имеют явные PASS/FAIL/UNKNOWN/NOT_RUN/UNSUPPORTED (либо
однозначное versioned отображение producer statuses). Неполный результат не PASS.

Stdout и stderr потоково сохраняются раздельно с момента старта, включая
частичные логи. Для каждого шага сохраняются argv, cwd, UTC start/end,
monotonic duration, exit code или signal, timeout/termination reason и producer
identity. Отсутствующие exit code/end time/duration обозначаются неизвестными,
а не вычисляются как успешные. Monotonic duration относится к одному boot/clock
context; после перезагрузки нельзя вычитать несопоставимые monotonic значения.

Runner создаёт собственную process group, регистрирует PID/PGID, host/boot и
process start identity, управляет только этой группой. При timeout/SIGTERM:
зафиксировать причину, отправить SIGTERM группе, после grace при необходимости
SIGKILL, дождаться доступных исходов, сохранить логи и terminal receipt при
возможности. Родительский процесс и чужие серверы не завершаются.

SIGKILL runner или потеря питания **не гарантируют** немедленный terminal receipt
или сохранность ещё не сброшенных буферов. Последующее явное reconciliation:

1. Найти RUNNING без подтверждённого завершения; проверить host/boot/start identity и живую принадлежащую запуску process group, не только PID или возраст файла.
2. При подтверждённом активном процессе оставить RUNNING; при недоступном host/неопределённой принадлежности записать неопределённость без ложного завершения и сигналов чужим процессам.
3. При подтверждённой потере процесса зарегистрировать INTERRUPTED, причину и наблюдённое время reconciliation; не выдумывать exit code/момент смерти.
4. Сохранить исходное состояние и частичные artifacts, добавить отдельную запись reconciliation и производный receipt с явным unknown scope; не переписать исторический receipt.

Автоматический resume экспериментальных серий v1 не требуется. Автоматический
retry fresh experiments запрещён; новый запуск требует отдельного решения и
сохраняет отрицательный/частичный предыдущий результат.

### Реализованный CLI и формат v1

Реализация: [scripts/dev_runner.py](../scripts/dev_runner.py), короткие synthetic
self-tests: [tests/test_dev_runner.py](../tests/test_dev_runner.py).
Новых обязательных зависимостей нет. Пример первого профиля формируется после
implementation commit из фактического чистого HEAD, без выдуманного итогового SHA.

```bash
cd /home/vanko/Projects/ANIMA
ANIMA_RUN_DIR=$(python3 -B -m scripts.dev_runner prepare --documentation "$PWD")
printf '%s\n' "$ANIMA_RUN_DIR"
python3 -B -m scripts.dev_runner run "$ANIMA_RUN_DIR"
python3 -B -m scripts.dev_runner status "$ANIMA_RUN_DIR"
cat "$ANIMA_RUN_DIR/steps/documentation.stdout"
cat "$ANIMA_RUN_DIR/steps/documentation.stderr"
cat "$ANIMA_RUN_DIR/steps/documentation.result.json"
cat "$ANIMA_RUN_DIR/artifacts/documentation.xml"
```

`prepare --documentation REPO [--run-id ID] [--root ABSOLUTE_PATH]` создаёт план
для существующего `tests/test_documentation.py`, добавляя `--junitxml` в новый
каталог. SHA/tree берутся из HEAD; Python — `REPO/.venv/bin/python`, версия pytest
наблюдается при подготовке, входной test file хешируется. Перед подготовкой
этого профиля требуется чистый checkout. `prepare --plan /absolute/plan.json`
принимает пользовательский JSON того же формата; preconditions проверяются при
`run`. Новый run root должен быть пустым; marker `.anima-run-root` отличает уже
зарегистрированный корень. Исторические каталоги нельзя назначать run root.
Не размещать run root ни в одном Git checkout, включая untracked подкаталоги.

Сразу после prepare проверить напечатанный `plan.json`, его snapshot/argv и scope.
`run DIRECTORY` исполняет существующий PREPARED plan последовательно ровно один
раз. Exit CLI 0 означает только COMPLETED; 2 — отказ/другой execution outcome.
Отрицательный criterion при COMPLETED виден в process records, поэтому exit 0
runner не является PASS тестов. `status DIRECTORY` читает последнее состояние,
**не определяет живость**. `reconcile DIRECTORY` добавляет наблюдение о живости
и при подтверждённой потере регистрирует INTERRUPTED. При занятом `flock` run или
reconcile отказывает без изменения состояния; status доступен во время запуска.

Самостоятельный запуск при установленном `tmux` (вместо прямого `run`):

```bash
tmux new-session -d -s anima-docs "cd /home/vanko/Projects/ANIMA && python3 -B -m scripts.dev_runner run '$ANIMA_RUN_DIR'"
python3 -B -m scripts.dev_runner status "$ANIMA_RUN_DIR"
# После аварии runner, когда требуется проверка stale RUNNING:
python3 -B -m scripts.dev_runner reconcile "$ANIMA_RUN_DIR"
```

Использовать уникальное имя tmux session и путь, полученный prepare. Команды не
требуют активного Codex. Не запускать direct run и tmux run одного плана повторно.
Первый профиль имеет общий timeout 60 s, step timeout 55 s, grace 2 s. При timeout
не увеличивать предел ради PASS автоматически; результат сохранить, новый план
согласовать отдельно. A5 и экспериментальные серии этот профиль не запускает.

Точная структура plan v1 (все поля обязательны, неизвестные поля отклоняются):

| Объект | Поля и типы |
| --- | --- |
| Верхний уровень | `protocol_version="anima.dev-run/1"`, `plan_version=1`, `run_id`, `stage`, `snapshot`, `steps`, `inputs`, `environment`, `timeout`, `grace`, `resources` |
| `snapshot` | `repo` абсолютный canonical repository root; `sha`, `tree` — полные 40-значные Git IDs |
| `steps[]` | `id`, `argv` непустой массив строк, `cwd` абсолютный путь в том же repo, `dependencies` IDs только предшествующих шагов, `timeout`, `producer`, `outcomes`, `expected_artifacts`, `preconditions` |
| `producer` | `name`, `version` непустые строки; `kind` — `generic` или `pytest-junit`; `junit` — относительный artifact path или null для generic |
| `outcomes` | Непустой mapping строковых exit codes 0–255 в `UNKNOWN` или `FAIL`; сигналы и неуказанные коды не являются штатными исходами |
| `expected_artifacts[]` | `path`, `required` boolean, `format` строка, `sha256` 64 hex или null для ещё не созданного output |
| `inputs[]` | `path` абсолютный внешний/репозиторный вход, `bytes` неотрицательное целое, `sha256` 64 hex |
| `preconditions[]` | `kind` — `file`, `directory`, `executable`; `path` абсолютный |
| `environment` | Только явно заданные строковые значения `PATH`, `LANG`, `LC_ALL`, `PYTHONHASHSEED`, `PYTHONUNBUFFERED`, `PYTHONDONTWRITEBYTECODE`; остальное окружение не наследуется |
| `resources` | Mapping имён обязательных ceilings в положительные числа; v1 поддерживает только пустой объект, любой CPU/RAM/disk ceiling приводит к BLOCKED |
| Время | `timeout`, `grace`, per-step `timeout` — конечные положительные секунды; boolean недопустим |

IDs ограничены ASCII letters/digits/underscore/hyphen, длина до 80, начало —
letter/digit. Artifact paths начинаются с `artifacts/`, не содержат пустых,
`.`/`..` компонентов, backslash/NUL. Повторы IDs, artifact paths, JSON keys,
неизвестные версии и зависимости отвергаются. Shell parsing отсутствует;
явный Bash executable в argv допустим. Единственная подстановка в argv —
`{run_dir}`; остальные символы argv передаются буквально. Input references
только регистрируются/проверяются, не изменяются.

Для `pytest-junit` обязательный XML должен содержать testcase и согласованный
исход: exit 1 с failure/error даёт criterion FAIL; exit 0 без failure/error
оставляет UNKNOWN (это наблюдение, а не общий PASS). Malformed/missing JUnit,
collection error или несогласованный exit — FAILED. Нормализация test identities, skipped cases и counts выполняется A3;
результат runner не подменяется результатом reporter. Для generic используется только
заранее заданная семантика outcomes; exit 0 сам по себе не даёт PASS.

Layout внутри `ROOT/run_id/`:

- `plan.json`, `plan.sha256`: исходные bytes подготовленного плана и checksum;
- `state.json`: атомарно заменяемое последнее состояние; все переходы сохраняются
  в append-only `events.jsonl` с UTC;
- `run.lock`: Linux flock для исключительного run/reconcile;
- `environment.json`: только allowlisted значения, Python/platform и host/boot;
- `steps/ID.start.json`, `steps/ID.result.json`: producer, argv/cwd, process identity,
  UTC/monotonic duration, exit/signal, criterion, artifact/log bytes и hashes;
- `steps/ID.stdout`, `steps/ID.stderr`: непосредственная файловая запись потоков;
- `artifacts/`: исходные outputs producers, включая JUnit;
- `terminal.json`: однократно записанный execution record, отдельно от receipt A3;
- `reconciliation/UUID.json`: отдельные наблюдения с предыдущим state и решением.

Пропущенные шаги имеют отдельные result records с NOT_RUN и причиной. При
прерывании допускаются отсутствующие artifacts с явной отметкой MISSING.
FAILED сохраняет отрицательные/частичные outputs. Terminal records и outputs
создаются эксклюзивно; изменённый plan не запускается. Проверки путей отвергают
symlink destinations, включая state/log/artifact paths. От атак доверенного
workload, одновременно подменяющего filesystem, runner sandbox-защиты не даёт.

Provenance проверяется перед каждым шагом и после него: HEAD, Git tree, canonical
root, cwd и tracked/untracked status. Ignored файлы не входят в clean status;
нужные внешние/ignored inputs необходимо объявить с hashes. Сравнение границ не
доказывает отсутствия всех промежуточных изменений и не замораживает весь checkout.
Git/preflight и файловый I/O выполняются синхронно; wall-time контролируется при
переходах и в process loop, не гарантирует прерывание зависшего kernel I/O.
CPU/RAM/disk ceilings не обеспечиваются и не заявляются.

Каждый step получает новую session/process group; stdin — DEVNULL. Используются
`/proc` PID/PGID/session/start ticks, hostname/machine-id/boot-id. Сигналы допускаются
только подтверждённой собственной группе. Если главный процесс оставил активных
членов группы после выхода, группа останавливается, run считается FAILED.
Процессы, самостоятельно покинувшие session/group, не контролируются: запуск
демонизирующихся workloads в v1 не поддерживается. Ошибки доступа к process identity
сохраняют неопределённость и могут оставить RUNNING для reconciliation.

После SIGKILL runner lock освобождается, но child workload может продолжаться:
reconcile сохраняет RUNNING и отмечает активную/неподтверждённую группу. Только
подтверждённое отсутствие runner и workload допускает INTERRUPTED; неизвестная
identity не порождает сигналов. В окне launch intent → сохранение process identity
невозможность подтвердить workload остаётся UNKNOWN. Возраст state не критерий.
Exit code и время смерти при reconciliation неизвестны; новые наблюдения не
переписывают предыдущие records. Resume/retry отсутствуют.

Прямой файловый output сохраняет доступные bytes, но producer buffering может
задерживать запись. Fsync records/logs не гарантирует полную crash consistency
при потере питания: последний state и event могут расходиться, torn JSON требует
ручного разбора исходных records. Автоматическое восстановление повреждённых
файлов не выполняется. Уничтожение runner не обещает terminal record.

### A5-R1 — versioned lifecycle, gated launch и восстановление

Immutable plan остаётся `anima.dev-run/1`. Новые prepare добавляют sidecar
`lifecycle.json`: `schema=anima.dev-lifecycle/2`, run_id, exact plan_sha256,
`launch=pipe-gate/1`. Sidecar не добавляется к историческим runs. Старый PREPARED
plan нельзя исполнить новым runner без нового prepare/run_id; завершённые
исторические runs по-прежнему читаются и проверяются. Legacy RUNNING не получает
доказательство нового gate по отсутствию PID.

`execution.json` связывает schema/run_id/plan hash с полной runner identity.
Перед первым RUNNING шага сохраняется `steps/ID.launch.json` с тем же binding
и runner. После Popen собственного gated session child сохраняется
`steps/ID.gate.json` с identity; затем start record и `steps/ID.permit.json`
с hash gate record. Только после fsync данных и directory entries этих records parent отправляет байт G
по pipe. `steps/ID.released.json` с hash permit — наблюдение успешной передачи,
не утверждение о завершении или даже успешном exec workload. Permit без released
не доказывает отсутствие исполнения: авария могла произойти сразу после write.

Child имеет только read end; parent — только write end после spawn. До G child
не выполняет workload, при EOF/неверном token выходит fail-closed. При exec
read FD закрывается, controlling channel workload не наследуется. Все parent
FD закрываются в finally; гибель parent закрывает последний writer. Процессы
не возобновляются автоматически. Нет daemon/scheduler или нового research executor.

Reconcile проверяет sidecar/execution/launch/permit bindings и подтверждённую
потерю runner. До durable permit сочетание проверенного pipe protocol и его
records доказывает pre-execution interruption даже в окне child-created без PID
record; одно лишь отсутствие PID этого не доказывает. При смене boot до permit
pre-execution proof не переносится через перезагрузку: сохраняется UNKNOWN.
После permit необходима
проверка зарегистрированной identity/group; active/unknown workload оставляет
неопределённость. Foreign/mismatched PID/start/host/boot не разрешает сигналов.
Причины `PRE_EXECUTION_INTERRUPTION` и `CONFIRMED_LOSS` различаются. Неизвестные
exit/end/duration не реконструируются.

Status строго проверяет JSON без duplicate keys и точную структуру state:
PREPARED — status/utc; RUNNING — status/utc/runner/step и optional workload;
terminal — status/utc/reason. UTC timezone обязателен; nullable identity означает
неизвестную identity, присутствующая полная identity валидируется структурно
(host/machine/boot, nullable process, положительные integer PID/PGID/session/start,
boolean zombie). Structural validity не означает alive. Неизвестные fields/types,
версии или malformed bytes дают ненулевой exit без перезаписи источника.

Terminal v2 содержит schema/run_id/plan_sha256 и прежние status/reason/outcomes/
end_utc/duration. Reconcile под тем же exclusive lock проверяет immutable plan,
ordered exact step records, start/producer/argv/cwd, saved checkout provenance,
log/artifact integrity, согласованность причины и journal, подтверждённую потерю
runner и отсутствие неподтверждённых workload. COMPLETED с недостающим обязательным
artifact не восстанавливается. FAILED из-за исходно отсутствующего producer
artifact сохраняет отрицательную семантику, не превращается в COMPLETED.

Если terminal корректен, смерть wrapper не заменяет известный outcome на
INTERRUPTED. Terminal/step/log/artifact bytes сохраняются; добавляется observation
и обновляется только state. При уже записанном совпадающем terminal event state
публикуется из него без второго terminal transition. Авария между observation,
event и state publication допускает повторный reconcile: исходный префикс events
сохраняется, valid staging state records остаются Evidence. Противоречивый terminal,
причина, journal, ownership или material дают UNKNOWN с диагностикой; нет ложного
авторитетного результата. Это локальная crash-window recovery, не гарантия всех
сценариев потери питания или hostile filesystem writer.

## A3 — автоматическая техническая отчётность

Общий versioned receipt дополняет исходные JUnit XML, JSON и JSONL, сохраняя
producer schema/version, пути и hashes оригиналов. Исторические receipts не
переписываются. Реализация A3: `python3 -B -m scripts.dev_report`; формат
receipt — `anima.dev-validation/1`, версия нормализации новых lifecycle runs — `2`; историческая `1` сохраняется.

| Категория receipt | Обязательное содержание |
| --- | --- |
| Run identity | run_id, protocol/receipt schema version, ссылка на run directory |
| Plan identity | Версия и SHA-256 точных bytes неизменяемого плана |
| Stage | Утверждённый этап, профиль и scope |
| Execution snapshot | Запрошенный и фактический SHA/tree, проверки до/после |
| Producer/version | Имя, версия, source identity, исходный формат и mapping semantics |
| Checkout provenance | Repo/ref, фактический cwd, clean/dirty/changing, CI merge/head различение |
| Environment | Allowlisted значения, OS, Python/dependencies, hardware/model при участии, unsupported measurements |
| Counts | Planned/attempted/completed по шагам и экспериментам с единицами; backend attempts/generations/completions раздельно |
| Per-step process outcomes | Exit code/signal, UTC, monotonic duration, stdout/stderr, timeout и ошибки инфраструктуры |
| Criterion outcomes | Идентификатор, expected/actual, результат, scope, ссылка на первичную запись |
| Artifacts | Безопасный путь или внешний locator, роль, bytes, SHA-256, формат и доступность |
| Missing/unknown/unsupported scope | Явные списки, причины и ограничения полноты |
| Execution status | Execution state и причина, отдельно от результатов критериев |

Отсутствие записи об ошибке не даёт PASS. Отсутствующие сведения обозначаются
явно (`null` с причиной или явный status); неизвестные поля producer не теряются
молча. Несогласованные counts и artifacts регистрируются как проблемы полноты.
Execution status, test/criterion result, adoption decision владельца и independent
audit verdict — четыре разных сущности. Последние две могут иметь внешние ссылки,
но не выводятся автоматически из результатов тестов.

Receipt и Markdown строятся из **одного нормализованного объекта**. Для одинаковых
входных записей canonical payload должен быть byte-identical: UTF-8 JSON,
стабильный порядок ключей и коллекций по объявленным IDs/paths, фиксированное
представление чисел/UTC/null, без NaN и времени генерации. SHA-256 canonical payload
проверяется при повторной генерации. Время упаковки и иные переменные поля —
отдельная envelope, не часть canonical payload. Версия нормализации и её правила
входят в protocol version; новая интерпретация — новая версия и отдельный файл.
Аналитическая интерпретация, рекомендации и решение о принятии хранятся отдельно
от технической отчётности.

### CLI A3 и первичные источники

Реализация: [scripts/dev_report.py](../scripts/dev_report.py), synthetic tests:
[tests/test_dev_report.py](../tests/test_dev_report.py). Используются Python stdlib
и parser `summarize_junit` из [run_core_acceptance.py](../scripts/run_core_acceptance.py),
дополненный различением errors/failures, suite counters и required identities.
Специфические P4 requirements к произвольным pytest runs не применяются.

```bash
cd /home/vanko/Projects/ANIMA
python3 -B -m scripts.dev_report "$HOME/ANIMA-Evidence/runs/a2-owner-c60e35a"
python3 -B -m scripts.dev_report "$HOME/ANIMA-Evidence/runs/a2-owner-c60e35a" --check
python3 -B -m scripts.dev_report "$HOME/ANIMA-Evidence/runs/a2-validation-c60e35a"
```

Команда печатает каталог производного отчёта. Exit 0 означает согласованный
финальный технический receipt; он может содержать failing tests или UNKNOWN
criterion. Exit 3 означает сохранённый диагностический отчёт; exit 2 — отказ
(например, lock занят, источники меняются, небезопасный путь, повреждены уже
сохранённые производные bytes). Ни один код reporter не меняет execution outcome.
`--check` пересчитывает ожидаемые bytes по текущим первичным источникам и требует
наличия идентичного завершённого отчёта текущей версии, ничего не записывая.
Обычный повтор без `--check` также идемпотентен при неизменных источниках.

Первичные источники — plan/checksum, state/events, environment, terminal, step
start/result/logs, artifacts и reconciliation records. Input files вне run не
читаются заново: исторические ссылки и hashes в плане сохраняются как заявленные
inputs, а не выдаются за новую проверку внешнего файла. Текущий Git HEAD reporter
не запрашивает: execution snapshot и checkout boundaries берутся из сохранённых
records. Новый SHA инструментария не подменяет SHA испытанного запуска.

### Нормализация и validation semantics

Оба поддерживаемых adapter имеют интерфейс `(sources, step, process_record)` и
возвращают нормализованный criterion object. Диспетчеризация явная, через
`ADAPTERS`; новая JSON schema требует отдельного формального adapter и tests.

- `generic`: исходный criterion, exit/signal, process duration, log references и
  declared artifacts. Дополнительный PASS не выводится из exit 0.
- `pytest-junit`: total testcase count, passed, failed, errors, skipped, точные
  `classname`/`name`, case/suite durations, отдельные collection errors, required
  coverage и согласованность с exit/signal. Длительности — из XML и process record,
  а не пересказ terminal timing. Неизвестная duration остаётся null.
- Acceptance/endurance/experimental JSON schemas ещё не нормализуются: файлы
  остаются artifacts с hashes, неподдерживаемый producer явно отмечается
  `unsupported`; эвристической научной интерпретации нет.

Backward-compatible расширение producer в плане `anima.dev-run/1`:
необязательное поле `required_tests` — массив уникальных объектов
`{"classname": "module", "name": "test_name[param]"}` только для `pytest-junit`.
A2 валидирует/сохраняет metadata, A3 проверяет точную identity. Отсутствующий или
skipped обязательный тест исключает положительное подтверждение; никаких
неявных P4 списков не добавляется. Неуказанный required coverage остаётся
ограничением scope, а не обещанием полной проверки проекта.

Проверяются schema/checksum/run ID, steps/launch order, producer/argv/cwd,
start/result/terminal agreement, exit/signal/criterion semantics, checkout
boundaries, counts, log/artifact bytes/hashes, missing/unlisted/duplicate records
и безопасные пути. JUnit parser дополняет существующий parser проверками suite
counters, duplicate identities, malformed XML и process disagreement. Сумма
case durations не является wall-time запуска; collection errors вне testcase
указываются отдельно, не выдумываются как успешно исполненные тесты.

`validation.status` — CONSISTENT, INCOMPLETE или INCONSISTENT;
`normalization.status` — NORMALIZED, DIAGNOSTIC или UNSUPPORTED.
`authoritative_final` требует terminal execution state, terminal record,
согласованных records и отсутствия missing/unsupported scope. Это авторитетность
технической привязки, не acceptance. Отрицательный критерий может быть корректно
нормализован. При противоречиях test PASS подавляется до UNKNOWN и сохраняются
причины. UNKNOWN и NOT_RUN не становятся PASS по отсутствию ошибок.

Reporter не проверяет живость процессов и не выполняет reconcile сам. Активный
runner держит flock — reporter отказывает. Стабильный RUNNING без lock допускает
только диагностический snapshot. Если terminal уже записан, а последний state
ещё RUNNING, фиксируется `TERMINAL_STATE_CONTRADICTION`, authoritative final false.
Исторический сценарий A5.1 сохранён; его исправление и повторные испытания
регистрируются в [A5-R1](TESTING/Infrastructure_A5_R1.md). До reconcile противоречие
по-прежнему diagnostic; после проверенного восстановления возможен authoritative receipt.
После reconciliation без terminal record сохраняются частичные результаты,
INTERRUPTED и unknown end/exit/duration; timestamp наблюдения не считается временем
смерти процесса. Повреждённые JSON/JSONL/XML дают явную диагностику; unsafe paths
и symlink sources приводят к отказу без чтения внешних файлов.

### Receipt, детерминизм и сохранность

`receipt.json` и `report.md` формируются из одного canonical normalized object.
JSON: UTF-8, LF, sorted keys, indent 2, finite JSON numbers, явный null; case
identities и file listings сортируются, step order сохраняется по плану. Времени
генерации и текущего Git HEAD в payload нет. Local absolute paths и host/boot
observations допускаются только в локальном отчёте; публикация не разрешена.
Полный process environment не читается и не включается.

Верхние поля receipt schema `anima.dev-validation/1`:

| Поле | Содержание |
| --- | --- |
| `schema`, `normalization_version`, `confidentiality` | Версия и local-only policy |
| `run`, `plan`, `stage` | Run ID/path, protocol/plan version, hash точных plan bytes и этап |
| `execution_snapshot`, `environment` | Сохранённые Git bindings и allowlisted observations |
| `execution`, `counts` | Состояние, отдельно terminal status, UTC/duration либо null; planned/attempted/completed processes |
| `steps` | Producer/version, исходный process record, checkout provenance, criterion до/после нормализации, test identities/counts/durations, log/artifact references |
| `validation`, `normalization` | Согласованность, authoritative flag и отсортированные diagnostic codes |
| `missing`, `unknown`, `unsupported` | Явные ограничения и причины; неподдержанные resource/experiment метрики не выводятся |
| `sources`, `reconciliation` | Относительные primary paths, bytes/hashes и сохранённые наблюдения |
| `adoption_decision`, `independent_audit_verdict` | null с причиной: решения не вычисляются |

`counts.planned` — число steps; attempted — наличие start record; completed —
наличие result с exit code или signal. Это завершение процесса, не успешность
критерия. Несогласованные заявленные counts и порядок records диагностируются.
Backend attempt/generation/completion counts из неизвестных experimental schemas
не подменяются этими process counts.

Производные материалы:
`RUN/reports/dev-validation-VERSION/SOURCE_SHA256/{receipt.json,report.md,COMPLETE.json}`.
Без lifecycle sidecar используется frozen normalization 1; для lifecycle v2 —
normalization 2. Старые canonical bytes под version 1 не меняются. V2 дополнительно
использует strict state/journal/terminal validation и регистрирует launch records
и valid state staging files; данные v2 не приписываются legacy runs.
SOURCE_SHA256 вычисляется из canonical listing первичных paths/bytes/hashes.
`COMPLETE.json` записывается последним и связывает bytes/hashes обоих файлов.
`reports/`, `reporting-errors/` и bytes `run.lock` не входят в primary listing;
остальные незаявленные файлы диагностируются. Проверяется неизменность listing
до/после нормализации. Это не защита от всех промежуточных изменений в доверенной
локальной среде и не криптографическое доказательство authenticity.

Другая normalization version или другой primary listing получают отдельный
каталог. Существующие другие bytes не перезаписываются. Отсутствие COMPLETE
означает partial report; обычная команда и --check отказывают. Для сохранения
частичного каталога и генерации отдельного завершённого recovery-варианта:

```bash
python3 -B -m scripts.dev_report "$HOME/ANIMA-Evidence/runs/a2-owner-c60e35a" --recover-partial
python3 -B -m scripts.dev_report "$HOME/ANIMA-Evidence/runs/a2-owner-c60e35a" --recover-partial --check
```

Recovery suffix `-recovery-N` не входит в canonical payload. Он не разрешает
перезапись завершённого отчёта с другими bytes. Исторические receipts и первичные
A2 records не обновляются. Structured input ограничен 32 MiB на файл;
более крупный формат явно unsupported, логи хешируются потоково.

### Автоматический режим

Новые terminal runs A2 вызывают A3 после фиксации execution outcome и освобождения
runner flock. Reporter отдельно получает тот же lock. Ошибка A3 сохраняется в
новом `reporting-errors/UUID.json`, не меняет state/terminal/exit code runner.
При недоступной записи ошибки выводится краткое сообщение. Самостоятельный CLI
позволяет повторить генерацию после устранения причины; partial report можно
сохранить и обойти через --recover-partial. Автоматическая отчётность не делает
автоматического resume/retry, не исправляет противоречия lifecycle и не выполняет
внешнюю публикацию. Структурированная аналитическая интерпретация остаётся отдельно.

## A4 — локальный Audit Package Builder

Воспроизводимая локальная сборка использует результаты A0 после точной привязки
и структуру R9.5 из preparation commit `6f66c641d7ea8e2d48557943593d44f175c0e1a6`:
`docs/AUDITS/E2.6/R9.5/`, `SNAPSHOT_BINDINGS.json`, `EVIDENCE_MANIFEST.json`,
`HISTORICAL_BUNDLES.json`, `validation_receipts/`, `experimental_summaries/`,
`historical_reports/`, `REPRODUCTION_RU.md`, `MISSING_MATERIALS.md`, `SHA256SUMS`.
Этот каталог отсутствует в исходном snapshot A1; его история не переносится и
не реконструируется. Локальный образец: `~/ANIMA-Evidence/v0.2/E2.6/R9.5/package-42d5dbb/`.
Его preparation receipt не является итоговым независимым аудитом.

Разделяются четыре роли:

- Компактный documentary package: README, snapshot bindings, Evidence registry,
  validation receipts, test/research summaries, reproduction instructions,
  previous independent reports, checksums, missing materials.
- Primary execution evidence: оригинальные логи, записи, archives и producer outputs,
  отдельно от компактного пакета.
- Public metadata projection: только допустимые к публикации metadata, без приватных
  тел отчётов, evaluator labels, секретов и пользовательских данных.
- Independent audit report: отдельный оригинал аудитора, не вывод Package Builder.

Вход сборки фиксирует версии, scope, обязательные роли материалов, paths/locators,
bytes/hashes и missing materials. Не копировать весь Evidence root; крупные
неизменные архивы допустимы как проверяемые ссылки на локальные оригиналы с
hash/bytes, инструкцией доступа и явной отметкой external/local-only. Без доступа
к оригиналу его integrity считается непроверенной. Не переупаковывать исторические
архивы без необходимости. Для одинаковых входов и версии сборки package listing,
checksums и ZIP должны быть воспроизводимы: стабильные пути, порядок, timestamps,
permissions и параметры compression; версия упаковщика фиксируется.

| Проверка | Что подтверждает и чего не заменяет |
| --- | --- |
| Integrity | Bytes/hashes соответствуют объявленному manifest; не устанавливает автора |
| Completeness | Все обязательные роли и файлы представлены либо явно отсутствуют; выявлены missing и незаявленные файлы, включая дополнительные ZIP members |
| Provenance | Связи snapshot → plan → producer → artifact → receipt подтверждены источниками; неизвестные связи явно unknown |
| Authenticity | Проверяется заявленное происхождение оригинала доверенным отдельным способом; совпадение checksum само по себе не подтверждает подлинность |

Пустой checksum listing, отсутствие обязательной роли, missing или незаявленный
файл исключают безусловный положительный итог проверки пакета. Self-referential
checksum file и служебные envelope учитываются явными правилами manifest, а не
молчаливыми исключениями. Повреждение artifact — integrity failure; отсутствие —
completeness failure. Итоги четырёх проверок сохраняются отдельно.

Передача по умолчанию: код и допустимая документация — GitHub, компактный
документальный пакет — ZIP, primary Evidence — отдельно при необходимости.
Автоматическая внешняя публикация приватных материалов запрещена; public projection
требует проверки допустимости. Техническое задание аудитору и независимый verdict
не входят в ответственность Package Builder.

### Реализованный CLI A4

Реализация: [scripts/dev_package.py](../scripts/dev_package.py), tests:
[tests/test_dev_package.py](../tests/test_dev_package.py). Python standard library,
без сетевых сервисов и новых обязательных dependencies. Используются принципы
потоковой SHA-256 проверки R9.5, структура snapshot/manifest/index/missing/checksums
и существующая проверка A3. Исторический R9.5 verifier сохраняется без изменений;
его listed-file integrity не подменяет новые проверки комплектности.

```bash
cd /home/vanko/Projects/ANIMA
python3 -B -m scripts.dev_package prepare --spec /absolute/selection.json
python3 -B -m scripts.dev_package build /absolute/prepared-package
python3 -B -m scripts.dev_package verify /absolute/prepared-package/documentary
python3 -B -m scripts.dev_package verify /absolute/prepared-package/package.zip
```

`prepare --spec FILE [--root PATH]` регистрирует план в новом эксклюзивном каталоге
`ROOT/package_id/`. Default root — `~/ANIMA-Evidence/packages/`, переопределяемый.
Запрещены Git checkouts, symlink destinations, исторические каталоги внутри
`~/ANIMA-Evidence/` вне `packages/` и непустой незарегистрированный package root.
Маркер корня — `.anima-package-root`. Другие локальные roots выбирает владелец,
они не должны находиться в исторических хранилищах. Идентичность существующего
пакета не переиспользуется для другого плана; исходные bytes `plan.json` и
`plan.sha256` не меняются при build. Никакая область независимого аудита не
выбирается автоматически.

`build DIRECTORY` проверяет checksum и версию плана, pinned packaging tool bytes,
Python version, выбранные источники и связь A3 с доступными primary records;
затем создаёт `documentary/`, `package.zip`, `BUILD_COMPLETE.json`. Повторная
сборка того же плана сравнивает все directory/ZIP bytes, а не заменяет их.
Изменившийся source, tool или source relationship требует нового плана и ID.
Незавершённый `documentary/` или ZIP сохраняется; продолжение поверх него
запрещено. При ошибке записи после начала сборки создаётся `BUILD_ERROR.json`,
если запись доступна. SIGKILL/power loss не обещают немедленный error record;
отсутствие completion означает partial package. Build сериализуется flock.

`verify TARGET` принимает именно `documentary/` либо ZIP; ZIP проверяется без
распаковки и независимо от исходного каталога. Exit 0 — только
`TECHNICAL_CHECKS_ONLY`, **не PASS аудита или authenticity**. Exit 3 —
`INCOMPLETE_OR_INCONSISTENT` с раздельными findings; exit 2 — отказ CLI.
Обычная проверка не читает external paths из manifest. Для явно разрешённых
локальных оригиналов и первичных A2 runs:

```bash
python3 -B -m scripts.dev_package verify /absolute/package.zip \
  --allow-source /absolute/selected-original.zip \
  --allow-run /absolute/selected-run
```

Флаги повторяемые; `--allow-source` разрешает только точный canonical file path,
не всё дерево. `--allow-run` разрешает проверку только выбранного A2 run через
существующий `dev_report.generate(check=True)`; pytest не повторяется. Без этих
флагов external integrity и первичная связь A3 — UNVERIFIED. Это отличается от
MATCHED checksum производных A3 files по COMPLETE. Локальная доступность не
означает доступ аудитора.

### Package plan и Evidence Registry v1

Спецификация выбора для prepare содержит поля ниже, `reports=[]` и дополнительный
`report_selections`: массив `{id, directory, run_directory}`. Directory указывает
на конкретный готовый A3 report, run_directory — на первичный run или null.
Prepare добавляет pinned receipt/Markdown/COMPLETE/исходный run plan в materials,
фиксирует execution snapshot и результат проверки доступных локальных sources.
Неизвестные/отсутствующие оригиналы не реконструируются. Исторические manifests
и receipts регистрируются обычными materials без преобразования содержимого.

Сохранённая схема `anima.dev-package-plan/1`:

| Поле | Контракт |
| --- | --- |
| `schema`, `package_id` | Версия и уникальный ID по правилам ASCII IDs A2 |
| `purpose`, `scope`, `reproduction` | Явные непустые инструкции владельца; отсутствие научного reproduction workflow указывается текстом, команды не угадываются |
| `snapshots` | `candidate` — полный SHA; отдельные списки `implementation`, `execution`, `historical`, `preparation` |
| `required_roles` | Непустой список уникальных обязательных ролей; комплектность проверяется по ним |
| `materials` | Записи выбранных оригиналов со stable IDs, bytes/hashes, режимом и access policy |
| `reports` | Подготовленные A3 descriptors: run ID, selected report/run locators, IDs четырёх материалов, execution snapshot, source manifest hash и source check at prepare |
| `confidentiality` | Только `LOCAL_ONLY`; передачи и публикации нет |
| `tool` | Версия `anima.dev-package/1`, SHA-256 исходника упаковщика, Python version, ZIP profile `STORED-1980-0600-v1` |

Snapshot lists не отождествляются друг с другом. SHA материала должен быть явно
зарегистрирован в соответствующем наборе; неизвестные bindings сохраняются пустым
списком с ограничением UNKNOWN. Наличие historical result не доказывает его
применимость к candidate. Snapshot подготовки не подменяет execution SHA.
Версии A3 reporter schema/normalization сохраняются в registry producer metadata.

Evidence Registry `anima.evidence-registry/1` содержит `package_id`, `materials`
и report bindings. Материал содержит:
`id`, `original_name`, `role`, `format`, `format_version`, `producer`, `stage`,
`run_id`, `snapshots`, `bytes`, `sha256`, `dependencies`, `mode`, `required`,
`source`, `access`, `confidentiality`, `limitations`, `observed` и `destination`.
Stage/run/version допускают null. Dependencies должны существовать и не иметь
циклов; duplicate IDs отвергаются. Expected bytes/SHA-256 обязательны для
EMBEDDED/EXTERNAL, для MISSING допускаются неизвестные значения.

- EMBEDDED: точные исходные bytes в `materials/ID`, original name отдельно.
- EXTERNAL: locator и ожидаемые bytes/hash, без копирования тела. Observation
  at prepare не выдаётся за современную проверку или доступность аудитору.
- MISSING: явная отсутствующая роль/оригинал, без восстановления по пересказу.

`observed` — MATCHED, UNAVAILABLE либо MISSING при prepare. Это зафиксированное
наблюдение, а не результат будущей проверки на другой машине. Required EXTERNAL
без явного текущего разрешения/проверки исключает положительный технический итог.
Required roles могут включать создаваемые documentary roles (readme, package-plan,
snapshot-bindings, evidence-manifest, evidence-index, missing-materials, checksums,
reproduction-instructions) и роли выбранных оригиналов, например validation-receipt,
technical-report, previous-independent-report и reproduction-script.

### Формат и воспроизводимость

Documentary directory и ZIP содержат одинаковые regular files:
`README.md`, `PACKAGE_PLAN.json`, `SNAPSHOT_BINDINGS.json`,
`EVIDENCE_MANIFEST.json`, `EVIDENCE_INDEX.md`, `REPRODUCTION.md`,
`MISSING_MATERIALS.md`, `PUBLIC_METADATA.json`, `PACKAGE_LISTING.json`,
`SHA256SUMS`, `COMPLETE.json`, а также явно выбранные `materials/ID`.
Исходный package plan включается exact-byte. Listing содержит bytes/hash всех
документов кроме себя/checksums/completion. SHA256SUMS включает listing и остальные
документы, кроме себя/COMPLETE; COMPLETE связывает весь состав кроме самого себя.
Таким образом checksum self-reference исключён явным контрактом, не пропуском.

Сортировка paths лексикографическая, JSON — UTF-8/LF/sorted keys/indent 2 без
NaN; текущее время в canonical payload отсутствует. ZIP использует STORED
(без zlib), timestamp 1980-01-01 00:00:00, Unix regular mode 0600, create_system=3,
без ZIP64. Совпадающие plan/input/tool bytes при зафиксированном Python дают
совпадающие manifest/index/listing/checksums/ZIP. Перенос на другую версию Python
требует нового плана; cross-version воспроизводимость v1 не заявляется.
Локальные paths в неизменяемом плане сохраняются, автоматической relocation нет.

Embedded file ограничен 32 MiB, общий documentary объём — 64 MiB, максимум
1000 members. ZIP и directory проверяются с этими пределами; архив не извлекается.
Крупные external originals хешируются потоково только после явного разрешения,
с пределом 1 GiB; выше — unsupported/unverified. Полное Evidence root не обходится.
Воспроизводимость предполагает неизменные источники; инструмент доверенный,
не sandbox против атакующих локальных writers или всех filesystem races.

### Раздельная верификация и confidentiality

Verifier возвращает schema `anima.package-verification/1`:
Integrity, Completeness, Provenance, отдельный Authenticity и external/source
checks. Internal integrity directory/ZIP представляется отдельно от external
availability/integrity. Проверяются exact listing, обязательные роли/материалы,
непустые checksums, bytes/hash, IDs, дубли ZIP members, несовместимые snapshot
bindings, missing/unlisted files (включая relisted extras), unsafe paths, symlinks,
partial packages и A3 completion/source bindings. Хеши не являются независимым
trust anchor: согласованная подмена всего unsigned пакета не доказывается ими.
Authenticity всегда UNVERIFIED; independent audit verdict не вычисляется.

Готовый диагностический/отрицательный A3 report включается без исправления его
статусов. Partial report без COMPLETE не считается готовым. Проверка производных
A3 files, связь с первичными records, отсутствие sources и mismatch с выбранным
отчётом — отдельные факты. Без доступа к primary records provenance PARTIAL;
ни candidate, ни текущий HEAD не подставляются вместо execution snapshot.

`PUBLIC_METADATA.json` — локальная ограниченная проекция: только фиксированная
schema, hash package plan, численность EMBEDDED/EXTERNAL/MISSING,
`publication_authorized=false`, `contextual_privacy_review=NOT_PERFORMED`.
Нет original names, user IDs, абсолютных paths, host/boot/machine, raw prompts,
evaluator labels или тел receipt/report. Это allowlist, не regex privacy scan и
не разрешение публикации. Все полные documentary материалы остаются LOCAL_ONLY.
Передача владельцем аудитору, private repo и GitHub Release assets не автоматизируются.

## Исторические Evidence и итоговый отчёт R9.5

Исторические Evidence неизменяемы. Новый запуск проверяет новые материалы и
заявленные зависимости через scoped verification; полное повторное хеширование
всего хранилища не является обязательным завершением каждого запуска. Область,
метод и непросмотренные материалы явно регистрируются. Существующие archives и
receipts не перемещаются и не переписываются.

Итоговые оригиналы R9.5 должны отдельно регистрироваться в
`~/ANIMA-Evidence/v0.2/E2.6/R9.5/independent-audit/`:

- `ANIMA-R95-Independent-Audit-RU.md`;
- `ANIMA-R95-Independent-Reproduction.zip`.

При регистрации указать original name, bytes/SHA-256, источник предоставления,
дату получения UTC, snapshot bindings и confidentiality/access status. На A1
оригиналы не были доступны. На A2 владелец указал каталог; оба оригинала найдены
29 ноября 2026 года и отдельно проверены scoped SHA-256:
`ANIMA-R95-Independent-Audit-RU.md` —
`c1253d21f7827b33a2d31ef3da34c6822d3140e28ebbc07f2133d0369caf8221`;
`ANIMA-R95-Independent-Reproduction.zip` —
`326e7f7b396fbc6ccb18bf4c6b35ba8beec4426d60dda0c2283c611940e53a68`.
Оригиналы остаются вне Git, contents и independent verdict здесь не публикуются.
Размеры оригиналов — 31325 и 70200 bytes соответственно; отдельная запись
наблюдения — `~/ANIMA-Evidence/development-sources/R95/registration.json`.
Это регистрация доступности, а не новый аудит, проверка authenticity или verdict. Preparation receipt не заменяет итоговый отчёт. Содержимое
оригиналов не публикуется без проверки допустимости публикации.

## A5 — приёмка инфраструктуры (ACCEPTED_SCOPED)

Методика и результаты A5.1: [Infrastructure A5.1](TESTING/Infrastructure_A5_1.md).
A5.2 требует самостоятельного исполнения владельцем и отдельного решения.
A5 проверяет реализованные A2–A4 на отдельном малом корпусе. Для каждого случая
нужны план, ожидаемое поведение, process/criterion outcomes, partial logs, artifacts
и проверка связей. Историческая A5.1: 47 PASS, 3 FAIL, 1 NOT_RUN; исходные FAIL сохраняются.
[A5-R1](TESTING/Infrastructure_A5_R1.md): исправления проверены на
`379c239b45ed8a50b4c5d9068d7bfc9ee58a4b71`, повторная матрица — 50 PASS,
0 FAIL, 0 BLOCKED, 1 NOT_RUN. Самостоятельный A5.2 завершён; отдельное наблюдение O01-owner и решение
ACCEPTED_SCOPED зарегистрированы в [A5.3](TESTING/Infrastructure_A5_3.md).
Исходные матрицы с O01 NOT_RUN остаются неизменными.
Self-tests A2–A4 не заменяют комплексную приёмку и решение владельца.

| Случай | Ожидаемая проверка |
| --- | --- |
| Малый pytest run | COMPLETED, корректные counts и положительный criterion result |
| Штатно завершившийся failing test | COMPLETED с FAIL критерия, без инфраструктурной ошибки |
| Отсутствующее предусловие | BLOCKED, без запуска запрещённого шага |
| Timeout | INTERRUPTED с причиной, остановкой принадлежащей process group и частичными логами |
| SIGTERM | Управляемая остановка и регистрация доступных исходов |
| SIGKILL и stale RUNNING | Последующее reconciliation, без обещания немедленного receipt |
| Частичные логи | Сохранены доступные stdout/stderr после прерывания |
| Повторный run_id/output | Отказ от перезаписи и сохранность прежних bytes |
| Dirty/changing checkout | Отказ до старта или FAILED при изменении; нет PASS на чистом snapshot |
| Отсутствующий обязательный artifact | Явная ошибка полноты, без безусловного успеха |
| Повреждённый artifact | Несовпадение hash/bytes и integrity failure |
| Незаявленный файл | Выявлен package completeness check |
| Повторная генерация receipt | Byte-identical canonical payload и Markdown из того же объекта |
| Малый synthetic recorded replay | Переиспользован существующий исполнитель; recorded отделён от fresh inference |
| Закрытие сеанса Codex | Локальный запуск продолжается и сохраняет результат самостоятельно |

Godot — необязательный opt-in профиль с отдельными предусловиями. Полная
регрессия, fresh inference, endurance и большие матрицы не входят в A1/A5 по
умолчанию. Их необходимость определяется отдельным утверждённым планом.

## Граница реализованного A2

A2 ограничен тонким локальным CLI:
versioned immutable plan, уникальный run directory, preconditions, process group,
потоковые логи, execution states и reconciliation поверх существующих executors.
Первый малый профиль, argv, protocol version, allowlist environment,
timeout/resources и политика checkout определены выше. Общая нормализация
receipts/adapters реализуется отдельно в A3, сборщик пакета относится к A4,
доказательство приёмки — к A5. A2 не получает автоматического разрешения на fresh experiments, исправление
R9.5, изменение runtime или внешнюю публикацию.

## A6 — Development Console: проект A6.0

### Статус, среда и технология

A6.0 — принятая спецификация. A6.1 реализует Application Shell, описанную ниже;
A6.2 реализован в границах ниже; A6.3 реализован в границах ниже; A6.4 реализован в области ниже; A6.5 не начат. Архитектура полного приложения ниже задаёт будущие границы,
а не объявляет все его функции реализованными.
GUI — локальная необязательная оболочка над принятыми A2–A4, вне runtime ANIMA.
Выбран Tkinter + ttk без сторонних обязательных пакетов. Проверка 29 ноября 2026:

| Среда | Python | tkinter / ttk | Tcl / Tk | Краткий desktop probe |
| --- | --- | --- | --- | --- |
| `/usr/bin/python3` | 3.14.4 | доступны | 8.6.17 / 8.6.17 | PASS: скрытый Tk root, ttk.Frame, update_idletasks, destroy |
| `.venv/bin/python` | 3.14.4 | доступны | 8.6.17 / 8.6.17 | PASS: тот же probe |

ОС: Linux x86-64, kernel 7.0.0-44-generic, glibc 2.43. DISPLAY и WAYLAND_DISPLAY
присутствуют; фактический `tk windowingsystem` — x11. Это подтверждает работу Tk
через X11-интерфейс текущего desktop, не native Wayland поддержку и не все DPI/WM
конфигурации. Доступные ttk themes: clam, alt, default, classic. По умолчанию
системная theme; необязательная нейтральная тёмная palette на clam — после ручной
проверки контраста. Новых пакетов не установлено. На другой машине отсутствие
Tk/display блокирует только GUI, а не CLI/runtime; не выполнять auto-install.

Probe проверяет среду, но не заменяет GUI Acceptance A6.5. Для интерактивного
ручного smoke допустим `python3 -m tkinter` или `.venv/bin/python -m tkinter`;
окно закрывает пользователь. Tk поставляется текущей Python/OS установкой,
зависимость runtime ANIMA на него не вводится. В будущей реализации Tk imports
изолируются внутри GUI entry point, с понятной ошибкой при недоступной среде.

### Архитектура и жизненный цикл приложения

Основной интерфейс операций — существующие CLI как argv arrays, без shell=True.
Команды запускаются выбранным Python с cwd repository. Пути передаются отдельными
аргументами. CLI остаётся источником validation, ownership, locks, reconciliation,
normalization и package checks; GUI не реализует альтернативные алгоритмы.

Допустимые read-only Python APIs: `dev_runner.load/read_state`, A3 inventory и
canonical receipt parsing, A4 schema validation. Обёртка вызывает существующие
validators и обрабатывает их errors, а не копирует проверки. Запрещены прямые
записи GUI в plan/state/events/receipt/COMPLETE/manifest. API boundary оформляется
в одном service adapter; при несовпадении версии interpreter/module и repository
операция блокируется, GUI предлагает согласовать checkout/Python, не мигрирует
старые records автоматически. Headless CLI остаётся самостоятельно используемым.

```mermaid
flowchart LR
  UI["Tk main thread: views"] --> Q["Task queue / service adapter"]
  Q --> CLI["Existing A2 / A3 / A4 CLI"]
  CLI --> E["Persistent local records"]
  Q --> D["Detached run process"]
  D --> E
  E --> Q
  Q --> UI
```

Tk widgets изменяет только главный thread. Короткий worker executor выполняет
filesystem/Git/CLI операции, возвращая DTO/error через bounded queue; `after()`
забирает результаты и обновляет views. Число workers ограничено (предлагается 2),
сериализация mutating операций одного run/package дополнительно делегируется
существующим locks. A3 generation и A4 build/hash могут длиться долго: UI остаётся
отзывчивым, показывает отдельный operation state. Отмена GUI task не означает
отмену subprocess или испытания.

Run стартует отдельным process session с stdin DEVNULL и stdout/stderr в файл
вне primary run directory, например в local console operation logs. Контрольный
FD/PIPE GUI не удерживается; окно не является родителем supervisor, который
гарантированно нужен для жизни run. На Linux использовать стандартный
`Popen(..., start_new_session=True)`; доказать в A6.2/A6.5, что закрытие GUI не
посылает сигналов runner и run завершается после потери UI. Старт не требует tmux;
существующий owner nohup workflow — проверенный способ самостоятельной цепочки,
его нельзя объявлять универсальным workflow engine. Не создавать daemon/БД/
scheduler или постоянный GUI heartbeat, от которого зависит испытание.

После повторного открытия GUI строит список из фактических persistent records.
Saved RUNNING отображается как «RUNNING, живость не проверена», не как ACTIVE.
Только явный reconcile через A2 даёт observation ACTIVE/LOST/UNKNOWN и может
обновить state по действующему контракту. GUI не сигналит PID/PGID самостоятельно.

**Отмена:** A2 имеет обработчики SIGTERM/SIGINT и внутренний `signal_group`, но
нет публичной операции cancel с atomic lock/ownership проверкой активного run.
`status` не проверяет живость; reconcile не является cancel. Кнопка отмены run
отсутствует/disabled с объяснением. A6.2 отдельно проектирует минимальный публичный
cancel contract и его отрицательные tests; реализация требует согласования,
а не выводится из наличия signal handler. Не использовать kill по сохранённому PID.

### Семь разделов и пользовательские действия

| Раздел | Содержимое и действия | Источник истины / ограничения |
| --- | --- | --- |
| Обзор | Repository, branch, HEAD, clean/dirty, последние runs, быстрые «Подготовить», «Открыть plan», «Проверить report» | Git отдельно от execution SHA; незавершённая полная цепочка видна отдельно |
| Испытания | Поддерживаемый profile, prepare; открыть существующий PREPARED; preview snapshot/tree/argv/cwd/timeouts/preconditions/resources/artifacts; подтвердить run | `dev_runner prepare/run`; argv read-only, нет поля свободной команды |
| Процессы | Saved execution state, последний observation, bounded stdout/stderr viewer, UTC/duration если известны, явный reconcile | `status/reconcile`; UNKNOWN/BLOCKED/errors видны; отмена недоступна до отдельного контракта |
| История | Runs с фильтрами stage/SHA/status/date, отрицательные/partial results, schema/lifecycle version | Выбранные runs roots, без обхода всего Evidence; legacy v1 и lifecycle v2 сохраняются |
| Отчёты | Counts/criteria, validation/normalization, authoritative flag, receipt/Markdown/COMPLETE, generate/check, открыть primary files | A3; diagnostic не зелёный PASS; execution, criterion, adoption, audit verdict раздельны |
| Аудит | Выбрать runs и дополнительные материалы, роли/modes/dependencies, package plan preview, prepare/build/verify, ZIP | A4; dimensions раздельно; allow-source/allow-run только явным выбором, нет публикации |
| Настройки | Repo, Evidence/runs/packages roots, Python, theme, font/scale, log/page limits | XDG local config вне tracked paths; сохраняются только явные поля, без полного environment/секретов |

Будущая таблица runs: run_id, stage, execution SHA (short + copy full), saved
status, last observation, начало UTC, duration/unknown, reporting status, package
status. Дата берётся из source record с указанием смысла (prepare/start/end),
не из mtime как будто это время смерти. Sorting/filtering не исключает FAIL,
BLOCKED, INTERRUPTED и corrupt entries; последние получают diagnostics row.

### Профили, подтверждения и существующие интерфейсы

Две равноправные модели:

1. Владелец выбирает documentation profile; GUI вызывает prepare, показывает
   новый immutable plan, затем отдельное явное подтверждение запуска.
2. Codex заранее подготовил plan; GUI открывает его исходный run directory и
   проверяет plan/checksum/state через A2, показывает те же детали и подтверждение.

JSON, просто выбранный с диска, не равен зарегистрированному PREPARED run:
`prepare --plan` создаёт новый run directory. Существующий saved plan не
переписывается и не редактируется через GUI. Trust boundary: локальный plan
исполняет argv как developer tool, не sandbox; «открыть» никогда не означает
«исполнить». Ошибка validation не обходится подтверждением пользователя.

| Возможность | Уже поддерживается | Что остаётся A6.2+ |
| --- | --- | --- |
| Малый profile | `prepare --documentation REPO`, pytest documentation + JUnit | GUI adapter и preview/confirmation; новые профили не выдумывать |
| Подготовленный plan | `prepare --plan FILE`; run зарегистрированного PREPARED directory | Удобный выбор directory/JSON и различение import/open |
| Состояние/reconcile | A2 CLI, strict read_state и lifecycle v2 recovery | Асинхронное отображение и explicit reconciliation action |
| Owner chain | `accept_dev_infra owner-prepare/owner-package` и local shell workflow, привязанные к конкретному owner run | Не переиспользовать как общий engine; универсальная цепочка требует отдельного scoped решения |
| Reports/packages | A3 generate/check; A4 prepare --spec/build/verify | Формы selection/spec preview, schema-aware errors, большие операции в worker |
| Безопасный cancel | Публичного контракта нет | Отдельное предложение и согласование A6.2; до этого disabled |
| Другие targeted/full/live profiles | Есть executors и generic argv plan, но готового GUI profile catalogue нет | Ограниченный versioned catalogue с тестами; без arbitrary command textbox |

Не запускать автоматически full regression, fresh inference, endurance, Godot.
Новый дорогой профиль требует отдельного утверждённого плана и явного
подтверждения scope/стоимости; default catalogue включает только documentation.
После COMPLETED reporting/package операции имеют собственные состояния:
IDLE/RUNNING/SUCCEEDED/DIAGNOSTIC/FAILED/UNKNOWN. SUCCEEDED worker означает успех
операции, а не test PASS или adoption. Отдельный sequence indicator показывает
«execution завершён, отчёт отсутствует» или «ZIP ещё не проверен».

### Визуальная структура

Основной экран 1920×1080: default window около 1440×900, минимально полезное
1024×680 с resizing, без обязательного fullscreen. Слева navigation 190–220 px,
сверху repo/branch/SHA и dirty badge, центр — resizable PanedWindow с таблицей
и деталями выбранного объекта, снизу status bar с task progress и diagnostics.
При уменьшении окна детали переходят в tabbed view, таблицы получают горизонтальный
scrollbar; кнопки не обрезаются. Русский основной текст, статусы/IDs оригинальные.

Treeview показывает одну страницу данных (предлагается 100 rows), детали — tabs
Plan / Process / Logs / Report / Artifacts. Не полагаться только на цвет:
подписанные badges и текстовые причины обязательны. Логи — read-only Text с
переключением stdout/stderr, tail/pause/copy и явной отметкой усечения; initial
read не более 256 KiB, ring buffer до 1 MiB, дальнейшее чтение кусками по offset.
Большие receipts/logs не открываются целиком по умолчанию. Markdown — bounded
plain-text view или внешний локальный viewer, без browser HTML/JS execution.
Никаких анимаций, внешних web/fonts, графических тяжёлых dependencies.

Dialogs: выбор repo/Python/run/spec, immutable plan preview, подтверждение run
с snapshot/argv/scope, явный allowlist external file/run для verify. Expensive
scope нельзя скрыть за общей кнопкой «Запустить». File-open для primary материалa
проверяет путь через service boundary; shell interpolation не допускается.
Keyboard traversal, видимый focus, копирование полного SHA/ID, масштабирование
шрифта и проверка контраста входят в A6.5 manual checklist.

### Надёжность и локальные данные

| Ситуация | Поведение GUI |
| --- | --- |
| Закрытие/повторное открытие | Никаких kill/cancel при close; предупредить о незавершённых UI operations, восстановить view из records; persistent run продолжает работу |
| Checkout отсутствует / dirty / SHA сменился | Read-only history доступна, launch prepare/run блокируется backend либо показывается точная причина; reset/checkout автоматически не выполняются |
| Повреждён state / неизвестная schema | Diagnostic row и оригинал read-only; не реконструировать данные и не считать RUNNING живым |
| Lock занят / двойной запуск | Показать отказ backend, сохранить введённый selection, не retry автоматически |
| Partial report/package | Показывать отсутствие completion; report recovery только явный --recover-partial, package требует нового ID по A4 |
| Missing files / external недоступен | MISSING/UNVERIFIED, отсутствие не PASS; проверка external только после отдельного разрешения |
| Worker exception / ненулевой CLI exit | Сохранить локальный operation log, различить отказ, diagnostic exit 3 и execution outcome; UI не переписывает результат |
| Большие логи / множество runs | Bounded reads, пагинация, отмена только чтения UI; explicit refresh с ограниченной частотой, без full Evidence scan/rehash |
| Active RUNNING | Локальное UI обновление коротких views допустимо; никакого длительного polling сеанса Codex, automatic reconcile или retry experiments |

Настройки: `$XDG_CONFIG_HOME/anima-development-console/settings.json` либо
`~/.config/anima-development-console/settings.json`. Operation logs/view cache:
XDG state/cache директории приложения, отдельно от primary run directory, чтобы
не менять A3 source listing после отчёта. Config schema/version и
atomic save реализованы в A6.1, см. ниже. Runs/packages roots остаются настраиваемыми
стандартными A2/A4 paths. Cache — необязательная производная view, без отдельной
управляющей БД и без authoritative status. Paths не пересылаются наружу.

### A6.1 — реализованная Application Shell

Entry point (из checkout; Tk imports изолированы в GUI модулях):

```bash
.venv/bin/python -B -m scripts.dev_console
# Короткий автоматический desktop smoke с закрытием, без пользовательских settings:
.venv/bin/python -B -m scripts.dev_console --smoke
```

`--help` и headless `settings/services/tasks` не импортируют Tk. При отсутствии
Tk/display entry point выдаёт понятную диагностику и code 2, ничего не устанавливая.
Окно использует системную ttk theme, начальный размер до 1440×900, minimum до
1024×680 с учётом screen size. Есть keyboard traversal, resizing и scrollbar
настройки/обзора; шрифт масштабируется через named fonts. Проверка контраста,
малых экранов и различных WM остаётся пользовательской проверкой.

Функциональны **Обзор** и **Настройки**. Пять остальных разделов открываются с
NOT_IMPLEMENTED и конкретным будущим scope, без фиктивных action buttons.
Обзор асинхронно читает Git repository root, branch/detached HEAD, полный/короткий
SHA, CLEAN/DIRTY (включая untracked), показывает путь/доступность Python и roots,
его `--version`, текущий Tcl/Tk и Tk backend. Доступны явный refresh и copy SHA.
Git error/timeout отображается как UNKNOWN с diagnostics, не CLEAN. Git observations
последовательны, не атомарный execution snapshot и не acceptance checkout.
Filesystem проверяется только по выбранным paths, без сканирования Evidence.

| Модуль `scripts/dev_console/` | Реализованная граница |
| --- | --- |
| `__init__.py`, `__main__.py` | Изолированный entry point, диагностика отсутствия Tk/display, opt-in smoke |
| `app.py` | Все семь views, два функциональных раздела, dialogs, bounded in-memory diagnostics; только Tk main thread меняет widgets |
| `settings.py` | Frozen settings DTO, строгие load/validate, XDG path, atomic save и explicit backup/restore |
| `services.py` | Только Git read-only argv и проверки paths/Python; без A2–A4 execution APIs |
| `tasks.py` | Два daemon worker threads, максимум четыре outstanding tasks вместе с results; bounded task/result queues |

Views намеренно остаются в `app.py`: для shell из двух функциональных views
отдельные пустые modules не нужны. Последующие этапы могут выделить views при
реальном расширении. Новых зависимостей, daemon, scheduler и БД нет.

**Settings schema `anima.dev-console-settings/1`.** Файл:
`$XDG_CONFIG_HOME/anima-development-console/settings.json`, fallback
`~/.config/anima-development-console/settings.json`; относительный XDG_CONFIG_HOME
игнорируется по XDG правилу. Required keys (unknown/duplicate keys отклоняются):

| Поле | Тип, значение/ограничение |
| --- | --- |
| `schema` | Строка `anima.dev-console-settings/1` |
| `repository_path` | Абсолютный путь; default checkout, содержащий GUI module |
| `evidence_root` | Абсолютный путь; default `~/ANIMA-Evidence` |
| `runs_root`, `packages_root` | Абсолютные пути; default Evidence root + `runs` / `packages` |
| `python_executable` | Абсолютный путь; default workspace `.venv/bin/python`, если доступен, иначе текущий Python |
| `theme` | `system` (default) либо ttk theme name; недоступная theme даёт диагностику и system fallback |
| `font_scale` | Finite number 0.75–2.0, default 1.0; bool запрещён |
| `log_initial_bytes` | Integer 1024–1048576; default 262144 |
| `log_limit_bytes` | Integer 1024–16777216, не меньше initial; default 1048576 |
| `page_limit` | Integer 1–1000; default 100 |

Log/page limits зарегистрированы для будущих views; A6.1 не читает run logs.
Missing paths допустимы в settings, отображаются как MISSING/UNAVAILABLE. File и
directory dialogs меняют только форму. Изменения применяются после **Save**;
**Reload** перечитывает файл, **Restore defaults** после подтверждения сохраняет
оригинальные bytes как `settings.backup-<uuid>.json` рядом с файлом и записывает
defaults. При malformed/unsupported settings автоматической перезаписи нет:
остаются defaults в памяти и постоянная diagnostic надпись; доступны Reload/Restore.
При отсутствии файла используются defaults без автоматической записи.

Сохранение: validate, UTF-8 JSON, temporary file в той же directory с mode 0600,
flush/fsync, replace и directory fsync; при обнаруженном изменении оригинала во
время сохранения — отказ с требованием Reload. Это локальные настройки, не
межпроцессный transactional store; одновременное редактирование двумя GUI не
поддерживается. Повреждённый original обычный Save не перезаписывает. Settings
symlinks и размещение settings внутри checkout отклоняются. Избранные roots не
создаются, Evidence не переносится. Файл не содержит credentials/environment.

**Task contract.** Submit возвращает operation ID либо busy, повторные запросы
с одинаковыми key/revision подавляются. UI показывает IDLE/RUNNING/SUCCEEDED/FAILED;
worker success не означает test PASS. Immutable settings revision привязана к DTO:
после Save/Reload/Restore старые результаты игнорируются, включая соседние results
в одной UI delivery batch. `after(50)` дренирует bounded queue, но не опрашивает
runner. Git/Python subprocess имеют per-command timeout 5 s, argv без shell=True,
stdin DEVNULL и вывод через temporary files с bounded чтением. Worker exceptions
возвращаются как errors/traceback DTO. Diagnostics отображаются локально через
«Подробности», максимум 16 KiB в памяти; постоянные operation logs в A6.1 не нужны,
ничего не пишется в run directories. Service layer не является sandbox.

При pending settings operation Close предлагает явное закрытие без ожидания.
Close останавливает delivery/приём задач, уничтожает окно и **не выполняет join**
фоновых workers. Daemon threads не удерживают Python; read-only subprocess может
кратко закончить работу самостоятельно. Отмена/запуск run отсутствуют. Независимость
будущего испытания от UI должна отдельно проверяться в A6.2/A6.5.

**Короткие проверки A6.1:** `tests/test_dev_console.py` использует temporary
synthetic Git repositories, settings и workers; проверяет strict schema, atomic
failure/preservation, Git clean/dirty/detached/errors, unavailable Python, timeout,
bounds/duplicate tasks, exception/stale result и close, включая выход interpreter
при незавершённом worker. GUI `--smoke` создаёт семь views, переключает их, выполняет
первое и явное повторное asynchronous Git refresh и закрывает окно; temporary
settings не меняют пользовательский файл. Автоматический smoke не подтверждает
ручные resize/contrast и не является A6.5.

На этапе A6.1: 36 headless tests и 27 documentation tests — 63 PASS;
GUI smoke на текущем Tk/x11 desktop — PASS. `git diff --check`,
`update_docs.py --check`, `scripts/check.sh` — PASS. Дополнительно AST parsing
всех шести Python modules нового namespace — PASS (действующий project check
проверяет только Python files непосредственно в `scripts/`, не его subpackages).
Пользовательская проверка ниже остаётся отдельной NOT_RUN.

Владелец подтвердил открытие A6.1, семь разделов, фактический Git, resizing и
diagnostics. Следующий checklist сохранён; неподтверждённые copy SHA/refresh,
keyboard/contrast, settings persistence/Reload/Restore и закрытие остаются
NOT_RUN для пользовательской A6.5, не превращаются автоматически в PASS:

1. Запустить приложение, проверить заголовок и все семь разделов.
2. Сверить полный SHA с `git rev-parse HEAD`, проверить copy SHA и refresh.
3. Уменьшить/увеличить окно, пройти controls клавишей Tab; проверить читаемость.
4. В Настройках изменить допустимое значение, Save, закрыть и открыть приложение;
   проверить сохранение, Reload и при необходимости явный Restore defaults.
5. Проверить корректное закрытие. Не запускать испытания: A6.2 не реализован.

### A6.2 — Execution Management

Entry point прежний: `.venv/bin/python -B -m scripts.dev_console`.
Работают «Испытания» и «Процессы». `execution.py` — service extension к A6.1,
`execution_views.py` — Tk views/controller; `app.py` подключает их и доставляет
DTO через прежний bounded dispatcher. A2–A4 не изменены.

**Каталог:** documentation через существующий `prepare --documentation`, открытие
зарегистрированного run и импорт Codex JSON через `prepare --plan`. Project checks
изучен: `bash scripts/check.sh` вызывает `check_project.py`, не производит JUnit
и не определяет test criterion. Встроенный profile не добавлен. Его можно отдельно
утвердить как generic plan с UNKNOWN criterion, не как pytest PASS. Другие/full/
replay/fresh/Godot/endurance scopes — только отдельно согласованные prepared plans;
в испытаниях A6.2 они не исполняются.

Open и import — отдельные действия. Run должен находиться непосредственно в
выбранном runs root; для другого root сначала изменить Settings. Open использует
`runner.load/read_state`, проверяет ID/directory и ничего не пишет. Preview содержит
полный JSON plan (до 1 MiB), checksum, saved state и provenance mismatches: run/stage,
repo/SHA/tree, ordered argv/cwd/producers, inputs, timeouts/grace, resources,
preconditions/artifacts. Подготовка/чтение/validation выполняются в workers.
Не редактировать argv из GUI и не обходить backend validation подтверждением.

Confirm повторно проверяет PREPARED, checksum и `runner.provenance`; token связан
с run directory, checksum, Settings value/revision и текущим selection. Изменение
selection/settings инвалидирует UI token; launch заново проверяет источники.
Диалог явно указывает checksum/revision и необходимость согласования дорогого scope.
Runner сохраняет окончательную authority и собственный execution lock; гонка после
GUI preflight приводит к backend отказу, не автоматическому retry.

Выбранный Python вызывает `-B -m scripts.dev_runner` с cwd выбранного repo.
Adapter требует совпадения bytes `dev_runner.py`, `dev_report.py`,
`run_core_acceptance.py` в выбранном checkout и GUI checkout, чтобы read-only APIs
и CLI не расходились. Это не полная аттестация interpreter/dependencies; CLI errors
остаются диагностикой. Detached `Popen(start_new_session=True, close_fds=True)`:
stdin DEVNULL, stdout/stderr в уникальном mode-0600 operation log под
`$XDG_STATE_HOME/anima-development-console/operations/` или
`~/.local/state/anima-development-console/operations/`, вне checkout/Evidence.
GUI-owned pipe нет, worker не ждёт workload. Ответ **DISPATCHED_NOT_ACCEPTED**
означает только отправку команды. Для acceptance/state пользователь обновляет
records; немедленный отказ runner виден в operation log через «Подробности».
GUI не сигналит PID/PGID, не делает retry и не является supervisor.

**Процессы:** при открытии и явном refresh читается одна страница прямых каталогов
runs root (page_limit; Next/Previous, без полной сортировки/исторических фильтров).
Порядок filesystem не является хронологией. PREPARED/RUNNING/terminal/negative и
corrupt entries сохраняются. Таблица показывает ID/stage/SHA/saved state/reporting;
выбор — UTC, известную duration, последний сохранённый reconciliation observation
и diagnostics. RUNNING помечен «живость не проверена». Lifecycle v1/v2 читается
существующими validators; максимум 128 observations на run, затем explicit UNKNOWN.
Reconcile — только явная кнопка с подтверждением, вызов существующего API под его
lock. UNKNOWN/lock conflict не обходятся heuristics или сигналами.

A3 исполняется самим runner. Reporting отображает ABSENT, REPORTING_ERROR,
PARTIAL_OR_UNKNOWN, DIAGNOSTIC_REPORT либо READY_DERIVED_ONLY; SOURCES_UNCHECKED.
Проверка COMPLETE/file sizes/hashes и связанного run ID ограничена 32 отчётами;
она **не** проверяет всю source provenance и не утверждает test PASS. Receipts не
нормализуются повторно, A4 автоматически не запускается. Полный report explorer,
`dev_report --check`, counts и historical filters остаются A6.3.

**Логи:** только зарегистрированные step IDs и stdout/stderr через `runner.safe`;
никаких произвольных относительных paths/symlinks и non-regular files. Worker читает
до log_initial_bytes, view хранит максимум log_limit_bytes. Есть step/stream,
manual refresh, opt-in Live tail (1 s), Pause, copy доступного текста и отметка
bounded/truncation. При изменении inode/size/mtime cursor сбрасывается на tail;
изменение при неизменных metadata не гарантируется обнаружить. Это окно, не
доказательство полноты лога. Tail скрытого раздела не читает файлы; чтение/DTO
bounded, Tk обновляется только main thread. Пагинация/log limits берутся из settings.

**Проверки:** synthetic fixtures в `tests/test_dev_console_execution.py`, A6.1
regression, релевантные runner/report tests и `--smoke`. Detached test запускает
настоящий Tk GUI subprocess, вызывает тот же ExecutionViews→worker→service launch,
наблюдает start marker, завершает GUI process до finish marker, затем получает
COMPLETED, stdout start/end и автоматический A3 COMPLETE; новый GUI process читает
persistent rows без старых Popen objects. Это автоматический synthetic test, не
пользовательская приёмка. Наблюдение и копия новых records сохраняются при явном
`ANIMA_CONSOLE_ACCEPTANCE_ROOT` (новый отсутствующий directory). Первичная совмещённая проверка: 148 PASS за 20,58 s (A6.2/A6.1/A2/A3/docs);
после уточнения size/schema guards — 77 PASS за 11,10 s (A6.2/A6.1/docs).
Detached observation: `~/ANIMA-Evidence/development-sources/A6.2/detached-a8d03ea9e7d1/`.
Исторические runs не изменяются. Все GUI Python modules дополнительно проходят AST parsing;
до A6.5 рекомендуется отдельно согласовать замену scripts/*.py на рекурсивную
область стандартного project check. Сам check сейчас не расширяется.

**Пользовательская A6.2 проверка — NOT_RUN:**

1. Выбрать documentation, «Подготовить», проверить clean SHA/tree/argv и checksum.
2. «Подтвердить и запустить», перейти в Процессы, обновить saved state.
3. Выбрать run/step/stdout, проверить manual refresh/Live tail/Pause, затем terminal
   state и отдельный reporting indicator. Ошибка не означает PASS.
4. Для закрытия во время исполнения использовать отдельно подготовленный безопасный
   synthetic plan; закрыть GUI после start marker, открыть снова, обновить список
   и получить фактический результат. Documentation может закончиться до закрытия.
5. Не запускать дорогостоящие prepared plans ради smoke. Cancel отсутствует.

Для A6.5 сохранены визуальные предложения: структурированный dashboard вместо
большого text block, группировка settings, согласованный русский UI, необязательная
нейтральная dark theme после contrast/focus/resize проверки. Redesign сейчас нет.

### A6.2-R1 — уточнения Execution Management

Baseline `ea137722aab820b5b6d1a46623f4cc07e4a92087`: финальные 149 PASS за
20,64 s, GUI smoke и автоматический detached test PASS. Владелец выполнил GUI runs:

| Run | Сохранённый результат |
| --- | --- |
| `docs-cc2f63fa8fee4a47be9d98edca87b5eb` | COMPLETED, 27 passed / 7,06 s, JUnit 3489 bytes |
| `a6-2-owner-synthetic-ea13772-59d726` | COMPLETED, START/progress 1–20/FINISHED, owner-finish.txt 9 bytes |

Records прочитаны без повторного исполнения. Закрытие GUI **владельцем до конца
workload не подтверждено**; COMPLETED этого не доказывает. Автоматизированное
доказательство detached execution отдельно сохраняет свой статус. Первоначальная
причина сообщения «plan/state/checkout изменился» UNKNOWN: сохранённого контекста
UI отказа нет, успешные поздние runs не восстанавливают его. Это ограничение не
обходится предположением о dirty checkout или неверном выборе.

R1 подтвердил общий selection как дефект: строка Processes раньше заменяла plan
Tests. Теперь Tests и Processes имеют разные objects/revisions; stale callbacks
отбрасываются, новый выбор сначала инвалидирует старый объект, даже при ошибке
загрузки. Reconcile указывает Run ID/directory и привязан к process selection;
launch — к test selection/checksum/settings revision. Preview можно явно обновить.
Confirmation различает checksum changed, state is not PREPARED, repository/snapshot
mismatch, dirty checkout, invalid plan/state и settings/selection change. Все A2
validators и окончательная backend authority сохраняются.

Таблица получила vertical/horizontal scrollbars и resizable vertical panes для
таблицы/details/logs. Полные ID/status доступны в details, загруженное количество
и доступность страниц показаны явно. Refresh сохраняет выбранную directory.
После dispatch GUI переходит в Processes и выбирает именно отправленный run вне
зависимости от страницы; selection закреплён отдельно от page membership.
DISPATCHED_NOT_ACCEPTED не равен RUNNING; operation log доступен отдельной кнопкой.
Если saved state остаётся PREPARED, показывается доступный startup log, а не
утверждение об активном workload. Startup logs текущего сеанса известны GUI;
после перезапуска они остаются локальными XDG files, автоматической привязки нет.

Selected run обновляется отдельно от списка каждые 1,5 s только в Processes,
не более 40 попыток до manual refresh/смены selection. Terminal execution с
ABSENT/partial reporting продолжает ограниченные observations; готовый/diagnostic
report останавливает ненужный watch. Failed reads также расходуют бюджет.
Никаких автоматических run retry или reconciliation нет. Saved RUNNING по-прежнему
не является доказательством живости. Остальные rows обновляются вручную.

Acceptance aggregates с method.json/method.sha256/results.json и без всех A2
plan/checksum/state/lifecycle markers явно обозначаются NON_RUN_AGGREGATE и остаются
видимыми. Прочие незарегистрированные/неполные каталоги не скрываются, получают
UNKNOWN/diagnostics. Это классификация структуры, не проверка integrity aggregate.

Пользовательский R1 checklist (NOT_RUN): открыть A в Tests и B в Processes;
проверить независимые preview/log/reconcile targets; refresh и сохранение selection;
растянуть panes и прокрутить таблицу; запустить новый безопасный plan и проверить
переход к нему, DISPATCHED и operation log; наблюдать terminal/reporting отдельно.
Не повторять успешно завершённые runs. Полная история/фильтры — A6.3; визуальные
предложения выше остаются A6.5. A2–A4 и historical Evidence не изменяются.

### Предложение cancel contract — NOT_IMPLEMENTED

Отдельно согласовать versioned cooperative request, не внешние сигналы из GUI.
Runner после получения execution lock создаёт новую incarnation nonce, привязанную
к run ID/plan checksum и host/boot/process start identity. Endpoint живёт в отдельном
локальном control root, не переписывает historical plans. Клиент атомарно публикует
request UUID с этой binding под отдельным request lock; execution lock не нужен.
Runner читает запрос в controlled wait loop, сверяет incarnation/binding и принимает
его через существующую TERM/grace/KILL логику. Сам GUI не устанавливает ownership.

До публикации endpoint — NOT_READY, запрос не откладывается для будущего runner.
Повторный request UUID получает прежний acknowledgement; разные запросы не приводят
к повторному termination. Terminal/closing endpoint даёт ALREADY_TERMINAL/TOO_LATE;
запрос старой incarnation никогда не применяется к новому процессу. Потерянный или
неподтверждённый runner — UNKNOWN, без сигнала и без автоматического restart;
владелец отдельно вызывает reconcile. Это trusted local protocol, не sandbox/auth.

Acknowledgement/outcome и границы принятия должны стать durable records, не менять
известные exit codes/outcomes и не скрывать partial Evidence. Потребуются новая
protocol extension и проверка влияния на A3 inventory/normalization; старые canonical
v1/v2 receipts остаются неизменными, при изменённой normalization — новая версия.
Fault tests: before/after endpoint/request/acceptance, concurrent requests, stale
nonce, runner death, terminal race, busy execution lock, malformed request, unknown/
foreign identity, сохранность partial logs и повторный reconcile. Реализация требует
отдельного задания; A6.2 cancel API и кнопка отмены отсутствуют.

[Runtime Observability](RESEARCH/observability-concept.md) зарегистрирована отдельно
как PROPOSED / NOT_IMPLEMENTED, O0–O6 не начаты; это не функция Development Console.

### A6.1–A6.5: этапы и границы реализации

Предполагаемый изолированный namespace — `scripts/dev_console/`, entry point
`python3 -m scripts.dev_console`; A6.1 уже использует этот namespace. Не переносить GUI в `anima/`.

| Этап | Цель, зависимости и граница | Предполагаемые модули | Observable criteria и короткие tests | Пользовательская проверка |
| --- | --- | --- | --- | --- |
| A6.1 Application Shell | Tk/ttk shell, семь navigation views, settings, task dispatcher; A6.0 и desktop probe | `__main__.py`, `app.py`, `settings.py`, `tasks.py`, `services.py` (реализованы; views пока в app.py) | Навигация/ошибки settings, mock worker queue, main-thread update; headless tests без Tk root и opt-in GUI smoke | Запуск/закрытие, resize, focus, theme/DPI на desktop |
| A6.2 Execution Management | A6.1; documentation prepare/open/run, detached execution, status/reconcile; cancel отдельно согласовать | `services.py`, `execution.py`, `views/tests.py`, `views/processes.py` | Synthetic subprocess survives UI close, duplicate/dirty/invalid plan отказ, unknown identity и lock errors; без повторной реализации ownership | Подтвердить plan, закрыть UI во время малого run, открыть и получить фактический результат |
| A6.3 Reporting & History | A6.1/2; bounded index/logs, v1/v2 compatibility, A3 adapter | `history.py`, `log_view.py`, `views/history.py`, `views/reports.py` | Synthetic legacy/current/diagnostic fixtures, tail cap, pagination, --check/recovery semantics | Найти FAIL/partial, открыть logs/receipt, убедиться в раздельных execution/criterion states |
| A6.4 Audit Management | A6.1/3; формы selection/spec, A4 prepare/build/verify; без публикации | `audit.py`, `views/audit.py` | EMBEDDED/EXTERNAL/MISSING, explicit allow, corrupt/partial/duplicate cases через backend; worker responsive | Собрать малый local package, проверить ZIP и четыре dimensions |
| A6.5 GUI Acceptance | A6.1–4 и исходные backend contracts | `tests/test_dev_console*.py`, отдельная GUI acceptance методика | Bounded end-to-end tests с synthetic repos; UI failures не меняют primary records; закрытие UI и повторный attach | Linux desktop, resizing, клавиатура, contrast/scale, самостоятельное выполнение владельцем и решение о приёмке |

Минимально практически полезная версия: A6.1+A6.2 с bounded stdout/stderr view и
read-only историей prepared/active/completed runs. Она запускает только заранее
подготовленный или documentation plan, переживает закрытие GUI и явно показывает
pending report/package. A6.3 добавляет полноценную историю/отчётность, A6.4 — audit
selection. A6.1 реализует только shell; практически полезная execution версия требует отдельного A6.2.

### Риски и решения владельца

Основные риски: различие системного/venv interpreter при import APIs, особенности
WM/DPI и X11 bridge в Wayland session, ошибочное трактование saved state как alive,
наследование stdio при detach, долгие hashing/large-log задачи и дрейф абсолютных
paths. Проверки и границы выше адресуют их без новых runtime полномочий.

Для A6.0/A6.1 блокирующих ответов владельца не требуется: приняты defaults Tk/ttk, системная theme,
documentation-only catalogue, cancel disabled, локальные XDG настройки. Задание A6.1 согласовано владельцем; перед расширением A6.2 — требуемые дополнительные
профили и безопасный cancel contract. Выбор альтернативного toolkit/обязательной
тёмной темы или внешней публикации потребует отдельного решения, не автоматизации.

### A6.3a — UX foundation

Три уровня: основное состояние/действия, расширенные причины/метрики и технические
JSON/checksum/paths/logs. Dashboard заменяет основной JSON overview, plan summary
сохраняет полный argv и отдельный immutable JSON. Settings получают смысловые
категории и русские action labels, schema не меняется.

Расхождение строки PREPARED/ABSENT и details COMPLETED/READY воспроизводится из
исходного controller: `update_selected` обновлял только details, тогда как rows и
Treeview оставались от последнего list refresh. Это подтверждённая причина в коде;
точное расписание операций на пользовательском скриншоте не сохранено. Теперь
единый observation обновляет matching row, модель и details; поздний list refresh
для выбранного run использует тот же selected observation. Регрессия проверяет
одинаковые execution/reporting значения. Primary records не изменяются.


### A6.3b — History и A3 Report Explorer

`reporting.py` — bounded read-only index/report views и делегирование операций A3;
`browser_views.py` — независимые history/report selections с settings revisions и
stale callback suppression. `presentation.py` — общий язык summaries, не criterion
calculator. Entry point прежний: `.venv/bin/python -B -m scripts.dev_console`.
В интерфейсе функциональны История и Отчёты; Аудит остаётся NOT_IMPLEMENTED (A6.4).

Индекс читает только первые 500 прямых каталогов выбранного runs root, без
рекурсивного Evidence scan. Scope/число indexed/matched/partial/страница показаны
явно. Фильтры: Run ID, stage, saved state, SHA substring и диапазон дат YYYY-MM-DD
по UTC state record. Сортировка хронологическая по UTC state **внутри индекса**,
не глобальная хронология вне его области и не start/end time. Unknown timestamps
не реконструируются. Страницы используют page_limit; обновление перечитывает индекс.
Registered, NON_RUN_AGGREGATE, MALFORMED и UNSUPPORTED остаются видимыми; отрицательные
runs не исключаются. Dashboard показывает до пяти последних записей по UTC state
в первых 20 каталогах; это отдельно обозначенная частичная область, без глобальных
показателей. Полная индексация большого хранилища не обещается.

История открывает summary выбранного run, конкретный report либо Processes с точной
directory. Processes также открывает report выбранного run. Переход не выполняет
run/reconcile/generation. Report selection не заменяет Tests/Processes selection;
при смене report/run/settings старые отображения очищаются и callbacks игнорируются.

Explorer перечисляет до 32 report directories normalization 1/2, включая partial;
показывает конкретный relative report path, version и наличие COMPLETE. Receipt
schema — существующая `anima.dev-validation/1`. Основное представление разделяет
execution, validation, normalization, adoption и independent audit verdict, выводит
только сохранённые counts/duration. Expanded view содержит steps/criterion outcomes,
producers, diagnostics, snapshot и ограничения; technical tabs — исходный JSON с
artifacts/source references и Markdown. JSON/record чтение ограничено 1 MiB;
Markdown больше 1 MiB явно усекается. Неизвестные значения остаются UNKNOWN;
generic UNKNOWN не становится PASS. Неизвестная schema/malformed receipt — ошибка,
а не положительный результат. Settings сгруппированы в четыре смысловых блока;
пользовательские actions локализованы, settings schema/atomic save неизменны.

Три разные операции через **существующий** `dev_report.generate`:

- Сформировать: normal generation, без восстановления partial автоматически.
- Проверить источники: check=True с конкретной normalization; полученный canonical
  current-source report должен совпасть с выбранным directory. Другой fingerprint
  не принимается за проверку выбранного исторического отчёта.
- Восстановить partial: только после отдельного подтверждения recover_partial=True;
  исходные файлы сохраняются, создаётся backend recovery destination.

Чтение COMPLETE или receipt не проверяет primary sources: основной view сначала
NOT_CHECKED. После явного check появляется CHECKED_CANONICAL_CURRENT_SOURCES и
отдельный validation result, без общего test/audit PASS. Ошибка reporting не меняет
execution. Все операции filesystem/A3 работают в bounded dispatcher, Tk — main
thread. Старые canonical bytes и A2–A4 contracts не меняются.

Read-only проверка реальных runs: `a2-owner-c60e35a`, `a2-validation-c60e35a`,
`a3-auto-30f0a56` (normalization 1), `a6-2-owner-synthetic-ea13772-59d726`,
`docs-cc2f63fa8fee4a47be9d98edca87b5eb`, `docs-b6370c3de8b84dae9c1061239a673014`
(normalization 2). Explorer и A3 check прошли для всех шести; hashes всех файлов
до/после совпали, pytest этих runs не повторялся. Это техническая проверка,
не независимый аудит и не новая applicability всех snapshots к текущему HEAD.

Tests: `test_dev_console_ux.py`, `test_dev_console_reporting.py`, короткая
A6.1/A6.2/R1/A3/documentation regression и GUI smoke. Все вложенные GUI modules
дополнительно проверяются AST; стандартный project check не расширен. Полный
визуальный redesign, dark theme/contrast/focus acceptance остаются A6.5.

Пользовательская A6.3 проверка — NOT_RUN до выполнения владельцем:

1. Открыть Историю, прочитать scope/partial, найти ранее завершённый Run ID.
2. Проверить state/summary, фильтры и страницы, включая negative/diagnostic rows.
3. Открыть конкретную версию отчёта, увидеть counts и раздельные outcomes без JSON.
4. Просмотреть Markdown/technical JSON; выполнить «Проверить источники».
5. Перейти к первичным результатам и сравнить selected row/details/logs.
6. Переключить run/settings во время чтения — прежние данные не должны подменить
   новый selection. Recovery проверять только на отдельном synthetic partial, не
   повреждать historical reports ради демонстрации.

Проверка A6.3: 135 PASS за 17,75 s (console UX/reporting/R1/execution/shell,
A3 regression, documentation), GUI smoke PASS. User checklist выше остаётся
NOT_RUN. Final static/project/documentation и AST выполняются при фиксации.


### A6.3-R1 — настольное взаимодействие и компоновка

Финальная A6.3 regression: **136 PASS / 21,12 s** на
`3cb6713b6fb559364505bb7944b336a2463d7048`; GUI smoke, project/docs/static/AST PASS.
Владелец подтвердил поиск, исторические отчёты и source checks. Полный checklist
A6.3 не объявляется пройденным: неподтверждённые пункты остаются пользовательскими.

`interactions.py` добавляет один application bindtag для Entry/ttk.Entry/Text/
Combobox, включая новые диагностические окна: Ctrl+A/C/V/X, Delete, undo через
штатный virtual event там, где поддерживается, и правое меню. Обработчик возвращает
break только для своих действий, предотвращая double execution. Read-only/disabled
widgets допускают только выделение/copy/copy-all; mutating bindings блокируются.
Остальные штатные Tk bindings сохраняются. Меню учитывает текущий focus/state.

History/Processes имеют row-specific context menus: отчёт, первичные результаты,
copy ID/SHA/path и подробности. Правый щелчок выбирает строку, пустая область
снимает selection; callbacks сверяют epoch и directory строки, не общий mutable
selection. Изменяющих операций в меню нет. Double click зарегистрированного run
History открывает explorer; отсутствие report сообщается явно, не запускает generation.

History: критерий + одно query поле, finite status Combobox, Enter search,
«Сбросить» и раскрываемые advanced filters. Дата: YYYY-MM-DD либо from..to.
Multi-field mode — substring по отображаемым id/stage/status/SHA/UTC/kind.
Advanced значения комбинируются; непустой основной query заменяет advanced значение
только своего поля. Reset очищает оба уровня. Индекс не расширен (500 каталогов).
Search/scope сверху, table по центру, page controls ниже, selected summary/actions
отдельно. Page buttons disabled на границах; scope/matched/partial остаются видимыми.

Reports: выбор run/version, actions, source result и technical tabs разделены.
Основной заголовок не содержит JSON source check; исходный ответ остаётся в diagnostics.
Execution, criterion, validation и source check независимы. Страницы History/Reports
имеют вертикальную прокрутку, Settings также горизонтальную для большого font scale;
report actions расположены вертикально. Проверены Tk layouts 1024×680/1440×900 и
scale .75/1/2 (автоматическая проверка построения/resize, не contextual visual audit).
Ручная оценка удобства/контраста остаётся за владельцем/A6.5.

**Recovery limitation подтверждено:** A3 generate вычисляет canonical destination из
current sources, не принимает identity выбранного partial. Поэтому GUI recovery
выбранного report отключено с объяснением; adapter отклоняет такую попытку до вызова
A3. Backend не расширяется. Отдельно согласованное canonical CLI recovery остаётся
действующим A3 контрактом; GUI не подменяет выбранную цель другим destination.

Tests: `test_dev_console_interactions.py` и короткая console/report regression.
Tk fixtures изолированы в subprocess (несколько Tk interpreters в pytest process
могут быть собраны GC в worker thread). User runs не повторяются, Evidence не меняются.

Пользовательский R1 checklist — NOT_RUN: Ctrl+A/copy/paste в query, copy-only в
report/diagnostics; right-click по строке и пустой области обеих таблиц; поиск по
критериям/status/date и комбинированные advanced filters, Reset/Enter; границы страниц;
double click и точный Run ID; source check без JSON в заголовке; прокрутка при малом
окне/масштабе. A6.4/A6.5, dark theme, cancel и Observability не реализуются.

Regression observer note R1: первый полный прогон дал 139 PASS / 1 FAIL в прежнем
fixed-sleep detached test: GUI exit наблюдался после конца workload (1,5 s).
Критерий не ослаблен: synthetic workload теперь ждёт bounded release marker,
который тест публикует только после подтверждённого выхода GUI process. Без release
workload заканчивается ошибкой, а не ложным FINISHED. Это изменение test observer,
не runner protocol; backend и пользовательские runs не меняются.

### A6.3-R2 — popup lifecycle remediation

На baseline `2e1395f5da51ea4c4b1f20f0fb3cdab3a238fe2c` воспроизведено:
popup mapped=True, grab=None, click вне меню оставляет mapped=True. Причина:
`tk_popup` сразу сопровождался `grab_release`, отсутствовал общий manager и
закрытие при navigation/focus loss. Новый manager владеет одним local popup,
закрывает его по command/Escape/outside/navigation/потере desktop focus/owner
 destruction/новому popup. Grab снимается при закрытии, глобального grab нет.
Read-only bindings и row/revision guards сохранены.

### A6.3-R2 — Visual System и adaptive layout

`visual.py` задаёт семантические bg/panel/text/accent/selected/muted роли и общие
styles стандартных ttk widgets, classic Text/Canvas/Menu и Toplevel. Темы light,
dark, graphite используют согласованные палитры (#EEF1F5/#FFFFFF/#1E293B/#2563EB;
#14181F/#222933/#E2E8F0/#60A5FA; #252525/#333333/#EEEEEE/#E0B06C). System и прежние
native ttk имена сохраняются. Theme — прежнее string поле settings schema/1;
никакой миграции/автозаписи owner settings нет. Named title font участвует в scale.
Цвет дополняет текстовые статусы; disabled/selected/focus/hover имеют style maps.
Стандартные OS file dialogs остаются native, их chrome не принудительно окрашивается.

Minimum client 760×540; wide от 1050 px, compact ниже. Sidebar автоматически
сворачивается, ☰ разрешает ручной override, compact Combobox сохраняет все семь
русских названий вместо неоднозначных иконок. Активный section имеет постоянные
фон/маркер ▸; hover и focus не меняют selection. Configure обработчик debounced,
перестроение идемпотентно. History search адаптируется в один wide row / переносы
compact, scope краткий с отдельным disclosure. Tables допускают horizontal scroll;
обычные actions при scale 1 доступны без horizontal scroll всего приложения.
History/Reports/Settings сохраняют vertical scrolling, при scale 2 одновременное
отображение всех controls не обещается. Настройки logs/page limits реально
применяются, старое «будущее» удалено; названия содержат bytes/records единицы.

Launch использует собственный transient dialog «Подтверждение запуска»: stage,
snapshot, steps/timeout/state, technical disclosure полного plan/argv, copy checksum,
Отмена/Запустить. Escape/WM close — отказ. Диалог не topmost; локальный grab только
пока открыт. Token по-прежнему checksum/directory/settings/selection-bound, backend
повторно валидирует plan непосредственно перед launch. Trust/expensive-scope warning
сохранён. Технический preview остаётся доступным до confirmation.

Reports Result — настоящие ttk cards, не невидимый/моноширинный Text dump. Wide grid
4/2 columns, compact 1; counts только из сохранённых нормализованных producer counts,
UNKNOWN явно при отсутствии данных. Execution, criterion, validation, sources и
independent audit разделены. Duration форматируется в seconds с двумя знаками,
adoption/audit null — «Не зарегистрировано». Raw Markdown/JSON/diagnostics и full
paths/fingerprints доступны отдельными tabs/actions. Большие technical Text tabs
заполняются только при выборе. Selected-partial recovery остаётся отключённым.

В GUI regression дополнительно устранена доставка следующего result после закрытия
окна callback-ом. GUI tests теперь получают synthetic initial settings DTO, чтобы
не обращаться к owner runs root при старте. Cold mapping отделён от неизменного
5 s operation deadline; общий subprocess bound 12 s. Это не гарантия startup latency:
в текущем desktop холодное отображение заметно дороже A6.3-R1. Ранние UI timeout
результаты сохранены как ограничение, не объявляются PASS. Матрица 4 themes ×
4 sizes (760×540/900×900/1024×680/1440×900) × 3 scales (.75/1/2) разделена на короткие
fixtures; она проверяет построение/переключение/сворачивание, не заменяет visual audit.

Фактические screenshot materials сохраняются локально в новых
`~/ANIMA-Evidence/development-sources/A6.3-R2/visual-*/`. Source — registered
`docs-b6370c3de8b84dae9c1061239a673014`, без повторного испытания; confirmation —
явно synthetic design fixture, не запуск. Root screen capture недоступен через
текущий Wayland compositor; XComposite window pixmap даёт фактические Tk pixels,
без концептуальной генерации. Снимки локальные, paths не означают разрешение
внешней публикации. Screenshots ранних iterations не подменяют final captures.

Отклонения/ограничения: native dialogs следуют desktop theme; при compact/scale2
cards/details требуют scrolling; cold startup и perceptual contrast на разных WM
не приняты как A6.5. Никакого окончательного visual acceptance, A6.4, cancel,
Observability или нового backend protocol. Owner checklist R2 NOT_RUN: проверить
три темы и сохранение settings, половину desktop/ручной sidebar, active section,
popup outside/Escape/navigation/alt-tab, dialog cancel/confirm с точным checksum,
History search и structured positive/negative/UNKNOWN reports.

R2 observer bounds: cold mapping отделено от 5 s functional deadline существующих
GUI source/execution tests (общий subprocess bound 12 s). Новые fixtures трёх scale
на один theme/size используют отдельный 30 s safety guard: первоначальные 12 s
оказались недостаточны для cold theme/layout/dialog setup. Assertions размера,
активной navigation, settings roundtrip, UNKNOWN/counts и cancel/approve не удалены.
Ранние прогоны имели timeout failures, они не считаются PASS. Mathematical contrast
checks text/panel, text/selected и muted/bg >=4.5 дополняют, но не заменяют visual
review. Lazy technical tabs и post-close result guard сохраняют UI boundaries.

R2 visual-check observations: dark/graphite 8 theme-size fixtures прошли (24 scale
cases). System 4 fixtures + popup/contrast прошли; foreign desktop activation test
SKIPPED: WM не позволил подтвердить requested foreign focus. Этот случай остаётся
BLOCKED для автоматического доказательства, owner Alt-Tab обязателен. Первоначальный
тест, считавший request focus_force подтверждённым переключением, исправлен: без
доказанного переключения положительный/отрицательный вывод о меню невозможен.
Popup непосредственно закрывается по FocusOut, в дополнение к application focus check.
Native unpost/command сохраняет Tcl callback до idle destruction, предыдущее modal
local grab восстанавливается после вложенного меню. Light fixtures повторяются
с documented safety budget; результаты отдельных iterations не являются A6.5.

R2 screenshot review: финальная wide Reports показывает все четыре test counters,
раздельные execution/criterion/validation/source/audit поля; compact History сохраняет
поиск/таблицу/pagination и vertical scroll к details/actions. Это сознательное
отклонение от одновременного показа всех controls при 760×540, horizontal scroll
всего приложения не требуется. На screenshot dialog выявлен недостаточный hover
contrast Primary button: map исправлен, active/pressed теперь сохраняют accent и
контрастный foreground; отдельный regression фиксирует это. Снимки после исправления
должны использоваться вместо ранних visual-9a49277850/visual-522a7cc151 iterations.

Legacy `test_layout_sizes_and_scales` перенесён в расширенную параметризованную
R2 matrix: сохранены старые 1024×680/1440×900 × .75/1/2, History/Reports/Settings
и assertion доступной view width >100; добавлены 760×540/900×900 и четыре темы.
Дублирующий старый cold-render subprocess с 10 s guard удалён, функциональное
покрытие не сокращено. Ранний timeout этого duplicate fixture не считается PASS.

### R2 final validation boundary

Implementation screenshot binding: clean `ddb8009cf825b8bc9cfc61d6f1c4fd5dd24092b8`,
local final set `~/ANIMA-Evidence/development-sources/A6.3-R2/visual-9c2f81a24e/`:
light/dark/graphite-reports-wide.png, reports-compact.png, history-compact.png,
active-navigation.png, confirmation-synthetic.png. Это фактические XComposite pixels;
первые шесть — existing registered data, последний — synthetic dialog без launch.
Визуально проверены palette/cards, active navigation, полный dialog heading и
primary hover correction. В compact 760×540 часть Result cards находится ниже
fold: нужен vertical scroll. Это зарегистрированное отклонение, не скрытый PASS.

На implementation snapshot: 137 коротких A6/A3/docs tests PASS / 14,04 s,
GUI smoke PASS; static/project/documentation/AST 13 GUI modules PASS. Матрица
48 theme/size/scale сочетаний проверялась поэтапно: system/light/dark/graphite
fixtures прошли в соответствующих iterations; полный консолидированный запуск
после объединения legacy assertions на итоговом SHA — **NOT_RUN** (длительность
свыше короткого цикла A1). Самостоятельная команда ниже не повторяет owner runs.

**Остаются FAIL:** финальный повтор `test_gui_explorer_and_check` и
`test_detached_actual_gui_process` дал 2 FAIL / 34,75 s: timeout cold GUI/source
check или reopen subprocess при 12 s observer bound. Ранее отдельный прогон тех же
сценариев завершался 2 PASS / 29,09 s; он не переносится как PASS на финальный SHA.
Причина нестабильной desktop responsiveness **UNKNOWN**. Отрицательные результаты
не скрыты повышением guard ещё раз. Это блокирует объявление R2 полностью прошедшим
и готовым к дальнейшему принятию; A5/backend acceptance этим не переопределяется.
Foreign-window focus остаётся SKIPPED/BLOCKED для автоматического подтверждения;
ручной owner Alt-Tab обязателен. Собственно popup outside/Escape/navigation/command/
owner lifecycle tests прошли, но не доказывают поведение всех desktop focus policies.

Самостоятельная consolidated regression (длительная, NOT_RUN на финальном SHA):

```bash
cd /home/vanko/Projects/ANIMA
mkdir -p "$HOME/ANIMA-Evidence/development-sources/A6.3-R2"
task_dir=$(mktemp -d "$HOME/ANIMA-Evidence/development-sources/A6.3-R2/owner-check.XXXXXX")
nohup .venv/bin/python -B -m pytest -q -p no:cacheprovider \
  tests/test_dev_console_visual.py tests/test_dev_console_interactions.py \
  tests/test_dev_console_reporting.py tests/test_dev_console_execution.py \
  --junitxml="$task_dir/junit.xml" >"$task_dir/console.log" 2>&1 </dev/null &
printf 'PID=%s\nRESULTS=%s\n' "$!" "$task_dir"
```

Запускать из обычного desktop terminal с доступным DISPLAY. Это synthetic test
suite и реальные краткие GUI windows, не full ANIMA regression и не A6.5 verdict.
Для R2 принятия нужны green финальные GUI scenarios либо отдельное согласованное
решение по environment limitation, owner visual review и manual focus/Alt-Tab.

### A6.3-R2.1 — click/release stabilization

Owner R2: 7 PASS (разделение desktop, confirmation, поиск, темы, reports,
active section, performance), 1 FAIL (popup требует удержания кнопки). Это owner
validation, не independent audit; оставшиеся manual scenarios не считаются PASS.
Owner Evidence `~/ANIMA-Evidence/development-sources/A6.3-R2/owner-targeted.UzWhBm/`:
console.log и junit.xml прочитаны без изменения: два указанных GUI tests PASS,
JUnit 3,046 s / console 3,05 s. Binding — owner-declared
`0d6ffef2c9ff304db6d48842131c3f89cb41901c`, corroborated local HEAD reflog:
commit от 29 ноября 23:51 +04 предшествует JUnit timestamp 30 ноября 00:52 +04,
между ними иных HEAD transitions не зарегистрировано. **JUnit/log не содержат SHA**:
это не самостоятельная cryptographic execution attestation. Исходные timeout FAIL
сохраняются, их нестабильность UNKNOWN; owner rerun не подменяет старые результаты.
SHA-256/bytes оригинальных файлов сохранены новым local binding под A6.3-R2.1.

RED на baseline: ButtonPress-3 → menu mapped=True; ButtonRelease-3 → active=False.
В Tk 8.6 menu.tcl class binding `Menu <ButtonRelease>` вызывает `tk::MenuInvoke %W 1`
для любой кнопки. Наш menu.post не устанавливал Priv(popup); native release unpost
закрывал меню на отпускании открывающей правой кнопки. Это не FocusOut hypothesis.

Исправление только lifecycle: конкретный menu перехватывает right press/release,
левый press/release и Escape до class bindings. Right release не invokes/unposts;
левый выбор вычисляет enabled command index под курсором и вызывает ровно один
существующий guarded callback. Outside press закрывает menu, global grab нет.
Deferred destruction/native keyboard support, readonly protection, row/revision
checks и restoration предыдущего modal local grab сохраняются. Owner destruction
реагирует именно на owner, не на произвольного уничтоженного descendant.

GREEN: `test_dev_console_popup_gesture.py` генерирует press/release/motion/left click,
не подменяет сценарий вызовом menu.invoke из observer. Проверены short/hold/release
без выбора, selected action, повторное открытие, outside двух кнопок, Escape,
readonly copy без изменения, два menu contexts, table stale revision, modal restore
и owner destruction. 80 targeted/A6/docs tests PASS / 9,25 s. Реальный desktop
Alt-Tab остаётся BLOCKED для автоматического подтверждения: synthetic focus request
не является доказательством switching; owner manual scenario обязателен.

Tk callback exceptions теперь печатают traceback в stderr, записывают local
callback_failure/exit_code и показывают diagnostics. В smoke/strict test mode окно
закрывается сразу с failure, assertion не должен превращаться в последующий timeout.
Обычный GUI продолжает работу с явной диагностикой. В source/detached test fixtures
включён strict mode; deadlines не увеличены, критерии source/exit/records неизменны.
Дизайн, темы, компоновка, A2–A4 и runtime не менялись.

Финальная consolidated matrix на новом clean SHA — **NOT_RUN**, самостоятельное
исполнение владельцем. A2 применим к headless shell tests и сохранению JUnit/A3;
GUI phase требует desktop DISPLAY/XAUTHORITY, которых нет в A2 environment allowlist.
Не расширять/обходить его ради приёмки: GUI pytest запускается непосредственно из
owner desktop environment через local nohup workflow. Два этапа и их outcomes
регистрируются раздельно; GUI JUnit не выдаётся за автоматически normalized A3 receipt.
Конкретные plan/workflow paths и copyable команда передаются владельцу после commit.

Owner checklist: обычный right click → отпустить → движение → левый выбор; повторить
в Entry, readonly report, diagnostics, History и Processes. Затем outside, Escape,
смена раздела, Alt-Tab, повторное открытие, меню внутри modal dialog; проверить
правильный Run ID/readonly и отсутствие оставшегося grab. Консолидированный запуск
не повторяет исторические owner runs, использует synthetic fixtures.


### A6.3-R2.1 — scoped acceptance владельцем

Owner workflow `r2-1-consolidated-2859973-4290a7/` проверен read-only:
execution-snapshot.txt и immutable headless plan/receipt связывают его с
`285997315d29a0ddd80545a911a1f1c8777ce445`, tree
`01a66b0b07663a403d3c913afae697c06f63551e`. Headless execution COMPLETED:
planned/attempted/completed steps 1/1/1, JUnit total=36, passed=36,
failed/errors/skipped=0; automatic A3 normalization 2 receipt присутствует,
A3 --check PASS, исходные bytes до/после совпали.

GUI: console 59 passed / 1 skipped / 34,16 s, exit code 0; JUnit 60 tests,
0 failures/errors, 1 skipped, duration 33,994 s (JUnit timing отличается от console).
Все 16 theme-size fixtures перечислены в JUnit, каждая реализует .75/1/2:
4 themes × 4 sizes × 3 scales = 48 выполненных cases, не 48 отдельных JUnit rows.
SKIPPED — `test_popup_foreign_desktop_focus`, причина: WM не позволил подтвердить
synthetic foreign focus. Автоматический SKIPPED остаётся SKIPPED; реальный Alt-Tab
и все десять menu scenarios отдельно подтверждены владельцем как 10/10 PASS.

**R2.1 ACCEPTED_SCOPED владельцем** в перечисленной области. Это не A6.5 acceptance,
не независимый аудит. Исторические timeout FAIL сохранены, UNKNOWN cause не
реконструируется по успешному rerun. Ранее подготовленная consolidated NOT_RUN
запись остаётся историей подготовки, эта запись отдельно регистрирует исполнение.
Существенного нового блокера перед A6.4 не выявлено. Оригинальные workflow/runs
не изменялись, pytest повторно не запускался.

### A6.4 — Audit Management

Entry point прежний: `.venv/bin/python -B -m scripts.dev_console`. Визуальная
система R2 не меняется. `packaging.py` — тонкий adapter к dev_package; `audit_views.py`
— три области «Пакеты», «Создание пакета», «Проверка». Tk только в main thread,
prepare/build/hash/verify/index в прежнем bounded dispatcher. A2–A4 schema и
semantics не изменены; никаких новых adapters/evaluators/report generators.

**Пакеты:** одна страница прямых directories packages root, page_limit и Next/Previous,
без recursive Evidence scan и без глобальной хронологии. Source of truth — A4
plan/checksum/ID/schema, BUILD_COMPLETE и реальные файлы. PREPARED,
COMPLETE_RECORDED_UNVERIFIED, PARTIAL, MALFORMED/UNSUPPORTED различаются; ZIP presence
не доказывает integrity. Selected summary показывает purpose/candidate/ZIP bytes,
EMBEDDED/EXTERNAL/MISSING counts и последнюю local verification observation,
явно historical, не текущий re-check. Copy path/hash и xdg-open выбранного local
folder — без shell/remote URL. Actual ZIP hash читается потоково, без утверждения
Authenticity. Полный plan/paths/diagnostics доступны отдельно.

**Создание:** scope fields (ID/purpose/scope/candidate и additional implementation/
historical/preparation SHA), явные required roles и reproduction instructions.
Candidate никогда не выводится из current HEAD автоматически. Материалы выбираются
через file dialog/явный path; roles, format/producer, mode, required, dependencies,
snapshot bindings и limitations заданы owner. Полная A4 metadata доступна в JSON
draft через «Применить JSON draft» (format_version/stage/run_id и прочие existing
schema fields). Missing оригиналы не реконструируются. Imported spec сначала только
читается/показывается: внешние paths не читаются до явного prepare confirmation,
где перечислены material/report/run sources. Draft — не immutable plan.

Run/report selection использует existing bounded A3 catalogue; конкретная версия
выбирается явно, auto-latest нет. Reports → «Выбранный report в пакет» добавляет
только точный selected report. History → draft сначала открывает report explorer
для точного выбора версии. A4 report_bytes/add_report сохраняют COMPLETE/source
manifest/original plan/execution snapshot bindings; фактический execution SHA
регистрируется отдельно от candidate. Diagnostic/negative outcomes не фильтруются.
После изменения scope/materials/JSON/selection/settings прежнее confirmation
недействительно. Backend prepare создаёт новый exclusive immutable plan; открытие
registered plan ничего не строит. Build требует отдельного confirmation checksum,
directory/scope/settings revision и повторного adapter/backend validation.
Идемпотентная проверка одинакового build разрешена A4, иные bytes не перезаписываются.

**Проверка:** выбранный documentary directory либо ZIP через existing A4 verify.
Отдельно Integrity/Completeness/Provenance/Authenticity, internal integrity, external
checks, report primary/derived checks, findings и overall. Никакого общего зелёного
PASS, принятия испытаний или audit verdict. Authenticity UNVERIFIED явно означает
отсутствие независимого подтверждения. Допуск external file/run — только явными
file/directory selections; перед verify показывается exact target/allowlists,
никаких разрешений по принадлежности ANIMA-Evidence и relocation. Смена target/
permissions/settings инвалидирует asynchronous callbacks. Undeclared external
sources остаются UNVERIFIED/PARTIAL по A4, untrusted manifest не расширяет доступ.
Selected spec/material preparation и explicit source verification имеют разные
области чтения; source validation повторно не реализуется в GUI.

Verification observation пишется отдельно под XDG_STATE_HOME либо ~/.local/state/
anima-development-console/package-verification/<target-key>/<uuid>.json, вне
primary run/package directories. Старый observation не выдаётся за current check;
UTC/target/allowlists/limitations сохранены. При ошибочном XDG path внутри checkout/
Evidence результат остаётся доступен, запись отклоняется. JSON views ограничены
1 MiB; package member/ZIP/source limits остаются A4. Публикации/передачи нет,
локальная сборка не разрешает распространение.

**Операции/закрытие:** mutating Audit operation блокирует повторные package actions
и settings changes, не Tk event loop. GUI success — operation, не test PASS.
Закрытие во время prepare/build/verify требует явного подтверждения риска partial;
не гарантируется detached packaging. Daemon worker может быть прерван завершением
GUI process, A4 completion contract определяет actual state при reopen. Нет сигналов
по PID, retry/resume/очистки partial. После reopening index восстанавливается из
persistent records; требуется explicit verify. Промежуточный package не готовый ZIP.

Tests: synthetic `test_dev_console_packaging.py` проверяет adapter boundaries,
immutable plan, exact A3 normalization 1/2 selection, несколько snapshots,
EMBEDDED/EXTERNAL/MISSING, negative/incomplete checks, explicit allowlists,
corrupt/partial/overwrite, stale callbacks, unchanged primary bytes и настоящий GUI
end-to-end + второй GUI process. Короткая A4/A6/docs regression — 100 PASS / 19,23 s;
отдельный Audit layout probe: light/dark/graphite × 760×540/900×900/1440×900 PASS.
Automatic smoke/построение не являются owner visual acceptance/A6.5.

Demonstration package под новым ~/ANIMA-Evidence/packages/ создаётся после commit,
из уже выполненного owner headless run без повторного pytest. Candidate/execution
сохраняют 2859973; GUI implementation/preparation имеют собственный SHA. Пакет
демонстрационный, не полный независимый audit ANIMA. Пути/ZIP hash/точные dimensions
и screenshots выдаются владельцу отдельно; локальные Evidence не публикуются в Git.

Owner checklist A6.4 NOT_RUN: открыть пакет → проверить purpose/candidate/counts;
выбрать конкретный run/report → draft scope/roles/materials → prepare plan → inspect
checksum → подтвердить build; проверить ZIP без allow и затем с одним явным allow-run/
allow-source; различить четыре dimensions и UNVERIFIED authenticity; copy ZIP/hash,
reopen и убедиться, что stored verification помечен historical. Проверить compact
scroll/navigation/context menu. Никакой автоматической публикации. A6.5 не начат.

A6.4 demonstration: package `a6-4-demonstration-d775ac0-860714`, ZIP
`~/ANIMA-Evidence/packages/a6-4-demonstration-d775ac0-860714/package.zip`,
64297 bytes, SHA-256
`14caa3f719d14a061b13f9b8c9339f4d14cf0dc8d080a164d319d2a5dd2cd804`.
EMBEDDED=5, EXTERNAL=1, MISSING=1 (optional note, не реконструирован).
Implementation/preparation `d775ac02bdb013ec67253b3946ca53734fe81cb7`,
candidate/execution 2859973 остаются раздельными. Повторный build дал те же ZIP bytes.
Без allow-source/run: Integrity MATCHED, Completeness FAILED, Provenance PARTIAL,
Overall INCOMPLETE_OR_INCONSISTENT. С exact owner GUI JUnit source и headless run:
Integrity MATCHED, Completeness COMPLETE, Provenance CONSISTENT, internal MATCHED,
external MATCHED, A3 derived/primary MATCHED, Authenticity UNVERIFIED,
Overall TECHNICAL_CHECKS_ONLY. Это demo, не полный аудит ANIMA.

Локальные records и screenshots:
`~/ANIMA-Evidence/development-sources/A6.4/a6-4-demonstration-d775ac0-860714/`.
`demonstration.json`, no-permission/explicit-permissions verification JSON,
originals.sha256.json и owner-acceptance-binding.json сохраняют exact sources/results.
Выбранные originals до/после GUI prepare/build/verify побайтово неизменны.
Final screenshots: final-light-audit-1440x900.png (Пакеты),
final-dark-audit-900x900.png и final-graphite-audit-760x540.png (Проверка).
Presentation snapshot `cac4a96` отдельно от package implementation записан в
presentation-binding.json. Исходный JSON теперь раскрывается отдельно, external и
report-source findings показаны человекочитаемо; recorded allow scope обозначен
вместе с UTC, current controls не выдаются за разрешения прошлого observation.
На compact screenshot требуется vertical scroll — это известное ограничение,
а не обещание одновременного отображения всех действий. Без новых цветов/redesign.

Дополнительная точечная regression: 9 packaging GUI/adapter tests PASS / 20,65 s,
включая import/checksum guard, negative producer и два execution snapshots.
Окончательные короткие checks повторяются на final documentation/test commit.
Полная ANIMA regression, fresh/Godot/endurance и A6.5 NOT_RUN/out of scope.

### A6.4-R1 — общие GUI events

F01 RED на ff2027f: реальный Tcl-created toplevel/ttk::entry вызывает два
`'str' object has no attribute 'winfo_class'`. Подтверждённая причина: Tkinter
Event.widget может быть Tcl pathname без Python wrapper, global Map handler
считал любой target Python widget. widget_events.resolve принимает только живой
Python widget; native Tcl controls сохраняют штатные bindings/styles. Ожидаемые
KeyError/TclError destruction cases обработаны явно, прочие callback exceptions
по-прежнему попадают в diagnostics/strict mode. Real native file/directory dialogs
проверяются через Tk events, не только controller stubs.

Общий wheel bindtag: Button-4/5 и MouseWheel направляются к одному ближайшему
Text/Treeview/Canvas под исходным widget; Combo/Listbox сохраняют native behavior.
Если дочерний Text скроллится, outer Canvas не получает второй scroll. Механизм
применяется ко всем существующим разделам и новым modal/native mapped widgets,
не меняя popup bindings R2.1. Shared compact confirmations используют существующий
visual system и disclosure полного scope, Esc/WM close означают отказ.

### A6.4-R1 — уточнение рабочего процесса аудита

Исходный implementation — `ff2027f1d0048dcf32620f5bb4edc6fe5dfe33d0`.
A6.4 owner acceptance ранее BLOCKED; исправление GUI и автоматические checks
не являются новой пользовательской приёмкой. A5/A6.3-R2.1 ACCEPTED_SCOPED
сохраняются. A6.5, cancellation и Observability не начаты. A2–A4 не изменены.

Подтверждённые причины и изменения:

| ID | Причина в исходном GUI | Изменение / граница проверки |
| --- | --- | --- |
| F01 | Global Map handlers предполагали Python widget; native Tcl controls приходят строковым pathname | `widget_events.resolve`; реальные file/directory dialogs, повторный выбор ZIP; callback diagnostics/strict mode сохранены |
| F02 | Индекс требовал plan.json непосредственно в каждом каталоге | PACKAGE_ROOT, AGGREGATE, UNREGISTERED, PARTIAL, UNSUPPORTED и MALFORMED различаются с причиной; двойной щелчок по PACKAGE_ROOT открывает ограниченный вложенный индекс |
| F03 | Четыре шага были заголовком одной длинной формы | Четыре отдельных представления, видимый шаг, постоянные Назад/Далее/Подготовить/Собрать; подготовку immutable plan нельзя пропустить |
| F04 | Отказ backend возникал без проверки полей до диалога | Обязательные поля отмечены *, локально проверяются ID/candidate/назначение/scope/reproduction/materials/roles; backend остаётся authority |
| F05 | Обязательные роли требовали ввода идентификаторов | Checkboxes с описаниями и исходными IDs; generated roles и роли actual A4 add_report; ничего не выбирается молча; дополнительная отсутствующая роль задаётся явно |
| F06 | Значения формы накладывались на отдельный JSON при collect | Один canonical draft; form changes сразу отражены в JSON; неприменённый JSON блокирует изменения формы/материалов и операции до Apply/Discard |
| F07 | System messagebox содержал длинные технические структуры | Общий compact transient confirmation, отдельное раскрытие scope/paths/fingerprint/allowlists, Esc/close = отказ; восстановление предшествующего modal grab |
| F08 | Действия находились в длинных вертикальных формах | Верхние action groups, adaptive перенос, отдельные шаги/панели, scroll; основные prepare/build controls остаются над формой |
| F09 | Ошибки сообщались преимущественно через status bar, результат содержал словари | Заметная локальная ошибка; четыре dimension cards, отдельные internal/external/A3 findings; raw JSON/traceback отдельно |
| F10 | Единого маршрутизатора колеса не было | Общий app bindtag, один ближайший scrollable widget; дочерний Text не прокручивает одновременно outer Canvas; native dropdowns сохраняют Tk behavior |
| F11 | Prepare/build не закрепляли согласованную новую строку; index читал hash каждого ZIP | Selected summary и строка обновляются одним item; selection закреплён независимо от страницы; stale callbacks отвергаются; ZIP hash только при build/явном copy checksum/verify |
| F12 | Смена target сохраняла allowlists/raw result; dependencies не были видны | Новая цель очищает разрешения/observation/JSON; manifest declarations отображаются без external reads; grant конкретного файла/run подтверждается отдельно; лишние permissions отмечаются |

Пять изученных каталогов `a5-r1-final-379c239`, `a5-1-94cc753-ea0a6ae`,
`a5-r1-green-557b724`, `a5-r1-red-629eaad`, `a5-2-owner-9933ab6-f20c9d5c`
содержат `.anima-package-root` и вложенные packages: это PACKAGE_ROOT,
а не malformed plan. Исторические schema не мигрируют и недостающие метаданные
не создаются. Индекс ограничен `page_limit`, не рекурсивен и не является verifier.
Переход на вложенный root выполняется явно; возврат — «Корень пакетов».

Мастер: «Создание пакета» → 1) обязательные scope fields → 2) конкретные
материалы/report и явный выбор required roles → 3) обзор фактического draft,
расширенный редактируемый JSON, подготовка → 4) immutable plan и отдельное
подтверждение build. Импорт spec/открытие immutable plan доступны с первого шага.
A3 suggestions включают validation-receipt, technical-report, report-completion,
execution-plan; generated roles берутся из A4. Дополнительная обязательная роль
может оставаться отсутствующей: это не основание улучшать Completeness.
Подготовка читает только явно выбранные источники, показанные в confirmation;
GUI предварительная проверка не вычисляет Evidence integrity/provenance.

Verify preview связывает действие с текущим target fingerprint, settings revision,
selection generation и точным набором permissions. Перед и после A4 verification
проверяется неизменность выбранного target; это не доказательство отсутствия всех
промежуточных изменений. Directory fingerprint использует A4 bounded read_payload,
ZIP — scoped streaming digest с A4 размерным пределом. Никакого доступа к external
файлам из declarations; пути остаются недоверенными строками до explicit grant.
Текущая цель, текущие grants и permissions прошлого observation разделены.
Stored verification после reopening обозначен историческим, не текущим.
Authenticity UNVERIFIED означает отсутствие независимого подтверждения.
Ни build, ни TECHNICAL_CHECKS_ONLY не разрешают передачу/публикацию материалов.

Read-only проверка owner package `a6-4-owner-demo-01`: 4 EMBEDDED, 0 EXTERNAL,
0 MISSING; ZIP 56494 bytes, SHA-256
`8630dfd4b4058cf22acb8ace6f76c53487e9d7bee899bbf0fba8f5773709986f`.
Candidate — `285997315d29a0ddd80545a911a1f1c8777ce445`; report selection сохранён
`dev-validation-2/b5509149f62d7d75af1ef22113f966f657fda591402f1eabbcf86499903ead54`.
Повторная проверка без rebuild: Integrity MATCHED, Completeness COMPLETE,
Provenance CONSISTENT, internal MATCHED, A3 derived/primary MATCHED,
Authenticity UNVERIFIED, Overall TECHNICAL_CHECKS_ONLY, findings нет.
Достаточен один явно разрешённый headless run; сохранённое owner observation
также разрешало GUI JUnit file, хотя EXTERNAL не заявлены. Это лишнее разрешение,
не свидетельство external material. Scoped before/after inventory: 20 package files
и 21 выбранный primary run file неизменны; pytest не повторялся.

Локальные R1 evidence:
`~/ANIMA-Evidence/development-sources/A6.4-R1/audit-r1-20261129T224827Z/`.
Здесь owner verification, stored observation, selected-original hashes,
historical classification, RED observations, JUnit/logs и реальные screenshots.
Они локальные, в Git не публикуются. Screenshots фиксируют actual widgets и явно
названный demonstration scope; это не independent audit и не owner UX verdict.

Пользовательская проверка R1: запустить `.venv/bin/python -B -m scripts.dev_console`;
открыть owner package/ZIP дважды после reopening, убедиться в отсутствии callback
exception; пройти четыре шага нового draft, выбрать A3 report и required roles
без ручного ввода IDs; проверить ошибку пустого поля и Apply/Discard JSON;
отменить confirmation, затем отдельно prepare/build нового ID; сверить строку и
summary; проверить declarations без grants, разрешить только нужный run и verify;
сменить ZIP — grants/старый raw result должны очиститься. Проверить колесо над
формой, Text и таблицами, popup и compact 760×540. Owner rerun R1 — NOT_RUN.

Ограничения: selected-package metadata индекс не проверяет ZIP integrity;
unsupported исторические форматы требуют отдельного контракта; compact views
используют вертикальный scroll, одновременный показ всех сведений не обещается;
закрытие во время package operation может оставить partial package, detached
packaging не гарантируется. Новый backend, retry, recovery и автоматические grants
не добавлены. Системные native dialogs сохраняют собственное оформление и bindings.

R1 проверка: короткая A6/A3/A4/documentation regression — 162 PASS,
3 deselected / 18,44 s. Финальные adapter/native-target tests — 14 PASS,
4 deselected / 3,44 s. Synthetic wizard через widgets, явные подтверждения и
source verification выполнялся успешно; отмена не выполняла prepare.
Общий GUI smoke прошёл. Audit layout probe охватывает light/dark/graphite и
760×540/900×900/1440×900; построение widgets не равно UX acceptance.

Промежуточное ограничение до исправления observer: расширенная GUI suite дала 15 PASS и
2 FAIL / 103,00 s: native ZIP reopening и второй GUI process с package reopening
превышали исходный 15 s deadline. Повторные отрицательные результаты сохранены.
Phase timestamps показывают задержку startup/event delivery до 11–14 s при
простаивающих worker threads; faulthandler указывает на Tk update/mainloop.
Причина UNKNOWN; не установлено, совпадает ли она с исторической нестабильностью
R2. Новый Tcl pathname callback defect при этом отдельно воспроизведён RED и
проверен GREEN на real native dialogs. На том промежуточном этапе это не являлось полным GREEN всего F01.
Deadlines и исходные acceptance criteria не увеличены/не ослаблены. Native driver
ожидает mapped dialog/local grab, передаёт корректные root coordinates и проверяет
mapped button; callback assertions попадают в strict diagnostics.
Промежуточно, до успешной GUI регрессии в исходных deadlines и самостоятельной проверки владельцем, A6.4-R1
оставался BLOCKED по приёмке. Эта запись не исправляет исторические timeout FAIL.

На implementation `63cc07f7bda7271b56d35fcb8c5cbb7231c47993` создан новый
`a6-4-r1-demo-63cc07f-390242`: 4 EMBEDDED, 0 EXTERNAL, 0 MISSING. ZIP SHA-256
`1e072f02b1775a31b4c277d39ecf0b92876804e3d0fc7b9df5e33124daaa97c9`.
GUI workflow prepare/build/verify завершён; Integrity MATCHED, Completeness COMPLETE,
Provenance CONSISTENT, Authenticity UNVERIFIED; A3 derived/primary MATCHED.
Candidate/execution 2859973 сохраняются, implementation/preparation — 63cc07f.
Это demonstration, не полный аудит и не новая приёмка A5.
В отдельно открытом GUI process два actual native file chooser gestures по
owner ZIP прошли без callback exception, grants не добавлялись, bytes не менялись.
Это функциональное наблюдение в capture workflow, не замена FAIL 15 s regression.

Визуальная сверка обнаружила лишнюю подсказку COMPLETE.json из общего обхода AST
triples: каталог теперь читает именно таблицу label/filename/role в A4 add_report,
с exact-set regression assertion. Расширенный ввод IDs скрыт отдельно от checkbox
списка; generated roles получили русские описания. Dependency Listbox применяет
существующие palette roles с корректным возвратом system цветов; новые темы не
добавлены. Double-click пустой области не открывает ранее выбранный package root;
контекстное меню PACKAGE_ROOT открывает вложенный индекс вместо поиска plan.json.
Короткая проверка этих уточнений — 15 PASS, 4 deselected / 3,48 s.

Завершающие guards R1: все operational refusals идут в заметную inline диагностику;
status bar содержит одну краткую причину, полный список/traceback остаётся в details.
Новый verification target очищает также прежнюю inline ошибку. Закреплённая строка
получает selection/focus/see по одной identity, включая item вне видимой части
таблицы. Финальный короткий набор — 19 PASS, 4 deselected / 2,98 s; исключённые
GUI scenarios учитываются отдельно, их отсутствие не обозначает PASS.

На GUI implementation `c9f5ca41a17de36126527a6527aa84b3b0cad58e` smoke PASS.
Отдельная GUI regression дала 6 PASS и 1 FAIL / 59,77 s; FAIL был в новом test driver:
параллельные delayed retries directory chooser продолжались после его принятия и
корректно выявлялись strict callback diagnostics. Driver исправлен одной цепочкой,
revision binding и cleanup на owner destroy. Исходный отрицательный log сохранён.
После исправления тот же полный wizard criterion — 1 PASS / 25,14 s при прежнем
30 s deadline. Native file/directory/owner-close tests — 2 PASS / 4,99 s при прежнем
8 s deadline. Это не исправление/переклассификация исторических timeout FAIL.
Успешные GUI cases включают Audit light/dark/graphite × 760×540/900×900/1440×900,
popup click-release-select/readonly/modal и существующие interaction safeguards.
На промежуточном test/docs snapshot `53cd820` два исходных 15 s reopening tests повторно
не исполнялись (на этом snapshot NOT_RUN); их предыдущие FAIL и UNKNOWN cause остаются блокером
полной приёмки до воспроизводимого GREEN и решения владельца.

Дополнительная точечная проверка F07/F11: шаг 4 содержит readonly просмотр именно
сохранённого immutable plan; build confirmation раскрывает его sources/bindings.
При открытии другого каталога прежняя summary немедленно очищается, до завершения
чтения показывается запрошенный directory, а не старый package. Audit устанавливает
row selection до фиксации menu revision; повторный queued TreeviewSelect той же
identity не инвалидирует подтверждение. Empty context click очищает selection.
Действующие revision/row-directory guards не ослаблены; другие table views сохраняют
прежнее поведение optional callback. Actual native targets, driver cleanup,
правый клик Audit root/empty area и полный wizard с readonly plan — 4 PASS / 33,22 s.

### Итог проверок A6.4-R1

Два reopening tests повторно дали FAIL на GUI implementation
`9332e2d` (2 FAIL / 51,80 s); предыдущие логи/JSON/XML сохранены.
В test observer выявлено неограниченное опустошение очереди через `root.update()`.
Ожидание теперь обрабатывает по одному Tk event через
`dooneevent(ALL_EVENTS | DONT_WAIT)` с проверкой predicate между событиями.
Это изменение только observer: сохранены assertions реальных widgets, package
bytes/source bindings и прежние deadlines 8/15/30 s. В reopen observer дополнительно
дожидается завершения initialization dispatcher, а не только settings load.
Synthetic непрерывно занятая Tk queue проверяет возврат при readiness; два исходных
reopening scenarios вместе с этим test — 3 PASS / 13,39 s. Это не устанавливает
причину исторических timeout R2: для них причина остаётся UNKNOWN.

Консолидированный набор R1: **33 PASS / 27,91 s**, без skipped, failures и errors.
Включены [Audit integration tests](../tests/test_dev_console_audit_refinement.py),
package service tests, native dialogs, полный widget wizard, Audit 3 themes ×
3 sizes, существующие popup/readonly/keyboard safeguards. Production GUI соответствует
`9332e2d`; последующее исправление observer не меняет A2–A4 или runtime.
Технический блокер двух reopening tests снят; пользовательская приёмка R1 ещё
**NOT_RUN** и требует отдельного решения владельца. A6.5 не начат.

| Finding | Результат в проверенной области | Основное подтверждение |
| --- | --- | --- |
| F01 | PASS: Tcl/native/destroyed/unknown targets; повторный native ZIP выбор | real native + reopening + strict callback tests |
| F02 | PASS: пять каталогов — PACKAGE_ROOT; malformed/unsupported/partial различаются | read-only classification и nested index test |
| F03 | PASS: четыре отдельных шага, Back/Next, prepare/build | полный synthetic widget workflow |
| F04 | PASS: пустое обязательное поле блокирует dialog prepare | baseline RED, widget error и structural tests |
| F05 | PASS: exact A4 roles, без молчаливого выбора | exact-set assertion и выбор checkbox widgets |
| F06 | PASS: единый draft, pending JSON требует Apply/Discard | baseline RED и widget workflow |
| F07 | PASS: shared confirmations, cancel, readonly stored plan, bindings | modal/native + immutable sources + full workflow |
| F08 | PASS scoped: текущие themes/sizes, scroll и верхние actions | Audit layout probe и factual screenshots |
| F09 | PASS: inline причина, bounded status, полный details | error-channel tests и compact screenshot |
| F10 | PASS scoped: wheel routing, вложенный Text без двойного scroll | native wheel test и семь views |
| F11 | PASS: fresh row/summary, pin/see, exact context и ошибки чтения | selection tests, actual context gestures, package screenshot |
| F12 | PASS: declarations отдельно от grants, target reset, exact fingerprint | baseline RED, source permission/target tests и workflow |

PASS здесь относится к указанным автоматизированным/synthetic/read-only проверкам,
не к независимому аудиту или окончательной A6.5. Owner checklist остаётся обязательным.
Реализация: [Audit views](../scripts/dev_console/audit_views.py),
[package adapter](../scripts/dev_console/packaging.py),
[safe widget events](../scripts/dev_console/widget_events.py).

Локальный итоговый реестр и галерея: `README.md`, `RESULTS-08306b5.json` и
`SCREENSHOTS.json` в указанном R1 evidence directory. Галерея содержит девять
actual screenshots: список packages, все четыре шага, compact confirmation,
dependencies, четыре verification dimensions и ошибка обязательного поля.
Palette/неизменённые views сняты на ad637dd; финальные list/step4/error —
`08306b5-q2-*` на чистом 08306b5, GUI code 9332e2d. Перед capture обработаны
Configure/Expose и проверены фактическая ширина scroll contents/видимость selection.
Ранние незавершённые captures сохранены отдельно и не считаются UI verdict.

Отклонения/границы: compact layout использует vertical scroll; вторичные copy/details
actions при длинной summary могут требовать scroll также в wide mode. Primary
prepare/build/verify доступны сверху. Количество records ограничено page_limit,
индекс не является integrity verification. Stored observation не становится текущим
после reopening. Закрытие во время packaging может дать partial; detached packaging
не гарантируется. Это сохранённые границы A4, не новая автоматизация resume/retry.
Runtime и backend A2–A4, profiles, historical Evidence и release roadmap не изменены.

Самостоятельный старт владельцем:

```bash
cd /home/vanko/Projects/ANIMA
.venv/bin/python -B -m scripts.dev_console
```

Короткий owner checklist: дважды открыть owner ZIP через native dialog после нового
GUI process; пройти четыре шага нового draft с конкретным report и checkbox roles;
проверить пустое обязательное поле, Apply/Discard JSON и readonly immutable plan;
отменить confirmation, затем отдельно prepare/build нового уникального ID; сверить
выделенную строку и summary; verify без grants и с одним необходимым allow-run;
сменить ZIP и проверить очистку grants/raw/result; проверить wheel/context menu
и reopening со stored (не текущим) observation. Пользовательский R1 run — NOT_RUN.


## A7 — автоматизированный workflow: проект A7.0

### Статус, метод и граница исследования

A7.0 — **ARCHITECTURE_REVIEW / PROPOSED**, 30 ноября 2026 года. Утверждённый
владельцем целевой сценарий: подготовленное Codex задание → одно подтверждение
владельца → самостоятельные испытания → технический отчёт → краткая сводка →
локальный пакет и техническая проверка. После подтверждения штатная цепочка не
требует ручного переноса SHA, ролей, paths или reproduction instructions.
Архитектура ниже представлена для утверждения; это не реализованный CLI.
На момент A7.0: A7.1–A7.5 **NOT_IMPLEMENTED / NOT_RUN**. Последующая реализация
A7.1/A7.2 описана отдельно ниже; A7.3–A7.5 и A6.5 не завершены.

Исследован чистый HEAD `2eecaecdb1ea53ecfc9cb63a5bd807b45f0406ad` ветки
`work/v02-development-infrastructure`. A0–A5 и A6.0–A6.3-R2.1 приняты в ранее
указанных областях. A6.4-R1 реализован, пользовательская приёмка **PAUSED** по
сообщению владельца в задании A7.0; это изменение цели, не новый FAIL или PASS.
Исторические результаты и UNKNOWN причины timeout сохраняются.

Метод: статическое чтение A2–A4, GUI adapters, A5 owner orchestration и targeted
тестов; чтение только выбранных локальных records. Испытания ANIMA, сборки пакетов
и повторная нормализация исторических запусков в A7.0 не выполнялись. Изучены
[roadmap](roadmap.md), [A5.3](TESTING/Infrastructure_A5_3.md) и ограничения A6.
Release roadmap не меняется: A7 — инфраструктура разработки, не обязательство
включения runtime-функции в следующий выпуск.

Термины инвентаризации: **IMPLEMENTED** — механизм существует; **PARTIAL** —
реализована часть целевого сценария; **MISSING** — общего механизма нет;
**UNSUPPORTED** — операция явно вне действующего контракта. Эти метки не заменяют
приёмку или независимый аудит.

### Инвентаризация существующих механизмов

Точные схемы, CLI и семантика остаются в разделах A2–A4 выше. Таблица указывает
возможность композиции, не вводит параллельную validation или Evidence Registry.

| Операция и статус | Контракт и источник | Автоматический вызов, persistent records и reopening | Ошибки, ограничения и существующие tests |
| --- | --- | --- | --- |
| Test plan — IMPLEMENTED | `anima.dev-run/1`, `prepare --documentation` или `--plan`; plan содержит criteria/outcomes, inputs, SHA/tree, argv, timeouts | `dev_runner.prepare`; exclusive run directory, immutable `plan.json`/checksum, lifecycle v2; повторное открытие через load/status | Clean checkout; зарегистрированный run_id нельзя переиспользовать; только documentation catalogue и явные custom plans. `test_prepare_immutable_and_refuse_reuse`, `test_validation_and_paths` в [runner tests](../tests/test_dev_runner.py) |
| Execution/provenance — IMPLEMENTED | `dev_runner.execute`; plan, checkout до/после каждого шага, gated launch | CLI `run`, собственная process group, streaming stdout/stderr; state/events/start/result/environment/terminal, lifecycle `anima.dev-lifecycle/2` | Exit CLI 0 означает COMPLETED, не test PASS; CPU/RAM/disk ceilings UNSUPPORTED, UNKNOWN ownership не устраняется догадкой. `test_negative_vs_unexpected`, timeout/signal/provenance tests и [A5-R1](TESTING/Infrastructure_A5_R1.md) |
| Status/reconciliation — IMPLEMENTED; автоматическое resume испытания — UNSUPPORTED | Строгий state validator; reconcile под A2 lock, identity и journal | Status только читает saved state; reconcile добавляет observations, может восстановить terminal/state или INTERRUPTED; перезапуск GUI использует records | RUNNING не доказывает живость; reconcile не запускает A3 автоматически; legacy records не приобретают gate v2. R04–R08 [A5 методики](TESTING/Infrastructure_A5_1.md), lifecycle tests |
| Automatic A3 — IMPLEMENTED; гарантированная доставка после любой аварии — PARTIAL | `execute` вызывает `dev_report.automatic` после освобождения run lock | `anima.dev-validation/1`, normalization 1/2; `receipt.json`, `report.md`, `COMPLETE.json`; namespace по normalization/source fingerprint | Reporter failure записывается отдельно в reporting-errors, execution не меняется; гибель wrapper до вызова A3 требует отдельного действия. `test_automatic_failure_does_not_change_execution` в [A3 tests](../tests/test_dev_report.py) |
| A3 check/recovery — IMPLEMENTED с ограничениями | `generate(check=True, version=...)`; источники — scoped inventory run, COMPLETE и canonical bytes | Идентичная генерация идемпотентна; изменившиеся sources/version создают другой derived path; explicit recover-partial сохраняет исходный каталог | Lock busy/меняющиеся sources — отказ; check относится к текущим sources, не произвольному старому fingerprint. CLI выбирает normalization по lifecycle; выбранный partial recovery в GUI отключён. Version/change/recovery/active-lock tests A3 |
| Producer normalization — IMPLEMENTED для generic/pytest-junit; прочие adapters — UNSUPPORTED | `ADAPTERS`, JUnit и saved producer/outcome | Counts, cases, suite/case duration, required tests, collection errors; source references в receipt | Generic не выводит PASS; JUnit skip/failure messages не переносятся в normalized cases; raw artifact сохраняется. `test_junit_outcomes`, `test_required_missing_or_skipped`, `test_unsupported_producer` |
| A4 spec → immutable plan — IMPLEMENTED; профиль комплектации — MISSING | `prepare(spec, root)`, `anima.dev-package-plan/1`; explicit materials/report_selections, required_roles, reproduction, snapshots | A4 add_report добавляет receipt/report/COMPLETE/execution-plan и зависимости; создаёт plan/checksum, exclusive package_id | Роли, candidate и reproduction сейчас задаёт вызывающий; prepare читает и хеширует выбранные источники, проверяет A3 relationship без verify allow-flags. `test_real_a3_schema_and_multiple_snapshots`, `test_partial_a3_report_not_selected` в [A4 tests](../tests/test_dev_package.py) |
| Evidence Registry — IMPLEMENTED | `anima.evidence-registry/1`, A4 materials/reports и generated roles | Manifest/index, EMBEDDED/EXTERNAL/MISSING, bytes/hash/dependencies, source bindings; включается в documentary/ZIP | EXTERNAL не означает доступность аудитору; отсутствующие metadata не восстанавливаются. Historical/external/missing tests A4 |
| Build/rebuild — IMPLEMENTED; продолжение partial — UNSUPPORTED | `dev_package.build`, plan/tool/runtime binding | documentary, fixed ZIP profile, BUILD_COMPLETE; тот же plan+inputs+tool/Python даёт те же bytes, существующее содержимое проверяется | Build lock; изменения inputs/tool/runtime дают отказ; partial сохраняется, нужен новый согласованный package identity. `test_correct_deterministic_package`, `test_plan_immutability_partial_and_overwrite` |
| Verify — IMPLEMENTED; общий persistent verification envelope — PARTIAL | `anima.package-verification/1`; directory/ZIP, exact allow-source/allow-run | A4 CLI возвращает JSON и exit 0/3/2; GUI [packaging.verify](../scripts/dev_console/packaging.py) дополнительно сохраняет XDG observation; A5 workflow сохраняет verification.json | Без grants проверяет внутренние bytes, внешние связи UNVERIFIED/PARTIAL; Authenticity всегда UNVERIFIED. Stored observation не текущая проверка. External, source-mismatch, portability tests A4 |
| Owner orchestration — PARTIAL | [accept_dev_infra.owner_prepare/owner_package](../scripts/accept_dev_infra.py), `anima.a5.2-workflow/1` | Run-owner shell: A2 → A3 check → spec/prepare/build/verify; workflow-plan/checksums/log/verification отдельно от run; nohup использован в A5.2 | Фиксирован один documentation run, кандидат приравнивается snapshot этого специального профиля; `set -e`/check=True останавливает non-COMPLETED execution, diagnostic A3 и отрицательную verification; обычный test FAIL при authoritative COMPLETED сам по себе цепочку не обрывает. Нет общего resume journal. Не общий workflow engine |
| GUI — IMPLEMENTED для ручных A2–A4 операций; единый approved workflow — MISSING | [execution](../scripts/dev_console/execution.py), [reporting](../scripts/dev_console/reporting.py), [packaging](../scripts/dev_console/packaging.py) | Detached A2; независимые selections/revisions; bounded history/report/package index; ручной Audit wizard | Dispatcher — daemon threads внутри GUI, не автономная упаковка; закрытие может оставить partial. [A6 integration tests](../tests/test_dev_console_packaging.py), [R1 tests](../tests/test_dev_console_audit_refinement.py) |
| Owner result summary — PARTIAL | A3 Markdown/receipt и GUI presentation | Есть per-step counts и structured views; отдельного сохраняемого краткого результата всей цепочки нет | Нет объединённой готовности package/next actions; нельзя суммировать пересекающиеся tests. [Report explorer tests](../tests/test_dev_console_reporting.py) |
| Cancel/publication — UNSUPPORTED | Нет публичного cooperative cancel contract A2; public metadata A4 — только allowlist projection | Нет разрешения публикации, отправки или автоматической доставки | Signal handling runner не публичный cancel API; hash не authenticity. Предложение cancel в A6 остаётся отдельно |

Read-only сверка выбранных Evidence на исходном HEAD A7.0:

| Run | Saved execution SHA | Normalization / stored результат |
| --- | --- | --- |
| `a2-owner-c60e35a` | `c60e35ade56aa78d788818e1d3d8e2f21d579ee2` | 1; COMPLETED, authoritative CONSISTENT, 27 passed |
| `a3-auto-30f0a56` | `30f0a56b91c6f0d15df587dd7b381ed02ed9a2b4` | 1; COMPLETED, authoritative CONSISTENT, 27 passed |
| `a5-2-owner-9933ab6-f20c9d5c` | `9933ab66765e5677cde4e82b50f64a2c9a334df5` | 2; COMPLETED, authoritative CONSISTENT, 27 passed |
| `r2-1-consolidated-2859973-4290a7-headless` | `285997315d29a0ddd80545a911a1f1c8777ce445` | 2; COMPLETED, authoritative CONSISTENT, 36 passed |

Источники — только `~/ANIMA-Evidence/runs/<run_id>/plan.json`, state/lifecycle и
соответствующие reports. Во всех четырёх receipt planned/attempted/completed =
1/1/1; hashes и sizes receipt/Markdown совпали с локальным COMPLETE. Это проверка
**derived bytes** и чтение сохранённых выводов, не новая A3 source verification,
не повторное pytest и не перенос результатов на A7 candidate.
A5.2 `workflow-plan.json` в зарегистрированном workflow root имеет SHA-256
`0f58bcf37a9b5a87d7779f4965cfcb269d3ce555932ff451fbcf15d6d054e69e`;
`verification.json` — `644129cae3dbe8d9ca132eff9a21e619eed610e0b83556090a015289cd1cf4f5`.
Они подтверждают конкретную сохранённую цепочку, не универсальность orchestration.
Owner package `a6-4-owner-demo-01` связывает candidate/execution 2859973, содержит
три report files и execution plan, required roles validation-receipt,
technical-report, report-completion; reproduction записано как «Проверка ранее
сформированного A3 report». Этого текста нельзя выдавать за полную инструкцию
воспроизведения испытания. Исходники и пакеты не изменены; полный Evidence root
не инвентаризировался и не хешировался.

### Gap analysis и выбор архитектуры

Недостаёт одного утверждаемого задания, декларативного профиля, общей durable
связи этапов, обработки отрицательного пути, persisted summary и verification
observation вне GUI. Имеющиеся поля и форматы достаточны для A4 spec: менять A4
schema для первой версии A7 оснований нет. Новый слой отвечает за выбор и порядок,
A2 — за исполнение/ownership, A3 — за normalization, A4 — за Registry/build/verify.

| Вариант | Сложность / надёжность | Совместимость и воспроизводимость | Решение |
| --- | --- | --- | --- |
| Продолжить shell owner workflow | Мало начального кода; exit-based short circuit, слабая диагностика crash windows/отрицательных результатов | Привязан к A5 и текущему checkout; универсализация станет новым неявным протоколом | Сохранить историческую reproduction convenience; не расширять в общий engine |
| Post-processing terminal records | Удобно для старых завершённых runs; требует отдельно доставлять событие, approval и обрабатывать lost notifications | Terminal сам не содержит scope/required roles/access; запуск sweep/watch не решает approval | Предусмотреть явный режим attach completed runs в coordinator; без watcher/автосканирования |
| Добавить упаковку в A2/A3 hooks | Небольшой happy path, но crash wrapper теряет весь tail, ошибки этапов связаны с runner | Расширяет принятые contracts, осложняет locks и compatibility | Не выбирать; существующий automatic A3 остаётся, нового A4 hook нет |
| Конечный локальный workflow coordinator | Умеренный новый orchestration ledger, один последовательный процесс на подтверждённый workflow | Прямая композиция A2–A4, stable bindings; отдельные ошибки/recovery, можно вызвать без Tk | Предлагаемый вариант; stdlib, без daemon/scheduler/БД |

Минимально полезный A7: один заранее подготовленный A2 run, один профиль и пакет;
после одной approval запись проходит всю цепочку без технического ввода владельца.
Формат может содержать конечный явный список runs; поддержка нескольких runs
требует соответствующих A7.2 integration tests, не discovery по всему хранилищу.
Реальные execution snapshots допускаются разные, candidate всегда явно задан.

```mermaid
flowchart LR
    P[Подготовленное задание и профиль] --> C[Подтверждение владельца]
    C --> W[Автономный coordinator]
    W --> R[A2: исполнение и primary records]
    R --> T[A3: receipt и report]
    T --> S[Краткая сводка]
    T --> Q[Детерминированный A4 spec]
    Q --> B[A4: prepare и build]
    B --> V[A4: verify и observation]
    S --> U[Результат владельцу]
    V --> U
```

### Предлагаемый Audit Package Profile v1 — NOT_IMPLEMENTED

Профиль — reusable декларация комплектации, не A4 plan и не разрешение на доступ.
Предлагаемая версия `anima.audit-package-profile/1`; хранение по умолчанию локально
вне Git/Evidence runs. В Git в A7.1 допускаются лишь безопасные generic templates
без пользовательских путей и первичных данных. Canonical JSON: UTF-8, фиксированная
версия сериализации, sort keys, LF, finite numbers, ordered arrays. Неизвестные
поля/версии, duplicate keys/IDs, небезопасные paths и неразрешённые selectors — отказ.

| Поле профиля | Минимальный контракт и разрешение данных |
| --- | --- |
| `schema`, `profile_id`, `revision` | Versioned immutable content; SHA-256 bytes, изменение требует новой revision |
| `purpose`, `scope` | Непустые русскоязычные назначение и область; не техническое задание независимому аудитору |
| `candidate_binding` | V1 только explicit SHA из workflow task; никакого default HEAD, latest run или inferred execution SHA |
| `run_rules` | Явные logical run refs задания, ожидаемые stage/plan checksum, необходимые steps и producer schemas; никаких glob/latest успешного run |
| `report_rules` | Для нового run — текущий complete report по стабильному source manifest и объявленной normalization policy; для attach — точный directory, normalization, COMPLETE/receipt hash; partial запрещён как completed selection |
| `required_roles` | Явный непустой набор ролей A4: например execution-plan, validation-receipt, technical-report, report-completion плюс нужные generated/document roles; утверждается в задании, не выбирается GUI молча |
| `additional_materials` | Стабильные IDs, role, source ref, format/version, producer, snapshot refs, dependencies, required; никаких guessed metadata или исключения FAIL |
| `inclusion` | Явный EMBEDDED/EXTERNAL для каждого selector; MISSING — регистрация отсутствующего, а не подмена original; compact limits A4 сохраняются |
| `reproduction` | Проверенная инструкция/документ с hash; допускаются только ограниченные подстановки известных task/run refs, без shell evaluation. Для повторного испытания указывается prepare с новым ID; завершённый run нельзя запустить повторно. Неизвестные команды отмечаются отсутствующими |
| `missing_policy` | V1 `record-and-continue-if-A4-valid`; обязательный MISSING/role не маскируется. Если spec невозможно валидировать — packaging BLOCKED с причиной, summary сохраняется |
| `access_requests` | Явные файлы и runs, необходимые prepare/build/verify; профиль только запрашивает, разрешения выдаёт approval с точными bindings |

В workflow task после подстановки refs разрешённый профиль становится **resolved
profile**: фактические package ID/root, candidate, пути, hashes известных входов,
список run/report refs, required roles и reproduction фиксируются до запуска.
Поля A2 plan повторно не копируются: task хранит reference+checksum; preview
открывает plan для просмотра argv, preconditions, scope и timeouts.
Из A3 берутся фактические execution snapshot, producer/version, normalization,
source fingerprint, counts/criteria/diagnostics; bytes/hash outputs вычисляются
после их создания. Candidate, implementation, preparation, historical bindings
поставляет задание отдельно. Unknown execution SHA не заменяется candidate.

Детерминированный resolver A7.1 создаёт обычный A4 **spec** с `reports=[]` и exact
`report_selections`, а A4 prepare создаёт immutable plan/tool identity и Registry.
Не создавать параллельный registry или формат A4 report descriptors. A4 добавляет
зависимости receipt → plan, Markdown → receipt, COMPLETE → receipt/Markdown и
четыре фактические роли; A7 только объявляет требуемую комплектацию и проверяет
полученный plan против approval. Не использовать GUI AST role catalogue как
отдельный authority: contract A4 и его integration fixtures остаются источником.
Snapshot applicability исторических материалов требует отдельного основания.

Новый producer adapter, изменение A4 schema или A3 normalization не входят в
минимальный профиль. Есть существенное ограничение текущего A4 check_sources:
он вызывает A3 check с автоматическим выбором normalization по lifecycle и
сравнивает точный report path. Исторический default v1 без lifecycle и v2 с ним
поддерживаются; произвольно выбранная другая версия/старый fingerprint может
дать MISMATCH. V1 resolver обязан диагностировать это до prepare, не заменять
выбранный report последним и не заявлять совместимость без проверки.

### Workflow task, approval и локальные разрешения — NOT_IMPLEMENTED

Предлагаемый внешний контракт `anima.dev-workflow/1`, предполагаемый CLI namespace
`scripts.dev_workflow`; это проект, исполняемых команд A7 пока нет. Предлагаемые
операции: prepare/inspect/start/status/continue; continue возобновляет только
постобработку и требует явного владельческого действия. Ни одна операция не
осуществляет automatic retry или resume испытания.

Immutable task содержит workflow ID, название/цель, scope и criteria refs,
версию протокола; ссылки на A2 plans с hashes и repo/SHA/tree; resolved profile
с hash; tool/Python identity и ограничения; фиксированные output roots и package ID;
режим `execute-prepared` либо `attach-terminal` для каждого run; ресурсы/таймауты
механических этапов; строгую policy отрицательных/partial исходов. Формальные test
criteria остаются в A2 plan/producer, дополнения задаются ссылкой на утверждённую
методику. Coordinator не выполняет произвольный evaluator или научный adoption.

Approval хранится отдельно от task: task/profile/plan hashes, hash показанного
preview, локальная заявленная identity владельца, UTC, точные grants/output roots
и одноразовое разрешение execution. Это локальное подтверждение доверенного
инструмента, не криптографическое доказательство личности. До подтверждения
доступен inspect без start. Изменение task, candidate, inputs, selectors, scope,
permissions или tool policy требует новой approval. Изменение GUI selection/settings
инвалидирует ещё не использованное подтверждение; работающий workflow пользуется
сохранённой конфигурацией, а не изменяемыми GUI settings.

Для будущих outputs approval утверждает правило происхождения: точный run/plan,
normalization policy и ожидаемые роли/paths, но не выдуманный заранее checksum.
После A3 фиксируются реальные directory/fingerprint/COMPLETE hashes; после A4 —
plan/ZIP hashes. Непредусмотренный input или другой отчёт не добавляется молча.

Разрешение охватывает чтение выбранных repo/plan/inputs/документов, scoped records
утверждённых runs, создание новых output directories, A2 execution и производные
A3/summary/A4 внутри заданных roots. До approval не хешировать private extra files
только ради preview: показываются declarations; Codex может подготовить их hashes
в уже разрешённой ему области. A2 выполняет доверенный локальный argv и не является
sandbox. Разрешение A7 ограничивает действия coordinator, не права произвольного
producer code в ОС.

A4 allow-source/allow-run ограничивают **verify**, а не prepare/build: последние
читают sources и selected runs по spec. Поэтому coordinator до любого A4 вызова
проверяет каждый resolved input/output/ref против сохранённых grants, включая
A3 run directory и связанные inputs; затем передаёт verify только точные нужные
allow flags. Разрешение «всё ANIMA-Evidence» недопустимо. Для создаваемых run/report
допустимы только заранее утверждённые relative roles внутри эксклюзивного run,
проверяемые существующими path/symlink validators. Нет glob, обхода соседних runs
или получения разрешения из недоверенного manifest. Лишние grants показываются
отдельно, не расширяют spec. Потерянный/перемещённый source сохраняется UNAVAILABLE;
универсальная relocation не проектируется.

Все records локальные, с ограниченными правами; полного environment нет. Публикация,
GitHub assets, отправка аудитору и public projection требуют отдельного решения и
не являются этапом standard workflow. Authenticity остаётся UNVERIFIED; independent
verdict и adoption decision автоматизация не вычисляет.

### Coordinator: исполнение, records и восстановление — NOT_IMPLEMENTED

Предполагаемые модули stdlib: `scripts/dev_workflow.py` (CLI/координация),
`scripts/dev_workflow_profiles.py` (разрешение профиля), `scripts/dev_summary.py`
(производная сводка). Общие операции доступны headless, Tk imports отсутствуют.
A2–A4 вызываются их CLI через выбранный Python и argv без shell; read-only APIs
используются там, где CLI не позволяет выбрать конкретную normalization/report.
При несовместимом API/tool hash — BLOCKED, не собственная реализация validator.

Запуск workflow — отдельная session, stdin DEVNULL, stdout/stderr непосредственно
в локальные operation logs; нет GUI-owned pipe. Coordinator — конечный foreground
CLI, который можно отсоединить, а не resident service. A2 runner запускается
отдельным процессом/session с независимыми логами; смерть coordinator не даёт
права убивать или повторять workload. A7.2 обязан подтвердить процессную независимость
реальным kill/close test, одного Popen недостаточно. Ожидание child в самостоятельном
coordinator допустимо; GUI получает persistent observations через bounded tasks.

Предлагаемый root новых workflows: `~/ANIMA-Evidence/workflows/`, отдельный marker,
вне checkout, исторических каталогов и run directories. A3 inventory обходит run
рекурсивно, исключая только reports/reporting-errors: добавление workflow state,
summary или verification.json в primary run изменило бы fingerprint/validation.
Поэтому новые records хранятся отдельно; A4 packages — в принятом packages root.

Минимальный layout workflow: immutable task/profile/approval и их checksums;
append-only stage attempts/events; атомарный `state.json` как индекс; operation
logs; exact report bindings; versioned summary revisions; A4 spec и plan binding;
verification observations с target ZIP hash, dimensions и использованными grants;
completion record с hashes производных результатов. Переменные UTC/PID/host
observations отделены от canonical task/summary/spec. Известный tool identity —
source hash/Python; implementation/preparation Git SHA — отдельные bindings, не
замена execution snapshot. Ни checksum, ни completion не доказывает authenticity.

Lock workflow directory предотвращает два coordinator одного задания; A2/A3/A4
сохраняют свои locks. Не удерживать run lock при вызове reporter/reconcile и не
обходить package build lock. Run lock или сохранённый workflow state сами по себе
не доказывают живость процесса; ownership определяет только A2. Разные tasks не должны владеть одним новым run или
package ID: в A7.2 требуется атомарная reservation mapping и проверка конфликта
до execution; backend exclusivity остаётся последней защитой. Append-only records
каждого этапа имеют input digest, operation ID, intent и outcome; исключение или
exit code сохраняются отдельно от полученного backend result.

| Этап / окно сбоя | Возобновление и критерий безопасности |
| --- | --- |
| До dispatch | По approval и durable intent допускается ровно одна попытка A2 run; при изменившемся plan отказ |
| Intent записан, child acceptance неизвестен | Проверить фактические A2 records; PREPARED и отсутствие PID не доказывают отсутствия процесса. UNCERTAIN_DISPATCH, без автоматического повторного run; явная диагностика/решение владельца |
| Runner активен или workload ownership UNKNOWN | Сохранить stage WAITING/UNKNOWN; RUNNING из state не назвать ACTIVE. Reconcile только через A2 и заранее разрешённую recovery policy либо явное действие; при UNKNOWN execution не продолжать |
| Runner завершён, coordinator потерял ответ | Читать проверенные backend terminal/lifecycle records; не исполнять run снова. При terminal/state crash — поддерживаемый A2 reconcile. Reconciliation без terminal может дать диагностический A3, не authoritative final |
| A3 уже automatic, ответ потерян | Найти report для точных sources/version и проверить; повторный generate допустим только идемпотентно по контракту. Changing sources/busy не повод для tight retry; stage WAITING/BLOCKED |
| A3 partial | Сохранить bytes; обычная цепочка остановлена. Explicit continue с recover-partial только по A3, фиксирует новый recovery path; selected-partial GUI recovery не обходить |
| Spec сформирован, A4 prepare ответ потерян | Package ID детерминированно выделен до approval; проверить plan/checksum и связь с сохранённым spec/resolved inputs. При точном совпадении использовать тот же plan, не prepare второй ID |
| A4 build ответ потерян | Проверить BUILD_COMPLETE, plan, documentary и ZIP; идентичный повторный build допустим по A4 при неизменных inputs/tool/Python. Наличие ZIP без completion не означает ready |
| A4 partial | Никакой автоматической очистки/дописывания. Partial сохраняется; новый ID и новое согласование, связь с прежней попыткой в ledger |
| Verify ответ потерян | Повторный verify как новое observation с тем же exact target/grants допустим; прежние observations не переписываются. Публикуется только привязанный к ZIP hash результат |
| Completion/state publication crash | Проверить полный outcome manifest, восстановить индекс из ledger без повторения completed execution; недописанное событие сохранить как диагностическое, не молча truncate |

Идемпотентность здесь не означает безусловное повторение операции: A2 execution
одноразов, A4 prepare создаёт ID эксклюзивно, generate/build допускаются повторно
только в пределах их byte equality contracts, verify сохраняет новое observation.
Детерминированный package ID задаётся в task заранее; менять его после сбоя без
нового согласования запрещено.

State workflow описывает доставку этапов (PREPARED, APPROVED, RUNNING, WAITING,
BLOCKED, COMPLETED), а per-stage outcome различает pending/active/complete/error/
unknown/skipped. Это **предлагаемые** enums A7, не новые states A2. COMPLETED workflow
означает, что заявленные deliverables получены, даже если tests FAIL или technical
verification отрицательна. Отдельно показываются execution, criterion, reporting,
summary, packaging и verification; общий зелёный PASS из них не выводится.
Не обещается exactly-once исполнение при произвольной потере питания; гарантируются
backend refusal повторного execution, отсутствие автоматического retry и сохранение
неопределённости. Нет скрытого sweep scheduler или автоматического рестарта процесса
после перезагрузки; пользователь явно открывает/продолжает сохранённый workflow.

### Отрицательные, неполные и диагностические результаты

| Вход / событие | Сводка и постобработка |
| --- | --- |
| COMPLETED + pytest FAIL | A3 counts/criterion FAIL первыми; пакет строится со всеми отрицательными материалами, verification не изменяет test result |
| Execution FAILED/BLOCKED/INTERRUPTED | Сохранить A2 status/reason и неполные шаги; A3 complete diagnostic receipt допустим как материал. Доступность упаковки определяется A4 validity, не желательностью результата |
| RUNNING/UNKNOWN ownership | Нет authoritative final, нет заявления испытание завершено; диагностические deliverables только из стабильных sources, workflow остаётся WAITING/BLOCKED |
| SKIPPED testcase/step | Различать testcase skipped и неисполненный dependency step; required skipped не PASS, reasons только если присутствуют в источнике |
| Missing/изменённый artifact | Явные missing/validation issues, недостоверные counts не преподносятся как подтверждённые; A3/summary сохраняют ограничение |
| A3 generation error/unsupported input | Execution неизменен, reporting ERROR. Краткое workflow notice с source/error refs и unknown metrics доступно; это не A3 summary/receipt. Профиль может сформировать A4 diagnostic package из заранее выбранных доступных primary records и MISSING report-role; не подделывать receipt |
| Partial/corrupt A3 COMPLETE | Не передавать как завершённый report selection; первичные файлы можно включить только как явно обозначенные diagnostic materials по профилю |
| Partial package/build error | Summary уже доступна; packaging PARTIAL/ERROR, artifact refs на сохранённую попытку, ready ZIP не заявлен |
| Verification FAILED/PARTIAL/UNVERIFIED | Сохранить все dimensions/findings, точные grants и target hash; пакет не называть полностью проверенным. Authenticity UNVERIFIED допустима как честный результат, не успешная аутентификация |

Если fallback spec невозможно составить без выдуманных данных, packaging BLOCKED;
обязательные роли не удаляются ради положительной комплектности. Наличие FAILED
испытания не обрывает цепочку по одному CLI exit code. Coordinator сначала сохраняет
records/backend outputs и различает CLI error, diagnostic return и test outcome.
Данные из конфликтующих sources не используются для «улучшения» результата.

### Краткая сводка v1 — NOT_IMPLEMENTED

Предлагаемый формат `anima.dev-summary/1`: canonical normalized summary object и
русскоязычный Markdown из него. Основной technical source — конкретный A3 receipt
`anima.dev-validation/1` normalization 1/2 с COMPLETE/source binding; workflow/profile
дают название, цель, scope, label групп и правила комплектности. Summary не новая
normalization и не receipt adapter. Исходные receipt и Markdown A3 не меняются.

Минимальные категории: workflow/run IDs; summary schema/renderer version;
receipt/COMPLETE hashes и exact report path/source fingerprint; original execution
snapshot; execution status/reason/duration; per-step producer, counts, criterion,
validation/trusted flag; formal criteria refs; missing/unsupported/unknown;
основные source issue codes и ссылки на logs/artifacts; reporting status;
отдельный delivery overlay package/verification refs; необходимые действия.
Adoption и independent verdict — отдельные поля «Не вычисляется», не общий итог.

Counts берутся из `steps[].normalized.counts`, duration — из соответствующего
сохранённого run/step/case/suite, с явной единицей и происхождением. Эти длительности
не взаимозаменяемы. Suite durations могут быть вложенными; их не суммировать в
wall time. Counts верхнего уровня A3 planned/attempted/completed — **шаги**, не
тесты. Формальные критерии выводятся из сохранённых original/normalized outcome и
required_tests; отсутствие критерия generic сохраняет UNKNOWN. Test cases FAIL,
collection errors, inconsistent/missing и required skipped выводятся перед PASS.
Не подтверждённые authoritative/trusted данные отмечаются диагностическими.

Группы v1 — только явное отображение на конкретные run/step refs, без скрытой
интерпретации labels. Counts разных steps/runs по умолчанию не суммируются: те же
case identities могут повторяться. Внутри группы допускаются только counts одного
подтверждённого набора; aggregate требует отдельно объявленного disjoint основания
и целевых tests, иначе отсутствует. Automatic tests, owner checks, experiments и
independent reports — отдельные категории; численный общий «процент успеха» из них
не вычисляется. Метрики ресурсов/экономии Codex не выводятся без фактических данных.

Normalized JUnit cases сейчас не содержат failure/skip message. Summary выводит
доступные issue/outcome/reason и ссылку на зарегистрированный JUnit, а неизвестную
причину пишет UNKNOWN. Не извлекать новые метрики/причины эвристически и не расширять
A3 в A7.0. Глубокая интерпретация экспериментальных результатов вне scope.

Первичная summary публикуется сразу после A3, **до** package prepare. Она неизменна
и полезна при любом исходе упаковки. После build/verify создаётся отдельная delivery
revision с ссылкой на исходную summary и verification observation; старые bytes
не заменяются. Хранение в workflow directory, не primary run. Детерминированный
payload не включает generation time; локальная envelope хранит время observation.
Одинаковые receipt/profile/delivery refs и renderer version дают одинаковые JSON и
Markdown. Partial summary обнаруживается completion listing с hashes; explicit
recovery сохраняет прежние файлы. GUI читает тот же объект, не считает показатели
заново; подробности A3 и первичные Evidence всегда доступны. LLM не используется.

### Development Console: будущая интеграция

Визуальная система и ручной мастер сохраняются. GUI выбирает подготовленное
задание, показывает реальные scope/argv/criteria, candidate и все snapshots,
package profile, read/write/access scope, отрицательные/partial policies; подтверждает
конкретные hashes и запускает автономный coordinator. Не семь последовательных
форм. Текущий wizard остаётся дополнительным режимом нестандартной комплектации.

| Раздел | Предлагаемое изменение A7.4 |
| --- | --- |
| Обзор | Prepared/active workflows и последние delivery summaries; готовность summary/report/package отдельно, без неподтверждённых глобальных метрик |
| Испытания | Открыть prepared task, проверить immutable run plans/resolved profile/permissions, одно подтверждение; текущий ручной plan path сохранён |
| Процессы | Per-stage execution/reporting/summary/packaging/verification; operation dispatch не acceptance; saved RUNNING не alive; без auto retry/reconcile |
| История | Workflow → exact runs/reports/packages; bounded индекс workflow root, неизвестные/partial записи видимы; selections/revisions независимы |
| Отчёты | Сначала owner summary, затем A3 technical view/source check; partial/negative видны, старые normalization 1/2 сохраняются |
| Аудит | Prepared profile/spec и готовый ZIP/hash/четыре dimensions; explicit grants уже в approval, дополнительные требуют отдельного согласия; ручной мастер доступен отдельно |

Coordinator не импортирует Tk; закрытие/повторное открытие Console лишь меняет
представление. Технический отказ не скрывается в status bar; показывается этап,
причина и допустимое следующее действие. Ни ошибку packaging, ни test FAIL нельзя
отобразить как ошибку execution другого run. Отправки аудитору нет.

### A7.1–A7.5: последовательность реализации

Все перечисленные файлы **предполагаемые**; A7.0 их не создаёт. Каждый этап требует
отдельного утверждённого задания. Внедрение summary обязательно в конечную цепочку,
хотя базовый coordinator A7.2 предшествует renderer A7.3.

| Этап / зависимости | Scope, контракты и предполагаемые модули | Observable criteria и короткие targeted tests | Integration, риски и пользовательская проверка |
| --- | --- | --- | --- |
| A7.1 Package Profiles; A2–A4 | `dev_workflow_profiles.py`, safe profile templates, `tests/test_dev_workflow_profiles.py`; schema/resolved refs → обычный A4 spec, без изменения A4 | Explicit candidate; exact report norm1/2 selection; required roles/dependencies, mixed snapshots, missing/external, reproduction refs; deterministic spec; unknown schema/duplicate IDs/unsafe refs отказ | Synthetic A3→profile→A4 prepare/build/verify; hashes primary неизменны. Риски default normalization и неполных metadata; owner утверждает минимальный профиль и fallback |
| A7.2 Automated Workflow; A7.1 | `dev_workflow.py`, tests; task/approval/ledger, detached start, exact access/reservations, A2→A3→spec→A4→verification observation; без summary renderer и daemon | Один approval, clean/dirty, conflicts/locks, negative/blocked/interrupted, no retry; crash перед/после dispatch/report/prepare/build/verify; повторный continue не запускает A2 и не создаёт дубль package | Реальный небольшой synthetic chain, kill coordinator/GUI с продолжающимся A2, повторное открытие/явное continue, partial сохраняется. Стандарт ещё не завершён до A7.3; риск uncertain dispatch и OS interruption |
| A7.3 Result Summary; A7.1/2 и A3 | `dev_summary.py`, tests; versioned canonical object/Markdown, delivery revisions, регистрация до упаковки | Positive/FAIL/collection error/skipped/UNKNOWN/generic/diagnostic, unknown metrics, overlapping groups не суммируются; deterministic bytes и no overwrite; summary при build/verify error | Synthetic A3 negative и неполные sources; postprocessing-only attach старых norm1/2; owner читает результат без JSON. Риски missing messages и неверной агрегации |
| A7.4 GUI Integration; A7.1–3 и принятая Console | Ограниченные service/views в `scripts/dev_console/`, dispatcher/presentation reuse; task preview/approval/progress/summary/delivery, ручной Audit сохранён | Exact task/grants/revision, stale callback, смена settings, UI reopen, bounded logs; нет скрытых операций при навигации, никакого нового дизайна | Полный widget path с реальными dialogs/confirmation, закрытие GUI во время run и получение готового результата после reopen. WM/focus риски из A6 сохраняются |
| A7.5 / A6.5 End-to-end Acceptance; A7.1–4 | Отдельная методика в TESTING и synthetic acceptance harness; новая matrix/receipts/package, без переноса исторических PASS | Полная цепочка и negative/crash/security/reproducibility matrix ниже; runtime/historical Evidence diff/hash invariants | Автоматическая integration acceptance плюс самостоятельный owner workflow и desktop проверки A6.5, отдельное решение владельца. Никакой подмены архитектурным или независимым аудитом |

### Критерии окончательной приёмки A7.5 / A6.5

До исполнения фиксируются implementation/method/execution snapshots, schemas,
expected outcomes и ресурсы; новая Evidence область не меняет старые матрицы.
Минимальная bounded программа:

1. Codex подготавливает task и resolved profile; владелец одним действием
   подтверждает scope/criteria/access. Без последующего ручного заполнения SHA,
   paths/roles/JSON/reproduction получены summary, A3 и package/verification.
2. GUI и Codex закрыты; самостоятельная цепочка реально завершается. После
   reopening видны exact task/run/report/package и separate stage outcomes.
3. Positive, test FAIL при COMPLETED, BLOCKED, INTERRUPTED, UNKNOWN identity,
   SKIPPED, missing/corrupt artifact и unsupported producer не дают ложного PASS;
   отрицательные/диагностические материалы сохраняются в пакете, где A4 допускает.
4. Reporter error не изменяет execution; summary/notice доступна до или независимо
   от packaging. Повреждённый/partial COMPLETE не становится finished report.
5. Fault injection на каждой durable границе; no duplicate execution/package,
   uncertain dispatch не повторяется; A2 recovery только по принятому контракту.
   Partial package/report сохраняется, ошибки доступа/locks явно видимы.
6. Concurrent starts и continue одного task исключены; конфликт двух tasks одного
   run/package выявляется. Изменённый approval/profile/plan/input/checkout отвергается.
7. Summary counts/units/groups соответствуют A3, нет overlap totals/выдуманных
   skipped reasons/adoption/audit verdict; same inputs/version дают те же bytes.
8. A4 directory/ZIP checks, deterministic rebuild на том же tool/Python, complete
   role registry и mixed snapshots; отрицательные verification dimensions видимы.
   Relocation/cross-Python reproducibility не обещаются.
9. Без exact grants нет внешних чтений ни на prepare/build, ни на verify;
   malicious manifest не даёт доступ, symlink/traversal/resource limits соблюдены.
   Explicit source verification отличается от internal integrity/Auth UNVERIFIED.
10. Primary records и исторические reports/archives неизменны; нормализации 1/2
    не переписываются, attach старого run не исполняет pytest повторно.
11. Сохранились manual wizard и действующие A6 workflows; доступность controls,
    keyboard/context menus, resize/themes и оставшиеся ручные A6.1 checks проверены
    владельцем в A6.5. Автоматический smoke не заменяет удобство и desktop focus.

Приёмка требует новой матрицы PASS/FAIL/BLOCKED/NOT_RUN/NOT_APPLICABLE с точными
Evidence refs, самостоятельного owner исполнения и отдельного решения владельца.
Технический COMPLETE/TECHNICAL_CHECKS_ONLY не означает принятие или независимый аудит.
Продолжительная матрица — автономный локальный процесс по правилам A1.

### Открытые решения и граница следующего задания

Рекомендуемые defaults: explicit candidate, один documentation run, exact report,
LOCAL_ONLY, package diagnostic fallback по утверждённым ролям, отсутствие automatic
execution retry/partial cleanup. Они предложены, а не уже реализованы.
Перед A7.1 владельцу требуется утвердить конкретный минимальный profile/scope,
required roles и проверенные reproduction materials; общий resolver не угадывает их.
Перед A7.2 — границу pre-approved reconcile/report recovery, перечень механических
stage timeouts/лимитов и допустимый attach режим. Дополнительные разрешения после
initial approval нужны только для непредусмотренного изменения scope/recovery;
штатный сценарий повторных технических форм не требует.

Cooperative cancellation остаётся отдельным незакрытым контрактом из A6:
run/plan/runner binding, stale request, execution lock, controlled termination,
identity UNKNOWN и fault tests требуют отдельного задания. A7 не реализует cancel
и не посылает сигналы по сохранённому PID/PGID. При аварии coordinator используются
существующие A2 ownership/reconcile гарантии; GUI закрытие не отменяет run.

Открытые технические риски: доверенный producer может менять разрешённые ему ОС
файлы; абсолютные paths ограничивают перенос; tool/Python binding блокирует старый
build; hashing большого выбранного run может быть длительным; interruption между
side effect и receipt требует осторожного восстановления. Это не повод для daemon,
БД, ослабления locks или подмены missing metadata. По результату A7.0 утверждаются
архитектура/план отдельным решением; реализация A7.1 не начинается автоматически.

Проверки документации A7.0: `tests/test_documentation.py` — **27 PASS / 7,34 s**;
`git diff --check`, `scripts/update_docs.py --check`, `scripts/check.sh` — PASS.
Изменены только этот регламент и два документационных входа; implementation,
GUI, release roadmap и исторические Evidence не менялись. Это проверка структуры
и согласованности документации, не исполнение/приёмка проектируемого workflow.
После документационного commit обязательные static checks повторяются на его SHA.


## A7.1 — Audit Package Profiles

### Статус и действующая граница

Реализован [stdlib resolver](../scripts/dev_workflow_profiles.py) и reusable template
[standard-regression/1](../config/development/standard-regression-1.json).
Исходная основа — `f71fbd3ebced76180bd15830080b924cbf4e5351`. Архитектура A7.0
принята за основу заданием владельца A7.1; конкретный контракт этого раздела
уточняет её для первой реализации. На момент A7.1 coordinator ещё не реализован;
его последующий контракт — в разделе A7.2 ниже. A7.3 summary, A7.4 GUI integration
и A7.5/A6.5 **не реализованы**. GUI и A2–A4 не изменяются.

Минимальный сценарий — один явно выбранный run и один package. Multi-run,
latest-success discovery, произвольные selectors/выражения/shell templates не
поддерживаются. Resolver не исполняет команды, не генерирует A3 report и не
вызывает A4 prepare/build/verify. Для структурной проверки spec используется
существующий A4 validate/add_report; последний проверяет A3 source relationship.
Это не альтернативный Registry или verifier.

### Schema профиля и immutable binding

`anima.audit-package-profile/1`, `profile_id=standard-regression`, `revision=1`.
Все поля обязательны; неизвестные поля/версии, duplicate JSON keys, duplicate IDs,
циклические/неопределённые зависимости и неподдерживаемые policies отвергаются.
Полный машиночитаемый пример — generic template по ссылке выше, без локальных
пользовательских paths, Evidence и current HEAD.

| Поле | Реализованное правило v1 |
| --- | --- |
| `schema`, `profile_id`, `revision` | Точная schema, A2 identifier, положительный int без bool |
| `purpose`, `scope`, `candidate_binding` | Только фиксированные bindings `task.purpose`, `task.scope`, `task.candidate`; это names, не вычисляемые expressions |
| `run_rules` | Ровно один объект `id`, `producers`; только generic/pytest-junit, явный набор без повторов |
| `report_rules` | `selection=task.report`, непустой набор normalizations 1/2 |
| `required_roles` | Сохраняет execution-plan, validation-receipt, technical-report, report-completion; можно явно добавить роли, включая отсутствующие |
| `additional_materials` | Объекты `id`, `selector`, `role`, `format`, nullable `format_version`, `producer`, boolean `required`, `dependencies` |
| Selectors | Ровно один `a3-sources` с logical run ref; `input` с exact task input ref. Нет glob, path expression или обхода Evidence root |
| `inclusion` | `default=EMBEDDED`, overrides только из `task.inclusion`; значения EMBEDDED/EXTERNAL, автоматического перехода в EXTERNAL нет |
| `reproduction` | Input ref, `substitutions=known-run-refs/1`; один reproduction selector обязателен |
| `missing_policy` | Только `record-and-continue-if-A4-valid` |
| `access_requests` | Точный набор объявленных `run:<ref>` / `input:<ref>`; не является grants |

Canonical serialization использует A3 canonical JSON: UTF-8, sorted keys, indent 2,
LF и один конечный newline, finite numbers, сохранённый порядок arrays.
`binding(profile)` возвращает profile_id/revision/SHA-256 **canonical bytes**.
Human-formatted template сначала канонизируется. `register_profile` сохраняет
canonical bytes в `<root>/<profile_id>/<revision>.json` эксклюзивно: одинаковые bytes
идемпотентны, другие bytes той же revision запрещены. Изменение требует новой
revision. `load_profile(path, expected=...)` проверяет и canonical binding, и bytes
зарегистрированного файла; даже изменение whitespace под прежним hash отвергается.
Registry конфигурации хранится вне ANIMA-Evidence, например в XDG config; наличие
файла профиля не заменяет approval владельца и не доказывает authenticity.

### Подготовленные inputs задания

Отдельный небольшой объект `anima.package-profile-inputs/1` — вход resolver,
**не** реализованный `anima.dev-workflow/1` coordinator. Строгая структура:

| Объект | Поля |
| --- | --- |
| Верхний уровень | `schema`, `package_id`, `purpose`, `scope`, `snapshots`, `run`, `report`, `inputs`, `inclusion`, `fallback_files` |
| `snapshots` | `candidate` — явный объект sha/basis; implementation/preparation/historical — отдельные arrays таких объектов; basis непустой, SHA полный. Execution сюда не вводится |
| `run` | `id` — logical ref из профиля, `run_id`, absolute canonical `directory`, `plan_sha256`, ожидаемый `stage` |
| Новый report | `mode=current`, объявленная `normalization` 1 либо 2; выбирается только canonical COMPLETE report текущих стабильных sources, без генерации |
| Attach report | `mode=exact`, normalization, точный directory, source_sha256 fingerprint, receipt_sha256, complete_sha256. Никакого выбора последнего report |
| `inputs` | Mapping refs в `path`, `bytes`, `sha256`, `snapshots`. Для доступного input expected bytes/hash обязательны; для заранее отсутствующего допустимы null. Snapshot refs должны быть зарегистрированы в task |
| `inclusion` | Mapping `primary:<relative source path>` или `input:<ref>` в EMBEDDED/EXTERNAL; неизвестный или неиспользованный override — отказ |
| `fallback_files` | Явный конечный список relative primary paths при недоступном current report, минимум plan.json/state.json; никакого обхода всего run для копирования |

Execution snapshot извлекается из проверенного A2 plan; plan/run_id/stage/checksum,
terminal state и A3 run/plan/execution_snapshot должны совпадать. Candidate никогда
не выводится из HEAD или execution SHA. Implementation/preparation/historical
сохраняются отдельно. `basis` — явное основание автора задания, не автоматически
проверенное доказательство научной применимости или independent audit.

Exact report должен находиться в этом run, namespace normalization и fingerprint
соответствуют directory и COMPLETE. `bind_report` получает bindings выбранного
report после grants; resolver сверяет их, A3 canonical bytes и source inventory.
A4 использует normalization 2 при lifecycle.json и 1 без него. Другой выбранный
normalization даёт `A4_NORMALIZATION_INCOMPATIBLE`, другой/устаревший fingerprint —
`A4_SOURCE_INCOMPATIBLE`; hashes — `REPORT_BINDING_MISMATCH`. Report не заменяется.
Legacy v1 и v2 проверены synthetic integration fixtures; неизвестные formats,
selected recovery destinations и невозможность A3 check остаются ограничениями.

### Access boundary и материализация

1. `selectors(profile, task)` — чистая декларация exact run/files; не вызывает
   stat/resolve/open/hash источников. `a3-sources` явно запрашивает scoped inventory
   одного run, а не всего Evidence. Future approval должен показывать эту policy.
2. `check_access(requested, grants)` требует точные arrays `runs`, `files`.
   Missing grants дают ACCESS_REQUIRED до любого filesystem access материалов.
   Избыточные grants возвращаются отдельно и не расширяют selectors. Root/home/
   ANIMA-Evidence и общий runs root не могут быть grants.
3. После доступа выполняются existing A2/A3/A4 path, checksum, lifecycle и report
   checks. Symlinks, traversal и неоднозначные paths отвергаются; RUNNING не
   используется как законченный run. Scoped inventory хешируется потоково A3.
4. `check_spec_access(spec, scope)` — отдельный чистый guard перед передачей A4;
   scope должен происходить из approval вызывающего, не из manifest. A4 prepare/build
   читают sources независимо от verify flags. EXTERNAL требует exact file grant,
   даже если primary файл находится внутри уже разрешённого run.

Объект grants передаёт вызывающий после разрешения владельца; durable approval,
проверка личности/отзывов/TOCTOU OS sandbox и scheduling не реализованы. Tool/config
files, явно открытые CLI аргументами, не являются произвольными private materials.
Resolver не читает extra grant sources. До каждого последующего A4 вызова coordinator
должен снова проверить task/profile/input identity и scope. Backend A4 повторно
проверяет bytes; resolver не выдаёт гарантию неизменности источников после возврата.

### Комплектация, отрицательные исходы и provenance

`a3-sources` раскрывается в **точный source manifest проверенного A3 report**:
primary state/events/environment/lifecycle/process records, logs и artifacts.
Это объявленная bounded policy, а не recursive copy run; reports/reporting-errors,
lock и незарегистрированные вне manifest материалы не добавляются. Сам source
manifest может включать диагностические undeclared records — исходный A3 finding
сохраняется. До 512 primary paths, до 512 объявлений/значений в bounded arrays.
Обязательные artifacts плана, отсутствующие в manifest, добавляются как MISSING.

Plan не дублируется: A4 add_report создаёт execution-plan и три report materials,
их роли и зависимости. Resolver добавляет выбранные primary files и reproduction
original; A4-generated README/Registry/checksums/bindings остаются только в A4.
IDs primary files стабильно получаются из prefix и hash relative path; scope mapping
сохраняется в resolver outcome. Native artifact format не переинтерпретируется.

EMBEDDED ограничен A4 MAX_FILE (32 MiB). Большой источник без заранее заявленного
EXTERNAL selector становится MISSING с причиной; EXTERNAL ограничен действующим
A4 пределом проверки 1 GiB, не означает переданный аудитору файл. Total/members/ZIP
limits, tool/Python profile и окончательная build validity остаются у A4.
`READY` resolver означает валидный spec, **не** test PASS или гарантию build.

FAIL при COMPLETED, BLOCKED, INTERRUPTED, skipped/UNKNOWN/generic и complete
diagnostic report не исключаются. При недоступном/partial/corrupt current report
допускается diagnostic spec с явно перечисленными fallback_files и MISSING report
roles. Нет fake receipt/COMPLETE. Explicit attach при конфликте не деградирует в
другой report/fallback молча. Невозможность получить корректный spec даёт BLOCKED.
Required roles не удаляются; A4 Completeness может честно быть FAILED.

Встроенные primary файлы позволяют изучать происхождение и сверять hashes с A3;
это больше, чем derived-only report. Однако действующий A4 проверяет A3 source
relationship **по original run**, а не реконструирует run из embedded files.
`a4_verify_requests` содержит exact source files/runs для отдельного разрешения
verify. Без run grants ZIP internal integrity может быть MATCHED при Provenance
PARTIAL; EXTERNAL остаётся UNVERIFIED без exact file grants. Пакет не является
независимым аудитом, portable первичные материалы и original source verification
различаются. Универсальная relocation не реализуется.

### Reproduction materials

Для documentation profile подготовлены
[проверяемые инструкции](TESTING/Documentation_Profile_Reproduction.md): среда,
проверка сохранённого A3 и новое выполнение через A2 prepare с новым Run ID.
Источник задаётся input ref с expected bytes/SHA-256, включается как original
reproduction-material. Spec reproduction ссылается на hash источника и сохраняет
его текст с одной детерминированной подстановкой.

Whitelist: run_dir, run_id, repository, execution_sha, candidate, plan_sha256.
Нет eval, format expressions, выполнения текста/команд или произвольных templates.
Неизвестные/nested braces отвергаются. Применимость выбранной методики к argv
подтверждает автор задания; resolver проверяет её bytes, не придумывает команды.
Reproduction text ограничен 1 MiB, при отсутствии source команды не угадываются.

### API и CLI

| API | Назначение |
| --- | --- |
| `validate`, `canonical`, `binding`, `load_profile`, `register_profile` | Строгий профиль и immutable revision |
| `validate_task`, `selectors`, `check_access` | Prepared inputs, декларативное разрешение selectors и точные grants до чтения |
| `bind_report(run_directory, directory, normalization, grants)` | Exact report hashes после разрешения run; A3/A4 compatibility check |
| `check_spec_access(spec, scope)` | Повторный pure guard перед любым A4 prepare/build |
| `resolve(profile, task, grants, expected_profile=...)` | READY/DIAGNOSTIC + spec либо BLOCKED + причины; profile/task/spec digests и exact report binding |

Outcome содержит diagnostics, source-ref/material mapping, access/excess grants,
a4_verify_requests, snapshot bases и сохранённый A3 validation. Это технический
resolver result, не summary renderer, approval или persistent workflow state.
Ошибки загрузки/schema API отклоняются исключением; resolve возвращает BLOCKED
без spec. Canonical spec не содержит времени генерации.

```bash
.venv/bin/python -B -m scripts.dev_workflow_profiles template
.venv/bin/python -B -m scripts.dev_workflow_profiles register \
  --profile config/development/standard-regression-1.json \
  --root "${XDG_CONFIG_HOME:-$HOME/.config}/anima-development/profiles"
```

`resolve --profile FILE --task FILE --grants FILE --profile-sha256 HASH` печатает
canonical outcome, а не только spec. Prepared task/grants готовит Codex или будущий
coordinator; они не должны заполняться вручную владельцем после approval.
Из outcome поле spec передаётся существующему A4 prepare. CLI 0 означает READY
**или DIAGNOSTIC**, 2 — BLOCKED/invalid input; test result не выводится из exit code.
Для inspect/generation A3 и A4 используются их существующие CLI, без нового wrapper.

### Проверки и граница A7.2

[Targeted/integration tests](../tests/test_dev_workflow_profiles.py) используют
только новые synthetic repositories: strict schema, keys/IDs/revisions, no-read
access boundary, candidate/execution разделение, exact norm1/2, corrupted/stale
report, missing/negative/diagnostic, external, symlink, reproduction и CLI.
Положительный и failing pytest fixtures проходят реальную цепочку A2→automatic A3→
resolver→A4 prepare/build/verify, сравнивают primary inventory до/после.

A7.2 должен сохранять task/profile/grants и resolved outcome, фиксировать будущие
outputs без заранее выдуманных hashes, повторно проверять input scope, связывать
mechanical stage outcomes и выполнять detached dispatch. Automatic execution retry
запрещён; partial report recovery требует явного решения; partial package сохраняется,
новый ID — новое согласование. Эти policies здесь только документированы.
Никаких coordinator/ledger/recovery, GUI integration, новых adapters или runtime
изменений A7.1 не вводит. Исторические owner runs не повторяются и не мигрируются.


### A7.1 — зарегистрированные integration результаты

Implementation и execution documentation run:
`ac5c540119671a08aa23beb4b80a5b17a697cae9`; итоговый documentation commit не
подменяет этот snapshot. Candidate выбран явно как этот же implementation SHA.
Negative fixture имеет отдельный execution SHA
`b65994d054618f72d485a7088e51e6ad26c1518b`; это новый synthetic repository,
не результаты проверки всего candidate.

| Fixture | Run ID | Execution / criterion / tests | Пакет, EMBEDDED / EXTERNAL / MISSING |
| --- | --- | --- | --- |
| Реальный существующий documentation profile | `a7-1-documentation-ac5c540-9a5998` | COMPLETED / PASS / 27 passed | `a7-1-documentation-ac5c540-9a5998`, 21 / 0 / 0 |
| Намеренный failing pytest | `a7-1-negative-ac5c540-194cfe` | COMPLETED / FAIL / 1 passed, 1 failed | `a7-1-negative-ac5c540-194cfe`, 21 / 0 / 0 |

ZIP находятся в `~/ANIMA-Evidence/packages/<package_id>/package.zip`.
Documentation ZIP: 122267 bytes, SHA-256
`f6eed39aad1b3e69aeafba79c126365736528ad060beb3907da0731dae506678`.
Negative ZIP: 100207 bytes, SHA-256
`2996ed5871607741c6ec06e888060b20f3312636f1f1cefbf528fa64a6f8d5c9`.

Для обоих с exact allow-run: Integrity MATCHED, Completeness COMPLETE,
Provenance CONSISTENT, A3 primary/derived MATCHED, Authenticity UNVERIFIED,
overall TECHNICAL_CHECKS_ONLY. Без original run grants — Provenance PARTIAL,
internal integrity MATCHED; никакого ложного полного provenance. Одинаковый
повторный A4 build сохранил ZIP bytes. Для каждого run сравнение 17 primary files
и трёх A3 files до/после resolver/packaging показало неизменность. Наборы не
суммируются в общий test count. Исторические owner runs не исполнялись.

Материалы в каждом пакете: 16 primary files по exact A3 manifest (с plan отдельно
через A4), reproduction original, три A3 report files и execution-plan. Среда,
checkout и execution inputs остаются зависимостями reproduction; negative source
repository сохранён отдельно локально. Это demonstration, не полный audit package
ANIMA или независимый аудит. A7.1 fixture grants выданы явно тестовой методикой в
разрешённой владельцем области задания, а не получены из профиля/manifest.

Полные локальные записи:
`~/ANIMA-Evidence/development-sources/A7.1/profile-validation-73fa25e3dc/`:
`profile.json`, `profile-binding.json`, `documentation-task.json`,
`documentation-grants.json`, `documentation-resolved.json`, `documentation-spec.json`,
аналогичные negative records, verification без/с grants, preservation listings,
JUnit/logs и `demonstrations.json`. Исходный canonical template binding:
`58696522897b7b854b60629289d4b2144f62023c6c1c66bbf156fa56d10d9fff`.
Содержимое первичных Evidence не публикуется в Git.


Короткие проверки A7.1: 47 новых targeted cases, включая два реальных pytest
integration fixtures; в релевантном A7.1/A2/lifecycle/A3/A4 наборе на implementation
ac5c540 — **186 PASS / 24,26 s** (`regression-ac5c540.xml`). Targeted + documentation
перед commit — **74 PASS / 13,25 s** (`targeted.xml`), scopes пересекаются.
AST нового модуля, `git diff --check`, `update_docs.py --check`, project checks —
PASS. Static/documentation проверки повторяются после итогового commit.
Полная ANIMA regression, GUI, fresh inference, Godot, endurance и A7.2–A7.5 NOT_RUN;
они не требуются для принятой границы A7.1. Пользовательская A6.4-R1 приёмка остаётся
приостановленной, A6.5 не объявляется завершённым.


## A7.2 — Autonomous Workflow Coordinator

### Статус и ответственность

Реализован конечный stdlib coordinator [dev_workflow.py](../scripts/dev_workflow.py)
и ограниченное durable storage [dev_workflow_records.py](../scripts/dev_workflow_records.py).
Исходная основа — `bb1354f2189395e1662f7b6cb34f1de64df7fae9`.
Один logical run, один A7.1 profile, один package ID. Coordinator связывает существующие
A2 → automatic/обычный A3 → A7.1 resolver → A4 prepare/build → A4 verify.
Нет собственного executor, normalizer, Registry, builder или verifier.
Workflow v1 не включает summary; versioned A7.3 описан ниже. A7.4 GUI integration,
A7.5/A6.5 и cancel не реализованы.

Задание и scope готовит Codex; владелец inspect и одним явным start подтверждает
всю объявленную цепочку и доступ. После approval стандартный цикл не требует
ручного заполнения metadata. Публикация, отправка аудитору, adoption decision и
independent verdict не входят в разрешённые операции. Это доверенный локальный
инструмент Linux, не sandbox и не криптографическая authentication владельца.

### Task, preview и approval v1

Task schema `anima.dev-workflow/1`, строго обязательные поля:

| Поле | Контракт |
| --- | --- |
| `workflow_id`, `title` | A2 identifier и непустое название |
| `criteria` | Непустой список id/input_ref: plan либо явно объявленный A7.1 input. Критерии и hashes сохраняются в plan/inputs, не дублируются новым evaluator |
| `mode` | execute-prepared либо attach-terminal |
| `profile_binding` | Canonical profile ID/revision/SHA-256; profile.json копируется отдельно |
| `inputs` | Существующий anima.package-profile-inputs/1; purpose/scope, explicit candidate и отдельные snapshot bases, run/path/plan hash/package identity, report policy, materials и inclusion остаются здесь |
| `plan` | Полный read-only preview A2 plan; canonical hash обязан совпасть с inputs.run.plan_sha256. Actual plan читается только после доступа и повторно сверяется |
| `tool` | Absolute Python path, version и binary SHA-256; hashes coordinator/storage/A7.1/A2/A3/A4/run_core_acceptance. Изменение — отказ, а не использование новых semantics под старой approval |
| `outputs` | Exact workflow_root, packages_root, reservations_root; конечные directories вычисляются только из утверждённых IDs |
| `access` | Exact arrays runs/files/repositories; соответствуют A7.1 selectors, plan inputs/preconditions и repo. Repository grants должны точно совпасть с выбранным repo; лишние repository roots отвергаются до approval. Python/его stdlib и известные tool modules — trusted tool boundary, не произвольные private materials |
| `limits` | Validation, execution wait и reporting/resolver/prepare/build/verify wall limits |
| `recovery` | execution_retry=false, reconciliation=owner-only, report_partial=owner-only, package_partial=preserve; явные boolean report_generation/diagnostic_packaging |

Unknown fields/versions, duplicate JSON keys, invalid types/paths/IDs/refs/bindings
отвергаются. Canonical JSON — существующий A3 canonical serializer. Saved task и
profile bytes сверяются с bindings.json, не переписываются; task не содержит
случайного generation time. Candidate всегда явный, execution берётся из точного
плана/records, не из HEAD. Attach не проверяет старый snapshot по текущему HEAD.

`inspect` читает только workflow metadata и сохранённый plan preview, не хеширует
private materials. Preview содержит task/profile/plan hashes, argv/cwd/producers,
критерии, resources/timeouts, все snapshots, expected outputs, access и recovery.
`preview_sha256` связывает фактически показываемое представление.

Approval schema `anima.dev-workflow-approval/1`: workflow ID, task SHA, profile
binding, plan SHA, preview SHA, grants, outputs, разрешённые operations, owner и UTC.
Локальная owner identity — заявление, не signature. Approval и её binding immutable;
изменение task/profile/permissions не применяется к прежней approval. Отдельный
approve разрешён; `start --approve TASK_HASH --detach` объединяет approval и dispatch
одним пользовательским действием. Непредусмотренный доступ требует нового задания.

### CLI и автономность

Рабочий интерфейс: `.venv/bin/python -B -m scripts.dev_workflow`.

| Операция | Назначение |
| --- | --- |
| `prepare --task FILE --profile FILE` | Создать immutable workflow из подготовленных inputs; roots/identity фиксированы в task, CLI overrides не игнорируются молча |
| `prepare --documentation REPO --candidate SHA --workflow-id ID [--root PATH] [--packages-root PATH]` | Convenience подготовки: существующий A2 documentation prepare, standard-regression/1 и привязанная reproduction методика; не approve и не run |
| `inspect DIRECTORY` | Preview и его hash без чтения private materials |
| `approve DIRECTORY --task-sha256 HASH [--grants FILE] [--owner NAME]` | Явная отдельная approval; без grants файла используются ровно показанные declarations |
| `start DIRECTORY [--approve HASH] [--detach]` | Одна попытка execution dispatch и delivery; успешный detached Popen — DISPATCHED_NOT_ACCEPTED |
| `status DIRECTORY` | Проверить ledger/index, показать saved stages/delivery и разрешённое read-only A2 observation; не reconciliation |
| `continue DIRECTORY` | Явная постобработка/новая verify observation; никогда не новый A2 dispatch |

CLI 0 — операция чтения/подготовки/доставки завершилась; 3 — WAITING/BLOCKED;
2 — invalid task/approval, busy/refusal. Ни один код не является test PASS.
Внутренние `_coordinate`/`_worker` не являются пользовательским run/cancel API.
Public Python API: make_task/prepare/inspect/approve/dispatch/run/status; run и
supervision используют Linux main-thread signal timers, GUI должен вызывать CLI.

Detached coordinator получает отдельную session, stdin DEVNULL и coordinator.log.
Pipe-gate разрешает вход после освобождения workflow lock; EOF до permit закрывает
запуск. Pipe закрыт до A2 и не нужен дальнейшему исполнению. A2 runner — ещё одна
независимая session с wrapper log в workflow directory; primary stdout/stderr
сохраняет сам A2. После закрытия launcher/GUI/терминала эти процессы не зависят от
stdio pipes. Смерть coordinator не отменяет A2; resume процесса не выполняется.
Механические workers — конечные subprocess с alarm limits, не daemon/scheduler.

### Доступ, locks и повторная проверка

A7.1 selectors/check_access выполняются до private reads. Guard проверяет exact
repo/run/inputs и канонические paths, hashes, task/profile/approval/tool identity.
A7.1 check_spec_access применяется перед A4; EXTERNAL требует exact file grants,
verify получает только нужный subset. Manifest не выдаёт permission. A4 prepare/build
читают sources независимо от verify flags — guard обязателен перед обоими вызовами.
Полный environment не сохраняется; records/логи локальные, не разрешение передачи.

Exclusive workflow flock исключает start/continue одновременно. Отдельный operation
lock защищает workers. Глобальный XDG registry — по умолчанию
`~/.local/state/anima-development-workflow/reservations/`; exact namespace сохранён
в task и должен совпасть при возобновлении. Persistent O_EXCL reservations под
registry lock связывают absolute run (для execution) и package directory с task hash
и workflow path. Attach не резервирует новое execution. Конфликты между workflow
roots в этом namespace отклоняются. A2/A3/A4 locks не обходятся; run lock не
удерживается при A3/reconcile. Lock/PID не служат доказательством живости.

Reservations не очищаются и не передаются другому task автоматически, даже если
approval не использована. Для изменённого задания могут понадобиться новые IDs;
terminal run можно явно attach с новым package ID. Direct backend CLI сохраняет
собственные locks, но не участвует в A7 reservations. Это граница кооперации
локального инструмента, не защита от другого доверенного writer/TOCTOU.

Перед execution используются существующие A2 output_root/preflight/provenance;
при известном отказе до dispatch workflow BLOCKED, A2 остаётся PREPARED — outcome
испытания не придумывается. Durable dispatch intent записан до Popen. Есть отдельные
approval, intent, launch identity, A2 acceptance record, execution observation и
terminal status. A2 execution.json с проверенными run/plan binding означает
recorded acceptance, не начало workload и не ACTIVE. Saved RUNNING/наличие PID не
проверка живости. Никаких сигналов из saved PID/PGID или автоматического reconcile.

A7.1 resolution сохраняет canonical outcome и `specs/<spec_sha256>.json`.
Перед prepare/build/verify заново проверяются sources, exact report/COMPLETE,
spec bytes и scope против сохранённого resolver outcome. A4 plan сравнивается с
**A4 expansion** утверждённого spec через add_report/validate, включая generated
metadata/tool identity и report dependencies. Буквальное равенство spec и plan
не требуется. Неутверждённые роли/materials/bindings блокируют build, plan сохраняется.
BUILD_COMPLETE/plan/ZIP bytes/hash обязательны; наличие ZIP не означает ready.

### Storage, состояния и recovery

Новый root: `~/ANIMA-Evidence/workflows/`, marker anima.dev-workflow/1; нельзя
в checkout, primary run или исторические каталоги. Внутри workflow:

- task.json/profile.json/bindings.json и immutable approval/binding;
- append-only events.jsonl с sequence, UTC и hash chain; atomic state.json — индекс;
- dispatch.json — durable one-shot execution intent; launch/exit observations;
- operations — stage invocations, worker identity claims, immutable results и logs;
- specs — canonical A4 spec; package plan/ZIP bindings находятся в stage outcomes;
- completions — immutable manifests по content hash, включая exact stage refs,
  package readiness и verification; прежние версии не заменяются;
- refusals и index-observations — diagnostics/сохранённые повреждённые index bytes.

Schemas: anima.dev-workflow-event/1, anima.dev-workflow-state/1,
anima.dev-workflow-stage/1, anima.dev-workflow-completion/1 и refusal/1.
Structured record максимум 4 MiB, ledger 16 MiB/1024 events; logs отдельными streams.
Workflow records не попадают в primary run и не меняют A3 fingerprint. Generation
UTC/process observations отделены от детерминированных task/profile/spec payloads.

```mermaid
stateDiagram-v2
    [*] --> PREPARED
    PREPARED --> APPROVED: явная approval
    APPROVED --> RUNNING: start
    RUNNING --> WAITING: неизвестность или busy
    RUNNING --> BLOCKED: проверяемый отказ
    WAITING --> RUNNING: явное continue
    BLOCKED --> RUNNING: явное continue при тех же bindings
    RUNNING --> COMPLETED: delivery records сохранены
    COMPLETED --> RUNNING: явная повторная verify
```

COMPLETED означает доставку предусмотренных результатов, в том числе test FAIL или
отрицательной verification. Execution/criterion/reporting/resolver/packaging/verify
сохраняются раздельно. Stage outcomes: DONE/DIAGNOSTIC/WAITING/ERROR. Общего PASS,
выдуманных counts или процентов progress нет.

| Crash/отказ | Поддерживаемое поведение |
| --- | --- |
| До execution intent | Continue не запускает A2; явный start допустим, если разрешение ещё не использовано |
| Intent есть, saved PREPARED | UNCERTAIN_DISPATCH, без нового Popen даже после потери wrapper |
| A2 RUNNING/ownership UNKNOWN | WAITING; owner может отдельно вызвать действующий A2 reconcile. Coordinator не сигналит и не объявляет process lost сам |
| A2 terminal после смерти coordinator | Проверить actual records, использовать terminal без pytest retry; неизвестный wrapper exit остаётся null с причиной |
| Automatic A3 отсутствует | Обычная generation только при approved report_generation и стабильных terminal sources; busy/changing → WAITING |
| Partial/corrupt A3 | Сохранить bytes. Exact selection не заменять; recovery только отдельным действием владельца. Approved current policy может дать A7.1 diagnostic spec/MISSING roles |
| Lost mechanical worker | Только подтверждённая потеря worker/group допускает новую postprocessing попытку. Нет identity/неподтверждённая group — WAITING, не PID/age эвристика |
| После A4 prepare | Использовать тот же package ID после exact expanded-plan comparison; несовпадение блокирует build |
| Во время build | Partial/BUILD_ERROR сохраняются; нет cleanup/нового ID. Новая identity требует нового согласования |
| После build | A4 проверяет прежние bytes; BUILD_COMPLETE и ZIP bindings обязательны. Исчезновение completion либо изменение ZIP отражается отдельно от raw A4 verification |
| После verify | Можно сохранить новую observation того же target/scope при explicit continue; старые outcomes неизменны |
| Перед completion/index publication | Восстановить индекс из валидного ledger, сохранить новые immutable completion refs; A2 не повторять |
| Malformed/partial ledger | BLOCKED/refusal без truncation/перезаписи. Повреждённый derived index можно восстановить explicit continue с сохранением raw оригинала |

Ни одна recovery policy не выполняет A2 retry или automatic reconciliation.
Известное ограничение A7.1/A4: selected recovery report destination не совместим
с текущим A4 check_sources. Coordinator не обходит это изменением normalization
или подменой report. Допустим diagnostic package либо BLOCKED с причиной.
Универсальное exactly-once при произвольном power loss не заявляется.

### Limits и результаты для A7.3

Defaults в секундах: validation 30, execution **wait после dispatch** 90,
reporting/resolver/prepare/build/verify по 30. A2 workload timeout/grace остаются в
его плане. Поддерживаемые значения .001–86400, только конечные положительные числа
без bool; иные значения требуют другой версии/решения, не повышения после FAIL.
Preflight/source barriers используют validation limit. Worker deadline включает
material initialization; supervisor имеет 3 s startup/teardown allowance, при
необходимости завершает только принадлежащую ему freshly launched worker group
через существующую A2 ownership проверку. Вложенный timer не продлевает outer limit.
Execution wait timeout не отменяет A2 и не доказывает отсутствия workload.
CPU/RAM/disk ceilings coordinator не обещает; A2 unsupported limits сохраняются.

`status` проверяет ledger/index; его delivery DTO содержит exact A3 binding,
исходные criterion outcomes, reporting error, resolver status/spec ref, package
record и verification observation. Run observation читает только разрешённые A2
records через существующие validators, показывает acceptance отдельно от liveness.
Package/verification записи — сохранённые observations, не новая проверка файлов.
Raw A4 output, CLI exit, target hash, used grants и observation UTC сохраняются
в stage result и stdout/stderr files. Authenticity UNVERIFIED не изменяется.

A7.3 получает task/run identity, execution snapshot, A3 refs, per-stage outcomes,
readiness/verification и next-action diagnostics без нового исполнения. В контракте v1 summary
renderer отсутствует; A7.3 renderer читает counts только из exact A3.
При невозможности reporting/packaging остаются records, error и допустимое следующее
действие. Методика и результаты — [scoped validation A7.2](TESTING/Workflow_A7_2.md).


### A7.2 — результаты и handoff

Implementation после strict scope fix — `a639d977c96ad7600022b5907a3381e3ec414673`
(initial implementation `10bb1fa0f15804b4c89b89ab8faefc2a55cd9ced`). На нём:
49 contract/integration PASS и 11 fault-boundary PASS, без skipped/failures/errors.
Релевантная A2/A5-R1/A3/A4/A7.1 regression на initial implementation — 186 PASS.
Scope fix не менял backend; это разные явно привязанные исполнения.

Persistent documentation/negative/attach/crash→continue workflows завершили цепочку
с A3 receipts и A4 ZIP. Test FAIL сохранён при execution COMPLETED. Реальный SIGKILL
coordinator после START не остановил workload. Partial package и permission refusal
сохранены отрицательными результатами. Post-fix attach проверен без повторного pytest.
Primary preservation MATCHED; source execution snapshots не подменены final Git SHA.
Все точные IDs/hashes, RED/GREEN, 60 case snapshots и ограничения зарегистрированы
в [методике/результатах A7.2](TESTING/Workflow_A7_2.md). Полная ANIMA regression,
fresh inference/Godot/endurance NOT_RUN. Independent audit не проводился.

Новый owner workflow готовится после final commit без его запуска Codex; точные
inspect/start/status команды находятся в той же странице и в локальном handoff.
Он остаётся NOT_RUN до владельца. Следующий A7.3 получает устойчивые technical
records и должен реализовать отдельную детерминированную сводку, не пересчитывая
результаты и не смешивая execution/criterion/verification/adoption/audit.


Историческая граница A7.2, реализованная versioned расширением A7.3 ниже: summary должна появляться после A3 до упаковки и
оставаться доступной при её отказе. Новый renderer/stage/operation требует явного
versioned расширения task/approval/tool identity и совместимого чтения старого v1;
нельзя запускать дополнительную операцию под прежней approval или менять старые
completion bytes. Требуется согласовать labels/groups без суммирования overlapping
tests и формат owner notice при отсутствии A3. Это граница следующего задания,
а не реализованная summary или разрешение начать A7.3.

Documentation tests перед итоговым commit: 27 PASS / 7,02 s. Project/static/docs
checks и AST новых modules — PASS. После commit обязательные checks повторяются.

## A7.3 — Deterministic Result Summary

### Назначение и compatibility

[dev_summary.py](../scripts/dev_summary.py) предоставляет локальное deterministic
представление зарегистрированных outcomes, без LLM, evaluator, нового normalizer
или source/ZIP verification. Summary независима от A4 и не добавляется в primary
run или обязательные package materials. GUI описан в A7.4 ниже; A7.5/A6.5 и cancellation не входят
в реализацию. Действующие A2–A4 и A7.1 schemas/semantics не меняются.

Новые задания используют `anima.dev-workflow/2`, approval `/2`, event/state/stage/
completion `/2`. V2 сохраняет A7.2 safety policy и добавляет:

- `summary`: renderer `1`, labels — явные `{run_id, step_id, label}`, только exact
  run и шаг immutable plan; без label отображается исходный step ID;
- конечные wall limits `summary=30`, `delivery=30` seconds (до approval доступны
  .001–86400); прежние validation/execution/stage limits не меняются;
- tool sources включают `dev_summary.py`; новая source identity не продолжает
  старое задание молча;
- approval operations включают `summary`/`delivery`; stage `summary` расположен
  строго после reporting, до resolver/prepare/build/verify;
- completion содержит ссылки на primary summary и delivery revision; ошибка
  summary сохраняется отдельно и не превращается в изменение execution outcome.

V1 имеет прежние fields/operations/шесть stages. Load/status/inspect читают v1
без миграции. Summary operation под approval v1 запрещена. Прежние task/approval/
ledger/completion/package bytes не переписываются. Продолжение старой задачи новым
кодом отвергается при несовпадении tool identity; read-only чтение допустимо.

### Schema и renderer contract

`anima.dev-summary/1` — один structured DTO для canonical JSON, Markdown, compact
CLI и будущего A7.4 API. Renderer version `1` и hash renderer source фиксированы.
Одинаковые inputs и renderer дают одинаковые UTF-8 canonical JSON и Markdown.
JSON использует существующий A3 serializer (sorted keys, indent=2, LF); Markdown
имеет стабильный порядок ссылок/технических descriptors. Generation UTC отсутствует
в canonical payload. Observation UTC хранится в отдельной envelope; UTC сохранённой
verification остаётся исходной metadata observation, а не временем новой проверки.

Основные поля DTO:

| Поля | Содержание |
| --- | --- |
| schema, renderer, kind | Version/hash; A3_SUMMARY или WORKFLOW_NOTICE |
| title, purpose, scope, workflow_id, run_id | Название, назначение, scope и exact identity |
| execution_snapshot, execution, execution_steps | Исходный snapshot, A3 execution и отдельно step counts |
| groups | Label/step ID, producer, original/normalized/trusted criterion, testcase counts, collection errors, durations, required tests, проблемные cases, source/log/artifact refs |
| testcase_counts | Только единственная группа с trusted A3 metrics; multi-group total не вычисляется |
| durations | execution_wall и workflow_through_reporting отдельно; step/testcase durations в groups |
| validation, report | A3 validation и exact normalization/source/receipt/COMPLETE binding |
| problems, limitations, next_actions | Существенные отрицательные outcomes сначала; допустимые действия без automatic retry |
| source_binding, links | Task/profile/plan/ledger/stage hashes, exact локальные ссылки |
| adoption_decision, independent_audit_verdict | Исходные A3 descriptors, не вычисляются renderer |
| delivery (revision) | Отдельная сохранённая packaging/verification observation |

Counts берутся из normalized A3, не из stdout или execution step counts.
Untrusted recorded counts доступны в structured details, но не выводятся как
подтверждённые метрики. Unknown остаётся null, не 0. Группы не суммируются даже при
разных testcase identities; совпадающие identities явно отмечаются как overlapping.
Нет общего процента по разнородным данным. Collection errors не прибавляются к
количеству testcase errors. Original и normalized criteria, trusted, execution,
validation и verification не объединяются в PASS. Generic UNKNOWN сохраняется.
A3 не регистрирует произвольный текст JUnit skip/failure messages: renderer не
выдумывает причины и ссылается на исходный JUnit/log. В primary summary включены
первые 100 проблемных cases группы с явным числом опущенных; полные данные — в A3.

`workflow_through_reporting` — известный интервал ledger от первой state execution
до reporting outcome, не полное время workflow/owner ожидания. Execution wall берётся
из receipt; step duration, suite durations и sum_cases не подменяют друг друга.
Полные SHA/paths/hashes находятся в JSON/details; основное представление русское,
компактное. При отрицательном результате проблемы предшествуют результатам.

### Source checks и permissions

`collect(workflow, grants)` валидирует immutable task/profile, approval и workflow
ledger; требует exact run grant до чтения primary plan или A3. Нет latest discovery,
HEAD substitution, generation/recovery, полного primary inventory или обращения к
внешним путям из receipt. Проверяются saved stage hashes, plan/run/snapshot,
normalization 1/2, exact report directory, source manifest fingerprint,
receipt/COMPLETE hashes и A4 `report_bytes` для derived checks. Receipt execution,
criteria/validation сопоставляются с reporting outcome; terminal hash — с execution
outcome. Это проверка существующих bindings, не новая primary source verification.

Missing/corrupt/contradictory report даёт WORKFLOW_NOTICE с execution/reporting
 diagnostics и неизвестными метриками. Повреждённый task/approval/ledger приводит к
явному отказу без подтверждённого результата. Summary не обходит ограничения A3/A4
на normalization/recovery destination.

### Publication, delivery и recovery

V2 worker сохраняет `summaries/primary-input.json` до publication; этот immutable
input snapshot обеспечивает идентичные bytes при восстановлении. Primary bundle:
`summaries/primary/{summary.json,summary.md,sources.json,COMPLETE.json}`.
Completion перечисляет непустой exact набор файлов с bytes/SHA-256 и renderer.
Идемпотентное повторение проверяет прежние bytes; partial bundle не очищается и не
переписывается. Ошибка renderer сохраняется как ERROR stage с причиной; упаковка
разрешённых технических материалов может продолжаться, отсутствие summary остаётся
явным в delivery/completion и не объявляется полной доставкой всех deliverables.

После packaging либо любого пойманного WAITING/BLOCKED публикуется immutable
`summaries/delivery/<payload_sha256>/` bundle. Он ссылается на primary summary,
содержит отдельные package stages, readiness, ZIP identity и raw stored verification.
Integrity/Completeness/Provenance/Authenticity и CLI outcome показываются отдельно.
Failed/PARTIAL verification не теряется. Derived `delivery-index.json` указывает
последнюю revision; envelopes — `summary-observations/`, ошибки delivery publication
— `summary-errors/`. Предыдущие revisions не заменяются. При смерти coordinator
primary остаётся доступна до любого дальнейшего packaging; после publication crash
явный continue переиспользует primary и прежние A2/package identities. Partial summary
не восстанавливается молча. Stored verification не является текущей проверкой ZIP.

### CLI и API

```bash
.venv/bin/python -B -m scripts.dev_workflow summary WORKFLOW_DIRECTORY
.venv/bin/python -B -m scripts.dev_workflow summary WORKFLOW_DIRECTORY --json
```

View — только чтение, без новых grants/recovery/generation/verify. Отсутствие summary
или нарушение integrity даёт явную диагностику. Inspect/start/summary — три действия
стандартного owner handoff. `status` остаётся техническим DTO.

Для отдельно инициированной ретроспективной summary v1:

```bash
.venv/bin/python -B -m scripts.dev_summary retrospective WORKFLOW_DIRECTORY \
  --allow-run EXACT_RUN_DIRECTORY --output NEW_DERIVED_DIRECTORY
.venv/bin/python -B -m scripts.dev_summary show SUMMARY_BUNDLE_DIRECTORY
```

Output вне исторического workflow, primary run, packages и Git checkout; разрешённый
новый root — например `~/ANIMA-Evidence/workflows/retrospective-A7.3/`. Retrospective
не запускает A2, A3 или A4 и не меняет старые approvals. API для A7.4:
`collect`, `compact`, `markdown`, `view`, `read_bundle`; managing coordinator stages
остаётся обязанностью A7.2, GUI не получает новый evaluator/verifier.

### Подтверждённое owner испытание A7.2

Владелец самостоятельно выполнил `a7-2-owner-6855084-15b0d4`, run
`wf-a7-2-owner-6855084-15b0d4`, execution snapshot
`685508455d140329d8a65b5528f517e135fb0df7`. Решение владельца — ACCEPTED_SCOPED
для проверенного функционального цикла, не независимый аудит.

Read-only сверка прочитала exact normalization 2 receipt с source fingerprint
`bbd0e539f1f87e55031467c24a06f8dd436031c0efc55632f6e00bd15d0f5d3e`:
27 passed, 0 failed/errors/skipped; execution wall 7.793576096999459 s,
step wall 7.756880038999952 s, JUnit suite 7.400 s, sum_cases 7.328 s.
Criterion documentation: original UNKNOWN, normalized PASS, trusted=true.
Workflow COMPLETED, шесть DONE stages, resolver READY, index MATCHED, ошибок нет.
ZIP 121771 bytes, SHA-256
`23c016c90bcb2c51164615c2211ba82d5a09870d88c853a80ad2d531ccf18615`.
Сохранённая observation: Integrity MATCHED, Completeness COMPLETE, Provenance
CONSISTENT, Authenticity UNVERIFIED; A3 primary/derived MATCHED;
overall TECHNICAL_CHECKS_ONLY. ZIP hash проверен read-only отдельно; новая A4 source
verification не выполнялась. Исторические bytes и исходный NOT_RUN handoff остаются
историческими, позднее исполнение регистрируется этой отдельной записью.

Методика и фактические результаты: [проверки A7.3](TESTING/Result_Summary_A7_3.md).

## A7.4 — Automated Workflow GUI Integration

### Статус и границы

Development Console использует действующие A7.2/A7.3 workflow v2 как основной
сценарий: выбрать подготовленное задание → прочитать назначение/критерии/scope →
подтвердить → получить summary/A3/package. GUI не создаёт executor, normalizer,
resolver, evaluator или verifier. A2–A4, A7.1 и coordinator/renderer implementation
не меняются; GUI source не входит в backend tool binding. Backend продолжает
отвергать несовместимую tool/Python identity. Новые dependencies/daemon/БД отсутствуют.
A7.5/A6.5, cancellation и Runtime Observability не реализованы.

### Settings и service boundary

В settings schema `anima.dev-console-settings/1` добавлено поле `workflows_root`.
Прежний exact набор полей принимается с in-memory default `evidence_root/workflows`;
новый полный набор также валиден. Иные неизвестные/неполные поля отвергаются.
Load не перезаписывает настройки; новое поле сохраняется только явным Save, через
прежний atomic save/backup. Default — `~/ANIMA-Evidence/workflows/`, без создания
каталогов от выбора пути. Это GUI location, не параллельная конфигурация coordinator.
Темы/scale/log limits/page limit и ручные инструменты сохранены.

[workflows.py](../scripts/dev_console/workflows.py) — ограниченный headless adapter:

| API | Ответственность |
| --- | --- |
| index | Первые 100 непосредственных каталогов выбранного canonical root; bounded filtering/pagination, saved state/summary/report/package отдельно |
| inspect, observe | Backend inspect/status/ledger readers; exact directory/task binding, без generation/recovery/verify |
| summary_state | Различить доступность pending/error/partial/corrupt; metrics/integrity — A7.3 view/read_bundle |
| confirmation | Exact task/preview hash, settings revision и operation; v1 только read-only; full preview должен укладываться в утверждённый GUI display limit |
| dispatch | Fixed argv существующего CLI, выбранный pinned Python, stdin DEVNULL, отдельная session, local operation log |
| operation_log | Ограниченные последние 16 KiB exact GUI operation log; не произвольный filesystem reader |

Index сортирует только загруженную область по сохранённому ledger UTC, не выдаёт
её за глобальную историю. UNREGISTERED, PARTIAL, CORRUPT и UNSUPPORTED видимы;
отрицательные outcomes не исключаются. Root не сканируется рекурсивно, ZIP hashes
не вычисляются при обычном refresh. Symlink/unsafe root/path отвергаются существующими
backend helpers. Package links ограничены exact task output identity.

Approval/start передаются CLI `start DIRECTORY --approve TASK_HASH --detach`.
Разрешения из inspect становятся разрешениями только после явного owner confirmation;
не берутся автоматически из manifest/profile. Adapter может до 5 s ожидать именно
короткую CLI submission, не A2 execution; timeout не отменяет процесс и не разрешает
retry. Успешная отправка остаётся DISPATCHED_NOT_ACCEPTED. CLI refusal показывается
в контексте операции, с local log/traceback, без имитации активного workload.

Explicit continue запускает существующий foreground `continue` в отдельной session
с file stdout/stderr; worker/UI не ждёт всей цепочки. Backend lock/reservations,
no duplicate execution, immutable bindings и recovery policy остаются authority.
Никаких сигналов по сохранённым PID/PGID. Закрытие GUI не завершает coordinator/A2.
Publication/передача материалов не входят в действия GUI.

### Рабочее пространство

[workflow_views.py](../scripts/dev_console/workflow_views.py) — лениво создаваемые
views внутри прежних семи разделов. В Испытаниях/Процессах/Истории/Отчётах/Аудите
первая вкладка — «Подготовленные workflow», вторая — «Ручные A2 / A3 / A4».
Ручные controllers работают в прежних пределах. `show_manual` открывает именно
manual pane, exact A3 link выбирает зарегистрированный report, не первый/latest.

- **Обзор:** первые 20 workflow directories, до пяти строк сохранённых результатов,
  отдельные summary/report/package states и переход к exact выбранному заданию.
  Частичная область указана, глобальные показатели не вычисляются. Dashboard прокручивается.
- **Испытания:** prepared task preview: purpose/scope, candidate/execution snapshots,
  criteria refs, полный argv/cwd/producer, artifacts, timeout/grace, profile и access;
  полные inputs/resources/preconditions/snapshot bases/recovery/hashes доступны в
  technical details и confirmation scope. Нет ручного переноса package metadata.
- **Процессы:** семь stage outcomes, acceptance observation, saved state и diagnostics
  отдельно от liveness NOT_CHECKED; explicit continue с подтверждением, operation log.
- **История:** фильтр ID/title и enum status, pagination и exact transitions ко всем
  связанным материалам. Manual A2 history с прежними фильтрами остаётся доступной.
- **Отчёты:** structured A7.3 summary — основное представление, negative problems перед
  статистикой, groups/criteria/counts/duration из DTO без суммирования или пересчёта.
  Неизвестное не заменяется 0. Полный JSON и A3 доступны отдельно.
- **Аудит:** сохранённые build identity/ZIP path/bytes/hash и отдельные четыре
  verification dimensions. UTC observation показан явно; stored verification не
  становится текущей проверкой. Новая проверка открывает manual A4 target, очищая
  прежние allowlists; разрешения запрашиваются его действующим явным механизмом.

Из выбранного задания доступны summary, preview, stages/package и technical tabs,
A3, primary run, copy ZIP/checksum, package directory и явная дополнительная verify.
Стандартный сценарий не требует обхода всех разделов. Material popup использует
принятый PopupManager и exact selection token. Не создаётся новый дизайн/palette.
В compact mode index раскрывается отдельно; после выбора виден результат, полный
список/пагинация доступны через «Список заданий». Wide mode сохраняет resizable panes.
Локальные dialogs принадлежат root; Escape/Cancel не дают approval.

### Pending и error semantics

| GUI summary state | Значение |
| --- | --- |
| NOT_STARTED | PREPARED/APPROVED, execution ещё не зарегистрирован |
| EXECUTION_PENDING | Ожидается execution/reporting; saved RUNNING не является liveness |
| PENDING | Reporting уже записан, summary ещё не опубликована |
| READY / NOTICE | A7.3 view доступна; notice отдельно от полноценной A3 summary |
| ERROR | Зарегистрированный summary ERROR stage с исходной причиной |
| PARTIAL | Сохранён partial primary bundle; автоматического recovery нет |
| CORRUPT / UNAVAILABLE | Broken/unsupported bindings или derived bytes; подтверждённых metrics нет |
| LEGACY_NO_SUMMARY | V1 read-only, без автоматического retrospective generation |

Первичная summary доступна до завершения A4. Отсутствующая delivery revision
показывается как PENDING отдельно от готовности primary. Ошибки workflow и package
не скрываются за положительными test counts. COMPLETED workflow не является test
PASS; UNVERIFIED authenticity означает отсутствие независимого подтверждения.

Selections независимы по разделам; callbacks связываются с directory, generation
и settings revision. Stale queued операции отвергаются до backend вызова; начатая
утверждённая операция не отменяется сменой GUI selection. Устаревший index не
перезаписывает selected row новым для неё наблюдением более старой давности:
строка/details используют одно selected observation. Settings reset очищает прежние
payloads. Сохранённое RUNNING не превращается в ACTIVE по GUI эвристике.

Selected-only refresh — 1.5 s, максимум 120 успешных/ошибочных observations до
ручного refresh. Скрытые panes не опрашиваются, весь root не сканируется на каждом
тике. WAITING/BLOCKED после трёх стабильных тиков прекращают ненужный refresh;
COMPLETED ждёт только незавершённой delivery publication. Tight polling, automatic
retry/reconciliation/cleanup и фиктивный процент отсутствуют. Bounded dispatcher
прежний: два worker threads, main-thread widget updates, no join on close.

### Scoped owner acceptance A7.3

Owner workflow `a7-3-owner-c6330c2-18689f` прочитан без изменения/повторного execution.
Решение владельца — ACCEPTED_SCOPED. Семь stages DONE, execution COMPLETED,
criterion documentation original UNKNOWN / normalized PASS / trusted=true;
27 passed, 0 failed/errors/skipped, execution wall 7.8392981459983275 s.
Summary прочитана владельцем; A3 CONSISTENT, resolver READY. Сохранённая verification:
Integrity MATCHED, Completeness COMPLETE, Provenance CONSISTENT, Authenticity
UNVERIFIED. ZIP 122096 bytes, SHA-256
`d509b0d1dfc3a28345801c2ee2576d666106bb86040862892ed69890f20d8565`.

Первое сообщение `Summary unavailable; inspect summary stage error/partial records`
зарегистрировано отдельно. Время первого запроса не сохранено, причина UNKNOWN;
ранний запрос до publication — гипотеза, не подтверждённый root cause. A7.4 различает
pending/error/corrupt явно, не меняя исторические A7.3 records или CLI bytes.

Методика, RED/GREEN, screenshots и ограничения среды: [проверки A7.4](TESTING/Workflow_GUI_A7_4.md).
