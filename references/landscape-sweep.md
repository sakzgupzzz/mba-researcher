# Landscape sweep playbook

Goal: the user finishes knowing a domain the way someone who has worked in it for two years does. Who every player is, what each one actually sells, who built it and why, how the money moves, what has already been tried, and where the user's own idea sits among all of it.

You are the orchestrator. A swarm of agents does the reading; you own the roster, the briefs, the quality bar and the synthesis. Agents research one company or one question each, in depth, and write to files. You never write a company profile from memory, and you never hand the synthesis to an agent.

Use this when the user asks to map a space, research every company in a domain, understand how an industry works, or see how an idea compares with what exists. For a question about five to eight known competitors and nothing else, `competitive-analysis.md` is enough.

## The shape of a sweep

| Phase | Who | Output |
|---|---|---|
| 0. Frame | You | `brief.md`: domain boundary, the user's idea, size |
| 1. Census | 3 to 6 discovery agents, parallel | `roster.csv`: every company found, tiered |
| 2. Dossiers | One agent per Tier A company, parallel | `companies/<slug>.md`, `.json`, `.evidence.csv` |
| 3. Industry mechanics | 3 to 5 agents, parallel with phase 2 | `industry/<topic>.md` |
| 4. Verification | 1 agent per ~6 dossiers | `verification.md` |
| 5. Synthesis | You | `landscape.md`, `companies.csv`, `evidence.csv` |

Phases 2 and 3 launch together. Nothing in phase 3 depends on the dossiers.

## Sizes

| Size | Tier A dossiers | Total agents | When |
|---|---|---|---|
| Scan | 8 to 10 | about 15 | Narrow niche, or a first look |
| Standard (default) | 15 to 20 | about 30 | Most requests |
| Deep | 30 to 40, plus light profiles for the rest | 50 or more | The user is about to commit real time or money to the space |

Pick the size from the request and say it in one line before launching: how many agents, doing what, and where the files will land. Scan and standard launch without waiting for a reply. Deep costs several times more, so confirm it once before starting.

Launch in waves of about ten agents, every call in a wave issued in the same turn so they run concurrently. Start the next wave as the previous one reports back. If the host offers a workflow or orchestration tool built for fan-out, use it for the dossier wave. If there is no way to spawn agents at all, run a scan yourself in sequence with the same briefs and file layout, and tell the user the roster is smaller for that reason.

## Where files go

One folder per sweep, `<root>/<yyyy-mm-dd>-<domain-slug>/`. Root is, in order: a location the user named, `engagements/` when the working directory is this skill's own repo, otherwise `~/mba-research/`. Never write research into an unrelated project the user happens to be working in.

Before the census, look in the root for earlier sweeps. A dossier for the same company that is under 90 days old is reused: copy it in, and give its agent the old file with the instruction to refresh what has changed. Over time the root becomes the user's own library of companies.

## Phase 0: Frame

Write `brief.md` before any agent starts. Every agent receives it.

- **Domain in one sentence**, defined by the customer and the job, with what is in and what is out. "Software that independent veterinary clinics use to run the front desk. In: scheduling, reminders, payments, client messaging. Out: diagnostics, hospital groups over 20 sites."
- **The user's idea or ideas**, in their own words, if they have any. With several ideas, number them; every dossier scores overlap against each.
- **What the user wants to walk away with.** Usually one of: deciding whether to enter, finding a gap, learning the industry, or pressure-testing an idea.
- **Geography and time window.**
- **Known names** the user already mentioned, so the census does not waste effort rediscovering them.

Infer all of this from the conversation when possible. Ask only when the domain boundary is truly ambiguous, because a wrong boundary wastes the whole swarm.

## Phase 1: Census

The failure to avoid is a roster made of the eight companies everyone already knows. Different lenses find different companies, so give each discovery agent one lens and tell it which lenses the others have.

