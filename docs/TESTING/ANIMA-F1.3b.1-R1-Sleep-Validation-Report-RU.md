# ANIMA — F1.3b.1-R1: оптимизация валидации Sleep

Дата: **05.12.2026**. Технический статус R1: **F1.3b.1-R1_PARTIAL_PREFLIGHT_RESOURCE_EXCEEDED**. Короткие функциональные проверки прошли, однако существенное превышение ресурсных ориентиров относительно B сохраняется. **Полная серия не подготовлена и не запущена**; статус PARTIAL_AWAITING_OWNER_RUNS не применяется. Отрицательный preflight с одним повтором не заменяет формальную оценку AC-06 R1 по трём повторам. C0 сохраняет статус **F1.3b.1_PARTIAL_PERFORMANCE_GATE_FAILED / AC-06 FAIL**. GAP-12 остаётся OPEN; владелец не принимал реализации R1 и C0.

## 1. Решение, исходная основа и идентичности

Владелец утвердил [проект R1-A](../ROADMAP/ANIMA-F1.3b.1-R1-Preparation-Report-RU.md) и observer fix отдельно. Основа clean fea82c1; новая ветка `codex/anima-f1-3b-1-r1`. Прежние F0/F1.1/F1.2 scoped AC-03 FAIL/F1.3a scoped/C0 verdict и исторические Evidence сохранены. [AC-протокол](ANIMA-F1.3b-Verification-Plan-RU.md) и [codec2](../system/sleep-text-checkpoint-codec-2.md) не менялись.

| Идентичность | Значение |
| --- | --- |
| Исходный documentation SHA | `fea82c16dab3cf6b40c333cc9adcb329798e0a50` |
| Acceptance baseline B | `7b36cacb4715e4a275c9efd9aea31ebab45c4e85` |
| C0 oracle | `072464ebba0b74a0ad3e1d06b5fcaae0511809b5` |
| Implementation R1-A | **`f36d35cf452d7f7213c9a1b2cf5f790d2fc854e7`** |
| Observer V3 SHA-256 | `022adc13202d752a25eca82361963a6842adc79e59c3d24de69012737ade1d6f` |

Observer — новая versioned копия `~/ANIMA-Evidence/development-sources/F1.3b.1-R1-20261205T160152Z/sleep-measure-v3.py`; V2 сохранён неизменным. Там же source/diff, before-measurement manifest с criteria hash,54 immutable preflight plans/receipt index, oracle/functional registrations. Scratch/data — `~/ANIMA-Test-Scratch/F1.3b.1-R1-20261205T160152Z/`, вне Evidence. Данные пользователя не использовались.

## 2. Минимальная реализация и гарантия проверки

Изменён только [staged_text.py](../../anima/sleep/staged_text.py); добавлен [новый test module](../../tests/test_sleep_staged_text_r1.py). Все75 C0 tests в [исходном module](../../tests/test_sleep_staged_text.py) сохранены без изменений. Generic signatures, Store/query interfaces, transaction boundaries, `_finalize`, canonical finalizer, semantic deterministic-text@1, codec2/schema3/default legacy/effect identity не менялись. Нет persistent/долгоживущего validation cache, новых stores или миграции.

На каждом pass создаётся один call-local initial/binding/seed. Все rows читаются последовательно в прежнем consistent snapshot; **каждый batch** проходит strict decode, binding/type/normalization/counter/sequence проверки и digest advance. Для CP exact UTF-8 canonical bytes сравниваются с canonical expected state, полученным из seed и всех проверенных batches; только при точном совпадении CP decode пропускается. TEXT/BLOB noncanonical или любое несовпадение идут через прежний strict decoder/envelope checks и expected comparison. Bool/int, extra/duplicate keys, NaN и изменение раннего CP не обходятся latest digest.

Input checkpoint/ref/identity/sequence checks сохранены. При одновременно повреждённых CP/batch сохранён прежний приоритет CP-диагностики. Для переопределённого `_validate_envelope` fast path отключается и прежний validator вызывается без новых аргументов; specialized policy не обходится. Legacy branch продолжает прежнюю проверку. `_read_prefix` возвращает прежний результат; созданное proof state не сохраняется между calls.

## 3. Функциональные результаты и RED/GREEN

