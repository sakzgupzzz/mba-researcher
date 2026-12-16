# Market sizing playbook

Goal: a defensible size for the market the user could actually sell into, with the arithmetic visible and a range instead of a single heroic number.

## Definitions

- **TAM** (total addressable market): annual revenue if every possible buyer of this type of solution bought it.
- **SAM** (serviceable available market): the slice the product and business model can actually serve (geography, segment, price tier, channel).
- **SOM** (serviceable obtainable market): what could realistically be captured in three to five years given competition and go-to-market capacity.

State exactly what is being counted: which product, which buyers, which geography, which year, and whether it is revenue, units, or spend.

## Method: always two ways

**Bottom-up (primary).** Count buyers and multiply by what they pay.

```
Market = number of buyers in segment x adoption or fit rate x annual price per buyer
```

- Get buyer counts from tier 1 sources: census and business registries, industry association counts, licensing bodies, public company customer disclosures.
- Get price from real pricing pages, comparable products, or current spend on the workaround.
- Segment when buyers differ a lot (small vs enterprise). One blended average hides everything interesting.

**Top-down (cross-check).** Start from a published industry figure and narrow it with stated percentages. Useful as a sanity check, weak on its own because each narrowing percentage is usually a guess.

**Reconcile.** If the two differ by more than about 2x, find out why before moving on. Usually the definitions differ, or one side is counting something the product does not address. The explanation often turns out to be the most useful finding.

Where possible add a third check: the summed revenue of the existing players in the space, from filings and credible estimates. If the leaders together make $300M, a claimed $20B market needs explaining.

## SOM: what could actually be captured

SOM is the number the decision usually depends on, and it is the one most often invented by taking a percentage of SAM. Build it from capacity instead, then check it against share.

**Capacity build (primary).** What the go-to-market can physically reach and close in the period:

```
Sales-led:   reps x deals closed per rep per year x years, net of churn, x annual price
Self-serve:  reachable audience per channel x visit-to-trial x trial-to-paid x annual price
Channel:     partners signed x customers each partner brings per year x annual price
```

Source each rate from a comparable company's disclosed numbers where one exists. Otherwise label it an Assumption with its rationale. The number of reps, the budget and the channels come from the user's constraints in Step 1, not from what the market could absorb.

**Share check (cross-check).** Express the capacity build as a share of SAM and compare it with what comparable entrants actually reached in their first three to five years, from the case studies or the competitor profiles. If the build implies a share no comparable entrant has reached, the build is wrong or the plan needs a reason it is different.

State the SOM as a range for a named year, with the binding constraint named: sales capacity, channel reach, switching cycle of the buyer, or capital.

## Growth

Give a growth rate only with a driver behind it: more buyers, higher penetration, higher price, or new use cases. Quote historical growth from real data when it exists. Treat forecast CAGR figures from paid report headlines as tier 3.

## Output

A table like this, with every input traced to the evidence log:

| Step | Value | Source / basis | Confidence |
|---|---|---|---|
| Buyers in segment | | E01 | High |
| Fit rate | | Assumption: rationale | Low |
| Annual price | | E04 | Medium |
| **SAM** | | Computed | |
| Reps, deals per rep, years (or channel funnel) | | Assumption or comparable: E07 | Low |
| **SOM, year N** | | Computed | |
| SOM as share of SAM vs comparables | | E09 | Medium |

Then:

- Low / base / high range, driven by the two or three least certain inputs.
- The top-down cross-check and the reconciliation note.
- Who actually pays, from which budget, and how they buy.
- A one-line verdict: is this big enough for what the user wants to build? A $40M SAM can be an excellent bootstrapped business and a non-starter for venture funding. Say which.

## Common errors to avoid

- Multiplying a huge population by "just 1%". Capture rates need a go-to-market reason.
- Counting spend the product does not displace.
- Mixing global buyer counts with US prices.
- Treating GMV or assets under management as revenue.
- Presenting TAM when the decision depends on SOM.
