# ANIMA — F0: отчёт о подготовке новой основы разработки

**Дата:** 04.12.2026. **Технический статус:** `F0_PARTIAL`.
**Основа:** `4d58e971b607518ff10ec98a962f9d45309a578f`.
**Рабочая ветка:** `work/anima-f0-foundation`.
**Приёмка владельцем:** не выполнена. Последующие этапы не начаты.

## 1. Резюме

Зафиксированы утверждение направления rev2 от 04.12.2026, roadmap F/M/A/C, сквозное требование v1.0 и шесть решений владельца. Оригиналы концепции и плана сохранены побайтно. Обновлены канонические статусы; сохранены отрицательные результаты R945c/E и freeze отклонённых профилей. Аудиторские материалы сохранены вне Git с SHA-256 и трассировкой. Выбрана база, создана новая ветка; runtime, модели, конфигурации, тесты и исторические Evidence не изменены.

На исходном чистом SHA короткие проверки прошли: Git fsck, generated/static checks, 36 targeted tests, 128-event no-LLM functional gate. Полная регрессия точного исходного и итогового SHA **NOT_RUN**: по правилам 7–8 AGENTS.md и регламенту она передаётся самостоятельному процессу; ожидание через регулярный polling не выполняется. До её результата AC-10 и полное подтверждение AC-11 не закрыты, итог не объявляется READY.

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
| `4d58e971b607518ff10ec98a962f9d45309a578f` | F preparation и архитектурная сверка; +385 commits, 299 files, +52468/−233 lines | Те же `anima/labs/scripts/tests/config` trees, добавлены F materials/gaps/reproduction; текущие короткие проверки выполнены на этом SHA | Экспериментальный код присутствует, его adoption отклонён; full regression этого SHA NOT_RUN. **Выбран условно:** пригоден для подготовки, окончательная техническая готовность ждёт полной регрессии |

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
| F0.6 | Короткие проверки исходной основы PASS; окончательная ветка проверяется после commit. Полная регрессия обеих точек передана самостоятельному запуску, NOT_RUN |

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

Linux x86_64, Python 3.14.4, pytest 9.1.1, SQLite и platform записаны в `baseline/results.json`; полный environment с секретами не сохраняется. DISPLAY/WAYLAND_DISPLAY исключены. Вызовы выполняются с `-B`, cacheprovider отключён; pytest temporary paths размещены в новом F0 Evidence. `run_release_v01_gate` изучен до запуска: создаёт собственные новые временные данные через TemporaryDirectory, 128 report events, базовый и отдельный SQLite sandbox-профили, stop/reopen/readback. LLM/Godot/Pi и данные рабочего экземпляра не используются.

Критерии: exit 0 static/checks, 0 failed/errors targeted tests, валидный JUnit с отдельными counts; `FUNCTIONAL_GATE_PASS`, source SHA точен, `checkout_clean=true`, model_calls=0, identity_reopen=true, source_links=ALL_ACCOUNTED и sandbox_effects=1. Resource timings — измерения, не новый SLO. Пропуски не PASS; научные H не считаются подтверждёнными.

### Исходная основа — точный SHA 4d58e971b607518ff10ec98a962f9d45309a578f

| Проверка / команда | Результат | Evidence |
| --- | --- | --- |
| `git fsck --full --no-reflogs` | PASS, exit 0 | baseline/fsck.stdout + stderr |
| `python3 -B scripts/update_docs.py --check` | PASS | baseline/generated.stdout |
| `bash scripts/check.sh` | PASS; 245 pages, 1789 local links, 503 Python, 3 JSON, 21 Bash | baseline/static.stdout |
| `.venv/bin/python -B -m pytest -q -p no:cacheprovider tests/test_documentation.py tests/test_release_v01.py tests/test_release_v01_acceptance.py tests/test_runtime.py` | **36 PASS / 0 FAIL / 0 SKIP**, 10.60 s pytest | baseline/targeted.xml, stdout, stderr; actual argv с --basetemp/--junitxml в results.json |
| `.venv/bin/python -B -m scripts.run_release_v01_gate --events 128 --report NEW_PATH` | FUNCTIONAL_GATE_PASS; 0 model calls, stop/reopen identity, Source links, 1 sandbox effect | baseline/functional.json; NEW_PATH = F0 Evidence/baseline/functional.json |
| Полная доступная регрессия | **NOT_RUN** на этом SHA | Самостоятельный план, см. ниже |

После исходных проверок tracked/untracked tree CLEAN. Окружение: Linux-7.0.0-44-generic-x86_64-with-glibc2.43; память/задержки scoped, p95=10.443 ms, RSS=33692 KiB — не новое принятие R-08 и не доказательство cognition.

### Итоговая ветка

До фиксации документационного commit результаты итогового SHA не заявляются. Результаты после commit и точная SHA/tree binding записываются в новый `delivery.json` F0 Evidence; он не перезаписывает исходные logs/receipts. Финальный SHA самого отчёта не может быть встроен в собственный commit: его полный идентификатор — `git log -1 --format=%H -- docs/TESTING/ANIMA-F0-Completion-Report-RU.md`, с проверкой remote branch. SHA проверенного документационного кандидата и финальные результаты будут уточнены отдельной записью ниже до передачи.

