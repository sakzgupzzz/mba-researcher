#!/usr/bin/env python3
"""Build a formula-driven starter financial model for a recurring-revenue business.

Usage:
    python build_model.py <assumptions.json> <output.xlsx>

The workbook contains:
    Assumptions  Bear, base and bull inputs, a scenario selector, and a source
                 and confidence level for every input.
    Model        Customers, revenue, costs, operating profit and cash by year,
                 followed by a unit economics block. Every cell is a formula
                 that references the Assumptions sheet.

Requires openpyxl. Recalculate the workbook after generating it (for example
with LibreOffice in headless mode) and confirm there are no formula errors.
"""

import json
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

SCENARIOS = ["Bear", "Base", "Bull"]
SELECTOR_CELL = "$B$3"
FIRST_INPUT_ROW = 6

HEADER_FONT = Font(bold=True)
INPUT_FONT = Font(color="0000FF")
HEADER_FILL = PatternFill("solid", fgColor="DDDDDD")
NUMBER_FORMATS = {"pct": "0.0%", "currency": "#,##0", "count": "#,##0"}


def load_config(path):
    """Read and validate the assumptions file."""
    with open(path, encoding="utf-8") as handle:
        config = json.load(handle)
    assumptions = config.get("assumptions", {})
    missing = [key for key in REQUIRED_KEYS if key not in assumptions]
    if missing:
        raise SystemExit("Missing assumptions: " + ", ".join(missing))
    for key in REQUIRED_KEYS:
        for scenario in ("bear", "base", "bull"):
            if scenario not in assumptions[key]:
                raise SystemExit(f"Assumption '{key}' has no '{scenario}' value")
    years = int(config.get("years", 5))
    if not 2 <= years <= 15:
        raise SystemExit("years must be between 2 and 15")
    return config, years


def write_assumptions(sheet, config):
    """Write the inputs and return a map from assumption key to its active cell."""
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

    active_cells = {}
    for offset, key in enumerate(REQUIRED_KEYS):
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
        active_cells[key] = f"Assumptions!$F${row}"

    note_row = FIRST_INPUT_ROW + len(REQUIRED_KEYS) + 1
    sheet.cell(
        row=note_row,
        column=1,
        value="Blue cells are inputs. All other cells are formulas.",
    )
    if config.get("note"):
        sheet.cell(row=note_row + 1, column=1, value=config["note"])

    for column, width in zip("ABCDEFGH", (38, 10, 14, 14, 14, 14, 44, 12)):
        sheet.column_dimensions[column].width = width
    return active_cells


