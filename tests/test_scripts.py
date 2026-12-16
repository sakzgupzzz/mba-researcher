"""Tests for the helper scripts. Run with: python -m unittest discover tests

build_model tests need openpyxl. check_evidence tests use the standard library only.
"""

import copy
import csv
import importlib.util
import io
import json
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HEADER = [
    "id", "claim", "value", "unit", "type", "source_title",
    "source_url", "source_date", "tier", "confidence", "notes",
]


def load(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


check_evidence = load("check_evidence")
try:
    build_model = load("build_model")
except ImportError:
    build_model = None


def run_check(folder, *flags):
    out = io.StringIO()
    with redirect_stdout(out):
        code = check_evidence.main(["check_evidence.py", str(folder), *flags])
    return code, out.getvalue()


def write_log(path, rows):
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(HEADER)
        writer.writerows(rows)


GOOD_ROW = [
    "E01", "US dental practices", "1000", "count", "Fact", "Census table",
    "https://example.gov/tables/dental", "2025", "1", "High", "",
]


class CheckEvidenceTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.folder = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def memo(self, text):
        (self.folder / "memo.md").write_text(text, encoding="utf-8")

    def test_clean_engagement_passes(self):
        self.memo("# Memo\n\nThere are 1,000 practices [E01].\n")
        write_log(self.folder / "evidence.csv", [GOOD_ROW])
        code, out = run_check(self.folder)
        self.assertEqual(code, 0, out)
        self.assertIn("No problems found", out)

    def test_cited_id_missing_from_log_fails(self):
        self.memo("The market is large [E01] and growing [E07].\n")
        write_log(self.folder / "evidence.csv", [GOOD_ROW])
        code, out = run_check(self.folder)
        self.assertEqual(code, 1)
        self.assertIn("cites E07", out)

    def test_missing_log_fails(self):
        self.memo("Nothing cited here.\n")
        code, out = run_check(self.folder)
        self.assertEqual(code, 1)
        self.assertIn("evidence.csv: missing", out)

    def test_fact_without_source_fails(self):
        row = list(GOOD_ROW)
        row[6] = ""
        self.memo("Practices [E01].\n")
        write_log(self.folder / "evidence.csv", [row])
        code, out = run_check(self.folder)
        self.assertEqual(code, 1)
        self.assertIn("a Fact needs a source link", out)

    def test_high_confidence_on_weak_source_fails(self):
        row = list(GOOD_ROW)
        row[8] = "3"
        self.memo("Practices [E01].\n")
        write_log(self.folder / "evidence.csv", [row])
        code, out = run_check(self.folder)
        self.assertEqual(code, 1)
        self.assertIn("High confidence on a tier 3", out)

    def test_assumption_needs_a_rationale(self):
        row = ["E02", "Fit rate", "0.2", "pct", "Assumption", "", "", "", "", "Low", ""]
        self.memo("Practices [E01], fit rate [E02].\n")
        write_log(self.folder / "evidence.csv", [GOOD_ROW, row])
        code, out = run_check(self.folder)
        self.assertEqual(code, 1)
        self.assertIn("needs its arithmetic or rationale", out)

    def test_unsourced_figure_and_homepage_warn(self):
        row = list(GOOD_ROW)
        row[6] = "https://example.gov/"
        self.memo("Practices [E01].\n\nThe market is worth $4 billion.\n")
        write_log(self.folder / "evidence.csv", [row])
        code, out = run_check(self.folder)
        self.assertEqual(code, 0, out)
        self.assertIn("state a figure with no evidence id", out)
        self.assertIn("homepage", out)
        code, _ = run_check(self.folder, "--strict")
        self.assertEqual(code, 1)

    def test_sweep_layout_and_prefixed_ids(self):
        companies = self.folder / "companies"
        companies.mkdir()
        (companies / "acme.md").write_text("# Acme\n\nFounded 2019 [E01].\n", encoding="utf-8")
        write_log(companies / "acme.evidence.csv", [GOOD_ROW])
        (self.folder / "landscape.md").write_text(
            "# Landscape\n\nAcme has 1,000 customers [acme-E01].\n", encoding="utf-8"
        )
        merged = ["acme", "acme-E01"] + GOOD_ROW[1:]
        with (self.folder / "evidence.csv").open("w", newline="", encoding="utf-8") as handle:
            writer = csv.writer(handle)
            writer.writerow(["origin"] + HEADER)
            writer.writerow(merged)
        code, out = run_check(self.folder)
        self.assertEqual(code, 0, out)

    def test_dossier_without_log_fails(self):
        companies = self.folder / "companies"
        companies.mkdir()
        (companies / "acme.md").write_text("# Acme\n\nNo citations.\n", encoding="utf-8")
        self.memo("Practices [E01].\n")
        write_log(self.folder / "evidence.csv", [GOOD_ROW])
        code, out = run_check(self.folder)
        self.assertEqual(code, 1)
        self.assertIn("no evidence log acme.evidence.csv", out)


@unittest.skipIf(build_model is None, "openpyxl is not installed")
class BuildModelTests(unittest.TestCase):
    def setUp(self):
        with open(ROOT / "assets" / "example_assumptions.json", encoding="utf-8") as handle:
            self.config = json.load(handle)

    def problems(self, config):
        return build_model.validate(config)[1]

    def test_example_is_valid(self):
        self.assertEqual(self.problems(self.config), [])

    def test_rejects_bad_values(self):
        cases = {
            ("arpa", "6k"): "must be a number",
            ("annual_churn", 1.5): "at most 1",
            ("cac", -5): "at least 0",
            ("gross_margin", True): "must be a number",
            ("new_customer_growth", -1): "above -1",
        }
        for (key, value), message in cases.items():
            config = copy.deepcopy(self.config)
            config["assumptions"][key]["base"] = value
            found = self.problems(config)
            self.assertTrue(any(message in p for p in found), (key, value, found))

    def test_rejects_bad_years_without_a_traceback(self):
        config = copy.deepcopy(self.config)
        config["years"] = "abc"
        self.assertTrue(any("years" in p for p in self.problems(config)))

    def test_missing_key_is_reported(self):
        config = copy.deepcopy(self.config)
        del config["assumptions"]["cac"]
        self.assertIn("cac: missing", self.problems(config))

    def test_placeholders_warn_and_strict_stops(self):
        warnings = build_model.validate(self.config)[2]
        self.assertTrue(any("placeholder" in w for w in warnings))
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "a.json"
            source.write_text(json.dumps(self.config), encoding="utf-8")
            with redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
                build_model.load_config(str(source), strict=True)

    def test_workbook_has_all_sheets_and_only_formulas(self):
        from openpyxl import load_workbook

        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "a.json"
            target = Path(tmp) / "m.xlsx"
            source.write_text(json.dumps(self.config), encoding="utf-8")
            with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
                code = build_model.main(["build_model.py", str(source), str(target)])
            self.assertEqual(code, 0)
            workbook = load_workbook(target)
            self.assertEqual(
                workbook.sheetnames,
                ["Assumptions", "Model", "Scenarios", "Sensitivity", "Calc"],
            )
            for name in ("Model", "Calc"):
                for row in workbook[name].iter_rows(min_col=2):
                    for cell in row:
                        if isinstance(cell.value, (int, float)):
                            self.fail(f"{name}!{cell.coordinate} is a hardcoded number")


if __name__ == "__main__":
    unittest.main()
