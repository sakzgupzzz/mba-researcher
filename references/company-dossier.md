# Company dossier spec

You are researching one company. Someone will read your dossier next to twenty others to understand a whole industry, so two things matter more than anything else: every dossier has the same shape, and nothing in it is invented.

Read `brief.md` first. It says what the domain is and what idea, if any, the reader is weighing.

## Ground rules

- **Look it up.** What you remember about this company is a list of things to search for. It is never a source. Companies pivot, reprice and die between one year and the next.
- **Unknown stays unknown.** If you cannot find the headcount, the field says `unknown` and Gaps says where you looked. A plausible guess in a comparison table is worse than a blank.
- **Shipped versus announced.** Say which features a customer can use today and which exist only in a launch post or roadmap.
- **Their words versus the evidence.** A company's own site is the best source for what it claims and a poor source for whether the claim is true. Keep the two apart.
- **Label every figure** as Fact, Estimate or Assumption, with source and date, per `evidence-standards.md`.
- **People: public professional information only.** Career history, roles, education, talks, writing, and public posts about their work. Nothing about family, home, health, politics, religion or personal life, and no attempts to derive private contact details.
- **Budget.** About 30 tool calls for a full dossier. When three different search angles on a question return nothing new, write the gap and move on.

## What to find, in this order

### 1. The company's own surface
Homepage, product pages, pricing, documentation, changelog or release notes, blog, careers page, about and team pages. Then look at how the homepage read in earlier years through a web archive. A changed headline is the cheapest way to see a pivot.

### 2. The product, concretely
Most profiles fail here by repeating the tagline. Work out what a user actually does:

- Who signs up or gets sold, and what they do in the first session.
- The core workflow, step by step, in plain words.
- What it replaces: which tool, person or spreadsheet did this job before.
- What it plugs into: integrations, data sources, platforms it depends on.
- What is technically hard about it, if anything, and what is a thin layer over something else.
- How often it ships, from the changelog.

Sources: docs, demo videos, app store listings, public repositories, integration directories, tutorials written by users.

### 3. History
A dated timeline: founding, first product, launches, each funding round, pivots, repricings, leadership changes, layoffs, acquisitions, shutdown. For each pivot, what they moved from, what to, and the stated reason. For dead companies, the cause of death in the founders' words where available, and in other people's words where not.

Sources: launch posts on community and launch sites, funding announcements, founder interviews, press, archived pages.

### 4. People
- **Founders and current leaders:** previous companies and roles, whether their background is in the domain, in technology, or in selling to this buyer, earlier companies founded and how those ended. One line on why this team was or was not an obvious fit.
- **Team shape:** approximate headcount and its trend, the rough split between engineering, sales and other functions.
- **Hiring now:** open roles by function. Hiring is the most honest statement of strategy a company publishes. Ten sales roles and no engineers means something different from the reverse.
- **Notable arrivals and departures** in the last two years.

Professional networking sites block most automated reading. Use what search results show of public profiles and company pages, then team pages, company-database listings, conference speaker bios, podcast introductions, personal sites, code-hosting profiles and press coverage of hires. Do not sign in to any site, and do not use a logged-in browser session, unless the brief says the user has asked for that. Record which sources the people section rests on.

### 5. Money and traction
Total funding, each round with date and lead investor, valuation if disclosed. Revenue or customer counts the company has stated publicly. Named customers and case studies. Indirect signals, each labelled as an estimate: review counts, app rankings, traffic estimates, community size, download counts, job-posting volume.

### 6. Go-to-market and pricing
Price points and model (per seat, usage, flat, percentage of transactions, services). Self-serve or sales-led. Channels and partners. Who the buyer is by title, and who the user is when that is someone else.

### 7. Customer voice
Reviews, forum threads, community posts. What customers praise, what they complain about, why they say they left. Paraphrase, and link the thread. Anecdotes are good for the language of the pain and bad for quantities.

### 8. The bet
The most valuable section and the one that needs thought. In two or three sentences: what does this company believe about the world that most others do not, and what has to be true for it to become large? Use founder interviews, investor announcements and the company's own essays for their version, then give yours if the evidence points elsewhere.

### 9. Weaknesses and direction
Where it is exposed: segments it ignores, complaints that repeat, dependence on one platform or channel, pricing that leaves room underneath. Then where it is heading in the next year, read from launches, hiring and executive statements.

### 10. Relevance to the brief
For each idea in `brief.md`: how much this company overlaps with it, what the company would do if the idea got traction, and the one lesson the idea's owner should take from this company. With no idea in the brief, say what opening this company leaves.

## Output: three files

### `<slug>.md`

```markdown
# <Company>

**URL:** <url>  **Status:** <active | acquired | dead | pivoted>  **Researched:** <yyyy-mm-dd>  **Confidence:** <High | Medium | Low>

## In one paragraph
<What it is, for whom, how big, and the one thing worth remembering.>

## Product
## History
<Dated timeline as a list.>
## People
## Money and traction
## Go-to-market and pricing
## What customers say
## The bet
## Weaknesses
## Direction
## Relevance
## Gaps
<What you looked for and did not find, and where you looked.>
```

Cite inline with evidence ids, like `[E03]`. One to two pages. Density over length.

### `<slug>.json`

Flat, one value per field, so that all companies merge into one table. Every key present. Use `"unknown"` for anything not found and `null` only for numeric fields not found.

```json
{
  "slug": "",
  "name": "",
  "url": "",
  "tier": "A",
  "status": "active",
  "segment": "",
  "one_liner": "",
  "founded_year": null,
  "hq": "",
  "headcount": null,
  "headcount_as_of": "",
  "total_funding_usd": null,
  "last_round": "",
  "last_round_date": "",
  "key_investors": "",
  "customer": "",
  "buyer_title": "",
  "pricing_model": "",
  "price_point": "",
  "gtm_motion": "",
  "founder_background": "",
  "hiring_focus": "",
  "traction_signal": "",
  "the_bet": "",
  "moat": "",
  "biggest_weakness": "",
  "direction": "",
  "cause_of_death": "",
  "idea_overlap": "none",
  "idea_threat": 1,
  "lesson": "",
  "people_sources": "",
  "confidence": "Medium",
  "gaps": ""
}
```

- `status`: `active`, `acquired`, `dead` or `pivoted`.
- `idea_overlap`: `none`, `low`, `medium`, `high` or `direct`. With several ideas in the brief, score the first and note the others in the markdown.
- `idea_threat`: 1 to 5, how dangerous this company is to the idea if the idea works. Use 1 when the brief has no idea.
- `cause_of_death`: `n/a` for active companies.
- Text fields are one short phrase or sentence. Lists are separated with semicolons.

### `<slug>.evidence.csv`

Header exactly:

```
id,claim,value,unit,type,source_title,source_url,source_date,tier,confidence,notes
```

Ids are `E01`, `E02` and so on within this file. One row for every figure in the JSON and every factual claim the dossier leans on. `source_url` is the specific page. Quote any field that contains a comma.

## Light profile (Tier B)

Same three files. The markdown is half a page: the one-paragraph summary, Product, The bet, Relevance, Gaps. Fill the JSON as far as about eight tool calls allow and set `"tier": "B"`.