| Проверка | Результат |
| --- | --- |
| RED на C0 | 2 expected FAIL: canonical CP decode10/136 вместо0; JUnit red.xml сохранён |
| Первый GREEN | 114PASS:75C0+39R1 |
| Расширенный targeted | **214PASS /0FAIL/ERROR/SKIP**:75C0+49R1+90прежних Sleep/agent tests |
| Exact C0/R1 oracle | 62 случая:допустимость/ошибки/выходы/source refs/operation key/history sequences совпали |
| R-08 на exactR1 | PASS:p95 **7.161ms**,peak SELF RSS **34196KiB**;128reports,noLLM |
| A3 функциональных V2-планов | Оба CONSISTENT/authoritative; exits0, target JUnit214PASS |

Targeted включает event/source integrity, Memory/Knowledge text eligibility, canonical/fallback, early CP/batch damage с неизменным latest, malformed/duplicate/NaN/bool/int/Unicode, TEXT/BLOB UTF8/UTF16, gaps/reordered metadata/duplicate SQL constraint, interruption/rollback/recovery/after-last/reopen, provenance/keyed effects/receipts, specialized overrides и Runtime без LLM. B служит основным semantic oracle в preflight, C0 — дополнительным acceptance/rejection oracle.

Первый дополнительный oracle probe на обоих SHA остановился на попытке NULL CP: необработанный **NOT NULL SQLite guard**, до записи oracle artifact. Оба run IDs f13br1-functional-{c0,r1}-20261205T160152Z со stateFAILED/A3 incomplete сохранены. Исправлен только probe в **новом** acceptance-oracle-v2.py: schema rejection классифицируется отдельно, после него проверяется безопасный resume. Новые unique V2 runs завершились; product/criteria не менялись ради прохождения. `functional-registration.json` и JUnit/62case JSON — первичные основания.

## 4. Observer как отдельное изменение

В V3 изменены только explicit WorkItem argument/callers и latest query:

```sql
SELECT checkpoint_json FROM work_item_checkpoints
WHERE work_item_id = ?
ORDER BY sequence DESC, row_id DESC LIMIT 1;
```

Offline повторно проверены **все58 сохранённых bases**: полные last_state dictionaries (M/every-table breakdown/latest/history/local/allocation) точно равны V2 artifacts; new EXPLAIN использует indexed SEARCH без TEMP B-TREE. Проверены empty, Unicode bytes, malformed JSON byte accounting, multi-WorkItem selection и absent target. M остаётся полным fresh-instance accounting, не подменяется per-item subset. Source DB/mtime и V2 hash сохранены,8MiB не использовался. `observer-equivalence.json`.

Все B/C0/R1 preflight ниже используют **один hash V3**. Поэтому product R1–C0 сравнивается при одинаковом observer; historical V2 времена не используются как новый контроль. Отдельный live V2/V3 performance эффект не измерен: доказаны query-plan improvement и metric equality, а не конкретный выигрыш CPU/RSS/wall. Observer fix не является доказательством устранения старого8MiB timeout.

## 5. Методика ограниченного preflight

54 новых fresh cases: **3SHA×16/64/256×continuous/pause/full reopen×timed/audit**, по1 repeat, без LLM,seed131,physical source и ordered corpus одинаковы,max_chars256/max_items2. Порядок B/C0/R1 чередуется, каждый случай — новый process/DB. AS1GiB,MemAvailable≥2GiB,disk≥max(2GiB,20%),60s/case неизменны; все cases без timeout/ошибок. Три короткие workload группы заняли28,354/35,560/33,274s; длинная механическая серия не ожидалась polling.

V3 measurement functions/accounting/sampler/corpus/ledger переиспользованы внешним stage-specific driver. Единственная workload ветка — pause **без** создания нового store/executor; при full reopen все прежние reassembly операции сохранены, никакого переноса context. Полная derived функция и hashes сохранены до runs. CPU boundaries прежние (reader/open/chunk/reopen/finalize, без observer/source/job setup); RSS и process I/O включают setup/observer. Audit counters собирались в **отдельных** fresh processes; их timings не подменяют ordinary data. Нули validation_counts в timed JSON означают NOT_INSTRUMENTED, не отсутствие работы.

Все54 A3 проверены CONSISTENT/authoritative; exits0, SHA/tree/clean совпадают с immutable plans. Все18 B/C0/R1 triplets (включая audit) имеют exact meaningful output/provenance/operation key/corpus/source equality; redo=0,calls=N. Нет перевода successful execution в formal acceptance PASS.

