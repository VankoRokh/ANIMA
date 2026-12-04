# ANIMA — F0: отчёт о подготовке новой основы разработки

**Дата:** 04.12.2026. **Технический статус:** `F0_READY_FOR_OWNER_REVIEW`.
**Основа:** `4d58e971b607518ff10ec98a962f9d45309a578f`.
**Рабочая ветка:** `work/anima-f0-foundation`.
**Приёмка владельцем:** окончательно выполнена 04.12.2026 в заявленной headless-области; отдельная поздняя запись — §13. Технический статус выше и сведения §1–12 отражают передачу результатов до этого решения.

## 1. Резюме

Зафиксированы утверждение направления rev2 от 04.12.2026, roadmap F/M/A/C, сквозное требование v1.0 и шесть решений владельца. Оригиналы концепции и плана сохранены побайтно. Обновлены канонические статусы; сохранены отрицательные результаты R945c/E и freeze отклонённых профилей. Аудиторские материалы сохранены вне Git с SHA-256 и трассировкой. Выбрана база, создана новая ветка; runtime, модели, конфигурации, тесты и исторические Evidence не изменены.

Короткие проверки исходного SHA и проверенной точки F0 `d02f765d60830aecb796f13fd930436ce45c2007` прошли на своих snapshots. После исправления организации испытаний оба новых полных запуска завершены: **3784 PASS / 0 FAIL / 0 ERROR / 38 SKIP** на каждом точном SHA; 3822 testcase identities, поимённые исходы и skip reasons совпадают. A2 COMPLETED, exit 0; A3 CONSISTENT, authoritative_final=true, issues/missing/unsupported отсутствуют. Пропуски desktop/Tk обоснованы headless окружением и не считаются PASS; сырые A2 criterion и A3 normalized status **UNKNOWN** сохраняются. Инженерная оценка F0 выполнена отдельно по фактическим JUnit и согласованной области.

Первоначальные отрицательные runs, RED/GREEN preflight и прежние NOT_RUN handoffs сохранены в истории (§7, §10–11) и во внешних Evidence без перезаписи. Окончательные наблюдения и hashes — §12. AC-10 и AC-11 — PASS в заявленной headless области; итоговая матрица AC-01…15 — §8. **F0_READY_FOR_OWNER_REVIEW** не означает принятие владельцем, release decision, научное подтверждение гипотез или разрешение F1. Результаты полной регрессии относятся только к 4d58e97 и d02f765; последующий документационный commit проходит свои короткие проверки.

## 2. Исходное состояние и preflight

| Поле | Наблюдение до изменения |
| --- | --- |
| Checkout | `/home/vanko/Projects/ANIMA` |
| Ветка | `codex/v02-e26-r95-f-audit-preparation` |
| HEAD и upstream | Оба `4d58e971b607518ff10ec98a962f9d45309a578f` |
| Tree | `b0e631df09971241d61c7e265b839df542fe3089` |
| Рабочее дерево | CLEAN; `git status --porcelain=v1 --untracked-files=all` пуст |
| Изменения владельца / untracked | Не обнаружены; ничего не удалено, не перемещено и не перезаписано |
| Origin | `git@github.com:VankoRokh/ANIMA.git` |
| Ветки/теги | Четыре обязательных snapshot доступны локально, исследовательские refs доступны в origin; теги v0.1 и v0.2.0-rc.1 подтверждены `ls-remote` |
| Существующие worktrees | Зарегистрированы в preflight.json; не переключались и не удалялись |
| Развитие / Evidence | Прочитаны AGENTS.md, development.md, verification.md, documentation.md, workspace.md, текущие канонические индексы |

Доступ к origin в исходной ограниченной среде отказал из-за проверки `/etc/ssh/ssh_config.d/20-systemd-ssh-proxy.conf`; та же штатная команда в разрешённой среде выполнена успешно. SSH/Git config не менялись. Канонические точки: [roadmap](../roadmap.md), [system](../system/README.md), [research](../RESEARCH/README.md), [история](../history/README.md), [версии](../versions/README.md), [Verification](../verification.md). `project.json` и AUTO-блоки — исторический Stage registry, не текущий план; менять их ради нового направления не требовалось.

## 3. Материалы и целостность

Все шесть обязательных материалов доступны. [Реестр источников](../RESEARCH/f0-foundation-sources-2026-12-04.md) содержит названия, назначения, snapshots, пути, SHA-256, доступность и пределы проверки. ZIP CRC — PASS; 9/9 checksum entries концептуального аудита и 16/16 архитектурной сверки MATCHED. Копии originals byte-equal. Оригинальная rev2, включая исторический «проект для согласования», не редактировалась; отдельная запись утверждения — в roadmap.

У пяти импортированных Git-копий (rev2, roadmap и три RC1 records) штатная проверка whitespace выявила исходные пробелы Markdown на концах строк. В copies для чтения нормализованы только эти пробелы, non-whitespace tokens идентичны. Originals вне Git и blobs RC1 в b772937 нетронуты; пары исходных/итоговых SHA-256 — `documentation-imports.json`. Содержимое концепции, исторический статус и verdict не переписаны. Проверка не отключалась и не ослаблялась.

Локальный диагностический каталог (далее **F0 Evidence**):
`/home/vanko/ANIMA-Evidence/development-sources/F0/20261204T100938Z/`.
Там `materials.json`, `preflight.json`, `remote-refs.stdout`, `snapshot-comparison.json`, `history-since-rc.txt`, `historical-anchors.json`, исходные шесть файлов и результаты коротких проверок. Первичные аудиторские тела, архивы, модели и экземпляры в Git не добавлены.

Сохранены оригинальные CON-01…24, GAP-01…27, P01–P20, H01–H14; Stage F F-01…13 и исторические F01/F02 не смешаны. Проверка локальных bytes не доказывает authenticity. Состав RA-01…16 архитектурной сверки и navigation.json F сохраняют трассировку исторических исследований. Большие архивы не дублировались и не проходили новый полный recount.

## 4. Сравнение базовых snapshots

Все кандидаты лежат на общей линии потомков RC1, `c4f0560 → 2772ad5 → 4d58e97` — последовательные commits. История и точные subtree IDs сохранены в `snapshot-comparison.json`. Ни один отрицательный научный verdict не трактуется как доказательство поломки всех последующих инженерных изменений.

