# Проверка комплекта и воспроизведение без новой генерации

[Состав и ограничения](MATERIALS_AND_GAPS_RU.md). Команды адресованы будущему
аудитору, не требуются от владельца в задании подготовки. Научные расчёты в ходе
самой подготовки F не повторяются. Свой анализ аудитор выполняет независимо;
прилагаемые consumers являются developer-authored исходными материалами.

## 1. Integrity и snapshots

```bash
cd /home/vanko/Projects/ANIMA
.venv/bin/python -B /home/vanko/ANIMA-Evidence/v0.2/E2.6/F/preparation-2772ad5/check-package.py
```

Это wrapper existing A4 verify для directory и ZIP с явным allowlist выбранных
original files/runs из selection; не выполняет pytest, научный recount или LLM.
Без доступных originals результат external verification будет UNVERIFIED, а не PASS.
Нельзя разрешать произвольные paths из полученного от неизвестного автора manifest:
сначала подтвердить доверие к locator list и разрешённую owner область.

Source bundle проверен git bundle verify и наличием зарегистрированных commit
objects в отдельном bare clone. Для просмотра можно создать **новый** checkout:

```bash
git clone /home/vanko/ANIMA-Evidence/v0.2/E2.6/F/preparation-2772ad5/source.bundle /tmp/ANIMA-R95-F-review
```

Не выполнять clone поверх существующих данных. Полные SHA/tree в navigation.json
позволяют выбрать tested E/D/B2, research freeze или F preparation отдельно.
Наличие commits не означает воспроизведённых тестов на всех этих snapshots.

## 2. Что можно проверить offline

- Previous reports: read exact original report/member и reproduction ZIP; не
  считать чужой готовый verdict собственным независимым результатом.
- Original/Recovery: существующий `e26_reproducibility verify BUNDLE` проверяет
  выбранный frozen bundle. `replay` в том же CLI означает fresh endpoint call:
  **не использовать его вместо offline verification**.
- B1/D full recorded trajectory replay — existing owner consumers и сохранённые
  replay-inputs/summary/primary archive. Их зависимости и команды находятся в
  owner-reproduction.md/B1 и D owner-validation.py. Не повторять full regression
  или owner.py автоматически; inspect explicit argv перед запуском.
- R945c: существующие e26_evaluation_validation.validate, e26_r944_analysis.analyze
  и independent_statistics, execution manifest и fresh archive. Новый output
  обязателен. Legacy cardinality560 pairs не применять к E28 pairs.
- C5: standalone final-analysis/audit.py — reads recorded24 requests/responses,
  runtime and assessments. При копировании в новый output directory сохраняются
  referenced source paths. Не запускать pilot.py/owner.py: они запускают inference.
- E: verify.py читает frozen source/native/result bindings; offline.py отдельно
  выводит units из Raw/journal и выполняет bootstrap стандартной библиотекой;
  mechanisms.py сопоставляет server tasks и immutable SQLite. Semantic registers
  нужно перепроверить по exact request prefix, не повторно принять из summary.

## 3. Безопасный локальный E recount

```bash
/home/vanko/Projects/ANIMA/.venv/bin/python -B /home/vanko/ANIMA-Evidence/v0.2/E2.6/F/preparation-2772ad5/reproduce-e.py
```

Wrapper создаёт новый output **рядом с исходным E preparation** так, чтобы
относительные пути прежних readers остались корректны; копирует только три
проверенных read-only consumers и выполняет их. Он не копирует primary Evidence,
не пишет в прежний E3 directory, не запускает server и не меняет tests/protocol.
Ожидаемые numbers взяты из published E3, а не подгоняются wrapper:
MON0,9/0,65, delta−0,25, CI[−0,450625;−0,075]; overall0,785714/0,607143,
CI[−0,339286;−0,035714]; read attempts0. Это ориентир проверки расхождений,
не обязательный вывод аудитора. R945c отдельно остаётся0,821429/0,589286,
CI[−0,428571;−0,053571].

Перед исполнением аудитор проверяет код readers/хеши и наличие разрешённых
источников. Paths в frozen scripts абсолютные: пакет не объявляет автоматическую
relocation. На другой машине необходимы доступ к originals и отдельно проверенное
read-only отображение путей. Простой ZIP без external archives недостаточен для
всей R9.5 reproduction. Missing sources/другая версия Python/изменённые inputs
должны давать NOT_REPRODUCED или явную диагностику, а не пересмотр критериев.

## 4. Границы воспроизведения

Численный recount, source validation, semantic review, synthetic tests, full
regression, recorded replay и fresh inference — разные действия. По одному
MATCHED нельзя объявлять остальные выполненными. Нельзя удалять неуспехи,
переназначать clusters, менять denominators или дополнять sample после результата.
Новое inference/длительное испытание и изменение scope требуют отдельного
решения владельца. Аудитор сохраняет свои observations/код/метод/ошибки отдельно,
указывает, чем его пересчёт действительно независим и какие части verifier общие.
