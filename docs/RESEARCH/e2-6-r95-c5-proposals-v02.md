# После C3/C4 — вопросы C5 и архитектурные гипотезы

Владелец согласовал [подготовку ограниченного C5 pilot](e2-6-r95-c5-pilot-v02.md);
исходные предложения ниже не означают разрешения всех дополнительных опытов.

[C3](e2-6-r95-c3-capabilities-v02.md) и [C4](e2-6-r95-c4-failures-v02.md)
завершены в области исторического анализа. C5 **NOT_RUN**; C6/D **NOT_STARTED**.
Ниже предложения для отдельного согласования, не утверждённый план запуска.
Рекомендация: узкий C5 полезен для attribution, но не нужен для сохранения уже
подтверждённого R945c completeness FAIL. Повторять2640 Q/I или всю1120 fresh
матрицу не требуется. Сначала закончить offline review уже сохранённых prefixes;
первый потенциальный inference slice — несколько frozen representatives F01,
partial latest и успешный control с заранее выбранными denominators и budget.
Число repetitions/токенов и stopping rules должны быть утверждены до запуска.

| ID | Гипотеза / изменяемый фактор | Контрольные условия | Измеряемый результат | Почему прежнего Evidence недостаточно |
| --- | --- | --- | --- | --- |
| E1 | Явный checked feedback улучшает называние gap, но ухудшает/не улучшает action selection; менять только feedback representation | Одна модель/hash/backend/template/initial state, один policy, одинаковые IDs и budget, fixed generic vs checked message, no retries | Следующий permitted lookup, Δrequired units, terminal class, unsupported verified assertions, calls/tokens | Исторические arms меняли несколько mechanism/representation факторов; verbal correction и productive action уже расходятся, causal источник не изолирован |
| E2 | Разделение native tools/schema/parser объясняет часть structured success; менять только interface/constraint | Один task/prompt и бюджет, заранее frozen schemas, raw outputs сохранены, no service-side authority bypass | Native/schema validity отдельно от useful evidence/semantic correctness; malformed/incomplete counts | Текущие tools и backend parsing совместны; JSON success не измеряет собственную format способность весов |
| E3 | Opaque ID representation влияет на выбор read; менять только typed bijective ID representation в полном permitted pipeline | Exact logical history/source bindings, mapping/inverse проверены, всё прочее фиксировано | Paired tool choice/args, admitted acquisitions, completeness, prose отдельно | R941b single-request/no-dispatch и R945c propagated-ID divergence не изолируют full-trajectory causal effect |
| E4 | Output cap/thinking affects completion независимо от allowed actions; один фактор за раз: cap либо thinking | Отдельные non-thinking cap arms, затем отдельно thinking; неизменные task/tools/requirements, заранее ограниченная стоимость | length/truncation, useful operations, final availability, completeness и output tokens отдельно | В6120 existing calls thinking выключен, нет counterfactual cap; S07 — verbose truncated prose, не доказанное exhaustion reasoning |

Архитектурные гипотезы для будущего C6/D, **не решения об интеграции**:

- Явно разделять «описал missing unit», «предложил проверку», «получил проверяемую
  source row» и «достиг requirement». Это помогает не путать conversational final
  с evidence completion; полезность конкретной реализации предстоит доказать.
- При единственном допустимом read возможно исследовать deterministic resolution
  с явной стоимостью и отдельными ambiguous controls. Это гипотеза из R9.5,
  не разрешение отбирать tool choice у модели или менять Core сейчас.
- Считать projection/verifier I/O, research calls и acquisition отдельно;
  меньше calls не заменяет потерянные факты. Не удалять integrity reads ради метрик.
- Exposed reference, retrieved metadata, verified fact и UNVERIFIED prose должны
  сохранять разные authority labels, включая downstream consumer. Исправления
  broad prose/UI не заявляются по успешному source verifier.
- Сокращение/типизация context может помочь, но pruning сначала требует proof,
  что task-relevant permitted source не потерян. Текущие данные не определяют
  оптимальную архитектуру памяти, prompts или модель.

Нет оснований рекомендовать дообучение, замену модели, повышение budgets или
смену default profile до отдельного discriminating evidence. Главное:
**наблюдаемый неуспех ANIMA не равен доказанному дефекту весов LLM**.
Часть проблем связана с историческими comparator/evaluation contracts,
часть — с orchestration и source requirements, часть — с конкретными model
outputs; causal attribution во многих случаях остаётся MIXED/UNKNOWN.