| Кандидат | Происхождение и diff от RC1 | Инженерные преимущества / подтверждение | Эксперименты, ограничения и решение |
| --- | --- | --- | --- |
| `1364e62634669ef553df0b2f2d7a1159d404383f` | Проверенный RC1/H5.8, tag v0.2.0-rc.1, +0 commits | Исторические 2315 repository tests, 62 original probes, 235 reviewer checks по карточке RC1; bounded Memory/Knowledge/Context/recovery | Доверенные writers/adapters, O58-01/02, не power-loss/ARM/LLM proof. Нет поздних termination/source-binding/spatial hardening и A2–A7 tooling. **Не выбран:** потеря полезных исправлений и необходимость переносов |
| `c4f05607dda18625521c67d9709b23f6c9182f59` | Подготовка и фактическое исполнение E; +383 commits, 292 files, +51613/−233 lines | Поздние canonical termination, source validation, пространственные admission fixes, version-aware replay/evaluation, A2/A3 | Содержит opt-in r945/C-min/Console, научный E FAIL; D 3784/0/38 — историческое подтверждение на другом точном SHA, не новый PASS c4f. **Не выбран:** нет итоговой E3/freeze навигации |
| `2772ad5294135dfc65b7f1f465fb83c058881e46` | Финальный E3 freeze; +384 commits, 295 files, +52159/−233 lines | Тот же executable tree, добавлены E3, 28 paired и 56 semantic records, окончательный FAIL | Все runtime-ограничения c4f сохраняются. **Не выбран:** 4d58e97 добавляет необходимую F-навигацию без runtime-различий |
| `4d58e971b607518ff10ec98a962f9d45309a578f` | F preparation и архитектурная сверка; +385 commits, 299 files, +52468/−233 lines | Те же `anima/labs/scripts/tests/config` trees, добавлены F materials/gaps/reproduction; текущие короткие проверки выполнены на этом SHA | Экспериментальный код присутствует, его adoption отклонён; первые runs были отрицательны из-за размещения scratch (§7); исправленный полный run — 3784 PASS/0 FAIL/0 ERROR/38 desktop skips (§12). **Выбран:** технически пригоден в заявленной headless области; приёмка владельцем ожидается |

### Фактические инженерные отличия от RC1

`git diff 1364e62 4d58e97 -- anima config` показывает 13 изменённых/добавленных production Python paths: agent termination/transport/planner/runtime/store, FAST/DEEP transport checks, shared canonical ingress validation и opt-in CoreSpatialActionGate; из config добавлен только профиль пакетирования `config/development/standard-regression-1.json`. Контракты Memory и код штатной `release_v01`, `core/assembly.py`, `anima/memory/` и `anima/runtime.py` от RC1 не менялись. Presence spatial gate не включает его в базовую assembly.

Сохраняются CA-01/02 spatial operation identity и scoped execution admission (`b8e5d23`, `33dd8e6`), CA-03 source policy (`271700b`), CA-04/07 native call correlation/usage (`415c319`), canonical termination и failure lifecycle (`55f57d1`, `29255ac`, `6e3cc85`), diagnostic usage (`cadd788`), B1/B2 (`4a46572`, `f5476d0`, `82f3fa8`) и автономные A2/A3 инструменты (`3676725`, `30f0a56`). Их исходные тесты и старые ограничения сохранены; F0 не повторяет их полный аудит.

Риск сопровождения выбранной основы: большой lab/Console corpus остаётся в checkout; Console заморожена, исследовательские механизмы opt-in. Откат к RC1 был бы проще по размеру, но требовал бы отдельного согласованного набора переносов. При выбранном потомке кандидатов на cherry-pick нет: изменения уже унаследованы; массовый cherry-pick не выполнялся. Гибридной архитектуры не создано.

## 5. Результаты F0.1–F0.6

| Подэтап | Результат |
| --- | --- |
| F0.1 | Направление, дата утверждения, оригинальная rev2, Q1–Q6 и roadmap интегрированы; требование v1.0 дословно и с пояснениями закреплено; будущие испытания явно предложения |
| F0.2 | Исходники и исторические якоря доступны и хешированы в заявленной границе, сохранены namespaces и отрицательные результаты; отдельный reproduction ZIP Stage F не входит в шесть материалов и данным реестром не идентифицирован |
| F0.3 | Текущие canonical statuses обновлены; старые draft/preparation страницы явно исторические. RC1 документы восстановлены из существующего Git snapshot с нормализацией только конечных пробелов строк |
| F0.4 | Четыре кандидата фактически сравнены; выбран 4d58e97, ограничения и условность готовности раскрыты |
| F0.5 | Ветка work/anima-f0-foundation создана непосредственно от 4d58e97; изменения docs сохраняются новыми commits, исторические refs не переписаны |
| F0.6 | Короткие проверки и исправленные полные runs на 4d58e97/d02f765 зарегистрированы: по 3784 PASS/0 FAIL/0 ERROR/38 обоснованных skips; A3 CONSISTENT/authoritative. Все прежние отрицательные результаты сохранены |

## 6. Изменённые файлы и назначение

- `README.md`, `docs/README.md`, `docs/history/README.md`: текущая точка входа и переход от R9.5 к F/M/A/C.
- `docs/roadmap.md`: единственная текущая сводка утверждённого направления, v1.0, планов и ограничений.
- `docs/ARCHITECTURE/ANIMA-Concept-2026-12-03-RU-rev2.md`, `docs/ROADMAP/ANIMA-Roadmap-and-Working-Plan-2026-12-04-RU.md`: копии для чтения с нормализацией только конечных пробелов строк; побайтные originals сохранены вне Git, индексы обоих разделов дают маршрут чтения и контекст исторических статусов.
- `docs/versions/v0.2/{contract,acceptance,release-notes}.md`, `docs/versions/README.md`: возврат существующих RC1 records из b772937 с нормализацией только конечных пробелов строк и навигация; исторические verdict не изменены.
- `docs/system/README.md`, `docs/system/cognition.md`, `docs/operations.md`, `docs/development.md`, `docs/RESEARCH/README.md`: актуализация текущих статусов и разграничение исторических разрешений.
- `docs/AUDITS/E2.6/R9.5/F/README.md`: историческая preparation помечена отдельно от полученного результата Stage F; исходное тело оставлено.
- `docs/DECISIONS/README.md`: добавлен ADR-011 выбора основы и сверка инвариантов ADR-001…010; прежние ADR не переписаны.
- `docs/RESEARCH/f0-foundation-sources-2026-12-04.md`: источники, hashes, ограничения и GAP-20/23/25.
- `docs/TESTING/ANIMA-F0-Completion-Report-RU.md`: настоящий отчёт.

Изменения product runtime, тестов, config, исторических TV/fixtures, новых версий и релизов отсутствуют. Генерируемые AUTO-блоки актуальны, регенерация не требовалась.

## 7. Технические проверки

