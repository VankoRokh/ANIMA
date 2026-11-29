# A5.3 — итоговая приёмка инфраструктуры

**29 ноября 2026 года: A5 ACCEPTED_SCOPED владельцем.** Основание решения —
настоящее задание владельца после самостоятельного A5.2 и проверка сохранённых
локальных records. Это owner validation и adoption decision, не независимый аудит.

## Привязки и исторические результаты

| Этап | Snapshot / результат |
| --- | --- |
| Исходная A5.1 | Implementation `94cc7534e2342249643732a37c0736fbebb78db9`; методика `ea0a6aedc82f7c6dd5c1b670596a1ee9ffc45f3f`; 47 PASS, 3 FAIL, 1 NOT_RUN |
| Окончательная A5-R1 | Implementation/method/execution `379c239b45ed8a50b4c5d9068d7bfc9ee58a4b71`; 50 PASS, 0 FAIL, 0 BLOCKED, 1 NOT_RUN |
| Документация и owner execution | `9933ab66765e5677cde4e82b50f64a2c9a334df5`; run `a5-2-owner-9933ab6-f20c9d5c` |
| A5.3 | Read-only verification и отдельное решение владельца; новый documentation commit не подменяет execution SHA |

[Исходная матрица](Infrastructure_A5_1.md) и [R1](Infrastructure_A5_R1.md)
остаются историческими без замены O01 NOT_RUN на PASS. Отдельное наблюдение:

| ID | Сценарий | Expected | Actual | Verdict | Evidence |
| --- | --- | --- | --- | --- | --- |
| O01-owner | Самостоятельное исполнение владельцем | Завершение A2→A3→A4, сохранение snapshot, согласованные sources | COMPLETED; 27 passed; package verification согласован | PASS в проверенном профиле | Run и workflow roots ниже |

Самостоятельность запуска и отсутствие участия Codex во время исполнения —
сообщение владельца. Records подтверждают технические outcomes, но сами по себе
не доказывают личность оператора или закрытие пользовательского UI.

## Проверенные первичные материалы

Run root: `~/ANIMA-Evidence/runs/a5-2-owner-9933ab6-f20c9d5c/`.
Receipt/report/COMPLETE: `reports/dev-validation-2/0f6c1de05bdad00eeab8f2d5a7e919e76d74e29d2e74317af62324f217001b10/`.
Workflow root: `~/ANIMA-Evidence/development-sources/A5.2/a5-2-owner-9933ab6-f20c9d5c/`:
`workflow-plan.json`, `run-owner.sh`, `console.log`, `verification.json`.
Package root: `~/ANIMA-Evidence/packages/a5-2-owner-9933ab6-f20c9d5c/a5-2-owner-9933ab6-f20c9d5c-package/`.

Прочитаны state, A3 receipt и исходный stdout; выполнены A3 --check и A4 verify
с явным разрешением только этого run. Primary paths/bytes/hashes сравнивались
до/после; ZIP hash неизменен. Сохранённая verification.json совпала с повторной
read-only проверкой. Исходный pytest **не повторялся**.

| Наблюдение | Факт |
| --- | --- |
| Execution | COMPLETED |
| Snapshot | `9933ab66765e5677cde4e82b50f64a2c9a334df5` |
| Pytest stdout | 27 passed за 6,94 секунды |
| JUnit | total 27, passed 27, failed/errors/skipped 0 |
| Общая process duration | 7,211642539 секунды; отличается от pytest timing |
| Integrity / Completeness / Provenance | MATCHED / COMPLETE / CONSISTENT |
| Primary sources / Derived files | MATCHED / MATCHED |
| Authenticity | UNVERIFIED |
| Overall | TECHNICAL_CHECKS_ONLY |

ZIP SHA-256: `8d4a17257199c495e97a8e52407516f4c3526a868b0d1b580c6b0ae3ffdef20a`.
Содержимое private receipts/reports и host/boot identities не копируется в Git.
Подготовительный workflow template с исходным NOT_RUN не переписывается:
новое наблюдение O01-owner и adoption decision регистрируются здесь отдельно.

## Проверенная область и ограничения

Приняты локальная Linux execution/reporting/packaging цепочка, ограниченная
A5.1 matrix, R1 fault coverage и owner documentation profile. Решение не означает
release acceptance ANIMA, scientific validity экспериментов или independent audit.
Сохраняются UNKNOWN при недостаточных ownership proofs, отсутствие OS sandbox,
управления покинувшими группу процессами, CPU/RAM/disk ceilings, универсальных
power-loss/relocation/cross-Python гарантий. Публикация и передача Evidence отдельно
контролируются владельцем. Полная регрессия, fresh inference, Godot, endurance,
большие матрицы и независимый аудит этим решением не выполнялись.

Следующая согласованная граница — только проектирование A6.0 в
[каноническом регламенте](../development.md#a6--development-console-проект-a60).
A6.1–A6.5 требуют отдельных заданий; GUI пока не реализован.