### 5.1. Обычные измерения

**Continuous.** CPU в ms,RSS вKiB,latency вms. Один repeat; это не median3.

| N | SHA role | CPU | Peak RSS | Run/Chunk p95 | Resume p95 | Finalize |
| --- | --- | --- | --- | --- | --- | --- |
| 16 | B | 32.843 | 25820 | 53.974 | — | — |
| 16 | C0 | 65.812 | 26040 | 89.976 | — | — |
| 16 | R1 | 54.697 | 25888 | 69.060 | — | — |
| 64 | B | 106.236 | 26616 | 231.406 | — | — |
| 64 | C0 | 354.831 | 26088 | 469.017 | — | — |
| 64 | R1 | 271.081 | 25772 | 384.900 | — | — |
| 256 | B | 589.598 | 30548 | 1091.914 | — | — |
| 256 | C0 | 3489.699 | 26632 | 4041.857 | — | — |
| 256 | R1 | 2296.528 | 26688 | 2789.417 | — | — |

Continuous поле Run/Chunk p95 — **whole executor run**, не per-chunk percentile. Resume и finalize отдельно не изолированы обычным observer, показаны «—»; новые внутренние таймеры не вводились, чтобы не менять frozen boundaries. Это ограничение наблюдаемости, не нулевая latency.

**Pause, те же objects.** CPU в ms,RSS вKiB,latency вms. Один repeat; это не median3.

| N | SHA role | CPU | Peak RSS | Run/Chunk p95 | Resume p95 | Finalize |
| --- | --- | --- | --- | --- | --- | --- |
| 16 | B | 64.094 | 29280 | 9.146 | 9.146 | 5.673 |
| 16 | C0 | 107.119 | 29056 | 11.242 | 11.242 | 8.386 |
| 16 | R1 | 86.771 | 29264 | 13.705 | 13.705 | 8.553 |
| 64 | B | 232.238 | 41220 | 9.481 | 9.481 | 7.239 |
| 64 | C0 | 469.655 | 40624 | 27.257 | 27.257 | 12.957 |
| 64 | R1 | 573.847 | 40824 | 16.844 | 16.844 | 13.233 |
| 256 | B | 1151.499 | 60268 | 10.669 | 10.669 | 16.944 |
| 256 | C0 | 3130.738 | 58512 | 25.148 | 25.148 | 37.934 |
| 256 | R1 | 2512.390 | 56652 | 20.777 | 20.777 | 28.580 |

**Полный reopen после каждого chunk.** CPU в ms,RSS вKiB,latency вms. Один repeat; это не median3.

| N | SHA role | CPU | Peak RSS | Run/Chunk p95 | Resume p95 | Finalize |
| --- | --- | --- | --- | --- | --- | --- |
| 16 | B | 66.280 | 29296 | 11.482 | 11.482 | 6.531 |
| 16 | C0 | 97.291 | 29456 | 9.898 | 9.898 | 6.887 |
| 16 | R1 | 80.099 | 29312 | 8.848 | 8.848 | 7.041 |
| 64 | B | 279.038 | 41124 | 9.056 | 9.056 | 7.877 |
| 64 | C0 | 403.128 | 40924 | 10.665 | 10.665 | 9.357 |
| 64 | R1 | 335.083 | 41096 | 9.163 | 9.163 | 8.705 |
| 256 | B | 1141.225 | 58160 | 11.814 | 11.814 | 7.975 |
| 256 | C0 | 3077.851 | 62992 | 22.716 | 22.716 | 37.658 |
| 256 | R1 | 2300.048 | 62204 | 16.652 | 16.652 | 18.562 |

### 5.2. Учёт состояния, reads/writes и strict counts (audit)

