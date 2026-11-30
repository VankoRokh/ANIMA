# A7.2 — scoped validation Workflow Coordinator

Методика новой интеграционной проверки, не Infrastructure Acceptance A7.5/A6.5,
не независимый аудит и не пользовательское исполнение владельца.
Нормативный контракт и CLI — [A7.2](../development.md#a72--autonomous-workflow-coordinator).
Исходная основа: `bb1354f2189395e1662f7b6cb34f1de64df7fae9`.
A2–A4/A7.1 schemas и semantics, runtime и GUI не меняются.

## Программа до итогового исполнения

Linux, существующий Python/pytest, stdlib coordinator, новые synthetic repositories
и отдельный results root. Без fresh inference/Godot/endurance/full ANIMA regression.
Критерии фиксированы до финального запуска; изменение observer отдельно объясняется.
FAIL/BLOCKED/WAITING backend может быть ожидаемым PASS конкретного safety test.
Один run ID не запускается повторно, потеря coordinator не является отменой A2.

[Test corpus](../../tests/test_dev_workflow.py) проверяет:

| ID | Область | Expected / источник |
| --- | --- | --- |
| W01 | Task/approval schemas, hashes, fields/versions/types | Invalid/refused до исполнения; strict_task, immutable_task_profile_and_approval, approval_schema |
| W02 | Private access, paths, changed plan/input | Нет чтений без grants, no dispatch, durable refusal; preview_and_missing_grants, changed_plan, unapproved_material |
| W03 | Reservations и start/continue locks | Conflicting namespaces/targets busy/refused; persistent_reservations, workflow_lock, two_real_coordinators |
| W04 | Positive и intentional failing pytest | Workflow COMPLETED, execution COMPLETED, criterion отдельно PASS/FAIL, A4 dimensions сохранены; real_pytest_positive_and_fail |
| W05 | Attach terminal, norm1/norm2 и report policies | Ни одного dispatch, сохранены bytes/normalization; attach_terminal, legacy_attach, exact_attach, normalization_policy |
| W06 | До/после execution intent, после dispatch | Нет повторного A2; PREPARED+intent → UNCERTAIN_DISPATCH; execution_crash_windows_no_retry |
| W07 | После terminal/automatic A3/report/resolver/prepare/build/verify, до completion | Explicit continue доставляет результаты с тем же run/package ID; postprocessing_crash_windows |
| W08 | Реальная смерть launcher/coordinator при workload | Workload продолжает работу и завершается; дальнейшая постобработка без pytest retry; detached_launcher, kill_coordinator |
| W09 | Partial/corrupt records/report/package | Оригиналы сохранены, index recovery отдельно от ledger, diagnostic либо BLOCKED; malformed_ledger, corrupt_index, partial_report, partial_package |
| W10 | Changed sources/A4 plan перед build | Build блокируется; created plan не исправляется; changed_report_source, completed_a4_plan_mismatch |
| W11 | Foreign/unknown process identity, limits | Нет неподтверждённых сигналов, A2 не отменён, bounded worker/context; foreign_worker, unknown_worker, timeout/limit cases |
| W12 | Verification FAILED/PARTIAL | Raw outcomes/exit 3 сохранены, нет ложного ready/Auth PASS; verification_failure, diagnostic package |

## RED/GREEN и границы наблюдений

Локальные Evidence: `~/ANIMA-Evidence/development-sources/A7.2/coordinator-6ba27c0de1/`.

- Initialization gap новой реализации: context exception первоначально попадала
  только в operation log, stage result сообщал generic worker loss. Подтверждённый
  RED — initialization-observed-red.xml; после claim/deadline до material context
  GREEN — initialization-green.xml. Assertion/deadlines не ослаблены.
- Первый initialization-red.xml имеет ошибку observer: helper повторно проверял
  изменённый input, не прочитав сохранённый outcome. Он не используется как
  подтверждение дефекта. observer-correction.json объясняет исправление read path.
- Supervisor wait boundary: wait-boundary-red.xml показывает timeout до dispatch,
  когда wait limit ошибочно охватывал preflight. Validation/preflight получили
  отдельный limit, wait limit .001 s и marker deadline не менялись; GREEN в
  wait-boundary-green.xml. Смерть/отсутствие workload не выводится из timeout.
- Strict repository scope: repository-scope-red.xml подтвердил приём лишних
  broad repository grants, не использовавшихся для чтения. Теперь repository grants
  совпадают только с выбранным repo; repository-scope-green.xml — GREEN, без
  изменения A2–A4/A7.1 или расширения источников.
- Промежуточная проверка diagnostic wording сохранена отдельно в
  supervisor-observation.json, не считается отдельным backend defect.

Метаданные и отрицательные результаты не переписываются. Fault hooks существуют
только как no-op Python seams, изменяемые owned test subprocesses; task не принимает
fault expressions. SIGKILL направляется только test-owned coordinator, fake foreign
PID принадлежит отдельному fixture, который сам test затем закрывает.

Итоговые точные implementation/method SHA, JUnit, fault observations и новые
persistent demonstration workflows регистрируются после фиксации implementation.
До этой регистрации финальное исполнение программы — NOT_RUN. Ранее выполненные
короткие worktree проверки не заменяют проверку конкретного commit.

## Owner workflow и последующая приёмка

После финального чистого snapshot Codex готовит отдельный documentation workflow,
его A2 PREPARED plan, profile/input/tool bindings и exact access declarations.
Владелец получает inspect, одну команду явного approve+detached start и status.
Никаких manual JSON/SHA/role edits. Owner workflow в рамках задания Codex **NOT_RUN**.
Длительные действия выполняются локальным процессом, а не Codex polling.

A7.3 должен читать сохранённые technical records для отдельной owner summary;
A7.4/A7.5 и A6.5 не начинаются автоматически. Самостоятельное owner исполнение
и отдельное решение владельца не подменяются integration fixtures.