### Условия и критерии, определённые до запуска

Linux x86_64, Python 3.14.4, pytest 9.1.1, SQLite 3.46.1 и platform записаны в `baseline/results.json`; полный environment с секретами не сохраняется. DISPLAY/WAYLAND_DISPLAY исключены. Вызовы выполняются с `-B`, cacheprovider отключён; pytest temporary paths размещены в новом F0 Evidence. `run_release_v01_gate` изучен до запуска: создаёт собственные новые временные данные через TemporaryDirectory, 128 report events, базовый и отдельный SQLite sandbox-профили, stop/reopen/readback. LLM/Godot/Pi и данные рабочего экземпляра не используются.

Критерии: exit 0 static/checks, 0 failed/errors targeted tests, валидный JUnit с отдельными counts; `FUNCTIONAL_GATE_PASS`, source SHA точен, `checkout_clean=true`, model_calls=0, identity_reopen=true, source_links=ALL_ACCOUNTED и sandbox_effects=1. Resource timings — измерения, не новый SLO. Пропуски не PASS; научные H не считаются подтверждёнными.

### Исходная основа — точный SHA 4d58e971b607518ff10ec98a962f9d45309a578f

| Проверка / команда | Результат | Evidence |
| --- | --- | --- |
| `git fsck --full --no-reflogs` | PASS, exit 0 | baseline/fsck.stdout + stderr |
| `python3 -B scripts/update_docs.py --check` | PASS | baseline/generated.stdout |
| `bash scripts/check.sh` | PASS; 245 pages, 1789 local links, 503 Python, 3 JSON, 21 Bash | baseline/static.stdout |
| `.venv/bin/python -B -m pytest -q -p no:cacheprovider tests/test_documentation.py tests/test_release_v01.py tests/test_release_v01_acceptance.py tests/test_runtime.py` | **36 PASS / 0 FAIL / 0 SKIP**, 10.60 s pytest | baseline/targeted.xml, stdout, stderr; actual argv с --basetemp/--junitxml в results.json |
| `.venv/bin/python -B -m scripts.run_release_v01_gate --events 128 --report NEW_PATH` | FUNCTIONAL_GATE_PASS; 0 model calls, stop/reopen identity, Source links, 1 sandbox effect | baseline/functional.json; NEW_PATH = F0 Evidence/baseline/functional.json |
| Полная доступная регрессия | Исправленный повтор: **3784 PASS / 0 FAIL / 0 ERROR / 38 SKIP** | Окончательные данные §12; первый отрицательный run сохранён ниже |

После исходных проверок tracked/untracked tree CLEAN. Окружение: Linux-7.0.0-44-generic-x86_64-with-glibc2.43; память/задержки scoped, p95=10.443 ms, RSS=33692 KiB — не новое принятие R-08 и не доказательство cognition.

### Короткие проверки документационного кандидата и проверенной точки F0

Документационный кандидат **`24c9b9e00b6c0d6776c56f75e1afff789a944b05`**, tree `7d560932d33fb9de9d4929754fa779f8816b1c0c`, CLEAN до и после:

| Проверка | Фактический результат |
| --- | --- |
| `git diff 4d58e97 HEAD --check`, generated check | PASS, exit 0 |
| `bash scripts/check.sh` | PASS; 252 pages, 1836 local links, 503 Python, 3 JSON, 21 Bash; вся документация достижима |
| Те же четыре targeted suites | **36 passed, 0 failed/errors, 0 skipped**, 10.71 s |
| 128-event functional gate | FUNCTIONAL_GATE_PASS; model_calls=0, identity_reopen=true, source_links=ALL_ACCOUNTED, sandbox_effects=1 |
| Сохранность refs / source inputs / implementation subtrees | PASS, `preservation.json` |
| Full regression кандидата 24c9b9e | NOT_RUN; полная регрессия выполнена только на 4d58e97 и d02f765, см. ниже |

Первичные `candidate-checks/results.json`, `targeted.xml`, stdout/stderr и `functional.json` привязаны к указанному SHA. После кандидата меняются только настоящий отчёт и редакционное уточнение статуса проверки GAP-25; runtime tree остаётся тем же. Само число PASS не подтверждает H01–H14.

Короткие проверки **`d02f765d60830aecb796f13fd930436ce45c2007`**, tree `76b0852ca7077019ae64a20ddf7038b1c8422b1b`, записаны в первоначальном F0 Evidence `final-checks/`: 36 passed / 0 failed/errors/skipped, 12.38 s pytest; static/generated/diff checks и 128-event functional gate PASS, model_calls=0. Исходный `delivery.json` описывает передачу этой точки с полной регрессией NOT_RUN на момент передачи; он не переписывается после последующего исполнения.

### Первые полные регрессии — историческая отрицательная регистрация 4869679

| Поле | Baseline | Final, проверенная точка F0 |
| --- | --- | --- |
| Run ID | `f0-baseline-20261204T100938Z` | `f0-final-20261204T100938Z` |
| Точный SHA | `4d58e971b607518ff10ec98a962f9d45309a578f` | `d02f765d60830aecb796f13fd930436ce45c2007` |
| Tree | `b0e631df09971241d61c7e265b839df542fe3089` | `76b0852ca7077019ae64a20ddf7038b1c8422b1b` |
| PASS | 3633 | 3633 |
| FAIL | 138 | 138 |
| ERROR (setup) | 19 | 19 |
| SKIP | 32 | 32 |
| Всего уникальных testcase identities | 3822 | 3822 |
| pytest wall time по stdout | 343.62 s | 321.81 s |
| JUnit suite time | 343.246 s | 321.524 s |
| A2 step duration | 344.485 s | 322.482 s |
| A2 run duration | 344.548 s | 322.530 s |
| A2 state / criterion / exit | COMPLETED / FAIL / 1 | COMPLETED / FAIL / 1 |
| A3 | ERROR, `ValueError: Symlink destination`; отчёт/receipt отсутствуют | ERROR, `ValueError: Symlink destination`; отчёт/receipt отсутствуют |
| Checkout до/после | Точный SHA/tree, CLEAN | Точный SHA/tree, CLEAN |

Проверены `plan.json`/`plan.sha256`, привязка terminal к plan hash, равенство `terminal.outcomes[0]` и `steps/full-regression.result.json`, `start.checkout_before`, before/after SHA/tree/status, hashes и размеры JUnit/stdout/stderr, объявленный requirements-dev input. Все связи **MATCHED**. Это сверка локальной целостности и привязок; внешняя аттестация происхождения не заявляется.

