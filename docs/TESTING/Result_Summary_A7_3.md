# A7.3 — проверка deterministic summary

Норматив — [A7.3](../development.md#a73--deterministic-result-summary).
Основа: `685508455d140329d8a65b5528f517e135fb0df7`. Это Feature/integration checks,
не окончательная A7.5/A6.5 acceptance и не независимый аудит.

## Область и expected outcomes

Новые synthetic repositories, owned subprocesses и временные каталоги. Короткие
наборы разделены на contracts и process integration; deadlines A7.2 не повышаются.
Runtime/GUI/A2–A4/A7.1 не меняются. Historical owner run не исполняется повторно.

| ID | Область | Expected |
| --- | --- | --- |
| S01 | Normalization 1/2, exact receipt/task/source bindings | Exact A3 metrics; wrong binding → notice без подтверждённых counts |
| S02 | Positive/negative/required SKIP/collection errors/generic | Original/normalized/trusted отдельно; UNKNOWN/null сохраняются |
| S03 | Groups и duration domains | Нет суммирования overlapping/разнородных групп; steps не testcase counts |
| S04 | Determinism/reload | Canonical JSON/Markdown одинаковы, immutable primary не заменяется |
| S05 | Missing/corrupt A3/reporting failure | WORKFLOW_NOTICE; причина и допустимое действие, метрики неизвестны |
| S06 | Permissions и legacy compatibility | До grants нет primary reads; v1 не получает summary operation |
| S07 | Real positive/intentional failing pytest through workflow v2 | A3 → primary summary до resolver; A4 сохраняет negative criteria |
| S08 | Packaging/prepare error после summary | Primary summary доступна; delivery BLOCKED/ошибка отдельны |
| S09 | Partial summary | Оригинал сохранён; ERROR явно зарегистрирован, разрешённая упаковка может продолжаться |
| S10 | SIGKILL на summary/delivery publication | Explicit continue без повторного A2; прежние primary bytes/run/package ID |
| S11 | Verification negative | Dimensions и raw outcome сохраняются, нет общего PASS |
| S12 | Retrospective owner | Exact counts из receipt, старые primary/A3/task/approval/ledger/completion/ZIP bytes MATCHED |

Tests: [test_dev_summary.py](../../tests/test_dev_summary.py), отдельно safety regression
[test_dev_workflow.py](../../tests/test_dev_workflow.py). В последнем fixture явно
использует task v1 для проверки прежних contracts, не подменяя их новыми stages.

## RED observations

Локальные новые Evidence:
`~/ANIMA-Evidence/development-sources/A7.3/summary-bf1a108513/`.

- initial.xml: primary повторное чтение обнаружило другой completion hash.
  Renderer использовал repr словарей и insertion order ссылок в Markdown.
  targeted-second.xml сохраняет неполное исправление (ссылки ещё не сортировались).
  Полная canonical serialization и sorted links/dimensions дали determinism GREEN.
- targeted-third.xml: required SKIP не имел сообщения о неизвестной причине,
  потому что renderer ожидал SKIPPED вместо фактического A3 case enum SKIP.
  Используется A3 enum, исходные A3 bytes и normalization не менялись.
- a72-contracts.xml: 47 PASS, 2 FAIL — v2 result schema требовала task в минимальном
  worker context до initialization. Добавлен уже валидированный task до private reads;
  ошибки initialization/deadline вновь сохраняются в durable channel.
- targeted-fourth.xml: 34 PASS исходного набора до дополнительных safety cases.
  Финальный набор и source binding регистрируются отдельно ниже.

Assertions и expected outcomes не ослаблялись. Raw JUnit skip/failure text A3 не
нормализует: отсутствие причин обозначается явно, данные не реконструируются.

## Owner A7.2 read-only observation

Workflow `a7-2-owner-6855084-15b0d4`: решение владельца ACCEPTED_SCOPED для
подтверждённого цикла. Exact owner результаты зарегистрированы в каноническом A7.3.
Первичная read-only inventory до изменений сохранена в owner-before.json;
owner-preservation.json сравнивает выбранные owner workflow/run/package files.
Retrospective root: `~/ANIMA-Evidence/workflows/a7-3-retrospective-owner-6855084-bf1a10/`.
Exact bundle ref — owner-retrospective.json в новом Evidence root. Сам старый
workflow не получает файлов summary, новых stages/approval или completion.

## Границы последующего owner запуска

После final clean commit готовится новый documentation workflow v2. Codex его
только prepare/inspect; owner execution NOT_RUN. Владелец получает inspect, один
явный approve+detached start и summary. Изменение tool/Python/checkout требует
нового согласованного задания, не обхода guards. A7.4/A7.5/A6.5 не начаты.

## Итоговое исполнение

Initial implementation/method: `4622395397263b4998b49bc70e0c7217e35c9113`.
Final implementation после compact presentation refinement:
`7976b2210e2c1f2872203dee3e4ff5d695b475fe`.
Refinement изменил только renderer и assertion видимости collection errors;
A7.2 execution/storage/backend code не менялся после 4622395.

| Набор | Source | Actual |
| --- | --- | --- |
| A7.3 contracts | 7976b22 | 34 PASS / 17.87 s |
| A7.3 process integration/faults | 7976b22 | 9 PASS / 25.16 s |
| A7.2 safety contracts | 4622395 | 49 PASS / 55.59 s |
| A7.2 crash windows | 4622395 | 11 PASS / 33.21 s |
| A2/A5-R1/A3/A4/A7.1 | 4622395 | 186 PASS / 30.10 s |
| Дополнительные persistent integration cases | 4622395 | 7 PASS / 15.99 s |

Во всех перечисленных наборах 0 failures/errors/skipped. XML durations отдельно
сохранены, таблица использует console time. 43 A7.3 cases не суммируются с
повторами/persistent cases или testcase counts самих demonstration runs.
validation-matrix.json хранит exact test IDs/source bindings. GUI не менялся;
AST всех 16 GUI modules и трёх infrastructure modules — PASS. Static/project/
documentation checks выполняются перед и после final documentation commit.

Persistent synthetic root (не pytest auto-cleanup):
`~/.local/state/anima-development-workflow/a7-3-integration-4622395-bf1a10/`.
persistent-demonstrations.json содержит exact workflow/run/report/package refs.
Семь случаев: положительный actual pytest, intentional test FAIL, prepare/build/
resolver failure после summary, partial summary с разрешённой упаковкой и reporting
error с WORKFLOW_NOTICE. Primary inventory для доступных exact receipts MATCHED;
summary counts сравниваются с exact receipt. Source identity старых fixtures
сохранена; они не возобновлялись новым renderer после tool hash change.

| Demonstration (подкаталог persistent root) | ZIP bytes | SHA-256 |
| --- | --- | --- |
| test_actual_prepared_pytest_wo0 | 98469 | c806c2b235e6e235b686cbab5106e3394a78a4df5cca133bd392e798792023cf |
| test_actual_prepared_pytest_wo1 | 98995 | 0a2e71e0633d6e819ec5abb85ce4a02fc924f6a049b9a21101edc71274ed6759 |
| test_summary_survives_packagin2 (primary summary ERROR) | 92899 | 8eb5dba55fd9e528eb7f641dcaca02e0dd8685d32aa93c41b929f29389b1e4d2 |

ZIP каждого — `packages/profile-package/package.zip`. Сохранённые A4 observations:
Integrity MATCHED, Completeness COMPLETE, Provenance CONSISTENT, Authenticity
UNVERIFIED, TECHNICAL_CHECKS_ONLY. Третий пакет не означает успешную primary summary:
summary_available=false и ERROR stage/next action сохранены. Ошибки других стадий
оставили primary summary доступной и BLOCKED overlay. SIGKILL tests на after_summary,
before/after_delivery_publication сохранили primary bytes и marker START/END ровно
одного execution; explicit continue использовал прежний package ID.

Final-renderer owner retrospective:
`~/ANIMA-Evidence/workflows/a7-3-owner-summary-7976b22-bf1a10/`, exact bundle в
owner-summary-final.json. owner-preservation-final.json: 109 выбранных файлов
owner workflow/run/package MATCHED, включая A3/task/approval/ledger/completion/ZIP.
Оригинальная ранняя retrospective и её source identity также сохранены отдельно.

## Примеры смыслового представления

- Positive: execution COMPLETED; criterion PASS/trusted=true; passed=1,
  failed/errors/skipped=0. A3 validation и A4 dimensions показываются отдельно.
- Intentional negative: execution COMPLETED; criterion FAIL; failed=1, passed=0;
  проблемный test ID вынесен в сводку. Workflow delivery может быть COMPLETED.
- Reporting error: WORKFLOW_NOTICE; execution известен из outcome, testcase metrics
  неизвестны, reporting reason и следующий допустимый шаг доступны; пакет не выдан
  за готовый. Notice сохранён до остановки resolver.
- Partial summary: ERROR primary stage, прежние partial bytes сохранены; технический
  пакет может быть готов, но primary summary не объявляется доставленной.

A7.4 получает read-only DTO `dev_summary.view`; не пересчитывает counts/verdicts.
Ограничения: один logical run, bounded 4 MiB structured records; группы не суммируются,
100 problematic cases на группу с omitted count; причины, не зарегистрированные A3,
не восстанавливаются. Partial summary требует owner решения; отсутствует OS sandbox,
automatic A2 retry/reconciliation/partial cleanup. Authenticity UNVERIFIED сохраняется.

Готовые команды нового owner workflow будут сохранены вне Git в owner-workflow.sh
и owner-workflow.json в Evidence root. Использование: `inspect`, затем явный `start`,
после завершения — `summary`; `status` доступен для технической диагностики. Owner
workflow NOT_RUN до самостоятельного решения владельца. A7.5/A6.5 не принимались.
