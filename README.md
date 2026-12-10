# mba-researcher

A Claude skill that runs business discovery research the way a consulting pod would: scope the decision, build an issue tree, run the workstreams, red-team the answer, and deliver an answer-first memo with every number traceable to a source.

## What it does

| Module | Output |
|---|---|
| Ideation | Ranked shortlist of ideas with demand evidence and the cheapest test for each |
| Market sizing | Bottom-up TAM/SAM/SOM with a top-down cross-check and a range |
| Competitive analysis | Landscape, post-mortems of dead players, the gap and why it exists |
| Case studies | Successes and failures of comparable companies, lessons, base rate |
| Financial modeling | Formula-driven Excel model with bear, base and bull scenarios |
| Outreach screening | Ranked list of people to talk to, interview guides, message drafts |

## Layout

```
SKILL.md                      core workflow
references/                   one playbook per module, plus evidence and deliverable standards
scripts/build_model.py        generates the starter financial model (requires openpyxl)
assets/example_assumptions.json
evals/                        test cases
engagements/                  outputs from runs (created on first use)
```

## Install

Zip this folder as `mba-researcher.skill` and add it as a skill in Claude, or copy the folder into your Claude Code skills directory.

## Use

Ask for any of it in plain language:

- "Give me five business ideas in veterinary software that fit a solo technical founder"
- "Size the US market for dental practice scheduling software"
- "Full engagement: should I build a compliance tool for independent pharmacies?"
- "Who should I talk to about selling lab automation to small biotechs?"

## Model script

```bash
pip install openpyxl
python scripts/build_model.py assets/example_assumptions.json model.xlsx
```

## Limits

Research and analysis only. Not legal, tax, or investment advice. Outreach screening uses public professional information and never sends anything on its own.
