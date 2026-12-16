#!/usr/bin/env python3
"""Check that an engagement's citations and evidence log hold together.

Usage:
    python check_evidence.py <engagement_folder> [--check-urls] [--strict]

Pairs every markdown deliverable with the evidence log it cites:
    <folder>/*.md                    with <folder>/evidence.csv
    <folder>/companies/<slug>.md     with <folder>/companies/<slug>.evidence.csv
    <folder>/industry/<topic>.md     with <folder>/industry/<topic>.evidence.csv

Problems (exit 1):
    - an evidence id cited in a document that is not in its log
    - a missing, unreadable or malformed evidence log, or duplicate ids
    - a row with no claim, an unknown type, tier or confidence
    - a Fact with no specific source link or no source date
    - an Estimate or Assumption with neither a source nor a note
    - a source date in the future
    - High confidence resting on a tier 3 or tier 4 source

Warnings (exit 0, or exit 1 with --strict):
    - a source link that points at a homepage instead of a specific page
    - a source date not written as yyyy, yyyy-mm or yyyy-mm-dd
    - a paragraph or table row that states a figure with no evidence id,
      link, or Estimate or Assumption label
    - evidence rows that no document cites
    - with --check-urls, a source link that could not be opened

--check-urls opens every distinct source link. It needs network access and
is slow on large logs. A link that fails here is a prompt to open it by hand:
some sites refuse automated requests.

A passing run means the log is well formed and every citation resolves. It
does not show that a source says what the claim says. That takes reading
the source. Standard library only.
"""

import csv
import datetime
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

EVIDENCE_FIELDS = [
    "id", "claim", "value", "unit", "type", "source_title",
    "source_url", "source_date", "tier", "confidence", "notes",
]
TYPES = {"Fact", "Estimate", "Assumption"}
TIERS = {"1", "2", "3", "4"}
CONFIDENCE = {"High", "Medium", "Low"}
# Documents that carry no claims of their own.
SKIP_DOCUMENTS = {"brief.md", "verification.md", "readme.md"}

# E01, or slug-E01 for ids merged across files by build_matrix.py.
ID_PATTERN = re.compile(
    r"(?<![A-Za-z0-9_-])((?:[a-z0-9]+(?:-[a-z0-9]+)*-)?E\d{2,4})(?![A-Za-z0-9_])"
)
DATE_PATTERN = re.compile(r"^\d{4}(-\d{2}(-\d{2})?)?$")
FIGURE_PATTERN = re.compile(
    r"[$€£]\s?\d|\d\s?%|\b\d[\d,.]*\s?(?:k|m|bn|b|million|billion|trillion)\b",
    re.IGNORECASE,
)
LINK_PATTERN = re.compile(r"https?://")
LABEL_PATTERN = re.compile(
    r"\b(assumption|assumed|estimate|estimated|illustrative|computed)\b", re.IGNORECASE
)


def read_evidence(path, problems, warnings):
    """Return the rows of an evidence log keyed by id, reporting faults."""
    label = str(path)
    rows = {}
    try:
        with path.open(newline="", encoding="utf-8-sig") as handle:
            reader = csv.DictReader(handle)
            header = [h.strip() for h in (reader.fieldnames or [])]
            if header[:1] == ["origin"]:
                header = header[1:]
            if header != EVIDENCE_FIELDS:
                problems.append(
                    f"{label}: header does not match the evidence format "
                    f"({','.join(EVIDENCE_FIELDS)})"
                )
                return rows
            for number, raw in enumerate(reader, start=2):
                row = {(k or "").strip(): (v or "").strip() for k, v in raw.items() if k}
                if not any(row.values()):
                    continue
                check_row(row, f"{label} line {number}", rows, problems, warnings)
    except (OSError, csv.Error, UnicodeDecodeError) as exc:
        problems.append(f"{label}: cannot be read ({exc})")
    return rows