def write_model(sheet, refs, years, currency):
    """Write the yearly model and the unit economics block."""
    sheet["A1"] = "Model"
    sheet["A1"].font = Font(bold=True, size=14)
    sheet["A2"] = "=\"Scenario: \"&Assumptions!$B$3"
    sheet["A3"] = f"Currency: {currency}"

    header_row = 5
    sheet.cell(row=header_row, column=1, value="Line").font = HEADER_FONT
    sheet.cell(row=header_row, column=1).fill = HEADER_FILL
    for year in range(1, years + 1):
        cell = sheet.cell(row=header_row, column=year + 1, value=f"Year {year}")
        cell.font = HEADER_FONT
        cell.fill = HEADER_FILL
        cell.alignment = Alignment(horizontal="right")

    lines = [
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
        "Operating profit",
        "Ending cash",
    ]
    rows = {name: header_row + 1 + index for index, name in enumerate(lines)}
    for name, row in rows.items():
        sheet.cell(row=row, column=1, value=name)
    for name in ("Revenue", "Gross profit", "Operating profit", "Ending cash"):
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
            "Operating profit": (
                f"={ref('Gross profit')}-{ref('Acquisition spend')}"
                f"-{ref('Fixed operating costs')}"
            ),
            "Ending cash": (
                f"={refs['starting_cash']}+{ref('Operating profit')}"
                if first
                else f"={ref('Ending cash', prev)}+{ref('Operating profit')}"
            ),
        }
        for name, formula in formulas.items():
            cell = sheet.cell(row=rows[name], column=year + 1, value=formula)
            cell.number_format = "#,##0;[Red]-#,##0"

    first_col = "B"
    last_col = get_column_letter(years + 1)
    summary_row = header_row + len(lines) + 2
    sheet.cell(row=summary_row, column=1, value="Summary").font = HEADER_FONT
    cash_range = f"{first_col}{rows['Ending cash']}:{last_col}{rows['Ending cash']}"
    profit_range = (
        f"{first_col}{rows['Operating profit']}:{last_col}{rows['Operating profit']}"
    )
    year_range = f"{first_col}{header_row}:{last_col}{header_row}"
    summary = [
        ("Lowest year-end cash", f"=MIN({cash_range})", "#,##0;[Red]-#,##0"),
        (
            "Additional capital required",
            f"=MAX(0,-MIN({cash_range}))",
            "#,##0",
        ),
        (
            "First profitable year",
            f'=IFERROR(INDEX({year_range},MATCH(TRUE,INDEX({profit_range}>0,0),0)),'
            f'"Not within horizon")',
            "General",
        ),
        (
            f"Year {years} revenue",
            f"={last_col}{rows['Revenue']}",
            "#,##0",
        ),
    ]
    for offset, (label, formula, number_format) in enumerate(summary, start=1):
        sheet.cell(row=summary_row + offset, column=1, value=label)
        cell = sheet.cell(row=summary_row + offset, column=2, value=formula)
        cell.number_format = number_format
        cell.alignment = Alignment(horizontal="right")

    unit_row = summary_row + len(summary) + 2
    sheet.cell(
        row=unit_row, column=1, value="Unit economics (year 1 inputs)"
    ).font = HEADER_FONT
    margin_per_account = f"({refs['arpa']}*{refs['gross_margin']})"
    units = [
        ("Gross profit per account per year", f"={margin_per_account}", "#,##0"),
        (
            "Expected customer lifetime (years)",
            f'=IF({refs["annual_churn"]}>0,1/{refs["annual_churn"]},"n/a")',
            "0.0",
        ),
        (
            "Lifetime value (LTV)",
            f'=IF({refs["annual_churn"]}>0,'
            f'{margin_per_account}/{refs["annual_churn"]},"n/a")',
            "#,##0",
        ),
        ("Customer acquisition cost (CAC)", f"={refs['cac']}", "#,##0"),
        (
            "LTV / CAC",
            f'=IF(AND({refs["annual_churn"]}>0,{refs["cac"]}>0),'
            f'{margin_per_account}/{refs["annual_churn"]}/{refs["cac"]},"n/a")',
            "0.0",
        ),
        (
            "CAC payback (months)",
            f'=IF({margin_per_account}>0,{refs["cac"]}/({margin_per_account}/12),"n/a")',
            "0.0",
        ),
    ]
    for offset, (label, formula, number_format) in enumerate(units, start=1):
        sheet.cell(row=unit_row + offset, column=1, value=label)
        cell = sheet.cell(row=unit_row + offset, column=2, value=formula)
        cell.number_format = number_format
        cell.alignment = Alignment(horizontal="right")

    sheet.column_dimensions["A"].width = 36
    for year in range(1, years + 1):
        sheet.column_dimensions[get_column_letter(year + 1)].width = 16
    sheet.freeze_panes = "B6"


def main():
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    config, years = load_config(sys.argv[1])
    workbook = Workbook()
    assumptions_sheet = workbook.active
    assumptions_sheet.title = "Assumptions"
    refs = write_assumptions(assumptions_sheet, config)
    model_sheet = workbook.create_sheet("Model")
    write_model(model_sheet, refs, years, config.get("currency", "USD"))
    workbook.save(sys.argv[2])
    print(f"Wrote {sys.argv[2]} ({years} years, scenarios: {', '.join(SCENARIOS)})")


if __name__ == "__main__":
    main()
