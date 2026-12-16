#!/usr/bin/env python3
"""Build a formula-driven starter financial model for a recurring-revenue business.

Usage:
    python build_model.py <assumptions.json> <output.xlsx> [--strict]

The workbook contains:
    Assumptions  Bear, base and bull inputs, a scenario selector, and a source
                 and confidence level for every input.
    Model        Customers, revenue, costs, operating profit and cash by year
                 for the active scenario, a summary and a unit economics block.
    Scenarios    Headline numbers for bear, base and bull side by side, plus
                 sanity checks to compare against real comparables.
    Sensitivity  Each input moved down and up by one step, ranked by its
                 effect on final-year ending cash.
    Calc         Working blocks behind Scenarios and Sensitivity.

Every calculated cell is a formula that references the Assumptions sheet.

Inputs are validated before anything is written. Invalid values stop the run
with a list of every problem found. Inputs with no source, or a source still
marked PLACEHOLDER, produce warnings; with --strict they stop the run too.

Requires openpyxl. Recalculate the workbook after generating it (for example
with LibreOffice in headless mode) and confirm there are no formula errors.
"""

import json
import math
import sys

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation

REQUIRED_KEYS = [
    "starting_customers",
    "new_customers_y1",
    "new_customer_growth",
    "annual_churn",
    "arpa",
    "arpa_growth",
    "gross_margin",
    "cac",
    "fixed_opex_y1",
    "opex_growth",
    "starting_cash",
]

# Optional inputs: key -> default entry used when the file does not supply one.
OPTIONAL_KEYS = {
    "variable_opex_pct_revenue": {
        "label": "Operating costs that scale with revenue",
        "unit": "pct",
        "bear": 0.0,
        "base": 0.0,
        "bull": 0.0,
        "source": "Default: not supplied, so no operating cost scales with revenue",
        "confidence": "Low",
    },
}
ALL_KEYS = REQUIRED_KEYS + list(OPTIONAL_KEYS)

# Allowed range per key as (minimum, maximum, minimum is exclusive). None means
# unbounded on that side.
BOUNDS = {
    "starting_customers": (0, None, False),
    "new_customers_y1": (0, None, False),
    "new_customer_growth": (-1, None, True),
    "annual_churn": (0, 1, False),
    "arpa": (0, None, False),
    "arpa_growth": (-1, None, True),
    "gross_margin": (0, 1, False),
    "cac": (0, None, False),
    "fixed_opex_y1": (0, None, False),
    "opex_growth": (-1, None, True),
    "starting_cash": (0, None, False),
    "variable_opex_pct_revenue": (0, 1, False),
}
# Inputs that cannot exceed 100 percent, capped when the sensitivity step is applied.
CAPPED_AT_ONE = {"annual_churn", "gross_margin", "variable_opex_pct_revenue"}

SCENARIOS = ["Bear", "Base", "Bull"]
SCENARIO_COLUMNS = {"Bear": "C", "Base": "D", "Bull": "E"}
UNITS = {"pct", "currency", "count"}
CONFIDENCE_LEVELS = {"High", "Medium", "Low"}
SELECTOR_CELL = "$B$3"
FIRST_INPUT_ROW = 6
SENSITIVITY_STEP_CELL = "Sensitivity!$B$3"

HEADER_FONT = Font(bold=True)
INPUT_FONT = Font(color="0000FF")
HEADER_FILL = PatternFill("solid", fgColor="DDDDDD")
NUMBER_FORMATS = {"pct": "0.0%", "currency": "#,##0", "count": "#,##0"}
MONEY = "#,##0;[Red]-#,##0"

LINES = [
    "Beginning customers",
    "New customers",
    "Churned customers",
    "Ending customers",
    "Average customers",
    "Revenue per account",
    "Revenue",
    "Cost of revenue",
    "Gross profit",
    "Acquisition spend",
    "Fixed operating costs",
    "Revenue-linked operating costs",
    "Operating profit",
    "Ending cash",
]
BOLD_LINES = ("Revenue", "Gross profit", "Operating profit", "Ending cash")


def is_number(value):
    """True for a finite int or float. Booleans are not numbers here."""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return False
    return math.isfinite(value)


