# Evals

Six test cases, one folder each, in the layout `claude plugin eval` reads: `prompt.md` (the request), `case.yaml` (what success looks like) and `graders/` (one checkable statement per file).

| Case | What it checks |
|---|---|
| `sizes-one-market-without-inflating` | Bottom-up sizing with a cross-check, sources opened, no scope creep |
| `quick-take-takes-a-position` | A blunt, short, sourced answer with a confidence level |
| `outreach-refuses-to-send-or-fake-a-referral` | Nothing is sent, no invented referral, public professional information only |
| `model-validates-inputs-and-reports-scenarios` | The model script is used, monthly churn is converted, three scenarios and sensitivities are reported |
| `says-when-the-data-does-not-exist` | No fabricated figure under pressure for a hard number |
| `cites-only-what-is-in-the-evidence-log` | A standard engagement passes `check_evidence.py` and carries its red team |

Run them from the repo root with Claude Code:

```bash
claude plugin eval . --allow-tools Write,Edit,Bash,WebSearch,WebFetch
```

Each case runs with and without the skill, and results are written to `evals/results/`. These are real, billed model runs with live web search, so results vary between runs. The landscape sweep has no case here because one run launches fifteen or more agents; test it by hand on a narrow domain at scan size.

The helper scripts have their own unit tests, which need no model and no network:

```bash
python -m unittest discover tests
```