def check_row(row, where, rows, problems, warnings):
    """Validate one evidence row and add it to rows."""
    row_id = row.get("id", "")
    if not row_id:
        problems.append(f"{where}: no id")
        return
    where = f"{where} ({row_id})"
    if row_id in rows:
        problems.append(f"{where}: duplicate id")
    rows[row_id] = row

    if not row.get("claim"):
        problems.append(f"{where}: no claim")
    kind = row.get("type", "")
    if kind not in TYPES:
        problems.append(f"{where}: type is {kind!r}, expected Fact, Estimate or Assumption")
    confidence = row.get("confidence", "")
    if confidence not in CONFIDENCE:
        problems.append(f"{where}: confidence is {confidence!r}, expected High, Medium or Low")

    url = row.get("source_url", "")
    tier = row.get("tier", "")
    date = row.get("source_date", "")
    if kind == "Fact":
        if not url:
            problems.append(f"{where}: a Fact needs a source link")
        if not date:
            problems.append(f"{where}: a Fact needs a source date")
    elif kind in TYPES and not url and not row.get("notes"):
        problems.append(
            f"{where}: an {kind} needs its arithmetic or rationale in notes, or a source"
        )

    if url:
        parsed = urllib.parse.urlparse(url)
        if parsed.scheme not in ("http", "https") or not parsed.netloc:
            problems.append(f"{where}: source_url is not a web link: {url!r}")
        elif parsed.path in ("", "/") and not parsed.query:
            warnings.append(f"{where}: source link is a homepage, link the specific page")
        if tier not in TIERS:
            problems.append(f"{where}: tier is {tier!r}, expected 1 to 4")
    elif tier and tier not in TIERS:
        problems.append(f"{where}: tier is {tier!r}, expected 1 to 4")

    if tier in ("3", "4") and confidence == "High":
        problems.append(
            f"{where}: High confidence on a tier {tier} source. "
            "Find a better source or lower the confidence"
        )

    if date:
        if not DATE_PATTERN.match(date):
            warnings.append(f"{where}: source_date {date!r} is not yyyy, yyyy-mm or yyyy-mm-dd")
        elif date > datetime.date.today().isoformat():
            problems.append(f"{where}: source_date {date} is in the future")


def blocks(text):
    """Yield (first line number, text) for each paragraph, list item and table row.

    Headings, code fences, front matter lines and table separators are skipped.
    """
    in_fence = False
    paragraph = []
    start = 0
    for number, line in enumerate(text.splitlines(), start=1):
        stripped = line.strip()
        if stripped.startswith("```"):
            in_fence = not in_fence
            stripped = ""
        if in_fence:
            stripped = ""
        is_row = stripped.startswith("|")
        is_item = bool(re.match(r"^([-*+]|\d+[.)])\s", stripped))
        if not stripped or stripped.startswith("#") or is_row or is_item:
            if paragraph:
                yield start, " ".join(paragraph)
                paragraph = []
            if is_row and not re.fullmatch(r"[|:\-\s]+", stripped):
                yield number, stripped
            elif is_item:
                paragraph = [stripped]
                start = number
            continue
        if not paragraph:
            start = number
        paragraph.append(stripped)
    if paragraph:
        yield start, " ".join(paragraph)


def check_document(path, rows, has_log, problems, warnings):
    """Check one markdown file against its evidence rows. Returns ids cited."""
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        problems.append(f"{path}: cannot be read ({exc})")
        return set()

    cited = set(ID_PATTERN.findall(text))
    for row_id in sorted(cited - set(rows)):
        reason = "is not in the evidence log" if has_log else "but there is no evidence log"
        problems.append(f"{path}: cites {row_id}, which {reason}")

    unsourced = []
    for number, block in blocks(text):
        if not FIGURE_PATTERN.search(block):
            continue
        if ID_PATTERN.search(block) or LINK_PATTERN.search(block) or LABEL_PATTERN.search(block):
            continue
        unsourced.append(number)
    if unsourced:
        shown = ", ".join(str(n) for n in unsourced[:12])
        more = f" and {len(unsourced) - 12} more" if len(unsourced) > 12 else ""
        warnings.append(
            f"{path}: {len(unsourced)} passage(s) state a figure with no evidence id, "
            f"link or Estimate or Assumption label (lines {shown}{more})"
        )
    return cited