def validate(config):
    """Return (years, problems, warnings) for a parsed assumptions file."""
    problems = []
    warnings = []

    years = config.get("years", 5)
    if isinstance(years, bool) or not isinstance(years, int):
        problems.append(f"years must be a whole number between 2 and 15, got {years!r}")
        years = 5
    elif not 2 <= years <= 15:
        problems.append(f"years must be between 2 and 15, got {years}")

    step = config.get("sensitivity_step", 0.25)
    if not is_number(step) or not 0 < step < 1:
        problems.append(
            f"sensitivity_step must be a number above 0 and below 1, got {step!r}"
        )

    assumptions = config.get("assumptions")
    if not isinstance(assumptions, dict):
        problems.append("assumptions must be an object keyed by assumption name")
        return years, problems, warnings

    for key in REQUIRED_KEYS:
        if key not in assumptions:
            problems.append(f"{key}: missing")
    for key in assumptions:
        if key not in ALL_KEYS:
            warnings.append(f"{key}: not a known assumption, ignored")
    for key in OPTIONAL_KEYS:
        if key not in assumptions:
            warnings.append(
                f"{key}: not supplied, defaulting to 0. Costs such as support, "
                "customer success and payment fees will not grow with revenue"
            )

    for key in ALL_KEYS:
        item = assumptions.get(key)
        if item is None:
            continue
        if not isinstance(item, dict):
            problems.append(f"{key}: must be an object with bear, base and bull values")
            continue
        unit = item.get("unit", "count")
        if unit not in UNITS:
            problems.append(f"{key}: unit is {unit!r}, expected one of {sorted(UNITS)}")
        low, high, exclusive = BOUNDS[key]
        for scenario in ("bear", "base", "bull"):
            if scenario not in item:
                problems.append(f"{key}: no '{scenario}' value")
                continue
            value = item[scenario]
            if not is_number(value):
                problems.append(f"{key}.{scenario}: must be a number, got {value!r}")
                continue
            if low is not None and (value <= low if exclusive else value < low):
                bound = f"above {low}" if exclusive else f"at least {low}"
                problems.append(f"{key}.{scenario}: must be {bound}, got {value}")
            if high is not None and value > high:
                problems.append(
                    f"{key}.{scenario}: must be at most {high}, got {value} "
                    "(percentages are written as fractions, 0.15 for 15 percent)"
                )
        source = str(item.get("source", "")).strip()
        if not source:
            warnings.append(f"{key}: no source or rationale")
        elif "PLACEHOLDER" in source.upper():
            warnings.append(f"{key}: source is still a placeholder")
        confidence = item.get("confidence", "")
        if confidence not in CONFIDENCE_LEVELS:
            warnings.append(
                f"{key}: confidence is {confidence!r}, expected High, Medium or Low"
            )
    return years, problems, warnings


def load_config(path, strict=False):
    """Read and validate the assumptions file. Exits with a report on failure."""
    try:
        with open(path, encoding="utf-8") as handle:
            config = json.load(handle)
    except OSError as exc:
        raise SystemExit(f"Cannot read {path}: {exc}")
    except ValueError as exc:
        raise SystemExit(f"{path} is not valid JSON: {exc}")
    if not isinstance(config, dict):
        raise SystemExit(f"{path}: top level must be an object")

    years, problems, warnings = validate(config)
    if warnings:
        print(f"{len(warnings)} warning(s):", file=sys.stderr)
        for warning in warnings:
            print(f"  - {warning}", file=sys.stderr)
    if strict and warnings:
        problems.append("--strict: warnings are treated as errors")
    if problems:
        print(f"{len(problems)} problem(s), no workbook written:", file=sys.stderr)
        for problem in problems:
            print(f"  - {problem}", file=sys.stderr)
        raise SystemExit(1)

    assumptions = config["assumptions"]
    for key, default in OPTIONAL_KEYS.items():
        assumptions.setdefault(key, dict(default))
    return config, years


