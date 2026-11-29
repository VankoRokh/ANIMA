# Регламент разработки и инфраструктуры ANIMA

## Статус и область действия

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
A4 реализует локальный Audit Package Builder. A5 (Infrastructure Acceptance)
и A6 (Development Console) остаются будущими этапами, **не реализованы/не приняты**.
Runtime, существующие executors/gates, когнитивные и экспериментальные профили,
permissions, historical fixtures и Evidence не изменяются. Findings R9.5 и roadmap
релиза вне scope; независимый аудит не выполняется.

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

## A5 — приёмка инфраструктуры (не принята)

Методика и результаты A5.1: [Infrastructure A5.1](TESTING/Infrastructure_A5_1.md).
A5.2 требует самостоятельного исполнения владельцем и отдельного решения.
A5 проверяет реализованные A2–A4 на отдельном малом корпусе. Для каждого случая
нужны план, ожидаемое поведение, process/criterion outcomes, partial logs, artifacts
и проверка связей. Историческая A5.1: 47 PASS, 3 FAIL, 1 NOT_RUN; исходные FAIL сохраняются.
[A5-R1](TESTING/Infrastructure_A5_R1.md): исправления проверены на
`379c239b45ed8a50b4c5d9068d7bfc9ee58a4b71`, повторная матрица — 50 PASS,
0 FAIL, 0 BLOCKED, 1 NOT_RUN. Новый A5.2 остаётся NOT_RUN; инфраструктура A5
**не принята** до самостоятельного исполнения и решения владельца.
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

## A6 — Development Console (будущий этап)

Согласованная граница: локальный графический интерфейс поверх принятых A2–A4.
GUI и CLI используют общие механизмы; закрытие GUI не должно останавливать
самостоятельное испытание. GUI не является частью runtime ANIMA. На A3/A4 GUI
не реализуется, графические зависимости не добавляются. Приёмка A5 и
Development Console A6 требуют собственных согласованных задач.
