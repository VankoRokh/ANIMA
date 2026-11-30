# A7.4 — Workflow GUI Integration: scoped validation

Норматив — [A7.4](../development.md#a74--automated-workflow-gui-integration).
Исходная основа: `c6330c25d3c36fab0a5440f296475448b6b05b37`.
Initial implementation: `31f2e9a397af15ae6061132f0c5131630bd1c4ae`.
Compact browsing refinement: `28559dc4123a94117ccf43bab1c24d2d3b4ef60c`.
A2–A4/A7.1/A7.2/A7.3 source, schemas и normalization не меняются.

## Область и expected outcomes

Новые synthetic repositories, unique roots, test-owned processes, stdlib GUI/backend.
Нет full ANIMA regression, fresh inference/Godot/endurance. Owner A7.3 — read-only.
Не проводится A7.5/A6.5 и независимый аудит. Положительные тесты GUI не являются
owner desktop acceptance. Keyboard IME и физический Alt-Tab не подменяются
programmatic events.

| ID | Сценарий | Expected |
| --- | --- | --- |
| G01 | Old settings / workflow root | In-memory additive compatibility, без auto rewrite |
| G02 | Bounded discovery/filter/pages | Первые 100 прямых directories, scope/partial явны; malformed/unsupported/partial не скрыты |
| G03 | V1 read-only | Inspect/status, без approval/start/retrospective generation |
| G04 | Exact preview/token | Task/preview hash, directory, settings revision/operation; private originals не читаются ради preview |
| G05 | Changed task/settings/queued selection | Отказ до backend; stale callbacks не заменяют current object |
| G06 | Pending/error/corrupt summary | Отдельные NOT_STARTED/EXECUTION_PENDING/PENDING/ERROR/PARTIAL/CORRUPT; без ложных counts |
| G07 | Actual widgets → cancel | Real Treeview/button/modal scope, Cancel/Escape не создаёт approval/dispatch |
| G08 | Actual widgets → dispatch | Exact prepared task, один approved detached start, registered seven stages и summary/A3/ZIP |
| G09 | Intentional negative pytest | Execution COMPLETED + criterion FAIL; negative problem впереди статистики |
| G10 | GUI process exit before workload END | Parent подтверждает exit GUI и отсутствие END, затем completion без нового dispatch |
| G11 | Reopen из records | Summary/ready package восстановлены, нет повторного A2/изменений primary |
| G12 | Packaging failure / historical view | Primary summary доступна при BLOCKED; navigation не вызывает A3 generation/A4 verify |
| G13 | Row/details/independent selections | Один observation для selected row/details, exact identities между разделами |
| G14 | Themes/layout | Actual X11 widgets в system/light/dark/graphite × 760×540/900×900/1440×900; scroll/actions доступны |
| G15 | Existing manual tools | Явная manual pane сохраняет A2/A3/A4/strict callback/menus/wheel semantics |
| G16 | Owner preservation | Read-only hashes primary/A3/task/approval/ledger/completion/summary/ZIP MATCHED |

Tests: [test_dev_console_workflows.py](../../tests/test_dev_console_workflows.py),
прежние GUI service/controller tests. Actual gesture helpers используют Treeview
ButtonPress/ButtonRelease и реальные modal dialogs со scope disclosure. Confirmations
новых workflow tests не заменяются unconditional True.

## Evidence и RED observations

Локальный root: `~/ANIMA-Evidence/development-sources/A7.4/gui-432788e752/`.
Никакие Evidence не публикуются в Git.

- initial-smoke.log: очередь read-only запросов при обходе пяти новых разделов
  отвергла final overview refresh. Скрытые manual panes больше не индексируются;
  smoke ждёт drain перед вторым refresh. Smoke deadline 15 s не повышен.
- layout-initial-760-light.png: primary result viewport был 22 px. Compact index
  раскрывается отдельно, после выбора показывается result viewport 193 px;
  layout-second-760-light.png и final screenshots фиксируют фактические widgets.
- startup-profile.txt: 7585 Tcl calls в eager construction, пять workflow panes
  строились заранее. Они создаются лениво по первому открытию.
- layout-phase-diagnostic.log: Configure/mapping trace и traceback сохранены;
  Wrap привязан к root size вместо собственной ширины Label. Это ограничивает
  потенциальный geometry feedback; причиной всех timer delays он не объявляется.
- gui-initial.xml, gui-second.xml, gui-third.xml, gui-views.xml,
  gui-core-31f2e9a.xml, gui-close-28559dc.xml и close-native-loop.xml сохраняют
  реальные timeout FAIL. Ни один из них не превращён задним числом в PASS.
- service-initial.xml: ошибка регистрации reused fixture (`setup` отсутствовал);
  service-second.xml: observer ожидал только ValueError, backend возвращал OSError
  при отсутствующем approval. Эти observations не считаются backend defects.
- manual-regression.xml: mock ожидал старый show вместо нового explicit manual pane;
  критерий exact directory сохранён, observer вызывает/проверяет show_manual.
- service-green.xml: incomplete mock не имел refreshes. Real view всегда создаёт
  счётчик; mock дополнен, критерий worker diagnostic не менялся.

## Environment / observer ограничения

Default Codex/X11 environment содержит `XMODIFIERS=@im=ibus`. В повторных probes
worker command/history/index завершались примерно за 0.25 s; после этого доставка
main-thread callback откладывалась примерно до 13 s. `_apply` занимал 0.008 s,
`_render_overview` — 0.002 s. Это зарегистрировано в worker-phases.txt,
callback-phases.txt и queue-phases.txt. Минимальный Tk Entry timer без Console
сработал за 0.369 s; отключение cyclic GC в отдельном probe не устранило задержку
(13.096 s), и изменение GC в продукт не внесено.

В отдельном процессе с `XMODIFIERS=@im=none` тот же Console достиг READY за 0.739 s
(input-method-diagnostic.txt). Подтверждено влияние input-method environment;
внутренняя причина Tk/IBus/configuration не установлена. Default launch и настройки
владельца **не меняются**, IBus не отключается продуктом.

Финальные автоматические gesture tests выполняются в явно зарегистрированной
controlled X11 environment `XMODIFIERS=@im=none`. Это реальные mapped widgets и
процессы, но не проверка desktop IME владельца. Исходные deadlines остаются:
8 s для observations, 25 s для first GUI process, 12 s для reopen и 15 s для
read-only selection scenarios. Observer использует настоящий Tk mainloop, а не
sleep + единственный dooneevent; expiration проверяется до predicate. Полные
stdout/exit/timeout и input_method сохраняются в gui-observations, без env dumps.
Default-environment FAIL остаются отдельным ограничением и обязательным пунктом
owner/A7.5 проверки, не маскируются controlled-environment PASS.

## Фактические screenshots

screenshots.json содержит 17 captures mapped X11 window framebuffer, source SHA,
размеры, exact owner workflow и явно обозначенный synthetic PREPARED fixture.
Основная матрица 4 × 3 включает system/light/dark/graphite и все три requested sizes.
Отдельно сняты History compact, stages/package, verification, prepared task и
confirmation. Pixels не генерировались и не редактировались.

Во всех matrix captures доступны основные controls и result viewport ≥100 px;
compact list/result переключаются отдельно, таблица имеет горизонтальную/вертикальную
прокрутку. Скриншоты с metrics сняты после настоящего scroll Canvas; не обещается
одновременное отображение всех карточек. Wide mode использует прежнюю боковую
navigation, compact — принятую top navigation.

Отклонения: disclosure technical data по-прежнему может содержать исходные enums/
англоязычные A3 descriptors; captions не переводят их в новый verdict. Один ранний
capture с именем confirmation-dark.png фактически использует system theme: synthetic
settings reset вернул system. Этот файл сохранён, filename не используется как
доказательство dark dialog. Полная report theme matrix от этого не меняется.
Автоматический smoke/capture не объявляется проверкой удобства владельцем.

## Пользовательская проверка

После final clean commit готовится **новый** documentation workflow v2. Он остаётся
PREPARED/NOT_RUN, owner approval/start не выполняется Codex. Владелец:

1. Запускает `.venv/bin/python -B -m scripts.dev_console` из checkout.
2. В «Испытания → Подготовленные workflow» находит указанное в handoff задание.
3. Открывает строку, читает «Задание», scope/criteria/argv/access и technical disclosure.
4. Подтверждает один запуск; отправка сначала DISPATCHED_NOT_ACCEPTED.
5. Наблюдает отдельные stages и pending summary без сообщения о неисправности.
6. Получает summary, exact A3, primary run и ZIP/checksum без ручного metadata transfer.
7. При необходимости открывает сохранённую verification и её UTC; Authenticity
   UNVERIFIED не является ошибкой тестов или независимым аудитом.

Для безопасного close/reopen во время реального workload нужен отдельный короткий
synthetic plan, если documentation run успевает завершиться. В этом задании такую
независимость проверяют owned automated fixtures; owner NOT_RUN не заменяется ими.
Обычный desktop startup/IME, keyboard input, theme/scale и отзывчивость при reopen
нужно подтвердить владельцу отдельно. Никаких terminal commands для A3/summary/A4
после подтверждения не требуется. A7.5/A6.5 остаются будущей приёмкой.


## Итоговые результаты

Final implementation: `c15f2de9937164289d687f8c6880c733a7be3ebd`.

| Набор | Actual | Область гарантии |
| --- | --- | --- |
| A7.4 targeted/service/actual GUI | 24 PASS / 27.73 s | 18 headless + 6 GUI cases; GUI environment @im=none |
| Manual A3/A4/native dialogs/menu/wheel | 4 PASS / 8.88 s | Actual widgets; controlled @im=none |
| Settings/dispatcher/manual API/selectors | 77 PASS / 3.26 s | Headless regression; не user desktop acceptance |
| Релевантные A7.2/A7.3/A4 safeguards | 39 PASS / 7.30 s | Strict hashes/grants/locks/versions/sources; не full ANIMA regression |
| Seven-view GUI smoke | PASS | @im=none, прежний deadline 15 s |

JUnit перечисленных наборов: 0 failures/errors/skipped. validation-matrix.json
содержит exact case IDs/source binding. Controlled-gui.xml с 5 PASS/1 FAIL сохранён:
он подтвердил queue-capacity дефект rapid selection. Исправление не расширяет очередь:
индекс имеет независимый revision, selected read получает приоритет, один latest
read после BUSY выполняется только при освобождении dispatcher; write operations
никогда не retry. Final 24 cases включают отдельный full-queue test.

Persistent fixture root:
`~/.local/state/anima-development-console/a7-4-final-c15f2de-432788/`.
Exact task/run/report/package/hash/verification refs — persistent-cases.json.
Positive/negative/close workflows прошли A2 → A3 → summary → A4; negative pytest
сохранил FAIL при execution COMPLETED. Cancel оставил PREPARED без approval/dispatch.
Close fixture подтвердил отсутствие END **после exit GUI subprocess**, затем END,
terminal records и reopen из сохранённых records, один execution dispatch.
Packaging failure оставил primary summary доступной; historical view сохранил
bytes workflow/run и не вызывал generation/verify. Имеющиеся exact receipts
сопоставлены с primary inventory — MATCHED. Hashes готовых synthetic ZIP сверены;
сохранённые A4 dimensions остаются техническими observations с Auth UNVERIFIED.

owner-preservation.json: 132 выбранных A7.3 owner files MATCHED, включая primary,
A3 receipt/report/COMPLETE, task/approval/ledger, summaries/completion и ZIP. Trial не
повторялся. Primary binding не подменялся Git SHA GUI.

Дополнительные screenshots-supplement.json: actual negative summary и корректный
**dark** confirmation (Escape, без approval). Всего 19 final screenshots; исходный
system capture с ранним именем confirmation-dark.png сохранён. Основная matrix
снята на 28559dc, supplement — на c15f2de; queue refinement не менял palette/layout.
Ни screenshot, ни controlled test не подтверждает физический IME/Alt-Tab владельца.

Documentation tests/project/static и AST всех GUI modules выполняются перед и после
final documentation commit; exact post-commit result сохраняется в Evidence.
Final owner ID/name/path/NOT_RUN фиксируются вне Git в owner-workflow.json после
clean commit, без самоссылочного изменения проверяемого SHA.


Дополнительный capture process завершился SIGSEGV во время modal screenshot;
причина UNKNOWN, observation сохранена в capture-supplement-failure.json. Это не
считается успешной GUI проверкой. В auxiliary X11 helper добавлены mapped-state
check и временный обработчик ошибок внешнего display connection; product/default
launch не меняются. Последующая bounded capture actual dark dialog + Escape прошла,
без approval visual fixture. Предыдущие отрицательные observations не удалены.
