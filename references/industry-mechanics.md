# Industry mechanics

Company dossiers describe the players. These workstreams describe the game they are playing: where the money comes from, who decides, who can block you, and how the category got to its current shape. An outsider's idea usually fails on something in this file, something every insider already knows.

Each workstream goes to one agent, alongside the company dossiers. Every agent receives `brief.md`, `evidence-standards.md`, the section below for its topic, and the output format at the end. Add the roster of company names so the agent can use them as examples, and tell it that profiling those companies is someone else's job.

## 1. Value chain and money flow

Questions to answer:

- What are the steps from raw input to the end customer getting the job done? Who performs each step today?
- Follow one unit of money, for example one customer's annual spend. Who collects it, who takes a cut at each step, and what margin is typical at each step?
- Where is work still manual, slow or done by an intermediary who adds little?
- Which step holds the power, and why: scarce supply, ownership of the customer relationship, data, a licence?
- What are the standard contract and payment terms? Who carries working capital and risk?

Sources: annual reports and filings of public companies in the chain (segment margins, risk factors), industry association statistics, trade press, earnings calls, published price lists and fee schedules.

Output includes a plain-text chain diagram, a table of steps with who does each and the typical margin, and a paragraph on where a new entrant can insert itself without needing permission from the step that holds the power.

## 2. The buyer and how buying happens

- Who feels the pain, who uses the product, who signs, and who can veto? These are often four different people.
- Which budget line does this come from, and how large is that line for a typical buyer?
- What triggers a purchase: a new hire, a regulation, a failure, a renewal date?
- How long is the sales cycle and what happens in it: pilot, security review, procurement, references?
- What do buyers use to choose: peers, consultants, review sites, a marketplace, the incumbent vendor's catalogue?
- What does switching cost them in money, time and risk? How often do they actually switch?
- How do buyers divide into segments that buy differently (by size, sophistication, regulation)?

Sources: buyer communities and forums, job descriptions for the buyer's role, procurement documents and public tenders, vendor case studies read for process details, conference agendas, practitioner surveys with disclosed methods.

Output includes a buying-process timeline, a table of the roles involved, and the two or three segments that behave differently enough to need different products or sales motions.

## 3. Rules, gatekeepers and chokepoints

- What regulation applies: licences, certifications, data rules, liability, sector-specific law? Which bodies enforce it, and what is changing in the next two years?
- What standards or certifications are required in practice even where the law does not require them?
- Which platforms, marketplaces, distributors or data owners does every company in the domain depend on? What do they charge, and what have they done to companies built on top of them?
- Which incumbents control distribution or integration points, and on what terms do they grant access?
- What takes a long time no matter how much money is spent: approvals, trust, integrations, accumulated data?

Sources: regulator sites and published guidance, statute and rule text, platform terms and partner programme pages, trade association guidance, accounts from companies that were cut off or delayed.

Output includes a table of each gatekeeper, what it controls, what it costs in money and months, and a note on anything that needs a licensed professional's review.

## 4. History of the category and why now

- When did the category begin, and what came before it?
- What were the waves: clusters of company formation, funding peaks, consolidation, shutdowns?
- For each wave, what external change opened the door (a technology, a regulation, a platform, a shock) and what ended it?
- What did earlier waves get wrong that later ones fixed?
- What has changed in the last two or three years that makes something possible now that was not before? Is that change real and durable, or is it a narrative?
- What do insiders argue about? Where do informed people disagree about the next five years?

Sources: long-form industry histories, retrospectives and post-mortems by founders, investor essays, trade press archives, the founding dates and funding rounds in the roster.

Output includes a dated timeline, a table of waves with what opened and closed each, and a direct answer to "why would this work now when it did not before", including the honest answer that it would not.

## 5. Technology and cost curves

Run this only when the domain turns on a technology or an input cost.

- Which input or capability sets the economics: compute, a sensor, a model, a material, bandwidth, labour?
- What has its cost and performance done over the last five years, and what is the credible projection?
- What becomes viable at the next step down the curve that is not viable today?
- Who owns the underlying technology, and can those owners move up into the application layer?
- What is commodity, and where is real technical difficulty that would take a strong team a year or more to match?

Sources: technical papers, benchmark results, supplier price lists over time, engineering blogs, standards documents.

## Output format, all workstreams

`industry/<topic>.md`:

```markdown
# <Topic>: <domain>

## What an insider knows
<Five to eight bullet points. The things someone with two years in this industry would say in the first conversation.>

## Detail
<The questions above, answered, with tables or diagrams where they help.>

## What this means for a new entrant
<Three or four direct implications.>

## Where informed people disagree

## Gaps
```

`industry/<topic>.evidence.csv`, same header as every evidence file:

```
id,claim,value,unit,type,source_title,source_url,source_date,tier,confidence,notes
```

Reply to the orchestrator with at most ten lines: the three things an outsider would get wrong, and the main gaps. The orchestrator reads the file for the rest.
