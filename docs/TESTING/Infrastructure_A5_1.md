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

Ещё не выполнялись: методика зафиксирована до исполнения. Матрица, defect registry,
ссылки на receipts/packages и наблюдаемые метрики будут добавлены после A5.1.
