# Financial modeling playbook

Goal: a model small enough to understand in five minutes that shows whether the business can make money, what it takes to get there, and which assumptions decide the answer.

A model is a tool for thinking, not a forecast. Its job is to expose which two or three inputs matter so the user knows what to go verify.

## Principles

- **Assumptions live in one place.** Every input sits on an assumptions sheet with a source or rationale and a confidence level. Calculations reference those cells. No hardcoded numbers inside formulas.
- **Formulas, not pasted values.** The user must be able to change an input and watch the result move.
- **Three scenarios.** Bear, base, bull. They should differ in the uncertain drivers, not be the base case plus or minus 10 percent across the board.
- **Simplest structure that answers the question.** Annual for five years is enough for a discovery-stage decision. Go monthly only when cash timing is the question.
- **Sanity-check against reality.** Compare outputs to real comparables: does year-three revenue per employee, gross margin, or growth rate look like anything that exists?

## Build order

1. **Unit economics first.** If one unit loses money, scale does not fix it.
   - Revenue per customer per year (ARPA) or per unit
   - Variable cost and gross margin
   - Customer acquisition cost (CAC), fully loaded: sales and marketing spend divided by new customers
   - Churn or repeat rate
   - Lifetime value: `LTV = ARPA x gross margin / annual churn`
   - `LTV / CAC` and `CAC payback months = CAC / (ARPA x gross margin / 12)`
   - Common investor rules of thumb are LTV/CAC above 3 and payback under 12 to 18 months for SaaS. Treat these as conventions, not laws, and compare to sourced benchmarks for the specific industry.
2. **Drivers.** Customers (starting, new, churned), price, growth rates.
3. **P&L.** Revenue, cost of goods, gross profit, acquisition spend, fixed operating costs, operating profit.
4. **Cash.** Cumulative cash, lowest point (the capital required), breakeven year.
5. **Costs that scale.** Decide which operating costs are fixed and which grow with customers or revenue: support, customer success, onboarding, payment fees, account management. A model where every operating cost is fixed shows margins at scale that no real company reaches.
6. **Sensitivity.** Vary each key input by plus and minus 25 to 50 percent one at a time and rank them by effect on the result. The top two are what the user needs to validate first.
7. **Scenario comparison.** Put bear, base and bull headline numbers side by side. The memo reports all three, not just the base case.

## Starter model script

`scripts/build_model.py` generates a formula-driven Excel workbook for a recurring-revenue business from a JSON file of assumptions.

```bash
python scripts/build_model.py assets/example_assumptions.json model.xlsx
```

Copy `assets/example_assumptions.json`, replace the values with sourced inputs, and put the evidence id or rationale in each `source` field. Percentages are fractions (0.15 for 15 percent), and churn is annual: convert a monthly rate with `1 - (1 - monthly)^12` before entering it.

The workbook has five sheets:

| Sheet | Contents |
|---|---|
| Assumptions | Bear, base and bull inputs, the scenario selector, source and confidence per input |
| Model | Customers, revenue, costs, operating profit and cash by year for the active scenario, a summary, unit economics |
| Scenarios | Headline numbers for all three scenarios side by side, and sanity-check prompts |
| Sensitivity | Each input moved down and up by a step (default 25 percent, editable), ranked by effect on final-year ending cash |
| Calc | Working blocks behind Scenarios and Sensitivity |

`variable_opex_pct_revenue` is the share of revenue spent on operating costs that scale with it. It is optional and defaults to zero with a warning, because zero means every operating cost stays fixed as revenue grows.

The script validates before it writes. Non-numeric values, churn or margins outside 0 to 1, negative costs and a bad `years` stop the run with a list of every problem. Inputs with no source, or with a source still marked `PLACEHOLDER`, produce warnings. Add `--strict` to turn those warnings into a failure, and use it for any model that goes into a deliverable:

```bash
python scripts/build_model.py assumptions.json model.xlsx --strict
```

The Scenarios sheet flags a final-year operating margin above 40 percent and an LTV/CAC above 10. Those thresholds are prompts to go and compare with sourced comparables, not benchmarks. Whatever they show, still do the sanity check against real companies described under Principles.

After generating, recalculate and inspect the workbook (LibreOffice headless or the xlsx skill if available) and confirm there are no formula errors before delivering.

The script fits subscriptions and other recurring revenue, and nothing else. Do not force another kind of business into it by relabeling rows. For other shapes, build a bespoke workbook following the same principles and build order, including the sensitivity table and the three-scenario comparison:

| Business type | Core drivers | Headline numbers for the memo |
|---|---|---|
| Recurring revenue | Customers, ARPA, churn, CAC | ARPA, gross margin, LTV/CAC, CAC payback, capital to breakeven |
| Marketplace | GMV = buyers x orders x order value; revenue = GMV x take rate; model both sides' acquisition | GMV, take rate, contribution margin per order, cost to acquire each side, repeat rate |
| Transactional / e-commerce | Orders, average order value, contribution margin after shipping and returns, repeat rate | Average order value, contribution margin per order, repeat rate, CAC and payback in orders |
| Hardware | Units, bill of materials, manufacturing yield, inventory and working capital, attach rate of services | Unit price, bill of materials, gross margin per unit, working capital per unit, services attach rate |
| Services / agency | Billable headcount x utilization x rate; the constraint is hiring | Rate, utilization, revenue and margin per head, hiring lead time |
| Usage-based | Active accounts x usage per account x price per unit; watch margin on compute or other variable cost | Revenue per account, variable cost per unit, gross margin, net revenue retention |
| Biotech / deep tech | Stage-gated milestones, cost and probability of success per stage, risk-adjusted NPV | Cost and duration per stage, probability of success per stage, capital to next value inflection, risk-adjusted NPV |

The third column replaces the unit-economics rows of the memo's Key numbers table. Reporting LTV/CAC for a hardware or biotech business is a category error, and a reader who knows the industry will stop trusting the memo there.

## Output

- The workbook.
- In the memo: a small table of headline numbers per scenario, taken from the Scenarios sheet (final-year revenue, first profitable year, capital required, and the unit economics that fit the business type).
- The two or three assumptions the result is most sensitive to, taken from the Sensitivity sheet, with their current confidence and how to firm them up.
- A note that capital required is measured at year end and is therefore a floor.
- A plain statement of what the model says: works comfortably, works only if X, or does not work.

Do not present model outputs as predictions. They are consequences of the assumptions, and most early assumptions are low confidence.