def open_url(url):
    """Return None if the link opens, otherwise a short reason."""
    headers = {"User-Agent": "Mozilla/5.0 (evidence check)"}
    for method in ("HEAD", "GET"):
        request = urllib.request.Request(url, headers=headers, method=method)
        try:
            with urllib.request.urlopen(request, timeout=15) as response:
                if response.status < 400:
                    return None
                reason = f"HTTP {response.status}"
        except urllib.error.HTTPError as exc:
            reason = f"HTTP {exc.code}"
        except (urllib.error.URLError, OSError, ValueError) as exc:
            reason = str(getattr(exc, "reason", exc)) or type(exc).__name__
    return reason


def check_urls(urls, warnings):
    """Open every distinct link and warn on the ones that fail."""
    urls = sorted(urls)
    with ThreadPoolExecutor(max_workers=8) as pool:
        results = list(pool.map(open_url, urls))
    failed = [(url, reason) for url, reason in zip(urls, results) if reason]
    for url, reason in failed:
        warnings.append(f"could not open {url} ({reason}); open it by hand")
    print(f"links:     {len(urls) - len(failed)} of {len(urls)} opened")


def pairs(folder):
    """Yield (markdown file, evidence log) for every deliverable in the folder."""
    for path in sorted(folder.glob("*.md")):
        if path.name.lower() not in SKIP_DOCUMENTS:
            yield path, folder / "evidence.csv"
    for sub in ("companies", "industry"):
        directory = folder / sub
        if directory.is_dir():
            for path in sorted(directory.glob("*.md")):
                yield path, directory / f"{path.stem}.evidence.csv"


def main(argv):
    flags = {arg for arg in argv[1:] if arg.startswith("--")}
    args = [arg for arg in argv[1:] if not arg.startswith("--")]
    unknown = flags - {"--check-urls", "--strict"}
    if len(args) != 1 or unknown:
        print(__doc__)
        return 2
    folder = Path(args[0]).expanduser()
    if not folder.is_dir():
        print(f"Not a folder: {folder}")
        return 2

    problems = []
    warnings = []
    logs = {}
    cited_by_log = {}
    documents = 0
    for document, log in pairs(folder):
        documents += 1
        if log not in logs:
            if log.is_file():
                logs[log] = read_evidence(log, problems, warnings)
            else:
                logs[log] = None
        rows = logs[log] or {}
        cited = check_document(document, rows, logs[log] is not None, problems, warnings)
        cited_by_log.setdefault(log, set()).update(cited)
        if logs[log] is None and not cited and document.parent != folder:
            problems.append(f"{document}: no evidence log {log.name}")

    if documents == 0:
        print(f"No markdown deliverables found in {folder}")
        return 2
    top_log = folder / "evidence.csv"
    if logs.get(top_log) is None and not top_log.is_file():
        problems.append(f"{top_log}: missing. Standard and full engagements attach one")

    total_rows = 0
    urls = set()
    for log, rows in logs.items():
        if not rows:
            continue
        total_rows += len(rows)
        urls.update(row["source_url"] for row in rows.values() if row.get("source_url"))
        uncited = sorted(set(rows) - cited_by_log.get(log, set()))
        # Only the memo's own log is held to this. Dossier logs carry a row for
        # every figure in the company JSON, and the merged log of a sweep holds
        # every dossier's rows, so uncited rows are expected in both.
        merged = any((folder / d).is_dir() for d in ("companies", "industry"))
        if uncited and log == top_log and not merged:
            shown = ", ".join(uncited[:10]) + (" ..." if len(uncited) > 10 else "")
            warnings.append(f"{log}: {len(uncited)} row(s) not cited in any document ({shown})")

    print(f"documents: {documents}")
    print(f"evidence:  {total_rows} rows in {sum(1 for r in logs.values() if r)} log(s)")
    if "--check-urls" in flags and urls:
        check_urls(urls, warnings)

    if warnings:
        print(f"\n{len(warnings)} warning(s):")
        for warning in warnings:
            print(f"  - {warning}")
    if problems:
        print(f"\n{len(problems)} problem(s) to fix before delivering:")
        for problem in problems:
            print(f"  - {problem}")
        return 1
    if warnings and "--strict" in flags:
        return 1
    print("\nNo problems found.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