Оба запуска используют Python 3.14.4 / pytest 9.1.1, Linux x86_64, одинаковое allowlisted headless environment (LANG/LC_ALL=C.UTF-8, PYTHONHASHSEED=0, PYTHONDONTWRITEBYTECODE=1, PYTHONUNBUFFERED=1, PATH=/usr/local/bin:/usr/bin:/bin). DISPLAY не передан. Абсолютный Python executable — `/home/vanko/Projects/ANIMA/.venv/bin/python`. Cwd baseline — `/home/vanko/Projects/ANIMA-F0-baseline-4d58e97`; cwd final — `/home/vanko/Projects/ANIMA`.

Фактически исполненный argv обоих runs (подстановка `{run_dir}` в result.json раскрыта в точный каталог запуска):

```text
/home/vanko/Projects/ANIMA/.venv/bin/python -B -m pytest -q -rs -p no:cacheprovider --basetemp={run_dir}/artifacts/pytest-tmp --junitxml={run_dir}/artifacts/full-regression.xml
```

Состав тестов сверён по паре `(classname, name)` для каждого JUnit testcase: 3822/3822 уникальны, дубликатов нет, tests только в baseline/final — 0/0. Изменений PASS/FAIL/ERROR/SKIP — **0**, сообщений FAIL/ERROR — **0**, skip reasons — **0**. Результаты двух запусков не суммируются как уникальный corpus. Деревья `anima/`, `labs/`, `scripts/`, `tests/`, `config/` у двух snapshots равны. Разница времени не оценивается как performance-эффект: отдельного сравнительного протокола нет.

### Разбор FAIL/ERROR и пропусков

| Причина первичного отрицательного исхода | Baseline | Final |
| --- | ---: | ---: |
| `ValueError: Workflow output inside historical Evidence` | 95 FAIL | 95 FAIL |
| `ValueError: Output inside historical Evidence` | 41 FAIL | 41 FAIL |
| `ValueError: Profile registry belongs outside Evidence` | 2 FAIL | 2 FAIL |
| Setup error `Workflow output inside historical Evidence` | 19 ERROR | 19 ERROR |
| `desktop unavailable` | 31 SKIP | 31 SKIP |
| `Tk display unavailable` | 1 SKIP | 1 SKIP |

Все 157 отрицательных исходов локализованы в infrastructure suites: workflow (48 FAIL), summary (46 FAIL), package (26 FAIL), workflow_profiles (8 FAIL), console_packaging (6 FAIL), console_audit_refinement (3 FAIL), console_workflows (1 FAIL + 19 setup ERROR). Тела 19 tests не исполнены из-за fixture setup; нулевых collection errors нельзя считать исполнением этих тел. 32 skips — ограничения headless среды, desktop coverage не доказан. Отличие от исторических 38 skips D не объявляется улучшением покрытия.

Предварительно выбранный Codex путь `--basetemp={run_dir}/artifacts/pytest-tmp` помещает synthetic package/workflow/profile roots внутрь `~/ANIMA-Evidence/runs/...`. Действующие guards в `dev_package.package_root`, `dev_workflow_records.output_root`, `dev_workflow_profiles.register_profile` запрещают такое размещение. Их отказ подтверждён сохранёнными traceback/messages. Это ошибка композиции подготовленного плана проверки, одинаково влияющая на обе точки; её нельзя выдавать за установленный новый дефект Core или убирать из counts как «ожидаемую». Guards не ослаблялись, FAIL/ERROR сохранены.

A3 отдельно обходит весь каталог run в `dev_report.inventory` и проверяет пути через `dev_runner.safe`, отвергающий symlinks. В scratch каждого run найдено по 1716 symlinks, включая pytest `*current` и synthetic fixtures; следовательно, scratch внутри источников A3 несовместим с этим inventory contract. В каждом `reporting-errors/*.json` записан `ValueError: Symlink destination`; `reports/` и итоговый A3 receipt отсутствуют. Статус CONSISTENT/UNKNOWN нормализации не выдумывается: A3 **не сформирован**. A2 намеренно сохраняет COMPLETED при criterion FAIL и отдельном сбое A3; COMPLETED не означает test PASS.

### Сохранение Evidence и пределы вывода

Первичные каталоги: `~/ANIMA-Evidence/runs/f0-baseline-20261204T100938Z` и `~/ANIMA-Evidence/runs/f0-final-20261204T100938Z`. Они читаются без изменения. Новая запись сравнения — `/home/vanko/ANIMA-Evidence/development-sources/F0/regression-registration-20261204T104813Z/`: `analysis.json` содержит весь состав cases/outcomes/skip reasons, durations и bindings; `primary-manifest-before.json` — контрольные суммы выбранных первичных файлов. После регистрации их неизменность проверяется отдельной записью. Новые данные анализа не являются восстановленным или независимым A3.

| Первичный файл | Baseline SHA-256 | Final SHA-256 |
| --- | --- | --- |
| `plan.json` | `7060b1d73e9992578f7a1f66ace996f5b48d9e4c47c06f3aed5f844e59c5003c` | `5bc657e23e7f63f4233bd646f6506c25af4ca78eec6e7dfde1c8fb67418814a2` |
| `artifacts/full-regression.xml` | `81f458d89bd0939f718025ab46a0e7fd682e8814663e3d0e3eee5b328c6c62e8` | `e6875b1e38ecf2e2182e6daa636373fffdfec40f89378727266f9447d3eefe54` |
| `steps/full-regression.stdout` | `87c3545290f27938bfd007c6237bb6c7df0916c5c793963fef0147f011bf528b` | `25b9bd4a2d8b6b82f0713fcd6843d6074f6800cdac65b13228a9ffa17e2f622c` |
| `steps/full-regression.stderr` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `terminal.json` | `af8126b12917551d04b61aa9a03017b154f2319235d1a24909620000651ab61f` | `f4cbe16527a898abaec1551fea12f6887440fb4647241f265cee5e1365eb43e5` |

На этапе 4869679 зелёная полная регрессия ещё не была получена; окончательная регистрация после исправления — §12. Исторические 3633 PASS подтверждают только соответствующие test cases на своих SHA; 138 FAIL, 19 ERROR и 32 SKIP не становятся PASS. Отсутствие поимённых отличий обосновывает AC-11 в наблюдаемой области, но не подтверждает поведение тел tests, не прошедших setup/guards, и не доказывает общую готовность основы, научные H, Pi/desktop coverage или корректность произвольных рабочих данных.

### Короткие проверки регистрации результатов на 4869679

До фиксации этой регистрации `git diff --check`, generated check и `scripts/check.sh` прошли; `tests/test_documentation.py` — **27 passed, 0 failed/errors/skipped за 7.00 s**. Логи/JUnit сохранены в новом каталоге регистрации `precommit-checks/`.

