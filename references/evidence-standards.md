# Evidence standards

The whole value of this skill rests on the reader being able to trust and check the output. These rules apply to every module.

## Source tiers

Prefer higher tiers. When only a lower tier is available, use it and say so.

| Tier | Examples | How to treat it |
|---|---|---|
| 1. Primary | Company filings (10-K, S-1, annual reports), government statistics (Census, BLS, Eurostat, national statistics offices), regulator databases, court records, peer-reviewed papers, earnings call transcripts, official pricing pages | Cite directly. Still check the date and the definition used. |
| 2. Reputable secondary | Major business press, established industry associations, well-known research firms where the methodology is disclosed | Usable. Trace back to the primary source when one is named. |
| 3. Weak secondary | Press-release market reports ("market to reach $X billion by 2032"), vendor white papers, listicles, SEO content | Never the sole basis for a number. Use only as a cross-check and label it. |
| 4. Anecdotal | Forums, reviews, social posts, founder interviews | Good for customer language and pain points. Not for quantities. |

Paid market-report headlines deserve particular suspicion. Their methodology is hidden, different firms routinely disagree by multiples for the same market, and the definitions are stretched to make the number large. When they are all that exists, show the range across firms and build a bottom-up estimate next to it.

## Every claim carries

- **Source**: a link to the specific page, not a homepage.
- **Date**: when the data is from, which is often older than the publication date.
- **Confidence**: High (primary source, recent, directly on point), Medium (reputable secondary, or primary but dated or adjacent), Low (weak source, extrapolation, or single unverified mention).
- **Type**: Fact (sourced), Estimate (derived, arithmetic shown), or Assumption (chosen, rationale stated).

Never present an estimate or assumption in the same voice as a fact.

## Verification

- Open the source. A search result snippet, a headline, or another article's paraphrase is a lead. A claim is cited only after the page itself has been opened and the claim found on it. If the page cannot be opened, the claim is Low confidence and its notes say `snippet only` or `source unreachable`.
- Any number that drives the recommendation needs two independent sources, or one primary source. Two articles repeating the same press release count as one source.
- When sources conflict, show the range and explain the likely cause (different definitions, geographies, years). Do not quietly pick the convenient one.
- Check definitions before comparing numbers: revenue vs GMV, users vs paying customers, global vs US, calendar vs fiscal year, nominal vs real.
- Re-run arithmetic with code or a spreadsheet, not by eye.
- If a claim cannot be verified, either drop it or label it unverified. Do not launder it through confident phrasing.
- Leaked or confidential documents are not sources: internal decks, private price lists, anything marked confidential, anything published by accident. Use what the company chose to make public, and customers' own public accounts of what they pay.

## Evidence log format

Keep this as you work and attach it as `evidence.csv` for standard and full engagements.

```
id,claim,value,unit,type,source_title,source_url,source_date,tier,confidence,notes
E01,US dental practices,<n>,count,Fact,<title>,<url>,2025,1,High,Definition includes group practices
```

Reference ids (E01, E02) in the memo and in model assumption notes so every figure traces back to a row. In a landscape sweep, each dossier cites its own log as `[E03]`, and `landscape.md` cites the merged log, where ids carry the file they came from: `[acme-E03]`.

## Checking the log

```bash
python scripts/check_evidence.py <engagement folder>
python scripts/check_evidence.py <engagement folder> --check-urls
```

Run it before delivering any memo or sweep. It fails when a document cites an id that is not in its log, when a Fact has no specific link or no date, when an Estimate or Assumption has neither a source nor a note, and when High confidence rests on a tier 3 or 4 source. It warns on homepage links, on figures stated with no id, link or label, and on rows nothing cites. `--check-urls` also opens every link. Fix problems, and either fix or consciously accept each warning.

The script checks that the paper trail is complete. It cannot check that a source says what the claim says. Only opening the source does that, which is why the red team and the sweep's verification phase re-open the sources behind the numbers that matter.

## Bias checks

Read each source asking who produced it and what they gain. Vendors inflate their category. Incumbents minimize threats. Founders narrate success as inevitable. Journalists favor a clean story. Academic and mainstream framings carry their own assumptions too. Where a claim is contested, state what is established and what is interpretation, and give the strongest version of each side.

## Quoting

Paraphrase. Keep any direct quote short and attributed. Never reproduce long passages from articles or reports.