### Полная доступная регрессия — NOT_RUN

Полная регрессия обязательна по заданию F0 и не заменяется правилом docs-only или старым D PASS. По правилам 7–8 AGENTS.md и разделу «Организация испытаний» не удерживается активный сеанс ожиданием. Подготовлены два плана существующего `scripts.dev_runner`, точный исходный SHA в отдельном detached worktree и итоговый SHA ветки, allowlisted headless environment, новые run IDs и эксклюзивные outputs. Никаких новых executors не создаётся.

Команды и абсолютные пути подготовленных планов фиксируются в `full-regression-handoff.json` F0 Evidence после final commit. Их binding проверяется штатным `prepare`; каждый plan включает argv полного `python -B -m pytest -q -rs -p no:cacheprovider`, JUnit и отдельный basetemp внутри своего нового run. Запуски последовательны; оба checkout должны сохранять свой SHA/tree/CLEAN до и после. Штатные full tests используют synthetic/disposable instances, не создают fresh model/Godot experiments. Ручные desktop tests в headless среде могут быть SKIP с точными причинами; 38 skips прежнего D не являются заранее назначенным результатом новых runs.

Ожидаемый технический результат: JUnit 0 failures/errors, все доступные tests выполнены; каждый skip отдельно классифицирован по фактической причине, не скрыт за общим PASS. Если collection/документация/исполнение падает — FAIL/ошибка infrastructure по контракту runner, без ослабления критериев. A3 UNKNOWN при skips не переименовывается в PASS. Timeout 3600 s на полный run, без inference, ресурсов/sandbox guarantees сверх существующего runner не обещается. Ни один план не запущен в F0-подготовке.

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
| AC-08 | NOT_RUN | Ветка и base созданы; final SHA/remote binding фиксируется при завершении в delivery.json |
| AC-09 | PASS | Исходное дерево CLEAN, прежние refs сохранены, originals/исторические Evidence не заменены |
| AC-10 | NOT_RUN | Короткие исходные проверки выполнены; обе полные регрессии отсутствуют, итоговые короткие проверки ждут commit |
| AC-11 | NOT_RUN | Изменения только docs; новых регрессий в исходных проверках не обнаружено, итоговая регрессия не выполнена |
| AC-12 | PASS | Runtime/config byte-unchanged; policy_profile=baseline, cmin=False, suite variant=baseline, no-LLM release assembly |
| AC-13 | NOT_RUN | Канонические тексты сверены; итоговая статика и документационные tests ещё не зарегистрированы |
| AC-14 | PASS | Нет runtime/tests/config изменений, последующие этапы не начаты |
| AC-15 | NOT_RUN | Отчёт подготовлен; требуется финальная SHA/проверки/handoff binding |

## 9. Статусы GAP и оставшиеся ограничения

GAP-20 **OPEN**: сохранена заморозка, причинный эффект дополнительного чтения не измерен. GAP-23 **RECONCILED_DOCUMENTATION**: ADR-инварианты сверены и не отменены; новые политики/лицензии не назначены. GAP-25 **UPDATED_CANONICAL**: текущие operational/research статусы исправлены, старые документы читаются как исторические. Детальные основания и hash исходного D report — [реестр](../RESEARCH/f0-foundation-sources-2026-12-04.md). Ни один из этих статусов не выдаётся за устранение runtime-дефектов.

Обязательный незакрытый технический шаг — полная регрессия исходного и финального SHA. Наследуются O58-01/02, static resource/lifecycle/sandbox limitations, научные F01/F02 и Stage F findings, C5 A3 inconsistency и неполнота старых originals. Не назначаются новый release, архитектура или технические критерии будущих F1/M/A/C. На продуктовые fixes обнаруженного блокера потребовалось бы отдельное решение; таких fixes в F0 не внесено.

## 10. Идентичность, границы и рекомендация

Ветка `work/anima-f0-foundation` начинается непосредственно на `4d58e971b607518ff10ec98a962f9d45309a578f`; исходные tests относятся к нему. Документационные изменения сохраняются новыми commits. Полные итоговые SHA/tree, remote comparison, список commits и точные argv/paths — в финальном delivery receipt F0 Evidence. Не используется самоссылочный фиктивный SHA.

Не было force-push, reset/clean, удаления веток/worktrees, merge в stable, публикации релиза, переписывания freeze, изменения Core/contracts/capabilities, включения отклонённых профилей, запуска новых когнитивных/LLM-экспериментов или независимого аудита. Работа F0 останавливается на подготовленной основе и handoff. F1 и остальные этапы требуют отдельного задания.

**Рекомендация:** сохранить выбранную основу для завершения F0, выполнить подготовленную самостоятельную регрессию и зарегистрировать результаты по точным SHA. До этого **F0_PARTIAL**, переход к последующим этапам не рекомендуется. Приёмка остаётся за владельцем.
