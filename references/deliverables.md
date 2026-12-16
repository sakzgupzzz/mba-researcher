# Deliverables

## Writing rules

- **Answer first.** The recommendation is the first thing on the page. Supporting arguments follow, then the evidence under each. This is the pyramid structure consulting firms use, and it exists because the reader may stop after one paragraph.
- **Headings state conclusions.** "The reachable market is about $180M, too small for venture scale" instead of "Market size".
- **So what.** Every finding ends in its implication for the decision. A fact with no implication gets cut.
- **Plain language.** No "leverage synergies". Short sentences, concrete nouns, numbers with units and dates.
- **Take a position.** State the recommendation and a confidence level. If the evidence does not support a position, say what is missing and what it would cost to get.
- **Show uncertainty honestly.** Ranges for estimates. Confidence labels on key claims. A named gap is better than a papered-over one.
- **Cite inline.** Each factual claim links its source or references an evidence log id.
- **Length.** A memo is one to three pages plus appendix. Depth lives in the appendix and the files.

## Memo template (standard and full engagements)

```markdown
# <Decision question>

**Date:** <yyyy-mm-dd>  **Prepared for:** <user>  **Depth:** <standard | full>

## Recommendation
<Two or three sentences. What to do. Confidence: High / Medium / Low, and why.>

## Why
1. <Reason one as a conclusion.> <Key evidence, with source.>
2. <Reason two.>
3. <Reason three.>

## Key numbers
| Metric | Value | Basis | Confidence |
|---|---|---|---|
| Serviceable market (SAM) | | | |
| Obtainable market (SOM), year N | | | |
| <Unit economics for this business type> | | | |
| Capital to breakeven (bear / base / bull) | | | |
| Time to breakeven (bear / base / bull) | | | |

<Pick the unit-economics rows from the "Headline numbers" column in `financial-modeling.md`: ARPA, gross margin and LTV/CAC for recurring revenue; take rate and contribution margin per order for a marketplace; unit margin and working capital for hardware; cost and probability per stage for biotech. Do not report SaaS metrics for a business that is not one.>

## Landscape
<Who else is here, the gap, why it exists.>

## What precedent says
<Lessons from the case set and the base rate.>

## Risks and what would change this answer
- <Risk, its early warning sign, and the mitigation.>
- <The assumption the conclusion is most sensitive to.>
- <The strongest counterargument and why it did or did not prevail.>

## Next steps
1. <Concrete action, owner, time needed.>
2. <First five people to contact, from the outreach list.>
3. <Cheapest test of the riskiest assumption.>

## Appendix
- A. Issue tree and hypotheses (with status: supported, refuted, open)
- B. Market sizing workings
- C. Model assumptions and sensitivities
- D. Evidence log
- E. Known gaps and how to close them
```

## Quick take format (chat reply)

1. The answer in one or two sentences.
2. Three supporting points with sources.
3. The main caveat.
4. One line offering the next most useful module.

## File set for a full engagement

```
engagements/<yyyy-mm-dd>-<slug>/
  memo.md         the answer
  model.xlsx      formula-driven model
  outreach.csv    ranked contacts and questions
  evidence.csv    every sourced claim
```

## File set for a landscape sweep

```
<root>/<yyyy-mm-dd>-<domain>/
  brief.md               domain boundary and the user's idea
  roster.csv             every company found, tiered
  landscape.md           the synthesis, start here
  companies.csv          one row per company, comparable fields
  companies/<slug>.md    one dossier per company
  industry/<topic>.md    how the industry works
  verification.md        what was spot-checked and what changed
  evidence.csv           every sourced claim
```

The `landscape.md` template is in `landscape-sweep.md`. In chat, give the short version and the section on the user's idea, then the folder path.

If the host environment has a native document, spreadsheet, or slide format and the user prefers it, produce the same content there. If the user asks for a deck, keep one message per slide, with the slide title stating the conclusion.

## Final check before delivering

- Does the first paragraph answer the question that was asked?
- Can every number be traced to a source or a labeled assumption? Run `python scripts/check_evidence.py <engagement folder>` and fix every problem it reports.
- Was every source behind a key number opened, not just seen in a search snippet?
- Has arithmetic been rerun in code or the spreadsheet?
- Are the red-team counterarguments in the memo, and does it say whether a fresh agent or a self-review produced them?
- Are the gaps listed?
- Would a skeptical reader find a claim stated more confidently than the evidence allows? Fix it.