Документационная регистрация `486967948db6a8907103b78f7c604d5b891cd91e` меняла только отчёт и согласованные указатели текущего состояния в документации. Runtime, tests/config и архитектура не меняются. Для него обязательны `git diff --check`, `python3 -B scripts/update_docs.py --check`, `bash scripts/check.sh` и короткие `tests/test_documentation.py` с отдельным новым basetemp вне каталогов первичных runs. Статика повторяется после commit; точный документационный SHA и результаты находятся в новой `registration-delivery.json` каталога регистрации. Полная регрессия этого документационного commit **NOT_RUN** по правилу docs-only; результат d02f765 на него не переносится. Новая полная регрессия и повторная генерация A3 не запускались.

## 8. Матрица критериев приёмки

| ID | Статус | Основание |
| --- | --- | --- |
| AC-01 | PASS | Byte-equal original rev2 во внешнем Evidence, Git-копия с идентичными non-whitespace tokens и отдельная датированная запись утверждения в roadmap |
| AC-02 | PASS | Исходный roadmap/план интегрирован, текущая сводка F/M/A/C и границы F0 |
| AC-03 | PASS | Дословное v1.0 и все пять пояснений; ориентиры испытаний не выданы за результаты |
| AC-04 | PASS | Реестр шести входов, checksum/CRC и сохранённые navigation/bundle/package/исторические refs; старые Evidence нетронуты, пределы доступности раскрыты |
| AC-05 | PASS | GAP-20/23/25 прочитаны по оригиналу, статусы обоснованы в реестре; scientific gaps не объявлены закрытыми |
| AC-06 | PASS | Числа R945c/E, unexposed C-min, неизвестные причины, опыт/desktop и отложенные направления сохранены |
| AC-07 | PASS | Реальный Git ancestry, diff, subtree identities, defaults и прежние результаты; ADR-011 и матрица выбора |
| AC-08 | PASS | Base 4d58e97 и проверенная final d02f765 привязаны к exact tree/CLEAN; последний документационный SHA определяется Git и новой final-delivery.json, полные results на него не переносятся |
| AC-09 | PASS | Исходное дерево CLEAN; прежние исследовательские/релизные ветки, теги и originals сохранены, old primary hashes и preflight A3 повторно сверены; новые Evidence отдельно |
| AC-10 | PASS | Оба исправленных exact-SHA runs: по 3784 PASS/0 FAIL/0 ERROR/38 классифицированных desktop/Tk SKIP; A3 CONSISTENT/authoritative, integrity MATCHED. PASS инженерной headless верификации не меняет raw UNKNOWN и не принимает GUI |
| AC-11 | PASS | У новых runs 3822 одинаковых IDs, статусов и skip reasons, 0 FAIL/ERROR; различий 0. Implementation subtrees равны; desktop и scientific hypotheses вне подтверждения |
| AC-12 | PASS | Runtime/config byte-unchanged; policy_profile=baseline, cmin=False, suite variant=baseline, no-LLM release assembly |
| AC-13 | PASS | Канонические текущие статусы обновлены, исторические границы обозначены; обязательные static/docs checks новой регистрации имеют отдельный SHA/receipt, неподтверждённые способности не заявлены |
| AC-14 | PASS | Нет runtime/tests/config изменений, последующие этапы не начаты |
| AC-15 | PASS | Отчёт содержит итоговую матрицу, exact SHA/tree bindings, новую пару полных результатов, все skip categories, A2/A3, old-to-new переходы, ограничения и F0_READY_FOR_OWNER_REVIEW |

## 9. Статусы GAP и оставшиеся ограничения

GAP-20 **OPEN**: сохранена заморозка, причинный эффект дополнительного чтения не измерен. GAP-23 **RECONCILED_DOCUMENTATION**: ADR-инварианты сверены и не отменены; новые политики/лицензии не назначены. GAP-25 **UPDATED_CANONICAL**: текущие operational/research статусы исправлены, старые документы читаются как исторические. Детальные основания и hash исходного D report — [реестр](../RESEARCH/f0-foundation-sources-2026-12-04.md). Ни один из этих статусов не выдаётся за устранение runtime-дефектов.

На этапе 4869679 успешная полная верификация блокировалась размещением scratch внутри Evidence. Этот организационный блокер устранён и проверен новыми полными runs (§12); первоначальные FAIL/ERROR и A3 errors сохранены. Незакрытых обязательных критериев F0 в заявленной headless области после регистрации новых данных нет. Наследуются O58-01/02, static resource/lifecycle/sandbox limitations, научные F01/F02 и Stage F findings, C5 A3 inconsistency и неполнота старых originals. Не назначаются новый release, архитектура или технические критерии будущих F1/M/A/C. На продуктовые fixes обнаруженного блокера потребовалось бы отдельное решение; таких fixes в F0 не внесено.

## 10. Идентичность, границы и рекомендация

Оригинальная ветка `codex/v02-e26-r95-f-audit-preparation` и исторические ветки/теги сохранены на прежних SHA; остальные существующие worktrees не изменены. `source.bundle` проверен `git bundle verify`, exit 0. Ничего не удалено.

Ветка `work/anima-f0-foundation` начинается непосредственно на `4d58e971b607518ff10ec98a962f9d45309a578f`; исходные tests относятся к нему. Документационные изменения сохраняются новыми commits. Проверенная реализация F0 — `d02f765d60830aecb796f13fd930436ce45c2007` (tree `76b0852ca7077019ae64a20ddf7038b1c8422b1b`), baseline — `4d58e971b607518ff10ec98a962f9d45309a578f`. Исходный delivery receipt F0 Evidence сохраняет передачу d02f765; отдельный `registration-delivery.json` фиксирует последующий документационный SHA. Последний также определяется `git log -1 --format=%H -- docs/TESTING/ANIMA-F0-Completion-Report-RU.md`; окончательная регистрация имеет отдельную `final-delivery.json` в каталоге §12. Точные primary argv/paths сохранены в §7. Не используется самоссылочный фиктивный SHA.

Не было force-push, reset/clean, удаления веток/worktrees, merge в stable, публикации релиза, переписывания freeze, изменения Core/contracts/capabilities, включения отклонённых профилей, запуска новых когнитивных/LLM-экспериментов или независимого аудита. Работа F0 останавливается на подготовленной основе и handoff. F1 и остальные этапы требуют отдельного задания.

