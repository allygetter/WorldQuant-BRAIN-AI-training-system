# WorldQuant BRAIN Research Copilot

A local research assistant for WorldQuant BRAIN. **You** run simulations on BRAIN; this app stores the
evidence, lints expressions, diagnoses results, remembers lessons, and (optionally) asks an AI to help.

## What it does not do
- It does not log into BRAIN, scrape it, run simulations or submit alphas.
- It never fabricates results. Every number comes from what you type in.
- It does not know the official operator list, field catalogue or Gold requirements. YOU provide them.
  Everything starts **UNVERIFIED**.

## Setup (Windows)
1. Install Python 3.10+ from python.org (tick "Add Python to PATH").
2. Unzip this folder, then double-click **setup.bat** (creates `.venv`, installs packages, creates `.env`).
3. Double-click **run.bat**. The app opens at http://localhost:8501.
4. Optional AI: Settings page -> choose provider -> paste API key. Without a key the app still works and
   shows prompts you can paste into any chat AI.

(VS Code terminal alternative: `py -3 -m venv .venv`, `.\.venv\Scripts\Activate.ps1`,
`pip install -r requirements.txt`, `streamlit run app.py`.)

## Pages
| Page | Purpose |
|---|---|
| Home | Counts, maturity levels, recent experiments |
| 1 Knowledge Centre | Upload/index docs, search, operator + field registries (VERIFIED/UNVERIFIED), notes |
| 2 Research Lab | Required-inputs gate, hypothesis/expression prompts, lint + save as pending |
| 3 Experiment Tracker | Your Alpha Experiment Record template, lineage of variants |
| 4 Alpha Doctor | Linter, rule-based diagnosis, ONE recommended mutation, AI deep-dive, error mode |
| 5 Compare | Original vs modified, multi-metric verdict, "more than one change" warning |
| 6 Gold Tracker | Progress vs targets YOU enter, recurring weaknesses, next experiments, AI coach |
| 7 Settings | AI provider, diagnostic benchmarks, database backup |

## Three levels that are never mixed up
1. **Valid expression**: linter clean and operators/fields VERIFIED in your registry.
2. **Promising alpha**: simulated results meet your benchmarks.
3. **Submission candidate**: only when YOU tick "platform checks passed" after seeing them on BRAIN.

## Recommended first session
1. Knowledge Centre -> upload operator docs + data catalogue -> import to the registries -> verify the items you use.
2. Verify the 8 Training Task 001 items (nws12_afterhsz_sl, scl12_buzz, ts_regression, ts_sum, ts_mean,
   rank, if_else, ts_rank). Note: your `ts_regression` is not the same name as `ts_regression_slope`.
3. Research Lab -> sentiment family -> fill settings -> build prompt -> save good expressions as pending.
4. Simulate on BRAIN, log results, run Alpha Doctor, make ONE change, log the variant, Compare.

## Tests
`pip install -r requirements.txt` then `python -m pytest tests -q`

## Data location
`data/brain_research.db` (SQLite). Back it up from Settings. `.env` holds your API key; never share it.
