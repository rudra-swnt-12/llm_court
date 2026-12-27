"""Render compact human-readable pilot results from the sealed machine-readable report."""


def proportion(value: dict) -> str:
    return f"{value['numerator']}/{value['denominator']}" if value["denominator"] else "Unavailable"


def render(report: dict) -> str:
    natural = report["natural_cost"]
    lines = [
        f"# {report['split'].capitalize()} synthetic pilot",
        "",
        (f"{report['cases']} cases grouped into {report['families']} authored template families. "
        "The confirmatory holdout remains locked."),
        "",
        "## Natural configuration",
        "",
        "| Arm | Agreement | Coverage | Selective error | False acquittal on failures |",
        "| --- | --- | --- | --- | --- |",
    ]
    for arm, value in natural["verdicts"].items():
        cells = [proportion(value[key]) for key in
                 ("agreement", "coverage", "selective_error", "false_acquittal_on_failing")]
        lines.append(f"| {arm} | " + " | ".join(cells) + " |")
    lines += ["", "## Paired natural comparison", "",
              "| Integrated minus comparator | Pairs | Families | Positive | Negative | Ties | Family-weighted difference |",
              "| --- | ---: | ---: | ---: | ---: | ---: | ---: |"]
    for arm, row in natural["paired_integrated_minus_baseline"].items():
        count_keys = ("paired_units", "family_clusters", "positive", "negative", "ties")
        difference = row["family_weighted_treatment_minus_baseline"]
        cells = [str(row[key]) for key in count_keys] + [f"{difference:+.4f}" if difference is not None else "Unavailable"]
        lines.append(f"| {arm} | " + " | ".join(cells) + " |")
    lines += ["", "## Mechanism checks", "", "| Check | Arm | Exact matches |", "| --- | --- | --- |"]
    for topic in ("applicability", "policy", "argumentation"):
        for arm, value in report["mechanisms"][topic].items():
            if arm != "paired":
                lines.append(f"| {topic} | {arm} | {proportion(value)} |")
    lines += ["", "### Precedent retrieval", "", "| Arm | Precision@3 | Recall@3 | Correct empty |",
              "| --- | --- | --- | --- |"]
    for arm, value in report["mechanisms"]["retrieval"].items():
        lines.append(f"| {arm} | {proportion(value['precision'])} | {proportion(value['recall'])}"
                     f" | {proportion(value['correct_empty'])} |")
    cf = report["counterfactual"]
    symbolic = report["mechanisms"]["certificates"]
    lines += ["", (f"Symbolic status agreement was {proportion(symbolic['agreement'])}. The no-symbolic arm "
              "removes the advisory certificate while retaining the deterministic outcome."),
              (f"Framing changes were {proportion(cf['framing'])}. Identical repeats changed "
              f"{proportion(cf['repeat'])}. The matched vote used the same stored assessments."),
              "", "## Calibration diagnostic", ""]
    calibrated = report["calibration"]
    if calibrated["status"] == "not_scored":
        lines.append(calibrated["reason"])
    else:
        lines += ["| Forecast | Mean Brier loss | Mean log loss |", "| --- | ---: | ---: |"]
        for arm, value in calibrated["score_by_arm"].items():
            cells = ["Unavailable" if value[key] is None else f"{value[key]:.5f}" for key in ("brier", "log_loss")]
            lines.append(f"| {arm} | " + " | ".join(cells) + " |")
        lines.append(f"\n{calibrated['eligibility']['validated_probability_forecasts']} sequential forecasts "
                     f"scored. {calibrated['eligibility']['omitted']} observations omitted by eligibility.")
    lines += ["", "## Interpretation and resources", "",
              ("Four authored template families per split do not support a confirmatory interval or power estimate. "
              "Paired cell counts are descriptive. See JSON for source bindings, abstentions, pair rows and budget data."),
              "Zero network inference and zero new provider tokens. The matched-token comparison is unavailable.", ""]
    return "\n".join(lines)