def write_assumptions(sheet, config):
    """Write the inputs and return a map from assumption key to its sheet row."""
    sheet["A1"] = config.get("name", "Financial model")
    sheet["A1"].font = Font(bold=True, size=14)
    sheet["A3"] = "Active scenario"
    sheet["A3"].font = HEADER_FONT
    sheet["B3"] = "Base"
    sheet["B3"].font = INPUT_FONT
    sheet["C3"] = "Change to Bear, Base or Bull"

    validation = DataValidation(
        type="list", formula1='"Bear,Base,Bull"', allow_blank=False
    )
    sheet.add_data_validation(validation)
    validation.add("B3")

    headers = ["Assumption", "Unit"] + SCENARIOS + ["Active", "Source", "Confidence"]
    for column, title in enumerate(headers, start=1):
        cell = sheet.cell(row=FIRST_INPUT_ROW - 1, column=column, value=title)
        cell.font = HEADER_FONT
        cell.fill = HEADER_FILL

    rows = {}
    for offset, key in enumerate(ALL_KEYS):
        row = FIRST_INPUT_ROW + offset
        item = config["assumptions"][key]
        unit = item.get("unit", "count")
        number_format = NUMBER_FORMATS.get(unit, "General")
        sheet.cell(row=row, column=1, value=item.get("label", key))
        sheet.cell(row=row, column=2, value=unit)
        for column, scenario in zip((3, 4, 5), ("bear", "base", "bull")):
            cell = sheet.cell(row=row, column=column, value=item[scenario])
            cell.font = INPUT_FONT
            cell.number_format = number_format
        active = sheet.cell(
            row=row,
            column=6,
            value=(
                f'=IF({SELECTOR_CELL}="Bear",C{row},'
                f'IF({SELECTOR_CELL}="Bull",E{row},D{row}))'
            ),
        )
        active.number_format = number_format
        active.font = HEADER_FONT
        sheet.cell(row=row, column=7, value=item.get("source", ""))
        sheet.cell(row=row, column=8, value=item.get("confidence", ""))
        rows[key] = row

    note_row = FIRST_INPUT_ROW + len(ALL_KEYS) + 1
    sheet.cell(
        row=note_row,
        column=1,
        value="Blue cells are inputs. All other cells are formulas.",
    )
    if config.get("note"):
        sheet.cell(row=note_row + 1, column=1, value=config["note"])

    for column, width in zip("ABCDEFGH", (40, 10, 14, 14, 14, 14, 52, 12)):
        sheet.column_dimensions[column].width = width
    return rows


def active_refs(rows):
    """References to the active-scenario value of every assumption."""
    return {key: f"Assumptions!$F${row}" for key, row in rows.items()}


def scenario_refs(rows, scenario):
    """References to one fixed scenario's value of every assumption."""
    column = SCENARIO_COLUMNS[scenario]
    return {key: f"Assumptions!${column}${row}" for key, row in rows.items()}


def shifted_refs(rows, key, sign):
    """Active-scenario references with one input moved by the sensitivity step."""
    refs = active_refs(rows)
    shifted = f"{refs[key]}*(1{sign}{SENSITIVITY_STEP_CELL})"
    refs[key] = f"MIN(1,{shifted})" if key in CAPPED_AT_ONE else f"({shifted})"
    return refs


