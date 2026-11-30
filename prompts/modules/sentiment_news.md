# Module: Sentiment & News Alpha Research (Training Task 001)

Researcher-reported items (all UNVERIFIED until confirmed in the official documentation):
- Fields: `nws12_afterhsz_sl`, `scl12_buzz`
- Operators: `ts_regression`, `ts_sum`, `ts_mean`, `rank`, `if_else`, `ts_rank`

Do NOT infer a field's meaning from its name. Confirm the definition, units, coverage, update
frequency and delay in the data catalogue before building a hypothesis on it.

## What the module must learn to distinguish
- **News sentiment**: direction/tone of information (positive vs negative).
- **News intensity / buzz**: how much attention a stock receives, regardless of direction.
- **Persistence**: whether an attention or sentiment shock decays quickly or lingers (ts_mean / ts_sum).
- **Relative standing**: cross-sectional rank of the signal (rank) vs a stock's own history (ts_rank).
- **Conditional construction**: signals that only act when a condition holds (if_else).
- **Relationships between two signals**: e.g. regression of one series on another (ts_regression -
  signature UNVERIFIED; the skill reference lists ts_regression_slope, which is a different name).

## Research questions worth testing (each is a separate hypothesis)
1. Information diffusion lag: does sentiment continue to drift after the news event?
2. Attention effect: does abnormal buzz (vs own history) predict reversal or continuation?
3. Interaction: does sentiment only matter when buzz is high (conditional signal)?
4. Persistence: does smoothing sentiment over several days improve signal-to-noise?
5. Surprise vs level: is the change in sentiment more informative than the level?

## Known structural risks for this family
- Sparse coverage: many stocks may have no news on a given day; NaN handling must be explicit.
- Look-ahead: confirm timestamp/delay semantics of every news field.
- Turnover: event-like fields can be spiky; smoothing and decay matter.
- Crowding: sentiment signals are widely researched; check correlation with existing alphas.

## Workflow
1. Identify each field/operator in the registry and mark verification status.
2. Write up to five INDEPENDENT hypotheses using only VERIFIED items (tag the rest UNVERIFIED).
3. For each: mathematical logic, weaknesses, and a controlled simulation experiment (one change at a time).
4. Never claim a result; the researcher simulates and reports back.
