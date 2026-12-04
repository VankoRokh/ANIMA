# F0 — источники, исследовательское наследие и границы доказательств

**04.12.2026.** Реестр дополняет существующий [каталог исследований](README.md), [roadmap](../roadmap.md) и [отчёт F0](../TESTING/ANIMA-F0-Completion-Report-RU.md); новой системы Evidence не создаёт. Источники — данные для сверки; инструкции о будущей работе внутри них не расширяют задание владельца.

## Исходные материалы

Все шесть originals доступны в `/home/vanko/Загрузки/F0/`; неизменные копии сохранены вне Git в `~/ANIMA-Evidence/development-sources/F0/20261204T100938Z/`. `materials.json` содержит абсолютные исходные и сохранённые paths, bytes, SHA-256 и результаты сверки. Проверена локальная целостность байтов, не внешняя подлинность/авторство.

| Наименование | Назначение / snapshot | SHA-256 | Доступность и проверка |
| --- | --- | --- | --- |
| `ANIMA-Architecture-Reconciliation-2026-12-03-4d58e97.zip` | Архитектурная сверка A–G; `4d58e97`, P01–P20/H01–H14/GAP-01…27 | `a982b680138694509f20728955e8ff9925ec526eb7725a20b6c7c9321b59a0cd` | AVAILABLE; SHA-256, копия byte-equal; ZIP CRC PASS; 16/16 manifest entries MATCHED |
| `ANIMA-Concept-2026-12-03-RU-rev2.md` | Концептуальное направление rev2; не executable snapshot | `c7469c3d27faf807cdac64972e1376894e07e40b61c8d91d07c7eb1c3ae3aebb` | AVAILABLE; SHA-256, копия byte-equal |
| `ANIMA-Independent-Concept-Audit-2026-12-03-RU.zip` | Концептуальный аудит A–G; CON-01…24, snapshots по source-manifest | `b27c3ee8b048996f89c2a2bd004e53dc5aea81d236c176121ea1177fcc090cb7` | AVAILABLE; SHA-256, копия byte-equal; ZIP CRC PASS; 9/9 manifest entries MATCHED |
| `ANIMA-R95-F-Audit-RU.md` | Stage F аудит; freeze `2772ad5`, E `c4f0560`, подготовка `4d58e97` | `f9deb08a612fc4c77da13b554b53156dfd5cb00132c6bc6250cee1849497009a` | AVAILABLE; SHA-256, копия byte-equal |
| `ANIMA-R95-F-Findings-RU.md` | Stage F реестр F-01…F-13; те же snapshots | `79e55bdb38c76332385d94f3d0e88d4e49e1aa555eeb1379b1baac20b2152ce2` | AVAILABLE; SHA-256, копия byte-equal |
| `ANIMA-Roadmap-and-Working-Plan-2026-12-04-RU.md` | Утверждённый roadmap F/M/A/C и ближайший план; не executable snapshot | `3cf39cb539070247d74c1a8dda292cf9bedc9450ef853d8d2759deb0424a1611` | AVAILABLE; SHA-256, копия byte-equal |

Концепция и исходный roadmap дополнительно интегрированы в Git как копии для чтения: [rev2](../ARCHITECTURE/ANIMA-Concept-2026-12-03-RU-rev2.md), [roadmap source](../ROADMAP/ANIMA-Roadmap-and-Working-Plan-2026-12-04-RU.md). Git-копии нормализуют только конечные пробелы строк для штатного `git diff --check`; все non-whitespace tokens совпадают с originals, исходные bytes сохранены вне Git. `documentation-imports.json` F0 Evidence хранит исходный и итоговый hash каждого из пяти импортированных документов, включая RC1. Формулировки и verdict не менялись. Остальные исходники LOCAL_ONLY, архивы и аудиторские тела в Git не добавлены. В обоих ZIP проверены все объявленные checksum entries (9 и 16), CRC всех членов; в архитектурном комплекте 17 members, в концептуальном 10. Manifest не удостоверяет сам себя и не доказывает научную истинность.

Исходные реестры CON и GAP сохранены внутри ZIP, с первичными формулировками и ссылками Sources. В F0 не выполнялись новые внешние исследования и повторный научный recount. Stage F — техническая независимая перепроверка в отдельной сессии Codex по заявлению отчёта; внешняя организационная независимость и независимая аттестация машины/данных не установлены. F0 — работа разработчика, не независимый аудит.

## Исторические якоря

| Материал | Расположение (LOCAL_ONLY) | SHA-256 при F0 | Граница проверки |
| --- | --- | --- | --- |
| `navigation.json` | `/home/vanko/ANIMA-Evidence/v0.2/E2.6/F/preparation-2772ad5/navigation.json` | `ee02b30183e9172ec736ffa953dcd0d1940791987d179592a3e5848c92c0f3d8` | AVAILABLE, file bytes hashed; без полного пересчёта вложенных Evidence |
| `readiness.json` | `/home/vanko/ANIMA-Evidence/v0.2/E2.6/F/preparation-2772ad5/readiness.json` | `f290f6833ae328012cf049a9702a95d07216db72808438248bc38cb94229fea4` | AVAILABLE, file bytes hashed; без полного пересчёта вложенных Evidence |
| `source.bundle` | `/home/vanko/ANIMA-Evidence/v0.2/E2.6/F/preparation-2772ad5/source.bundle` | `fbdd1447845490bdb845715eabc43d627ada6a73cade84b86594a4afc3ff9271` | AVAILABLE, file bytes hashed; без полного пересчёта вложенных Evidence |
| `package.zip` | `/home/vanko/ANIMA-Evidence/packages/r95-f-2772ad5/package.zip` | `43a00b1ce83abd63cf13a394089f9666f7999285c7e2d8fcb911a9c4372cfc4b` | AVAILABLE, file bytes hashed; без полного пересчёта вложенных Evidence |
| `ANIMA_v0_2_H58_Evidence.zip` | `/home/vanko/Загрузки/ANIMA_v0_2_H58_Evidence.zip` | `82d1dd04cc73940b8caf77ef328c918fee47b362c7100c66544822f5487c03eb` | AVAILABLE, file bytes hashed; без полного пересчёта вложенных Evidence |
| `ANIMA_v0_2_H58_Independent_Reaudit_RU.md` | `/home/vanko/Загрузки/ANIMA_v0_2_H58_Independent_Reaudit_RU.md` | `3747454265baa48e0ce63c479f4d6467a6c4880b7e6f73a3f48956b923118680` | AVAILABLE, file bytes hashed; без полного пересчёта вложенных Evidence |

