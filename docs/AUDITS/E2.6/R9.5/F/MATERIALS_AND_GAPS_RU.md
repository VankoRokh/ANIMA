# Состав и ограничения аудиторского комплекта

[Навигация F](README.md), [проект вопросов владельца](OWNER_BRIEF_DRAFT_RU.md).
Точные file-level paths/bytes/SHA-256, происхождение и способы доступа находятся
в navigation.json и A4 EVIDENCE_MANIFEST.json локального комплекта.

## Области материалов

| Область | Материалы и способ доступа |
| --- | --- |
| Исходная концепция | continuous-lifecycle plan от20 ноября, E2 initiative, архитектура Core/Memory/Knowledge/Context/FAST-DEEP, release contracts и Git history |
| Релизная основа | tag v0.2.0-rc.1 / `1364e62634669ef553df0b2f2d7a1159d404383f`, v0.1 и соответствующие документы; это не утверждение о новом принятом релизе |
| E2.5–E2.6 | Acceptance docs, contracts, source/tests в полном Git bundle; различия synthetic, recorded и live сохраняются |
| Предыдущие аудиты | Два original ZIP members из исторических архивов и отдельный R95 report/reproduction ZIP; исходные hashes и member locators сохранены |
| R9.4–R9.5 | Прежний registry89 materials, snapshot bindings, Original/Recovery bundle checksums, receipts, compressed580553-file inventory,15 archives и organizational snapshots как references |
| B1/B2 | Owner reports/acceptance, scientific replay summary, failed/partial finalizations, JUnit, final A2/A3, source-bound recount и ограничения desktop |
| C1–C6 | Model/runtime metadata и официальные source copies, C3/C4 objective/prefix/semantic records, C5 протокол/24 responses/runtime/семантика/ошибки запуска, C6 architecture и D plan |
| D | Код и49 tests в Git, owner regression/replay artifacts и scoped acceptance |
| E/E3 | Frozen protocol/revisions, preparation consumers,28/56/146 primary archive+inventory, A2/A3, source-independent recount,56 trajectory/146 call registers, resources и cause register |
| Решения и процесс | Git history, canonical plans/statuses, owner handoffs/receipts, recovery diagnostics; полнота conversation history не установлена |

Source snapshots, execution snapshots, documentation/preparation commits и
historical contexts — разные поля. У per-file snapshot association может быть
лишь значение «контекст этапа»; producer/execution authority устанавливается
по оригинальному record, а не по имени каталога. UNKNOWN/null сохраняются.
Старые документы экспортируются из своего Git SHA, а не подменяются текущей версией.

## Что именно проверяется при подготовке

Existing A4 проверяет declared listing, hashes, required roles, directory/ZIP,
selected A3 bindings и явно разрешённые external files. SHA архива подтверждает
его bytes, но не истинность каждого находящегося внутри результата. Полный
повтор прежнего580553-file rehash и научных испытаний не проводится.
Компоненты A4 Integrity/Completeness/Provenance/Authenticity выводятся отдельно;
TECHNICAL_CHECKS_ONLY не означает аудит PASS или полноту доказательств всей науки.

Большие архивы и per-file indices — EXTERNAL/LOCAL_ONLY. Для полного удалённого
пересчёта нужно передать разрешённые originals либо предоставить read-only доступ.
Наличие файла у разработчика не доказывает доступ аудитора. GPU/model binary не
поставляются внутри ZIP: frozen identity/config metadata включены; offline
recount не требует запуска LLM. Загрузка весов/дообучение не относятся к подготовке.

## Пробелы, которые нельзя скрыть

1. **F ещё не выполнен.** Независимость будущего аудитора и authenticity unsigned
   originals не устанавливаются checksum. Три прежних отчёта имеют заявленное
   происхождение; это не удостоверение независимости данного нового аудита.
2. **MC-0:** отдельный первичный отчёт не найден в ранее проверенных источниках;
   14 synthetic functions/17 cases не измеряют17 способностей LLM.
3. **Ранние logs:** прежний пакет отмечает отсутствие части оригинальных
   R9.0/R9.1/R940 RED/GREEN/full logs. Code/tests/docs не заменяют эти originals.
4. **E2.5:** исходники, критерии и acceptance docs доступны; полный набор ранних
   execution logs не идентифицирован данной ограниченной selection. Отсутствие
   записи в комплекте не доказывает, что материал нигде не существует.
5. **Процесс:** полные аутентифицированные conversations/tool transcripts всех
   owner/ChatGPT/Codex взаимодействий не предоставлены. Git, handoffs и авторские
   summaries позволяют проверять часть решений, но не полную историю мотивов.
6. **Desktop:**38 пропусков не подтверждают desktop coverage; Development Console
   не принята по A7.4 и заморожена. Пропуски не меняются на PASS.
7. **C5 A3:** INCONSISTENT / DIAGNOSTIC,248 undeclared auxiliary sources остаются;
   отдельная первичная проверка не исправляет A3 задним числом.
8. **E applicability:**0 attempted C-min reads,0 eligible UNCERTAIN+formal-gap;
   позитивный маршрут не измерен. E FAIL относится к профилю целиком, включая
   stop envelope и policy; отдельно causal effect selector неизвестен.
9. **Метрики и семантика:** no-service может быть1 при отсутствии ответа4;
   formal coverage не является whole-answer truth, semantic annotations авторские.
10. **Обобщение:** малые frozen corpora, вложенные Control/Host clusters,
    ограниченная C3/C4 qualitative sample, отсутствующие historical runtime
    attestations и неизвестные model/parser causal mechanisms.
11. **Integrity scope:** hash и common source verifier не дают независимого
    trust anchor; проверенная read-only lab область не равна production lifecycle,
    всему persistent состоянию, power-loss гарантии или аттестации backend.
12. **Доступ и confidentiality:** старые privacy screens содержат flagged paths;
    первичные архивы не разрешены к публичной публикации. Private repository/
    remote asset access и post-transfer download verification не подтверждены.

Эти пробелы передаются аудитору как предмет оценки, а не корректируются
новыми предположениями. MISSING entries и evidence-gaps document могут
сосуществовать с комплектным documentary listing; это **не** полная substantive
completeness всего требуемого исследовательского scope.