def write_block(sheet, header_row, refs, years, sheet_name):
    """Write one yearly model at header_row and its metrics below it.

    Returns (next free row, map from metric name to an absolute cell reference).
    """
    sheet.cell(row=header_row, column=1, value="Line").font = HEADER_FONT
    sheet.cell(row=header_row, column=1).fill = HEADER_FILL
    for year in range(1, years + 1):
        cell = sheet.cell(row=header_row, column=year + 1, value=f"Year {year}")
        cell.font = HEADER_FONT
        cell.fill = HEADER_FILL
        cell.alignment = Alignment(horizontal="right")

    rows = {name: header_row + 1 + index for index, name in enumerate(LINES)}
    for name, row in rows.items():
        sheet.cell(row=row, column=1, value=name)
    for name in BOLD_LINES:
        sheet.cell(row=rows[name], column=1).font = HEADER_FONT

    for year in range(1, years + 1):
        col = get_column_letter(year + 1)
        prev = get_column_letter(year)
        first = year == 1

        def ref(name, column=col):
            return f"{column}{rows[name]}"

        formulas = {
            "Beginning customers": (
                f"={refs['starting_customers']}"
                if first
                else f"={ref('Ending customers', prev)}"
            ),
            "New customers": (
                f"={refs['new_customers_y1']}"
                if first
                else f"={ref('New customers', prev)}*(1+{refs['new_customer_growth']})"
            ),
            "Churned customers": (
                f"={ref('Beginning customers')}*{refs['annual_churn']}"
            ),
            "Ending customers": (
                f"={ref('Beginning customers')}+{ref('New customers')}"
                f"-{ref('Churned customers')}"
            ),
            "Average customers": (
                f"=({ref('Beginning customers')}+{ref('Ending customers')})/2"
            ),
            "Revenue per account": (
                f"={refs['arpa']}"
                if first
                else f"={ref('Revenue per account', prev)}*(1+{refs['arpa_growth']})"
            ),
            "Revenue": f"={ref('Average customers')}*{ref('Revenue per account')}",
            "Cost of revenue": f"={ref('Revenue')}*(1-{refs['gross_margin']})",
            "Gross profit": f"={ref('Revenue')}-{ref('Cost of revenue')}",
            "Acquisition spend": f"={ref('New customers')}*{refs['cac']}",
            "Fixed operating costs": (
                f"={refs['fixed_opex_y1']}"
                if first
                else f"={ref('Fixed operating costs', prev)}*(1+{refs['opex_growth']})"
            ),
            "Revenue-linked operating costs": (
                f"={ref('Revenue')}*{refs['variable_opex_pct_revenue']}"
            ),
            "Operating profit": (
                f"={ref('Gross profit')}-{ref('Acquisition spend')}"
                f"-{ref('Fixed operating costs')}"
                f"-{ref('Revenue-linked operating costs')}"
            ),
            "Ending cash": (
                f"={refs['starting_cash']}+{ref('Operating profit')}"
                if first
                else f"={ref('Ending cash', prev)}+{ref('Operating profit')}"
            ),
        }
        for name, formula in formulas.items():
            cell = sheet.cell(row=rows[name], column=year + 1, value=formula)
            cell.number_format = MONEY

    last_col = get_column_letter(years + 1)
    cash_range = f"B{rows['Ending cash']}:{last_col}{rows['Ending cash']}"
    profit_range = f"B{rows['Operating profit']}:{last_col}{rows['Operating profit']}"
    year_range = f"B{header_row}:{last_col}{header_row}"
    final = {name: f"{last_col}{row}" for name, row in rows.items()}
    margin_per_account = f"({refs['arpa']}*{refs['gross_margin']})"
    churn = refs["annual_churn"]
    cac = refs["cac"]

    summary = [
        ("Lowest year-end cash", f"=MIN({cash_range})", MONEY),
        ("Additional capital required", f"=MAX(0,-MIN({cash_range}))", "#,##0"),
        (
            "First profitable year",
            f'=IFERROR(INDEX({year_range},MATCH(TRUE,INDEX({profit_range}>0,0),0)),'
            f'"Not within horizon")',
            "General",
        ),
        (f"Year {years} revenue", f"={final['Revenue']}", "#,##0"),
        (f"Year {years} operating profit", f"={final['Operating profit']}", MONEY),
        (
            f"Year {years} operating margin",
            f'=IF({final["Revenue"]}>0,'
            f'{final["Operating profit"]}/{final["Revenue"]},"n/a")',
            "0.0%",
        ),
        (f"Year {years} ending customers", f"={final['Ending customers']}", "#,##0"),
        (f"Year {years} ending cash", f"={final['Ending cash']}", MONEY),
    ]
    units = [
        ("Gross profit per account per year", f"={margin_per_account}", "#,##0"),
        (
            "Expected customer lifetime (years)",
            f'=IF({churn}>0,1/{churn},"n/a")',
            "0.0",
        ),
        (
            "Lifetime value (LTV)",
            f'=IF({churn}>0,{margin_per_account}/{churn},"n/a")',
            "#,##0",
        ),
        ("Customer acquisition cost (CAC)", f"={cac}", "#,##0"),
        (
            "LTV / CAC",
            f'=IF(AND({churn}>0,{cac}>0),{margin_per_account}/{churn}/{cac},"n/a")',
            "0.0",
        ),
        (
            "CAC payback (months)",
            f'=IF({margin_per_account}>0,{cac}/({margin_per_account}/12),"n/a")',
            "0.0",
        ),
    ]

    metrics = {}
    row = header_row + len(LINES) + 2
    for title, group in (("Summary", summary), ("Unit economics (year 1 inputs)", units)):
        sheet.cell(row=row, column=1, value=title).font = HEADER_FONT
        for label, formula, number_format in group:
            row += 1
            sheet.cell(row=row, column=1, value=label)
            cell = sheet.cell(row=row, column=2, value=formula)
            cell.number_format = number_format
            cell.alignment = Alignment(horizontal="right")
            metrics[label] = (f"{sheet_name}!$B${row}", number_format)
        row += 2
    return row, metrics


