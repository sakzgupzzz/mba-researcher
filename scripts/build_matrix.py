#!/usr/bin/env python3
"""Merge a landscape sweep's per-company files into one comparison table.

Usage:
    python build_matrix.py <sweep_folder>

Reads:
    <sweep_folder>/roster.csv                  (optional, used for the coverage check)
    <sweep_folder>/companies/<slug>.json
    <sweep_folder>/companies/<slug>.evidence.csv
    <sweep_folder>/industry/<topic>.evidence.csv

Writes:
    <sweep_folder>/companies.csv     one row per company, fixed columns
    <sweep_folder>/evidence.csv      every evidence row, ids prefixed with their origin

Prints a report of anything missing or malformed. Exits 1 if there are problems,
so the orchestrator knows to fix them before synthesis. Standard library only.
"""

import csv
import json
import sys
from pathlib import Path

FIELDS = [
    "slug", "name", "url", "tier", "status", "segment", "one_liner",
    "founded_year", "hq", "headcount", "headcount_as_of",
    "total_funding_usd", "last_round", "last_round_date", "key_investors",
    "customer", "buyer_title", "pricing_model", "price_point", "gtm_motion",
    "founder_background", "hiring_focus", "traction_signal",
    "the_bet", "moat", "biggest_weakness", "direction", "cause_of_death",
    "idea_overlap", "idea_threat", "lesson",
    "people_sources", "confidence", "gaps",
]
NUMERIC = {"founded_year", "headcount", "total_funding_usd", "idea_threat"}
ALLOWED = {
    "tier": {"A", "B"},
    "status": {"active", "acquired", "dead", "pivoted"},
    "idea_overlap": {"none", "low", "medium", "high", "direct"},
    "confidence": {"High", "Medium", "Low"},
}
EVIDENCE_FIELDS = [
    "id", "claim", "value", "unit", "type", "source_title",
    "source_url", "source_date", "tier", "confidence", "notes",
]
OVERLAP_ORDER = {"direct": 0, "high": 1, "medium": 2, "low": 3, "none": 4}


def load_company(path, problems):
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        problems.append(f"{path.name}: cannot be read as JSON ({exc})")
        return None
    if not isinstance(data, dict):
        problems.append(f"{path.name}: top level must be an object")
        return None

    slug = path.stem
    if data.get("slug") != slug:
        problems.append(f"{path.name}: slug field is {data.get('slug')!r}, file name says {slug!r}")
        data["slug"] = slug

    missing = [f for f in FIELDS if f not in data]
    if missing:
        problems.append(f"{path.name}: missing fields: {', '.join(missing)}")
    extra = [k for k in data if k not in FIELDS]
    if extra:
        problems.append(f"{path.name}: unexpected fields ignored: {', '.join(extra)}")

    row = {}
    for field in FIELDS:
        value = data.get(field)
        if field in NUMERIC:
            if value is None or value == "unknown":
                value = ""
            elif isinstance(value, bool) or not isinstance(value, (int, float)):
                problems.append(f"{path.name}: {field} should be a number or null, got {value!r}")
        else:
            if value is None or (isinstance(value, str) and not value.strip()):
                if field in data:
                    problems.append(f"{path.name}: {field} is empty, write \"unknown\" if not found")
                value = "unknown"
            elif isinstance(value, (list, dict)):
                problems.append(f"{path.name}: {field} must be a single value, not a list or object")
                value = json.dumps(value, ensure_ascii=False)
            else:
                value = " ".join(str(value).split())
        if field in ALLOWED and value not in ALLOWED[field]:
            problems.append(
                f"{path.name}: {field} is {value!r}, expected one of {sorted(ALLOWED[field])}"
            )
        row[field] = value

    threat = row["idea_threat"]
    if threat != "" and isinstance(threat, (int, float)) and not 1 <= threat <= 5:
        problems.append(f"{path.name}: idea_threat is {threat}, expected 1 to 5")
    return row


