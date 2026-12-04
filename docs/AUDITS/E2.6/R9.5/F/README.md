**Историческая карточка подготовки на `4d58e97`.** Последующий Stage F завершён по переданным отчётам от 03.12.2026, зарегистрированным в [реестре F0](../../../../RESEARCH/f0-foundation-sources-2026-12-04.md). Все NOT_STARTED и будущие формулировки ниже описывают подготовительный snapshot, а не текущий статус аудита. Заморозка отклонённых профилей сохраняется. Новый аудит в F0 не выполняется.

# R9.5 F — подготовка независимого аудита и заморозка направления

**Решение владельца: текущее направление заморожено, новый независимый аудит
предстоит.** Здесь подготовлены материалы и навигация; сам аудит не проводился.
Исследовательская основа — `2772ad5294135dfc65b7f1f465fb83c058881e46`,
испытанный E — `c4f05607dda18625521c67d9709b23f6c9182f59`.
Аудиторская ветка: `codex/v02-e26-r95-f-audit-preparation`.
Commit подготовки, Git tree, bundle/package hashes и результаты технической
проверки находятся в отдельном readiness receipt: самоссылочный SHA не выдумывается.

## Зафиксированное состояние

| Область | Статус и snapshot |
| --- | --- |
| B1 | ACCEPTED_SCOPED; tested `4a465720fda3230ff5721fd20a1df786ced19aa0` |
| B2 | ACCEPTED_SCOPED; tested `82f3fa8473d81954ff2f1b31cea055747aeb687c`, docs `93a8bfe804dcf9f5cd799930948f2c3fd5adeeaa` |
| C1–C6 | Завершены в своих исследовательских границах; последняя C6 documentation `4617bd3`, полный SHA в манифесте |
| D | ACCEPTED_SCOPED; tested `2789da82b431c4b984448df72b6016ebe6eeb2f7`, docs `009be7c5c754fbe35dcf841c6b5cdb9aa186ba03` |
| E / E3 | FAIL_REGRESSION; текущий экспериментальный профиль отклонён к принятию; эффективность непосредственно added read C-min не установлена |
| F | Подготовка разрешена; независимый аудит NOT_STARTED, его verdict отсутствует |
| Дальнейшее развитие | Приостановлено по решению владельца; production integration и альтернативная архитектура не разрабатываются |

R945c completeness FAIL и запрет stable adoption r945/0.1 сохраняются.
A3 C5 остаётся INCONSISTENT / DIAGNOSTIC с248 undeclared auxiliary files.
38 desktop skips B2/D не подтверждают desktop coverage; Console заморожена.
F01 и широкий F02 открыты. Последняя полная регрессия D3784/0/38 относится
к своему tested SHA, а не превращается в тест нового F documentation commit.

## Материалы передачи

- [Проект задания по поручению владельца](OWNER_BRIEF_DRAFT_RU.md).
- [Состав, происхождение и известные пробелы](MATERIALS_AND_GAPS_RU.md).
- [Инструкции проверки и независимого воспроизведения](REPRODUCTION_RU.md).
- Научные исходные выводы: [E3](../../../../RESEARCH/e2-6-r95-e3-results-v02.md),
  [C6](../../../../RESEARCH/e2-6-r95-c6-architecture-v02.md),
  [D](../../../../RESEARCH/e2-6-r95-d-cmin-v02.md),
  [изначальный continuous-lifecycle plan](../../../../RESEARCH/continuous-lifecycle-v02.md).

Полный локальный навигационный манифест:
`~/ANIMA-Evidence/v0.2/E2.6/F/preparation-2772ad5/navigation.json`.
Он содержит точные paths/bytes/SHA-256, назначения, snapshot associations,
оригинальные historical bindings с UNKNOWN/null и embedded/external policy.
Реестр A4 сохраняется дополнительно внутри пакета, не заменяет старые реестры.

Компактный пакет existing A4:
`~/ANIMA-Evidence/packages/r95-f-2772ad5/package.zip`.
Исходники с историей: `~/ANIMA-Evidence/v0.2/E2.6/F/preparation-2772ad5/source.bundle`.
Проверка готовности: `~/ANIMA-Evidence/v0.2/E2.6/F/preparation-2772ad5/readiness.json`.
Все эти локальные материалы — **LOCAL_ONLY**. В Git размещается документация;
primary bodies, старые закрытые отчёты и evaluator labels публично не публикуются.

Крупные архивы R9.4 и прежние inventories не дублируются; их проверяемые ссылки
указывают на оригиналы. **ZIP сам по себе не является переносимой копией всей
доказательной базы.** Для удалённого аудита нужен разрешённый доступ ко всем
required external originals. Локальная проверка не устанавливает этот доступ.
Authenticity, независимость аудитора и научная воспроизводимость не следуют из hash.

Особый вопрос E: во всех56 траекториях **0 C-min read attempts**, а среди28 candidate
stops **0 UNCERTAIN+formal-gap**. Это недостаток покрытия положительного маршрута,
который нельзя скрыть за synthetic D PASS или технической валидностью E.