def write_model(sheet, rows, years, currency):
    """Write the active-scenario model. Returns its metric references."""
    sheet["A1"] = "Model"
    sheet["A1"].font = Font(bold=True, size=14)
    sheet["A2"] = "=\"Scenario: \"&Assumptions!$B$3"
    sheet["A3"] = f"Currency: {currency}"
    next_row, metrics = write_block(sheet, 5, active_refs(rows), years, "Model")
    sheet.cell(
        row=next_row,
        column=1,
        value=(
            "Cash is measured at year end. An annual model understates the "
            "lowest point inside a year, so treat the capital required as a floor."
        ),
    )
    sheet.column_dimensions["A"].width = 36
    for year in range(1, years + 1):
        sheet.column_dimensions[get_column_letter(year + 1)].width = 16
    sheet.freeze_panes = "B6"
    return metrics


def write_calc(sheet, rows, years):
    """Write one model block per scenario and per sensitivity case.

    Returns (scenario metrics by scenario name, sensitivity metrics by
    (assumption key, "low" or "high")).
    """
    sheet["A1"] = "Working blocks behind the Scenarios and Sensitivity sheets"
    sheet["A1"].font = Font(bold=True, size=14)
    row = 3
    scenario_metrics = {}
    for scenario in SCENARIOS:
        sheet.cell(row=row, column=1, value=f"Scenario: {scenario}").font = HEADER_FONT
        row, scenario_metrics[scenario] = write_block(
            sheet, row + 1, scenario_refs(rows, scenario), years, "Calc"
        )
    sensitivity_metrics = {}
    for key in ALL_KEYS:
        for name, sign in (("low", "-"), ("high", "+")):
            title = f"Sensitivity: {key} {name}"
            sheet.cell(row=row, column=1, value=title).font = HEADER_FONT
            row, sensitivity_metrics[(key, name)] = write_block(
                sheet, row + 1, shifted_refs(rows, key, sign), years, "Calc"
            )
    sheet.column_dimensions["A"].width = 36
    for year in range(1, years + 1):
        sheet.column_dimensions[get_column_letter(year + 1)].width = 16
    return scenario_metrics, sensitivity_metrics


def write_scenarios(sheet, scenario_metrics, years):
    """Write the side-by-side scenario comparison and the sanity checks."""
    sheet["A1"] = "Scenario comparison"
    sheet["A1"].font = Font(bold=True, size=14)
    sheet["A2"] = "Each column uses that scenario's inputs, whatever the active scenario is."
    header_row = 4
    for column, title in enumerate(["Metric"] + SCENARIOS, start=1):
        cell = sheet.cell(row=header_row, column=column, value=title)
        cell.font = HEADER_FONT
        cell.fill = HEADER_FILL
        if column > 1:
            cell.alignment = Alignment(horizontal="right")

    labels = [
        f"Year {years} revenue",
        f"Year {years} operating profit",
        f"Year {years} operating margin",
        f"Year {years} ending customers",
        f"Year {years} ending cash",
        "Lowest year-end cash",
        "Additional capital required",
        "First profitable year",
        "Lifetime value (LTV)",
        "Customer acquisition cost (CAC)",
        "LTV / CAC",
        "CAC payback (months)",
    ]
    cells = {}
    row = header_row
    for label in labels:
        row += 1
        sheet.cell(row=row, column=1, value=label)
        for column, scenario in enumerate(SCENARIOS, start=2):
            reference, number_format = scenario_metrics[scenario][label]
            cell = sheet.cell(row=row, column=column, value=f"={reference}")
            cell.number_format = number_format
            cell.alignment = Alignment(horizontal="right")
            cells[(label, scenario)] = f"{get_column_letter(column)}{row}"

    row += 2
    sheet.cell(row=row, column=1, value="Sanity checks").font = HEADER_FONT
    sheet.cell(
        row=row,
        column=2,
        value="Prompts to compare with sourced comparables. They are not rules.",
    )
    checks = [
        (
            f"Year {years} operating margin above 40%",
            f"Year {years} operating margin",
            0.4,
            "Check: do costs really stay this flat as revenue grows?",
        ),
        (
            "LTV / CAC above 10",
            "LTV / CAC",
            10,
            "Check: churn or CAC is probably optimistic",
        ),
    ]
    for label, metric, threshold, message in checks:
        row += 1
        sheet.cell(row=row, column=1, value=label)
        for column, scenario in enumerate(SCENARIOS, start=2):
            source = cells[(metric, scenario)]
            cell = sheet.cell(
                row=row,
                column=column,
                value=(
                    f'=IF(ISNUMBER({source}),'
                    f'IF({source}>{threshold},"{message}","ok"),"n/a")'
                ),
            )
            cell.alignment = Alignment(horizontal="right", wrap_text=True)

    sheet.column_dimensions["A"].width = 36
    for column in "BCD":
        sheet.column_dimensions[column].width = 30