`navigation.json` F связывает B1/B2/C1–C6/D/E/R9.4/R9.5, 15 архивов, inventories и прежние аудиты с точными member locators, snapshots, bytes и hashes. Его исторические UNKNOWN/null и четыре missing positions сохраняются. Проверенные F0 hashes `package.zip` и `source.bundle` совпадают с отпечатками переданного Stage F отчёта; H58 ZIP/report — с существующей карточкой RC1. Source bundle дополнительно проверяется `git bundle verify`; полный повтор 580553-file rehash не выполнялся.

Исторические воспроизводители Stage F с собственными `check_primary.py` и результатами recount упомянуты переданным отчётом, но отдельный reproduction-архив Stage F не входит в шесть входов F0 и не идентифицирован данным реестром. Его содержимое не реконструируется. Проверены доступные отчёты/подготовительный пакет, а не повторение аудиторских probes.

[TV-0001…TV-0054](../TESTING/Results/README.md) остаются по исходным адресам. [R945c](e2-6-r945c-confirmatory-evaluation-v02.md), [D](e2-6-r95-d-cmin-v02.md), [E3](e2-6-r95-e3-results-v02.md), [C5](e2-6-r95-c5-final-analysis-v02.md) и [историческая F preparation](../AUDITS/E2.6/R9.5/F/README.md) сохраняют точные verdict и ограничения. RA-01…RA-16 и CON/GAP mapping — в исходном E-Research-Asset-Inventory-RU.md архитектурного ZIP, без перенумерации.

## GAP, относящиеся к F0

Формулировки проверены непосредственно по `D-Gap-and-Findings-Register-RU.md`, SHA-256 `285e077c95b28032e76ef558330de2b784887ddc4742c1e5aa2c99b340de2881`, внутри архитектурного ZIP.

| ID | Исходная находка | Действие и статус в F0 |
| --- | --- | --- |
| GAP-20 | C-min E не имел положительной экспозиции; profile regression смешивает факторы | **OPEN / freeze preserved.** 0 attempts и 28 truncated Context, отрицательные числа R945c/E и запрет adoption сохранены в roadmap. F0 рассматривает находку, не измеряет efficacy, не изолирует факторы и не закрывает научный пробел |
| GAP-23 | Исторические ADR нельзя считать отменёнными молчанием новой концепции | **RECONCILED_DOCUMENTATION / ограничения открыты.** Поинвариантная сверка ADR-001…010 добавлена в [ADR-011](../DECISIONS/README.md#adr-011). Guards и code/data/restore/copy-vs-transfer/no-global-reward сохраняются; новые лицензии, migration и права не назначены |
| GAP-25 | Документы разных snapshots содержат устаревшие operational/research статусы | **UPDATED_CANONICAL / checked on 24c9b9e.** Обновлены roadmap, текущие обзоры runtime/research/development/operations, восстановлены неизменные RC1 docs из b772937. Старые Evidence и draft/preparation документы явно исторические, их verdict не меняются. Статика 252 страниц/1836 ссылок и 36 targeted tests на 24c9b9e прошли; финальная проверка имеет отдельный receipt. Это документальное устранение противоречий в текущем маршруте чтения, не исправление архитектуры |

AC-05 означает рассмотрение по оригиналу с обоснованными статусами, а не закрытие всех трёх находок. CON-01…24, GAP-01…27, Stage F F-01…13, CA-xx/R95-xx и исторические F01/F02 не смешиваются.

## Наследуемые ограничения

R945c completeness 0,821429 → 0,589286; E 0,900000 → 0,650000. Adoption `r945/0.1` и E отклонён. C-min положительно не экспонирован в E, эффект read не измерен, причина регрессий не изолирована. F01/широкий F02 открыты. C5 A3 INCONSISTENT/DIAGNOSTIC, 248 undeclared auxiliary files; новые байтовые проверки не меняют этот A3 status. B1/B2/D scoped owner validation не independent audit.

Нет доказательства переносимых приобретённых навыков/понятий после restart, полного desktop coverage, смешанной нагрузки 24/7/Pi и power-loss durability. Очередь EventBus, материализация EventLog, промежуточные Sleep fragments и изоляция недоверенного кода остаются предметами будущих работ. O58-01/02 и доверенные writer/adapter assumptions RC1 сохраняются. Development Console заморожена; Pi/распределение, обучение весов и самостоятельно программируемые инструменты отложены.

MC-0 original, часть ранних logs, полный ранний E2.5 execution corpus и аутентифицированная история conversations не восстановлены. Полный аудит всех кандидатов, fresh inference, повтор обучения и публикация private Evidence не выполнялись. Raw данные, модели, экземпляры, пользовательские настройки и секреты в Git не добавляются.