| Mode | N | Role | M bytes | Logical writes | SQL returned-value bytes | Strict CP | Strict batch | Initial/seed |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| continuous | 16 | B | 34163 | 35301 | 36135 | 0 | 0 | 0 |
| continuous | 16 | C0 | 19511 | 20649 | 163353 | 136 | 136 | 171 |
| continuous | 16 | R1 | 19511 | 20649 | 163353 | 0 | 136 | 18 |
| continuous | 64 | B | 440123 | 444573 | 444735 | 0 | 0 | 0 |
| continuous | 64 | C0 | 73031 | 77481 | 2201049 | 2080 | 2080 | 2211 |
| continuous | 64 | R1 | 73031 | 77481 | 2201049 | 0 | 2080 | 66 |
| continuous | 256 | B | 6707878 | 6725576 | 6723361 | 0 | 0 | 0 |
| continuous | 256 | C0 | 288365 | 306063 | 33802150 | 32896 | 32896 | 33411 |
| continuous | 256 | R1 | 288365 | 306063 | 33802150 | 0 | 32896 | 258 |
| pause | 16 | B | 34164 | 36557 | 81699 | 0 | 0 | 0 |
| pause | 16 | C0 | 19512 | 21905 | 194273 | 136 | 136 | 171 |
| pause | 16 | R1 | 19512 | 21905 | 194273 | 0 | 136 | 18 |
| pause | 64 | B | 440124 | 449621 | 935763 | 0 | 0 | 0 |
| pause | 64 | C0 | 73032 | 82529 | 2325041 | 2080 | 2080 | 2211 |
| pause | 64 | R1 | 73032 | 82529 | 2325041 | 0 | 2080 | 66 |
| pause | 256 | B | 6707880 | 6745950 | 13640475 | 0 | 0 | 0 |
| pause | 256 | C0 | 288367 | 326437 | 34300157 | 32896 | 32896 | 33411 |
| pause | 256 | R1 | 288367 | 326437 | 34300157 | 0 | 32896 | 258 |
| reopen | 16 | B | 34164 | 36557 | 81843 | 0 | 0 | 0 |
| reopen | 16 | C0 | 19512 | 21905 | 194417 | 136 | 136 | 171 |
| reopen | 16 | R1 | 19512 | 21905 | 194417 | 0 | 136 | 18 |
| reopen | 64 | B | 440124 | 449621 | 936339 | 0 | 0 | 0 |
| reopen | 64 | C0 | 73032 | 82529 | 2325617 | 2080 | 2080 | 2211 |
| reopen | 64 | R1 | 73032 | 82529 | 2325617 | 0 | 2080 | 66 |
| reopen | 256 | B | 6707880 | 6745950 | 13642779 | 0 | 0 | 0 |
| reopen | 256 | C0 | 288367 | 326437 | 34302461 | 32896 | 32896 | 33411 |
| reopen | 256 | R1 | 288367 | 326437 | 34302461 | 0 | 32896 | 258 |

B имеет0 **staged-codec** counters: это не ноль всех JSON operations legacy processor. C0/R1 M/logical writes/SQL returned-value bytes точно совпали в каждой одноимённой группе; storage преимущества C0 сохранены. Raw CP/local rows всё ещё читаются полностью; SQL returned bytes не physical I/O и не все внутренние SQLite reads. Batch-chain hashing сохраняется:при25633152advance calls,16 993 564hashed bytes (включая process batches),из них16 862 207prefix bytes; initial binding SHA не входит в этот byte counter, его CPU включён.

## 6. Ресурсное превышение и решение остановить полную серию

При full reopen256 ordinary: B1141,225ms CPU /11,814103ms p95 /7,974787ms finalize; R1 **2300,048 /16,652295 /18,561620**. Это соответственно **×2,01542 /×1,40953 /×2,32754** B, существенно выше unchanged20% limits. R1 лучше C0 (3077,851 ms CPU, 22,716 ms p95, 37,658 ms finalize в этой паре), но сравнение только с C0 не является acceptance. R1 RSS62204KiB≤1,2×58160=69792KiB в этом случае. Полный planning comparison по всем sizes/метрикам — preflight-registration.json.

При256 strict CP decodes уменьшены32896→0, batch decodes32896 сохранены, initial/seed33411→258. Эти structural improvements подтверждены, но не устраняют O(history) SQL reads, batch JSON/normalization/encoding/hash на каждом pass. Exact причина оставшейся CPU/latency доли не изолирована новым контрфактическим профилем; call counts сами по себе не доказывают gate. One-repeat host/порядок/кеши и instrumentation ограничения раскрыты; дополнительными повторами результат не подбирался.

**Допуск к полной серии не предоставлен.** По условию владельца новые acceptance B/R1 matrix/full regression/extra source runs **не подготовлены и не запущены**. Статус PARTIAL_AWAITING_OWNER_RUNS и runnable owner command не выдаются.8MiB остаётся обязательной незавершённой проверкой и исключён из разрешённых запусков; timeout/envelope/source size не изменены. B/D/E не подключались.

