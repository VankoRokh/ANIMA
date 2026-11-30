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

Итоговая регистрация ниже относится к фактическим commits и новым Evidence.
Worktree RED/GREEN сохранены отдельно; они не подменяют проверку конкретного SHA.

## Owner workflow и последующая приёмка

После финального чистого snapshot Codex готовит отдельный documentation workflow,
его A2 PREPARED plan, profile/input/tool bindings и exact access declarations.
Владелец получает inspect, одну команду явного approve+detached start и status.
Никаких manual JSON/SHA/role edits. Owner workflow в рамках задания Codex **NOT_RUN**.
Длительные действия выполняются локальным процессом, а не Codex polling.

A7.3 должен читать сохранённые technical records для отдельной owner summary;
A7.4/A7.5 и A6.5 не начинаются автоматически. Самостоятельное owner исполнение
и отдельное решение владельца не подменяются integration fixtures.


## Итоговое исполнение

Initial implementation: `10bb1fa0f15804b4c89b89ab8faefc2a55cd9ced`.
Implementation после strict repository scope fix и финальная методика тестов:
`a639d977c96ad7600022b5907a3381e3ec414673`.
Первоначальные 58 PASS на 10bb1fa сохранены; добавлены два strict scope cases,
исходные критерии не ослаблены.

| Набор | Actual | Verdict / Evidence |
| --- | --- | --- |
| A7.2 contracts/integration на a639d97 | 49 PASS / 47,57 s | PASS; contracts-integration-a639d97.xml/log |
| A7.2 crash boundaries на a639d97 | 11 PASS / 27,57 s | PASS; fault-boundaries-a639d97.xml/log |
| Релевантные A2/A5-R1/A3/A4/A7.1 на 10bb1fa | 186 PASS / 24,24 s | PASS; backend-regression-10bb1fa.xml/log |

Все эти JUnit: 0 failures, 0 errors, 0 skipped. 60 A7.2 cases имеют отдельные
raw synthetic snapshots в final-case-observations; validation-matrix.json содержит
точные pytest node IDs/results. Время таблицы — console wall time; XML durations
отдельно сохранены. Наборы не суммируются с demonstration counts или историческими
испытаниями. Scope fix изменил только A7.2 approval и два tests, backend regression
не переносится как новое исполнение на другой SHA.

## Persistent integration demonstrations

Codex выдал fixture grants в разрешённой заданием области; это не owner validation.
Все сценарии созданы заново под `~/ANIMA-Evidence/workflows/` и `runs/`.
Candidate задан явно как initial implementation 10bb1fa; negative/crash execution
имеют собственный synthetic Git SHA, не подменённый candidate.

| Сценарий / workflow ID | Actual |
| --- | --- |
| `a7-2-docs-10bb1fa-ba5e53` | COMPLETED; существующий documentation profile: execution COMPLETED, 27 passed, criterion PASS |
| `a7-2-negative-10bb1fa-1b85a4` | COMPLETED; execution COMPLETED, 1 passed/1 failed, criterion FAIL сохранён |
| `a7-2-attach-10bb1fa-156c41` | COMPLETED; exact attach первого run без pytest/dispatch; прежние 27 tests не новый запуск |
| `a7-2-crash-10bb1fa-689460` | Coordinator действительно SIGKILL (-9) после workload START; A2 продолжил PROGRESS/END; explicit continue завершил delivery без нового run/package ID. Generic criterion UNKNOWN, counts отсутствуют |
| `a7-2-denied-10bb1fa-862e8f` | Approval REFUSED / ACCESS_REQUIRED, workflow PREPARED; private scope не расширен, A2 не запускался |
| `a7-2-partial-10bb1fa-80ebc1` | BLOCKED при реальном synthetic documentary write fault; report/resolver/prepare сохранены. Explicit continue не очищает partial и не меняет ID/bytes |
| `a7-2-final-attach-a639d97-f9391c` | COMPLETED новым coordinator после scope fix; exact attach того же documentation run 10bb1fa, primary bytes неизменны, без pytest |