| Lens | Where it looks |
|---|---|
| Funded startups | Funding announcements, investor portfolio pages, accelerator batch lists, investor-drawn market maps |
| Incumbents and platforms | Category leaders, public companies, large vendors with a module or feature in the domain |
| Bootstrapped, indie and open source | Product directories, launch sites, app stores, code hosting, marketplaces and plugin stores |
| What buyers name | Forums and communities where the customer talks, review-site category pages, "alternatives to" pages, comparison threads |
| Dead, acquired and pivoted | Shutdown posts, acquisition news, founder post-mortems, archived product pages |
| Adjacent and substitutes | Services firms, agencies, internal tools, spreadsheets, the non-software way the job gets done |
| Other geographies | The same job in other major markets, when the brief is not limited to one country |

Scan uses the first three or four lenses. Standard and deep use all that apply.

Each census agent returns rows, not prose:

```
name,url,one_line,status,segment_guess,why_it_belongs,source_url,lens
```

It keeps searching until three consecutive new queries surface no new names, and it says so in its report. It lists the queries it ran, so you can see what was not tried.

Then you build `roster.csv`:

```
slug,name,url,tier,segment,status,why,source_url
```

- Deduplicate (rebrands, parent and product, same company under two names).
- Drop anything outside the boundary in `brief.md`, and keep a short list of what you dropped and why.
- Tier every row. **A**: gets a full dossier. **B**: gets a light profile. **C**: listed in the roster only.
- Tier A is chosen for coverage, never for fame. It must include the leaders, the fastest-moving newcomers, at least two dead or pivoted companies, at least one substitute that is not software, and whichever companies sit closest to the user's idea. A sweep that only profiles winners teaches the wrong lessons.

Show the user the roster as a compact table when it is built, then continue straight into phase 2. They can add or cut names while the dossiers run.

## Phase 2: Dossiers

One agent, one company. The full spec is `company-dossier.md`; agents read it themselves. A fresh agent knows nothing about this conversation, so the brief has to carry everything. Use this, filled in:

```
You are researching one company for a landscape study. Your output is files, read by an analyst who will compare this company with about <N> others, so follow the spec exactly.

Company: <name> (<url>)   Status believed to be: <active | acquired | dead | pivoted>
Why it is on the list: <why, from the roster>

Read these first:
- <abs path>/brief.md                      the domain and the user's idea
- <abs path>/references/company-dossier.md what to find and the exact output format
- <abs path>/references/evidence-standards.md how claims are sourced and labelled

Write exactly three files:
- <abs path>/companies/<slug>.md
- <abs path>/companies/<slug>.json
- <abs path>/companies/<slug>.evidence.csv

Rules that matter most: look everything up, nothing from memory. Unknown is written as "unknown", never guessed. People research is public professional information only. Stop at about 30 tool calls and record what you could not find under Gaps.

Reply with at most ten lines: what the company is, the single most surprising thing you found, your confidence, the main gaps. Do not paste the dossier into your reply.
```

If an agent cannot read files, paste the three documents into the brief instead of the paths.

Tier B companies go to agents in batches of four or five per agent, same JSON, a half-page markdown file each, about eight tool calls per company.

When agents report back:

- A thin dossier on an obscure company is a valid result. Keep it with its gaps.
- An agent that failed or wrote nothing is relaunched once. After a second failure the company is recorded as not researched. You do not fill the hole yourself from recall.
- Run `python scripts/build_matrix.py <sweep folder>`. It merges every `.json` into `companies.csv`, merges the evidence files into `evidence.csv`, and lists roster companies with missing or malformed files. Fix what it reports before synthesis.

## Phase 3: Industry mechanics

Company dossiers explain the players. These agents explain the game. Briefs and output format are in `industry-mechanics.md`. The standard set:

1. Value chain and money flow
2. The buyer and how buying happens
3. Rules, gatekeepers and chokepoints
4. History of the category and why now
5. Technology and cost curves, when the domain turns on one

Scan runs the first two. Each writes `industry/<topic>.md` and `industry/<topic>.evidence.csv`.

## Phase 4: Verification

Agents make mistakes in the same confident voice as their findings, and a comparison table makes a wrong number look authoritative. Before synthesis, send verification agents the dossier files and nothing else: no summary from you, no conclusions.

