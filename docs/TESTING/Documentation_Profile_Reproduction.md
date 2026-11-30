# Воспроизведение documentation regression для A7.1

Статус: инструкции для существующего A2 documentation profile, а не новый executor.
[Контракт A2/A3/A4 и A7.1](../development.md) определяет validation и ограничения.
Текст выбирается заданием как reproduction input с bytes/SHA-256; resolver сохраняет
этот оригинал и его hash, а в A4 REPRODUCTION.md подставляет только известные refs.
Эта методика применима к `prepare --documentation`, не к произвольному custom plan.
Применимость выбранного документа задаёт автор подготовленного задания.

## Подготовка среды

См. [эксплуатацию](../operations.md#требования-и-установка),
[верификацию](../verification.md) и `requirements-dev.txt` в execution snapshot.
Требуются Linux, Git, поддерживаемый Python, существующая `.venv` с pytest.
A7.1 не устанавливает зависимости. Проверить среду и сопоставить checkout с
execution SHA `{execution_sha}` и записанными inputs/argv плана.
Candidate `{candidate}` может отличаться; он не заменяет execution snapshot.

```bash
cd "{repository}"
git rev-parse HEAD
git status --short
.venv/bin/python -B -m pytest --version
```

При отличии snapshot или dirty checkout остановиться; эти инструкции не выполняют
reset/checkout для автоматического исправления. Версии и inputs исходного запуска
сохранены в plan/environment/producer records. Не выводить отсутствующие версии
из текущего окружения.

## Проверка сохранённых результатов

Исходный Run ID — `{run_id}`, plan SHA-256 — `{plan_sha256}`.
Следующие операции не исполняют сохранённое испытание повторно:

```bash
.venv/bin/python -B -m scripts.dev_runner status "{run_dir}"
.venv/bin/python -B -m scripts.dev_report "{run_dir}" --check
```

Сверять exact report path/normalization/source binding из resolver outcome.
A3 --check проверяет canonical report текущих sources; старый fingerprint после
изменения sources не заменяется новым отчётом молча. При partial/несовместимости
сохранить диагностику; recovery требует отдельного решения.
A4 verify выполняется над точным каталогом/ZIP, возвращённым build, с отдельно
разрешёнными exact allow-source/allow-run. Они не следуют из недоверенного manifest.
Internal integrity и source provenance различаются; Authenticity UNVERIFIED не PASS.

## Новое исполнение документационных тестов

Это отдельная проверка на чистом исходном execution snapshot. Подготовка создаёт
новый уникальный Run ID; завершённый `{run_id}` запускать повторно запрещено.
Просмотреть новый plan перед запуском и согласовать область его исполнения.

```bash
ANIMA_REPEAT_RUN=$(.venv/bin/python -B -m scripts.dev_runner prepare --documentation "$PWD")
# Просмотреть plan.json, SHA/tree, argv, inputs, timeout и новый Run ID.
.venv/bin/python -B -m scripts.dev_runner run "$ANIMA_REPEAT_RUN"
.venv/bin/python -B -m scripts.dev_report "$ANIMA_REPEAT_RUN" --check
```

Ожидаемые первичные материалы — plan/checksum, process/lifecycle records,
stdout/stderr и `artifacts/documentation.xml`; точный состав задаёт plan/A3 sources.
Отрицательный test outcome сохраняется. Это техническая reproduction инструкция,
не независимый аудит, не разрешение публикации и не гарантия применимости к candidate.