def merge_evidence(folder, prefix_kind, out_rows, problems):
    if not folder.is_dir():
        return
    for path in sorted(folder.glob("*.evidence.csv")):
        origin = path.name[: -len(".evidence.csv")]
        try:
            with path.open(newline="", encoding="utf-8-sig") as handle:
                reader = csv.DictReader(handle)
                header = [h.strip() for h in (reader.fieldnames or [])]
                if header != EVIDENCE_FIELDS:
                    problems.append(f"{prefix_kind}/{path.name}: header does not match the evidence format")
                count = 0
                for line in reader:
                    line = {(k or "").strip(): (v or "").strip() for k, v in line.items() if k}
                    if not any(line.values()):
                        continue
                    count += 1
                    if not line.get("source_url"):
                        problems.append(
                            f"{prefix_kind}/{path.name}: row {line.get('id') or count} has no source_url"
                        )
                    merged = {f: line.get(f, "") for f in EVIDENCE_FIELDS}
                    merged["id"] = f"{origin}-{merged['id'] or count}"
                    out_rows.append({"origin": origin, **merged})
                if count == 0:
                    problems.append(f"{prefix_kind}/{path.name}: no evidence rows")
        except (OSError, csv.Error, UnicodeDecodeError) as exc:
            problems.append(f"{prefix_kind}/{path.name}: cannot be read ({exc})")


def read_roster(path, problems):
    if not path.is_file():
        return None
    expected = {}
    try:
        with path.open(newline="", encoding="utf-8-sig") as handle:
            for line in csv.DictReader(handle):
                slug = (line.get("slug") or "").strip()
                tier = (line.get("tier") or "").strip().upper()
                if slug:
                    expected[slug] = tier
    except (OSError, csv.Error, UnicodeDecodeError) as exc:
        problems.append(f"roster.csv: cannot be read ({exc})")
        return None
    return expected


def sort_key(row):
    threat = row["idea_threat"] if isinstance(row["idea_threat"], (int, float)) else 0
    return (
        OVERLAP_ORDER.get(row["idea_overlap"], 9),
        -threat,
        row["tier"],
        str(row["name"]).lower(),
    )


def main(argv):
    if len(argv) != 2:
        print(__doc__)
        return 2
    sweep = Path(argv[1]).expanduser()
    companies_dir = sweep / "companies"
    if not companies_dir.is_dir():
        print(f"No companies/ folder in {sweep}")
        return 2

    problems = []
    rows = []
    for path in sorted(companies_dir.glob("*.json")):
        row = load_company(path, problems)
        if row is not None:
            rows.append(row)
            slug = path.stem
            if not (companies_dir / f"{slug}.md").is_file():
                problems.append(f"{slug}: no dossier file {slug}.md")
            if not (companies_dir / f"{slug}.evidence.csv").is_file():
                problems.append(f"{slug}: no evidence file {slug}.evidence.csv")

    found = {row["slug"] for row in rows}
    roster = read_roster(sweep / "roster.csv", problems)
    if roster is not None:
        for slug, tier in sorted(roster.items()):
            if tier in {"A", "B"} and slug not in found:
                problems.append(f"{slug}: on the roster as tier {tier} but has no usable .json")
        for slug in sorted(found - set(roster)):
            problems.append(f"{slug}: has a dossier but is not on the roster")

    rows.sort(key=sort_key)
    with (sweep / "companies.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rows)

    evidence = []
    merge_evidence(companies_dir, "companies", evidence, problems)
    merge_evidence(sweep / "industry", "industry", evidence, problems)
    with (sweep / "evidence.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=["origin"] + EVIDENCE_FIELDS)
        writer.writeheader()
        writer.writerows(evidence)

    by_status = {}
    for row in rows:
        by_status[row["status"]] = by_status.get(row["status"], 0) + 1
    status_text = ", ".join(f"{n} {s}" for s, n in sorted(by_status.items())) or "none"
    print(f"companies.csv: {len(rows)} companies ({status_text})")
    print(f"evidence.csv:  {len(evidence)} rows")

    unknown_counts = []
    for field in ("headcount", "total_funding_usd", "price_point", "founder_background", "the_bet"):
        blank = sum(1 for row in rows if row[field] in ("", "unknown"))
        if blank:
            unknown_counts.append(f"{field} {blank}/{len(rows)}")
    if unknown_counts:
        print("unknown:       " + ", ".join(unknown_counts))

    if problems:
        print(f"\n{len(problems)} problem(s) to fix before synthesis:")
        for problem in problems:
            print(f"  - {problem}")
        return 1
    print("\nNo problems found.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