Each one takes about six dossiers and, for each, checks the claims the comparison will lean on: status, funding total and last round, headcount, pricing, founding year, founder background. It opens the cited source and records one of `confirmed`, `not at source`, `contradicted` (with what the source says), or `source unreachable`. Results go to `verification.md`.

Correct the JSON and markdown for anything contradicted, downgrade confidence on anything not at source, then rerun `build_matrix.py`.

Then run `python scripts/check_evidence.py <sweep folder>`. It checks every dossier and industry file against its own evidence log: ids cited but missing, Facts with no link or date, High confidence on weak sources. Fix what it reports before synthesis.

## Phase 5: Synthesis

This is your work, and it is where the value is. Twenty dossiers are raw material. Read `companies.csv` in full, read every Tier A dossier's "The bet" and "Weaknesses" sections, read the industry files, and write `landscape.md`.

The test for every section: does it say something no single dossier says? A landscape that is a list of company summaries has failed.

```markdown
# <Domain>: landscape as of <date>

**Swept:** <n> companies found, <n> researched in depth, <n> light profiles. **For:** <the user's question>

## The short version
<Five or six sentences. The shape of the space, who is winning and why, what has been tried and failed, where the opening is or that there is none. Confidence.>

## How this industry works
<Value chain, who pays whom, who the buyer is and how they buy, what the gatekeepers control. One paragraph each, with the implication for a new entrant. Detail lives in industry/.>

## The segments
| Segment | Players | Who pays | Price band | Crowding | Momentum |
<Then two or three sentences on each segment that matters.>

## The bets
<Group companies by what they believe, which is different from what they sell. Each camp: the belief, who holds it, the evidence so far that it is right or wrong. This is the section that shows what the smart money disagrees about.>

## How the category got here
<Timeline in waves: founding clusters, funding waves, deaths, the external changes that opened or closed doors.>

## Who builds these companies
<Where founders come from, which backgrounds correlate with traction, where talent is flowing, what the hiring pages say each company is investing in next.>

## Where the money is
<Funding concentration, pricing norms, who has real revenue versus raised capital, what a customer is worth.>

## The graveyard
<Each dead or pivoted company and its cause of death. Then the pattern, if there is one.>

## White space
<Empty cells in the map. For each: is it empty because nobody wants it, because nobody can serve it profitably, or because nobody has tried? Evidence for the answer.>

## Your idea in this landscape
<One block per idea the user has.>
- **Nearest neighbours:** the three to five closest companies, and precisely how each differs from the idea.
- **Who has already tried it:** including the dead ones, and what happened.
- **What would be new:** stated honestly. "Nothing, but execution" is an allowed answer.
- **How the strongest neighbour responds** if this gets traction, and how long that takes them.
- **What you have to believe** for it to work, as a short list of testable statements.
- **The wedge:** the narrowest customer and use case where it could be clearly best.
- **Walk-away signals:** what would show this is not worth pursuing.
- **Next three tests,** cheapest first.

## Read these first
<The five dossiers most worth the user's time, one line each on why.>

## Gaps
<What could not be found, companies not researched, and the cheapest way to close each gap.>
```

If the user has no idea yet, replace "Your idea in this landscape" with "Openings", three to five of them, each tied to evidence from the sweep. `ideation.md` has the screen to apply.

In `landscape.md`, cite the merged `evidence.csv`, where each id carries its file of origin: `[acme-E03]` for row E03 of `companies/acme.evidence.csv`. Run `check_evidence.py` once more after writing it.

Then run the red team from the main workflow against the landscape's conclusions, and deliver: the short version and the idea section in chat, the folder path, and the offer to go deeper on any company or run sizing and modelling on the best opening.

## Follow-ups the user will ask for

- **"Go deeper on X."** Relaunch one dossier agent with the existing file and a narrower question.
- **"Add these companies."** Add them to the roster, run dossiers, rerun the matrix, update only the affected sections of `landscape.md`.
- **"Here is a new idea."** No new swarm. Score it against the existing dossiers and add a block to the idea section.
- **"Who should I talk to?"** The dossiers already name founders, former employees and customers. Hand those to `outreach-screening.md`.
