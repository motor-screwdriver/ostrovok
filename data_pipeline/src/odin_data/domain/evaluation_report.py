"""Тексты eval: report.md и metrics.prom. Главная метрика — только независимые метки."""

from collections.abc import Mapping

from odin_data.domain.evaluation import Metrics
from odin_data.domain.labels import ORIGIN_MEANING, ORIGINS


def _pct(x: float) -> str:
    return f"{x:.1%}"


def _main_section(ind: Metrics, total: int) -> list[str]:
    lo, hi = ind.interval
    head = ["## Главное: независимая сверка", ""]
    if not ind.labels:
        return [*head, "Независимых меток нет — точность системы по этим данным не измерена.", ""]
    return [
        *head,
        f"- Независимых меток: **{ind.labels}** из {total} ({_pct(ind.labels / total)}); "
        f"посчитано системой: {ind.covered}",
        f"- Точность по независимым меткам: **{_pct(ind.accuracy)}** ({ind.correct}/{ind.covered}), "
        f"95% интервал Уилсона {_pct(lo)}–{_pct(hi)}",
        "- Выборка мала: она показывает, что конвейер не ломается на проверяемых случаях, но не доказывает точность "
        "по всей выдаче.",
        "",
    ]


def _origin_table(by_origin: dict[str, Metrics]) -> list[str]:
    lines = ["## Все метки по происхождению", "", "| происхождение | меток | покрыто | совпало | что это значит |",
             "|---|---|---|---|---|"]  # fmt: skip
    for o in ORIGINS:
        m = by_origin[o]
        lines.append(f"| {o} | {m.labels} | {_pct(m.coverage)} | {m.correct}/{m.covered} | {ORIGIN_MEANING[o]} |")
    return [*lines, ""]


def report_md(total: Metrics, by_origin: dict[str, Metrics], by_feature: dict[tuple[str, str], Metrics]) -> str:
    lines = [
        "# Отчёт eval: вычисленные признаки против разметки", "",
        f"- Строк разметки: {total.labels} (отелей {total.hotels}, признаков {total.features})",
        f"- Покрытие (значение посчитано): {_pct(total.coverage)}",
        f"- Доля конфликтов среди покрытых: {_pct(total.conflict_share)}",
        f"- Вопросов отельеру: {total.questions} ({_pct(total.question_share)} от всех пар юнит × признак)", "",
        *_main_section(by_origin["independent"], total.labels),
        *_origin_table(by_origin),
        "## Почему независимых меток мало", "",
        "Независимой разметки без людей почти нет: этажи, звёзды и шум берутся из тех же Catastro, реестра туризма и "
        "карты шума, из которых система считает значения (совпадение 100% — проверка чтения, не точности); вид на "
        "море и закат — геометрические оценки без учёта застройки; pets_allowed — синтетика симулятора. "
        "Независимая сверка возможна только где есть второй источник, которого система не использует: сейчас это "
        "этажность отелей, у которых в Wikidata задан floors above ground (P1101). Чтобы получить настоящую точность "
        "по виду, закату, звёздам и тишине, нужна ручная разметка (needs_human_check) хотя бы на 50–100 отелях.", "",
        "## По признакам", "", "| признак | происхождение | строк | покрытие | совпало |", "|---|---|---|---|---|",
    ]  # fmt: skip
    lines += [f"| {f} | {o} | {x.labels} | {_pct(x.coverage)} | {x.correct}/{x.covered} |"
              for (f, o), x in by_feature.items()]  # fmt: skip
    lines += [
        "",
        "Числовые оценки (estimate) сравниваются с допуском max(tolerance признака, 20%); независимые целые — ±1.",
    ]
    return "\n".join(lines) + "\n"


def _series(name: str, help_text: str, values: Mapping[str, float | None]) -> str:
    rows = "".join(f'{name}{{kind="{k}"}} {"NaN" if v is None else v}\n' for k, v in values.items())
    return f"# HELP {name} {help_text}\n# TYPE {name} gauge\n{rows}"


def prom_text(total: Metrics, by_origin: dict[str, Metrics]) -> str:
    """accuracy — по kind; 'independent' — единственная настоящая точность, остальное — согласованность/оценки."""
    acc = {o: (m.accuracy if m.covered else None) for o, m in by_origin.items()}
    plain = [
        ("odin_eval_coverage_ratio", "Доля значений, посчитанных системой", total.coverage),
        ("odin_eval_conflict_ratio", "Доля конфликтов среди покрытых", total.conflict_share),
        ("odin_eval_hotelier_question_ratio", "Вопросы отельеру / (отели × признаки)", total.question_share),
    ]
    out = _series("odin_eval_accuracy_ratio",
                  "Совпадение с разметкой по происхождению метки; точность — только kind=independent", acc)  # fmt: skip
    out += _series(
        "odin_eval_labels_total", "Строк разметки по происхождению", {o: float(m.labels) for o, m in by_origin.items()}
    )
    out += _series(
        "odin_eval_covered_total", "Из них посчитано системой", {o: float(m.covered) for o, m in by_origin.items()}
    )
    for n, h, v in plain:
        out += f"# HELP {n} {h}\n# TYPE {n} gauge\n{n} {v}\n"
    return out