## 7. Актуальная AC-матрица R1 и сохранённый C0 verdict

| AC | R1 статус | Основание |
| --- | --- | --- |
| AC-01 | NOT_RUN для полного gate | 214targeted/62oracle/18exact preflight triplets PASS в области; формальная матрица и8MiB отсутствуют |
| AC-02 | PASS в целевой области | Полная batch proof/earlier CP fallback/identity/ref/sequence/recovery/effects targeted сохранены |
| AC-03 | PASS в целевой области | 54cases redo0/callsN и interruption/cold-reopen tests PASS; не универсальная exactly-once гарантия |
| AC-04 | NOT_RUN | В preflight M256R1=C0=288367 противB6707880,но3-pair formal gate не выполнен |
| AC-05 | NOT_RUN | Одна точка/repeat по каждому mode не заменяет3-repeat affine acceptance; storage model прежняя |
| AC-06 | NOT_RUN формально; preflight NEGATIVE | Существенное превышение B,planning admission остановлен; не утверждать PASS по count reduction |
| AC-07 | PASS в целевой области | Legacy/49new+75C0,canonical/noncanonical/TEXT/BLOB/C0oracle,stable key/receipts;schema3/codec2/semantic1 |
| AC-08 | NOT_RUN | Полная regression R1 не запускалась;214targeted и отдельный R-08 PASS не заменяют её |
| AC-09 | NOT_RUN для полного gate | Short54 exactSHA/A3/accounting иobserver58base equality подтверждены;полная серия/8MiB metrics отсутствуют |
| AC-10 | NOT_RUN для полного gate | 90старыхtargeted и75C0PASS,но full R1 regression ещёнет; C0full3906PASS не переносится |
| AC-11 | PASS | Только A+observerSQL,безcache/BDE/finalizer/generic/schema/Raw/retention/8MiB/F1.4 изменений |

Дополнительный writes guard в preflight256 выполняется (R1=C0≤B), но формальный3-repeat R1 guard **NOT_RUN**. Утверждённые AC не менялись. **Исторический C0 AC-06 FAIL и F1.3b.1_PARTIAL_PERFORMANCE_GATE_FAILED сохранены**, его3906PASS/38SKIP остаются привязаны к072464e. R1 preflight не переписывает verdict C0. GAP-12 OPEN.

## 8. Оставшиеся испытания и действия владельца

1. Рассмотреть этот отрицательный preflight и ограниченную реализацию A; решить дальнейший scope R1 отдельно. Не включать другие cache/trust варианты автоматически и не ослаблять проверки/пороги.
2. Если владелец разрешит продолжение: уточнить остаточную стоимость guarded pass по коротким диагностическим данным/профилю, затем отдельное ограниченное исправление и новый exact SHA. Нынешний результат не обещает прохождения AC-06.
3. Только после перспективного preflight — новая fresh B/R1 matrix4/16/64/256×3 с full reopen,timed/audit,тот же observer/version/corpus; дополнительныеcontinuous/1MiB,R-08,full available regression иtest ID/SKIP diff. Это **NOT_PREPARED/NOT_RUN**, не команда к запуску сейчас.
4. 8MiB и любой новый timeout требуют отдельного owner decision. Ни old interrupted baseline,ни prepared candidate8MiB не запускать/не возобновлять. Исходное наблюдениеF1.3a suite slowdown UNKNOWN остаётся историческим, новые результаты не устанавливают его причину.

Документация и static checks фиксируются отдельным docs commit; его SHA и subtree equality записываются в finalization.json Evidence. Implementation SHA выше не подменяется docs HEAD. После завершения регистрации остановиться. Окончательная приёмка остаётся за владельцем.

## 9. Проверки документации и поставка

`tests/test_documentation.py`: **27 PASS / 0 FAIL / 0 ERROR / 0 SKIP**, 7,525 с; `documentation.xml` сохранён отдельно. Штатные проверки `git diff --check`, `scripts/update_docs.py --check` и `bash scripts/check.sh` пройдены; проверены ссылки, индексы и синтаксис. После документационного коммита те же короткие статические проверки выполняются на точном чистом HEAD через A2/A3; результат, SHA коммита, равенство implementation subtrees и состояние origin фиксируются в `finalization.json`. Результаты функциональных и ресурсных испытаний относятся только к указанным выше SHA, а не к последующему коммиту документации.
