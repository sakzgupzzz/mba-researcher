# mba-researcher

A Claude skill that runs business discovery research the way a consulting pod would: scope the decision, build an issue tree, run the workstreams, red-team the answer, and deliver an answer-first memo with every number traceable to a source.

Its main mode is the landscape sweep. A swarm of agents finds every company in a domain, one agent researches each company in depth (product, history, founders and team, funding, pricing, the bet it is making), more agents work out how the industry itself operates, and the result is a map of the space with your idea placed on it.

## What it does

| Module | Output |
|---|---|
| Ideation | Ranked shortlist of ideas with demand evidence and the cheapest test for each |
| Market sizing | Bottom-up TAM/SAM/SOM with a top-down cross-check and a range |
| Landscape sweep | A dossier per company, a comparison table, how the industry works, where your idea fits |
| Competitive analysis | A handful of known competitors, post-mortems of dead players, the gap and why it exists |
| Case studies | Successes and failures of comparable companies, lessons, base rate |
| Financial modeling | Formula-driven Excel model with bear, base and bull scenarios side by side and a ranked sensitivity table |
| Outreach screening | Ranked list of people to talk to, interview guides, message drafts |

## Layout

```
SKILL.md                      core workflow
references/                   one playbook per module, plus evidence and deliverable standards
scripts/build_model.py        generates the starter financial model (requires openpyxl)
scripts/build_matrix.py       merges a sweep's company files into one table and checks coverage
scripts/check_evidence.py     checks that every citation resolves to a well-formed evidence row
assets/example_assumptions.json
evals/                        test cases for the skill
tests/                        unit tests for the scripts
engagements/                  outputs from runs (created on first use, git-ignored)
```

## Landscape sweep

| Phase | What happens |
|---|---|
| Frame | The domain boundary and your idea are written down for every agent |
| Census | Discovery agents search through different lenses (funded, incumbent, indie, dead, substitutes) to build the roster |
| Dossiers | One agent per company writes a dossier in a fixed format |
| Industry | Agents cover the value chain, the buyer, gatekeepers and the category's history |
| Verification | Separate agents re-open the sources behind the key figures |
| Synthesis | Segments, the bets each camp is making, the graveyard, white space, and your idea among its nearest neighbours |

Sizes: scan (about 15 agents, 8 to 10 companies), standard (about 30 agents, 15 to 20 companies), deep (50 or more agents). Outputs land in `~/mba-research/<date>-<domain>/` unless you name another place.

## Install

Zip this folder as `mba-researcher.skill` and add it as a skill in Claude, or copy the folder into your Claude Code skills directory.

## Use

Ask for any of it in plain language:

- "Map the landscape of AI note-taking tools for therapists. My idea is one that also handles insurance claims"
- "How does the freight brokerage industry actually work, and who are the software players in it?"
- "Scan the companies doing spaced-repetition apps for medical students"
- "Give me five business ideas in veterinary software that fit a solo technical founder"
- "Size the US market for dental practice scheduling software"
- "Full engagement: should I build a compliance tool for independent pharmacies?"
- "Who should I talk to about selling lab automation to small biotechs?"

## Model script

```bash
pip install openpyxl
python scripts/build_model.py assets/example_assumptions.json model.xlsx
```

Writes five sheets: Assumptions, Model, Scenarios, Sensitivity and Calc. Inputs are validated first, and a bad value stops the run with a list of what to fix. Inputs without a source produce warnings; add `--strict` to make them errors. The script models recurring revenue only.

## Matrix script

```bash
python scripts/build_matrix.py ~/mba-research/2026-01-15-vet-software
```

Writes `companies.csv` and `evidence.csv` in that folder and reports missing or malformed company files. Standard library only.

## Evidence check

```bash
python scripts/check_evidence.py ~/mba-research/2026-01-15-vet-software
python scripts/check_evidence.py ~/mba-research/2026-01-15-vet-software --check-urls
```

Fails when a document cites an evidence id that is not in its log, when a fact has no specific link or date, or when high confidence rests on a weak source. Warns on figures stated with no citation. `--check-urls` also opens every link. Standard library only. A clean run shows the paper trail is complete. It does not show that a source says what the claim says.

## Tests

```bash
python -m unittest discover tests     # the scripts, no model or network needed
claude plugin eval . --allow-tools Write,Edit,Bash,WebSearch,WebFetch   # the skill, billed model runs
```

See `evals/README.md` for what each case checks.

## Works with

`idea-check` answers the narrow question of whether one idea already exists. This skill covers the wider decision: the whole domain, the economics, precedent, and who to talk to. With both installed, a bare "has anyone built X" goes to `idea-check`, and an engagement here hands its prior-art branch to it.

## Limits

Research and analysis only. Not legal, tax, or investment advice. Research on people uses public professional information, leaked or confidential documents are not used as sources, and the skill never sends anything on its own.

Research outputs are git-ignored because they hold real names and unreleased ideas. Keep them out of any public repo.

A sweep uses a lot of tokens: each company agent runs about 30 searches and page reads. Start with a scan when you are unsure a domain is worth a standard sweep.