**Историческая рекомендация на этапе 4869679:** **F0_BLOCKED** (окончательная оценка — §12). Существенный блокер в профиле верификации препятствует приёмке основы: успешная полная регрессия и A3 не получены. Выбранный SHA не признан непригодным продуктовым snapshot на основании этой ошибочной композиции запуска; замена архитектуры не обоснована. Поэтому статус BLOCKED отражает невозможность подтвердить готовность, AC-10 при этом честно FAIL, а не NOT_RUN или PASS. Итог не READY, успешная регистрация документации сама по себе его не меняет.

На момент регистрации 4869679 обоснованное минимальное направление следующего отдельного задания — размещать disposable pytest scratch вне Evidence и source inventory A3, оставить первичные logs/JUnit в новых уникальных run directories; проверить совместимость путей и отрицательные guards до самостоятельных повторных запусков двух точных snapshots. На момент 4869679 ни планы, ни runtime/tests/config не исправлялись; повторная полная регрессия не запускалась. Последующее разрешённое изменение организации испытаний описано отдельно в §11. Перезапись или очистка старых runs не допускается. Исправления продуктовых дефектов не выполняются без отдельного задания.

**Работа остановлена после регистрации результатов.** F1 и остальные последующие этапы не начаты; окончательная приёмка остаётся за владельцем.

## 11. История F0-R — preflight и handoff на 109fc69

**Состояние при передаче 109fc69, 04.12.2026:** F0-R1–R3 выполнены, F0-R4 подготовлен, оба новых полных запуска NOT_RUN на тот момент. Тогда F0-R5 ожидал результатов, статус был F0_BLOCKED. Результаты исполнения зарегистрированы позже в §12; F1 не начат.

### F0-R1 — первопричина по оригинальным данным

Повторно сверены исходные JUnit/plan/terminal/step records и hashes обеих регрессий. Каждый из 157 отрицательных исходов на snapshot сопоставлен с guard и traceback, а не только текстом summary. Полная поимённая группировка — `original-negative-cases.json` новой записи F0-R (314 cases на двух snapshots).

| Фактический отказ | FAIL на snapshot | ERROR на snapshot | Guard |
| --- | ---: | ---: | --- |
| Workflow output inside historical Evidence | 95 | 19 setup | dev_workflow_records.output_root |
| Output inside historical Evidence | 41 | 0 | dev_package.package_root |
| Profile registry belongs outside Evidence | 2 | 0 | dev_workflow_profiles.register_profile |

Все 157 исходов объясняются одним конфликтом размещения: pytest `tmp_path` был под `{run_dir}/artifacts/pytest-tmp`, внутри Evidence. Вложенные synthetic workflow/package/profile roots нарушали действующие namespaces. Второй самостоятельной первичной причины среди этих 157 не найдено; это не исключает скрытых ошибок после ранее блокировавших guards — их проверяет новая полная регрессия.

A3 имеет отдельную цепочку отказа того же размещения: `dev_report.inventory` обходит весь run, `dev_runner.safe` отвергает symlink, а pytest создаёт `*current` внутри своего scratch. Новый RED run воспроизвёл оба проявления, включая read-only отказ штатного `inventory`. Старые runs/A3 errors не изменены.

### F0-R2 — минимальное исправление и изоляция данных

Программного исправления не требуется. Использованы прежние `scripts.dev_runner` и A3; изменены только новые локальные планы и абсолютный `--basetemp`. `anima/labs/scripts/tests/config`, snapshot/path/symlink guards не менялись. HOME/XDG не переопределяются ради обхода проверок.

| Роль | Размещение |
| --- | --- |
| pytest scratch и synthetic fixtures | `/home/vanko/ANIMA-Test-Scratch/F0/repair-20261204T105824Z/`, новый физический parent и `pytest/` для каждого run, вне Evidence и Git |
| Тестовые экземпляры ANIMA | Существующие fixtures используют собственные уникальные tmp_path/TemporaryDirectory; данные рабочего экземпляра и пользовательский data-dir не подключаются |
| Постоянные первичные результаты | Новые `~/ANIMA-Evidence/runs/f0-r-*`: stdout/stderr, JUnit и A2 records; без scratch или symlink-ссылки на него |
| A3 и receipts | Штатный reports/dev-validation-2/source-fingerprint внутри своего run; scratch не входит в source inventory |
| Планы и диагностическая запись | `/home/vanko/ANIMA-Evidence/development-sources/F0/repair-preflight-20261204T105824Z/` |

Для exact final создан detached worktree `/home/vanko/Projects/ANIMA-F0-final-d02f765` на d02f765. Baseline worktree 4d58e97 переиспользован после проверки CLEAN. Документационная ветка не переключалась. Scratch сохраняется отдельно; старые материалы/worktrees не удаляются.

### F0-R3 — короткий RED/GREEN preflight

Выбраны 9 ранее неуспешных cases, охватывающие все module/message группы, и 11 штатных guard/A3 tests. Точный список node IDs, inputs и argv сохранён в `preflight-config.json` и immutable run plans. Тесты не редактировались.

| Run ID | SHA | PASS | FAIL | ERROR | SKIP | A2 step, s | A3 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | --- |
| f0-r-red-20261204T105824Z | 4d58e97 | 0 | 8 | 1 | 0 | 2.144 | ERROR: Symlink destination, ожидаемое воспроизведение |
| f0-r-green-baseline-20261204T105824Z | 4d58e97 | 20 | 0 | 0 | 0 | 3.211 | CONSISTENT, authoritative_final=true, normalized PASS/trusted |
| f0-r-green-final-20261204T105824Z | d02f765 | 20 | 0 | 0 | 0 | 3.182 | CONSISTENT, authoritative_final=true, normalized PASS/trusted |

RED — сохранённый отрицательный результат, не PASS регрессии. В каждом GREEN прошли те же 9 cases, включая исходный fixture ERROR; 11 дополнительных tests проверили wrong SHA/input/dirty cwd, unsupported resources/executable, symlink protections package/runner/source scope и idempotent A3. Три прямых guard probes вновь отказали недопустимым Evidence paths без создания roots.

По 23 symlinks остаются во внешнем scratch GREEN; в permanent run их нет. Symlinks не удаляли ради A3. Штатный `generate(check=True)` подтвердил ранее созданные outputs; A3 CONSISTENT, issues=[], authoritative_final=true, required 20 tests PASS, collection_errors=0. Оба checkout CLEAN с точными SHA/tree. Два прогона не считаются 40 уникальными tests. Допуск к полной регрессии **PASS в targeted scope**.

### F0-R4 — подготовка двух планов, PREPARED / NOT_RUN на 109fc69

