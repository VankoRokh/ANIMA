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

Результаты полной повторной A5.1 и package bindings будут зарегистрированы после
implementation commit и исполнения на его чистом snapshot. A5 остаётся не принят.
