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
5. **Sensitivity.** Vary each key input by plus and minus 25 to 50 percent one at a time and rank them by effect on the result. The top two are what the user needs to validate first.

## Starter model script

`scripts/build_model.py` generates a formula-driven Excel workbook for a recurring-revenue business from a JSON file of assumptions.

```bash
python scripts/build_model.py assets/example_assumptions.json model.xlsx
```

It writes an Assumptions sheet (bear, base, bull columns, a scenario selector, source and confidence per input), a Model sheet (customers, revenue, costs, operating profit, cash by year), and a Unit Economics block. Copy `assets/example_assumptions.json`, replace the values with sourced inputs, and put the evidence id or rationale in each `source` field.

After generating, recalculate and inspect the workbook (LibreOffice headless or the xlsx skill if available) and confirm there are no formula errors before delivering.

The script fits subscriptions and other recurring revenue. For other shapes, build a bespoke workbook following the same principles:

| Business type | Core drivers |
|---|---|
| Marketplace | GMV = buyers x orders x order value; revenue = GMV x take rate; model both sides' acquisition |
| Transactional / e-commerce | Orders, average order value, contribution margin after shipping and returns, repeat rate |
| Hardware | Units, bill of materials, manufacturing yield, inventory and working capital, attach rate of services |
| Services / agency | Billable headcount x utilization x rate; the constraint is hiring |
| Usage-based | Active accounts x usage per account x price per unit; watch margin on compute or other variable cost |
| Biotech / deep tech | Stage-gated milestones, cost and probability of success per stage, risk-adjusted NPV |

## Output

- The workbook.
- In the memo: a small table of headline numbers per scenario (year-five revenue, breakeven year, peak cash need, LTV/CAC, payback).
- The two or three assumptions the result is most sensitive to, their current confidence, and how to firm them up.
- A plain statement of what the model says: works comfortably, works only if X, or does not work.

Do not present model outputs as predictions. They are consequences of the assumptions, and most early assumptions are low confidence.