Штатные prepare/state/provenance выполнены. Subtree IDs `anima/labs/scripts/tests/config` baseline, final и документационного HEAD совпадают (`implementation-proof-at-preparation.json`); после документационного commit это фиксируется повторно в `repair-delivery.json`.

| Run ID | Точный snapshot | Scratch |
| --- | --- | --- |
| f0-r-full-baseline-20261204T105824Z | `4d58e971b607518ff10ec98a962f9d45309a578f` | `/home/vanko/ANIMA-Test-Scratch/F0/repair-20261204T105824Z/full-baseline/pytest` |
| f0-r-full-final-20261204T105824Z | `d02f765d60830aecb796f13fd930436ce45c2007` | `/home/vanko/ANIMA-Test-Scratch/F0/repair-20261204T105824Z/full-final/pytest` |

Оба argv запускают **полный неизменённый pytest suite**, без node selection, исключений и `-k/-m`. Условия одинаковы: interpreter/pytest, allowlisted headless environment, 3600 s step/3660 s run timeout, критерии; различаются лишь checkout и уникальные scratch/output paths. producer.required_tests дополнительно требует 20 cases preflight, остальные tests не исключаются. Hashes успешных GREEN records закреплены как inputs.

Критерии: FAIL=0, ERROR=0, collection_errors=0; сопоставить полные identities с прежними 3822; каждый SKIP классифицировать, desktop/Tk не считать PASS. A2 COMPLETED не является verdict. A3 должен иметь CONSISTENT, authoritative_final=true, необходимые outputs и отсутствие integrity/missing/unsupported issues. Штатные UNKNOWN/PARTIAL при skips сохраняются; scope оценивается по фактическому JUnit и skip reasons, а не искусственно назначенному PASS. После обоих запусков требуется сравнение результатов и пересмотр AC-10/11.

**Историческая команда передачи 109fc69 (оба run_id уже исполнены; повторно её не запускать):**

```bash
bash /home/vanko/ANIMA-Evidence/development-sources/F0/repair-preflight-20261204T105824Z/run-full-regression.sh
```

На момент передачи 109fc69 launcher последовательно вызывал только штатный scripts.dev_runner run; предусловие — не менять detached checkout до завершения. Тогда run IDs были новыми, scratch targets ещё не существовали, полные планы не были запущены, execution.json/terminal results отсутствовали. Эта запись описывает подготовку; состоявшиеся полные результаты — §12.

### Граница завершения подготовки

Новая запись F0-R хранит первоначальную группировку и контрольные суммы, RED/GREEN и штатные A2/A3, два новых full plans и `full-regression-handoff.json`. Старые результаты остаются отдельно и не перезаписываются. Документационные/статические проверки подготовки и её SHA — в `repair-delivery.json`, с повторной проверкой сохранности первичных Evidence; результаты frozen snapshots не приписываются документационному commit.

**Историческая граница подготовки 109fc69:** preflight PASS, handoff проверен, оба полных повтора тогда NOT_RUN; AC-10 сохранял FAIL исходных runs. Последующая окончательная регистрация и пересмотр критериев — §12. Приёмка остаётся за владельцем; следующие этапы не начаты.

## 12. Окончательная регистрация исправленных полных регрессий

**04.12.2026. Технический статус: F0_READY_FOR_OWNER_REVIEW.** Это техническая готовность в согласованной локальной headless области; окончательная приёмка владельцем не выполнена. Полные испытания не повторялись в задаче регистрации, A3 не перегенерировался: применён штатный read-only `generate(check=True)` к существующим outputs.

### Точные snapshots и фактические результаты

| Поле | Baseline | Final |
| --- | --- | --- |
| Run ID | f0-r-full-baseline-20261204T105824Z | f0-r-full-final-20261204T105824Z |
| SHA | 4d58e971b607518ff10ec98a962f9d45309a578f | d02f765d60830aecb796f13fd930436ce45c2007 |
| Tree | b0e631df09971241d61c7e265b839df542fe3089 | 76b0852ca7077019ae64a20ddf7038b1c8422b1b |
| PASS | 3784 | 3784 |
| FAIL | 0 | 0 |
| ERROR / collection errors | 0 / 0 | 0 / 0 |
| SKIP | 38 | 38 |
| Всего уникальных IDs | 3822 | 3822 |
| pytest wall time по stdout | 436.02 s | 434.88 s |
| JUnit suite time | 435.842 s | 434.644 s |
| A2 step duration | 436.749 s | 435.551 s |
| A2 run duration | 436.793 s | 435.613 s |
| A2 state / criterion / exit | COMPLETED / UNKNOWN / 0 | COMPLETED / UNKNOWN / 0 |
| A3 validation | CONSISTENT, authoritative_final=true | CONSISTENT, authoritative_final=true |
| A3 normalization / test criterion | NORMALIZED / UNKNOWN, trusted=true | NORMALIZED / UNKNOWN, trusted=true |
| A3 issues / missing / unsupported | [] / [] / [] | [] / [] / [] |
| Required tests | 20/20 PASS | 20/20 PASS |
| Checkout до/после | точный SHA/tree, CLEAN | точный SHA/tree, CLEAN |

Окружение обоих runs: Linux x86_64, Python 3.14.4, pytest 9.1.1; одинаковая allowlist среды без DISPLAY, полный неизменённый pytest suite, без исключения проблемных tests. Длительности — наблюдения отдельных запусков, не доказательство performance-эффекта или нового SLO. 3784 PASS двух runs не суммируются как уникальные tests.

### Состав, поимённые исходы и все пропуски

3822 `(classname, name)` уникальны на каждом snapshot; добавленных/удалённых identities нет. Изменений поимённых PASS/FAIL/ERROR/SKIP между новыми baseline/final — **0**, различий skip reasons — **0**. Полный case-level перечень, durations и классификация каждого из 38 skips сохранены в новом `analysis.json` окончательной регистрации. Все пропуски относятся к desktop/Tk тестам Development Console, без доступного DISPLAY:

| Модуль tests | Число | Дословная причина | Область, оставшаяся непроверенной |
| --- | ---: | --- | --- |
| `test_dev_console_audit_refinement` | 2 | `desktop unavailable` | GUI wizard/native reopening |
| `test_dev_console_execution` | 1 | `Tk display unavailable` | Tk execution view |
| `test_dev_console_interactions` | 1 | `desktop unavailable` | Native text/table interactions |
| `test_dev_console_native` | 4 | `desktop unavailable` | Native dialogs/gestures |
| `test_dev_console_packaging` | 2 | `desktop unavailable` | GUI package/layout |
| `test_dev_console_popup_gesture` | 2 | `desktop unavailable` | Popup gestures |
| `test_dev_console_reporting` | 1 | `desktop unavailable` | GUI reporting |
| `test_dev_console_visual` | 19 | `desktop unavailable` | Themes/layout/popups/focus |
| `test_dev_console_workflows` | 6 | `Desktop unavailable` | GUI workflow/selection |