Для пяти готовых ZIP: Integrity MATCHED, Completeness COMPLETE, Provenance
CONSISTENT, A3 derived/primary MATCHED, Authenticity UNVERIFIED, overall
TECHNICAL_CHECKS_ONLY. Это состояние observations, не continuous verification.
Partial package не имеет готового ZIP и не выдан за completed build.

ZIP расположены в `~/ANIMA-Evidence/packages/<workflow_id>-package/package.zip`:

| Workflow | Bytes | SHA-256 |
| --- | --- | --- |
| a7-2-docs-10bb1fa-ba5e53 | 121712 | caaa1ee45c5305489d0232b4cdb7a8c9a6952a22e916abd242f0a1aae1c3aa20 |
| a7-2-negative-10bb1fa-1b85a4 | 98875 | 9305256d975b4b21bf83ece663cb1fc5b7fd2d1c5bd8ad22c8a563216ec361b3 |
| a7-2-attach-10bb1fa-156c41 | 121716 | 3c0749abe47bd561482f3e55d871b3cc15d701aa8d8a1e7d151efefa72ac15ea |
| a7-2-crash-10bb1fa-689460 | 92631 | 7a4ad9474f08e1ff25eeadffc0b84737218ae939f4ad05116ee6e70a7f6ac954 |
| a7-2-final-attach-a639d97-f9391c | 121828 | 5c2ba719acbfd132ec6618e4fc41df23efa29f176a88b0e553005d6752d8e4bb |

Preservation JSON сравнивает primary inventory и A3 file hashes после A2 и после
постобработки; MATCHED. Attach не меняет primary/receipt/report bytes. Diagnostic
partial файлы также сохранены при повторном continue. Исторические owner Evidence
не исполнялись, не хешировались целиком и не изменялись. Raw case snapshots —
архивные byte observations с оригинальными absolute bindings, не relocation новых
registered runs. Полные reports/receipts находятся в исходных новых run directories;
все workflow outcomes и completion manifests — в соответствующих workflow dirs.

## Граница owner handoff и ограничения

После final documentation commit готовится отдельный PREPARED owner workflow на
его фактическом чистом SHA. Exact identity/hash, script и expected log/output paths
регистрируются вне Git в owner-workflow.json; owner-workflow.sh привязан к этому
заданию и к его XDG reservation namespace. Его start не исполнялся Codex.

```bash
bash "$HOME/ANIMA-Evidence/development-sources/A7.2/coordinator-6ba27c0de1/owner-workflow.sh" inspect
bash "$HOME/ANIMA-Evidence/development-sources/A7.2/coordinator-6ba27c0de1/owner-workflow.sh" start
bash "$HOME/ANIMA-Evidence/development-sources/A7.2/coordinator-6ba27c0de1/owner-workflow.sh" status
```

Inspect показывает реальную область, argv, snapshots, grants и limits. Start —
явное подтверждение именно этого task и detached запуск; status возвращает
technical delivery DTO с exact report/ZIP/hash/verification без manual metadata
transfer. coordinator.log сохраняется в workflow directory. A7.3 human summary
отсутствует, GUI не изменялся.

Ограничения: один run/package, Linux/current Python, tool/Python pinning,
консервативные UNKNOWN/UNCERTAIN windows, один reservation namespace, отсутствие
автоматической очистки/повторного execution/partial recovery и OS sandbox.
Повреждённый ledger требует отдельного решения, не truncation. A4 recovery-report
limitation сохранено. Известных открытых backend defects в этой проверенной области
не подтверждено; DEFECTS.json регистрирует три закрытых дефекта новой реализации,
а не findings R9.5. User owner workflow NOT_RUN, A7.3–A7.5/A6.5 не начаты;
отдельное решение владельца и end-to-end acceptance не заменяются этими checks.