def write_sensitivity(sheet, config, rows, sensitivity_metrics, model_metrics, years):
    """Write the one-at-a-time sensitivity table, ranked by effect on ending cash."""
    sheet["A1"] = "Sensitivity"
    sheet["A1"].font = Font(bold=True, size=14)
    sheet["A2"] = (
        "Each input is moved down and up by the step, one at a time, from the "
        "active scenario. Rank 1 moves the result most and is what to verify first."
    )
    sheet["A3"] = "Step (plus and minus)"
    sheet["A3"].font = HEADER_FONT
    sheet["B3"] = config.get("sensitivity_step", 0.25)
    sheet["B3"].font = INPUT_FONT
    sheet["B3"].number_format = "0%"
    sheet["C3"] = "Percentage inputs are capped at 100%."

    cash_label = f"Year {years} ending cash"
    profit_label = f"Year {years} operating profit"
    sheet["A4"] = f"{cash_label}, active scenario"
    sheet["B4"] = f"={model_metrics[cash_label][0]}"
    sheet["B4"].number_format = MONEY

    header_row = 6
    headers = [
        "Input",
        "Active value",
        f"{cash_label}: input down",
        f"{cash_label}: input up",
        "Swing",
        "Rank",
        f"{profit_label}: input down",
        f"{profit_label}: input up",
    ]
    for column, title in enumerate(headers, start=1):
        cell = sheet.cell(row=header_row, column=column, value=title)
        cell.font = HEADER_FONT
        cell.fill = HEADER_FILL
        cell.alignment = Alignment(wrap_text=True, vertical="top")

    first = header_row + 1
    last = header_row + len(ALL_KEYS)
    for offset, key in enumerate(ALL_KEYS):
        row = first + offset
        item = config["assumptions"][key]
        sheet.cell(row=row, column=1, value=item.get("label", key))
        active = sheet.cell(row=row, column=2, value=f"=Assumptions!$F${rows[key]}")
        active.number_format = NUMBER_FORMATS.get(item.get("unit", "count"), "General")
        low = sensitivity_metrics[(key, "low")]
        high = sensitivity_metrics[(key, "high")]
        values = [
            (3, f"={low[cash_label][0]}"),
            (4, f"={high[cash_label][0]}"),
            (5, f"=ABS(D{row}-C{row})"),
            (7, f"={low[profit_label][0]}"),
            (8, f"={high[profit_label][0]}"),
        ]
        for column, formula in values:
            sheet.cell(row=row, column=column, value=formula).number_format = MONEY
        sheet.cell(row=row, column=6, value=f"=RANK(E{row},$E${first}:$E${last})")

    sheet.column_dimensions["A"].width = 40
    for column in "BCDEFGH":
        sheet.column_dimensions[column].width = 18
    sheet.freeze_panes = "B7"


def main(argv):
    args = [arg for arg in argv[1:] if arg != "--strict"]
    strict = "--strict" in argv[1:]
    if len(args) != 2:
        print(__doc__)
        return 2
    config, years = load_config(args[0], strict=strict)

    workbook = Workbook()
    assumptions_sheet = workbook.active
    assumptions_sheet.title = "Assumptions"
    rows = write_assumptions(assumptions_sheet, config)
    model_metrics = write_model(
        workbook.create_sheet("Model"), rows, years, config.get("currency", "USD")
    )
    scenarios_sheet = workbook.create_sheet("Scenarios")
    sensitivity_sheet = workbook.create_sheet("Sensitivity")
    scenario_metrics, sensitivity_metrics = write_calc(
        workbook.create_sheet("Calc"), rows, years
    )
    write_scenarios(scenarios_sheet, scenario_metrics, years)
    write_sensitivity(
        sensitivity_sheet, config, rows, sensitivity_metrics, model_metrics, years
    )
    workbook.save(args[1])
    print(f"Wrote {args[1]} ({years} years, scenarios: {', '.join(SCENARIOS)})")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