Итого: 31 `desktop unavailable`, 6 `Desktop unavailable`, 1 `Tk display unavailable` — все 38 объяснены поддерживаемым headless профилем и сверены с соответствующими skip guards. Их имена и причины совпадают у обоих новых runs. Эти проверки **не прошли**, их тела не исполнены; принятие GUI/desktop, особенно замороженной Console A7.4, не производится.

От исходных отрицательных runs к исправленным на каждом snapshot: 3633 PASS→PASS, 138 FAIL→PASS, 13 ERROR→PASS, 6 ERROR→SKIP, 32 SKIP→SKIP. Все прежние 3822 IDs сохранены. Шесть ERROR→SKIP — GUI workflow cases: после исправления fixtures они достигли законного headless skip; это не шесть новых PASS. Прежние FAIL/ERROR не удалены и не переписаны задним числом.

### A2/A3, целостность и устранение инфраструктурного конфликта

Проверены plan SHA-256/plan.sha256/terminal binding, start и step before/after snapshot/CLEAN, declared input hashes, JUnit/stdout/stderr bytes и SHA, terminal/outcome equality. Штатный `generate(check=True)` для обоих A3 подтвердил существующие receipt/report/COMPLETE bytes, source manifest fingerprints и exact execution snapshots. Все 17 primary source descriptors и 3 derived output files каждого run сверены (40 files суммарно); issues/missing/unsupported отсутствуют. Reporting-errors нет; symlink в permanent run нет. Scratch находится физически вне Evidence, не включён и не связан symlink в A3 inventory; прежний конфликт отсутствует.

Сырые A2 criterion UNKNOWN и A3 normalized status UNKNOWN при 38 skips — корректная семантика существующих средств, не сбой и не новое положительное доказательство desktop. A3 normalization.status=NORMALIZED означает успешную обработку, не универсальный test PASS. Сохранены unknown scopes ресурсов/моделей/adoption/audit и общих requirements. Инженерный PASS AC-10 относится к согласованной **полной доступной headless регрессии**: нулевые FAIL/ERROR, весь состав учтён, каждый skip обоснован, необходимые A2/A3 результаты целостны. Это отдельная интерпретация, не изменение первичного verdict и не ослабление условий ради PASS.

| Отпечаток | Baseline | Final |
| --- | --- | --- |
| Plan SHA-256 | `679c43bf29fb24259ce105258b6f5397b67a890906747c4f593f7a31e80af7d7` | `d5c5600299ccb1db721ad27bead551cd8b689bf57d58ff3f3dcccfd647aeefd4` |
| JUnit SHA-256 | `630cdaa0979b4636c4299a11f8e7ece14fa5dd5e28ee6ad579b147b655599713` | `f1c213da102ea8a76596f014dde34d252943b77bf5304a30b03567adfce2deef` |
| A3 source fingerprint | `fcf0e97661792e9027cfeba5ff42c8bdb4be92a80fe4bfe23c66c498b3b20985` | `053df4e68f220e169556672b7fe575498adeee7e98452e1c232c93e02cd7f596` |

Полная окончательная диагностическая запись: `/home/vanko/ANIMA-Evidence/development-sources/F0/final-registration-20261204T115427Z/`. `analysis.json` содержит все case outcomes/skip IDs и A2/A3 bindings, `primary-manifest-before.json` — 40 hashes новых primary/derived files. Отдельно сверены 38 выбранных primary files исходных failed runs и прежние GREEN A3 receipts; прошлые Evidence сохранены. Полный повтор исторических больших inventories не проводился, внешняя authenticity не устанавливалась.

### Критерии, ограничения и остановка

AC-10 пересмотрен **FAIL→PASS** по новым результатам в указанной headless области. AC-11 подтверждён **PASS** по новым полным данным; итоговые AC-01…AC-15 — PASS с основаниями §8. Организационный блокер закрыт. Сохранены все научные отрицательные результаты и открытые CON/GAP/F ограничения; GUI, Pi/ARM, power-loss, длительная эксплуатация, перенос приобретённого опыта и новые когнитивные способности этим не подтверждены. Новая версия/релиз не назначены.

Baseline и проверенный final имеют неизменные полные SHA выше. `anima/labs/scripts/tests/config` у них и последующего документационного HEAD совпадают; новый documentation commit не получает полную регрессию d02f765. Он проходит только обязательную статику и релевантные короткие documentation tests, с точным SHA/результатами в новой `final-delivery.json`. Конкретный SHA этого отчёта также определяется `git log -1 --format=%H -- docs/TESTING/ANIMA-F0-Completion-Report-RU.md`. Первичные Evidence, old delivery и repair-delivery не переписываются.

**Рекомендация: F0_READY_FOR_OWNER_REVIEW.** Основа пригодна для рассмотрения владельцем в заявленных границах. Окончательная приёмка остаётся за владельцем; F1 и все следующие этапы не начаты. После регистрации работа остановлена.


## 13. Окончательная приёмка владельцем

**04.12.2026:** владелец явно указал в задании «ANIMA — F1.0: диагностика существующей основы и подготовка испытаний», что F0 окончательно принят в заявленной headless-области. Это отдельное решение владельца после технического `F0_READY_FOR_OWNER_REVIEW`, не независимый аудит и не новый результат испытаний.

Основания и границы неизменны: exact full-regression snapshots `4d58e971b607518ff10ec98a962f9d45309a578f` и `d02f765d60830aecb796f13fd930436ce45c2007`, на каждом 3784 PASS/0 FAIL/0 ERROR/38 SKIP; исходные runs, A2/A3 и матрица AC-01…AC-15 не переписаны. Desktop/Tk SKIP не становятся PASS; headless ограничения, raw UNKNOWN и отрицательные исторические Evidence сохраняются. Полные испытания последнего F0 documentation HEAD `a9057af371a2174685ae337817ca863951f37c3e` отдельно не проводились.

Ветка `work/anima-f0-foundation` сохранена на a9057af. По отдельному заданию от неё создана `codex/anima-f1-0-readiness`; [F1.0](../RESEARCH/ANIMA-F1-Readiness-Report-RU.md) разрешает диагностику и предложения, без реализации F1.1–F1.6. Фразы §1–12 «приёмка не выполнена» и «F1 не начат» описывают историческое состояние до настоящей записи. Новая версия/релиз не назначены.
