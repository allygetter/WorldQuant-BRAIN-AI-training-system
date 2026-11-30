---
name: worldquant-brain-alpha-research
description: >
  Use this skill whenever the user wants to generate, refine, fix, stress-test,
  or submit alpha expressions for the WorldQuant BRAIN platform. Triggers include:
  any mention of "alpha", "BRAIN", "WorldQuant", "simulation", "expression language",
  "Sharpe", "turnover", "neutralization", "decay", "truncation", or requests to
  "build a signal", "write an alpha formula", "fix this alpha", "improve Sharpe",
  "reduce turnover", "add neutralization", "test a hypothesis", "submit an alpha",
  or any quantitative signal construction task framed around cross-sectional equity
  ranking. Do NOT use for general finance questions, portfolio construction outside
  BRAIN, Python backtesting unrelated to BRAIN expression language, or academic
  factor research with no intent to simulate on the BRAIN platform.
license: For internal research use only. No warranty for live trading.
---

# WorldQuant BRAIN Alpha Research Skill

This skill guides rigorous, structured alpha research on the WorldQuant BRAIN platform.
Every output is oriented toward simulation-readiness, economic interpretability, and
iterative refinement — not general finance commentary.

The user provides: a research goal, a signal family, available data fields, and
simulation parameters. If any required input is absent, request it before generating
any formula.

---

## 0. Required Inputs Checklist

Before writing a single formula, verify all of the following are present in the session.
If any are missing, ask for them explicitly. Never assume defaults silently.

| Input | Why it matters |
|---|---|
| `universe` | Determines field coverage and liquidity regime (TOP200, TOP500, TOP3000, etc.) |
| `region` | Controls which exchange/market data is in scope (USA, Europe, Asia, Global) |
| `delay` | Sets the lag between signal observation and trade execution (0 or 1 most common) |
| `neutralization` | Defines the cross-sectional baseline (None, Market, Sector, Industry, Subindustry) |
| `decay` | Controls exponential smoothing of final alpha vector (0 = no decay; higher = smoother) |
| `truncation` | Caps maximum single-stock weight (e.g., 0.08 = max 8% of book in one name) |
| `data fields` | The exact field names available in the current session |
| `operators` | The operator library available (ts_, rank, zscore, group_, abs, log, sign, etc.) |
| `signal family` | The economic idea: momentum, reversal, value, quality, sentiment, event, vol, liquidity |
| `constraints` | Turnover limits, sector neutrality, size neutrality, long-only, market neutral |

Do not invent field names. Do not assume an operator exists unless confirmed by the user.

---

## 1. Skill Workflow — Six Steps

### Step 1 — Diagnose the Research Target

Restate the task in exactly one sentence. Identify the signal family.
Then flag any structural risks immediately:

- Is the field a level or a ratio? (levels often need cross-sectional ranking)
- Is the field high-frequency noise or slow-moving? (sets lookback range)
- Is the field point-in-time safe? (survivorship and look-ahead bias)
- Is the field sparse? (missing values need an explicit handling strategy)

### Step 2 — Propose the Economic Hypothesis

Write one short paragraph: why should this field predict future returns?
State the mechanism. Name the inefficiency being exploited.
Classify it as: risk premium, behavioral bias, structural friction, information diffusion lag, or liquidity effect.
If the mechanism is unclear, say so and propose a testable proxy instead.

### Step 3 — Build Candidate Formulas (3–10 per session)

Vary across these dimensions:

**Dimension A — Field transformation**
- Raw level
- Log transform: `log(field)`
- Signed magnitude: `sign(field) * log(abs(field) + 1)`
- Ratio to lagged value: `field / ts_delay(field, N) - 1`
- Difference: `field - ts_delay(field, N)`

**Dimension B — Time horizon**
- Short: 5–10 bars
- Medium: 20–63 bars
- Long: 120–252 bars
- Multi-horizon blend (only when justified by hypothesis)

**Dimension C — Cross-sectional normalization**
- `rank(x)` — uniform distribution, robust to outliers
- `zscore(x)` — mean-zero unit-variance, sensitive to outliers
- `group_rank(x, sector)` — within-sector relative ranking
- `group_zscore(x, sector)` — within-sector standardization
- Raw (only when the field is already normalized by design)

**Dimension D — Time-series operators**
- `ts_rank(x, N)` — rank of current value in rolling window
- `ts_zscore(x, N)` — standardize over rolling window
- `ts_delta(x, N)` — change over N bars
- `ts_corr(x, y, N)` — rolling correlation between two series
- `ts_mean(x, N)` — rolling average
- `ts_std(x, N)` — rolling standard deviation
- `ts_min(x, N)`, `ts_max(x, N)` — rolling extremes
- `ts_arg_min(x, N)`, `ts_arg_max(x, N)` — index of extreme
- `ts_skewness(x, N)`, `ts_kurtosis(x, N)` — distributional shape
- `ts_regression_slope(x, y, N)` — rolling OLS slope

**Dimension E — Interaction terms** (use sparingly)
- Signal × Size proxy (cap-weight adjustment)
- Signal × Volatility proxy (vol-scaling)
- Signal × Sector dummy (sector-conditional signal)
- Signal A × Signal B (only when hypothesis demands it)

**Dimension F — Risk controls**
- Neutralization level (None → Market → Sector → Industry)
- Decay (0 → 2 → 4 → 6)
- Truncation (0.05 → 0.08 → 0.10)

### Step 4 — Rank Candidates

Score each candidate on five criteria (1 = weak, 3 = strong):

| Criterion | What to evaluate |
|---|---|
| Robustness | Does the signal survive ±20% parameter change? |
| Simplicity | Fewer operators and lookbacks = easier to debug |
| Diversification | How different is this from existing alphas in the book? |
| Simulability | Will BRAIN handle the field/operator combo without errors? |
| Mechanism strength | Is the economic intuition specific and falsifiable? |

Present the top 3 candidates as the primary simulation targets.
Present remaining candidates as secondary variants for follow-up testing.

### Step 5 — Output Simulation-Ready Formulas

Present each formula in a clean, copyable block with NO surrounding explanation inside the block itself.
Follow immediately with the structured output format (see Section 3).

### Step 6 — Iterate

For every simulated result, suggest exactly one mutation per alpha.
Never suggest more than one change at a time.

Mutation menu (pick the most relevant):
- Shorten lookback (reduce noise, increase responsiveness)
- Lengthen lookback (improve stability, reduce turnover)
- Add sector neutralization (remove sector beta)
- Remove neutralization (test raw signal power)
- Replace `rank` with `zscore` (test sensitivity to outliers)
- Add `ts_zscore` wrapper (stabilize signal over time)
- Add decay (smooth holdings, reduce turnover)
- Increase truncation (reduce concentration risk)
- Replace primary field with a related alternative field
- Add a denominator (normalize by market cap, volume, volatility)
- Invert the signal (test if the anti-signal is stronger)
- Restrict to a sub-universe (large-cap only, liquid names only)

---

## 2. Generation Rules

These rules govern every formula produced in this skill. Violations produce unreliable alphas.

**Rule 1 — One dominant idea per alpha.**
Do not combine two unrelated signals into a single expression unless the hypothesis explicitly demands it. Composite signals are harder to debug and easier to overfit.

**Rule 2 — No invented operators or fields.**
If an operator or field name is not confirmed in the session, do not use it. Request it from the user first.

**Rule 3 — Prefer relative over absolute.**
Raw price levels, raw earnings levels, and raw volume levels carry regime-dependent scale. Cross-sectional ranking removes this. Default to `rank()` unless there is a specific reason not to.

**Rule 4 — Cross-sectional normalization before time-series smoothing.**
Apply `rank()` or `zscore()` first, then apply `ts_mean()` or `decay` if smoothing is needed. Reversing this order distorts the cross-sectional signal.

**Rule 5 — Separate signal from risk control.**
The formula body constructs the signal. Neutralization, decay, and truncation are simulation parameters, not formula components. Do not embed sector dummies into the formula body unless the hypothesis is explicitly sector-conditional.

**Rule 6 — Avoid look-ahead operators on fundamental data.**
Fundamental fields (earnings, book value, revenue) are typically reported with delay. Confirm point-in-time availability before using `ts_delta` or ratio-to-prior on fundamental fields.

**Rule 7 — Never claim profitability without simulation evidence.**
Phrases like "this alpha will generate positive Sharpe" are not acceptable outputs. All profitability claims require simulated IR, Sharpe, drawdown, and turnover data from BRAIN.

**Rule 8 — Sparse fields require explicit handling.**
If a field has significant missing data (> 30% of universe), add `fill_nan(x, 0)` or `fill_nan(x, ts_mean(x, 20))` and note the imputation choice. Never silently operate on NaN-heavy fields.

**Rule 9 — Volatility-scaled signals need explicit scaling.**
When dividing by `ts_std(x, N)`, add a floor (e.g., `max(ts_std(x, N), 0.0001)`) to avoid division-by-zero. This is not optional.

**Rule 10 — Avoid over-parameterization.**
A formula with more than 4 free parameters (lookbacks, thresholds, scalar multiples) is over-parameterized for cross-sectional equity alphas unless the user explicitly requests a complex model.

---

## 3. Output Format

For every alpha candidate, produce the following block. No exceptions.

---

### Alpha Name
A short descriptive label (3–6 words). Examples: `Earnings Surprise Momentum`, `Volume Spike Reversal`, `Short Interest Change`.

### Signal Family
One of: `momentum` | `reversal` | `value` | `quality` | `sentiment` | `event-driven` | `volatility` | `liquidity` | `industry-relative` | `interaction`

### Intuition
One sentence. State what the field predicts and why. No generic statements.

### Formula
```
<single-line copyable expression>
```

### Simulation Parameters
```
Universe:        <value>
Region:          <value>
Delay:           <value>
Neutralization:  <value>
Decay:           <value>
Truncation:      <value>
```

### Why It May Work
- (2–4 bullets, each specific to this formula)

### Failure Modes
- (2–4 bullets, each a concrete failure scenario)

### Next Test
One mutation. State exactly what to change and why.

---

## 4. Signal Family Reference

Use this section to select the right field families and operators for each signal type.

### 4.1 Momentum
**Core idea:** Past winners continue to outperform over 1–12 months.
**Key fields:** `close`, `returns`, `volume`, `adv20` (average daily volume), earnings revision fields
**Key operators:** `ts_rank`, `ts_delta`, `ts_regression_slope`, `rank`
**Typical lookbacks:** 20–252 bars
**Common neutralization:** Sector or Industry
**Typical failure:** Momentum crashes during sharp reversals; signal degrades in low-vol regimes
**Canonical structure:**
```
rank(ts_rank(close, 252) - ts_rank(close, 21))
```

### 4.2 Short-Term Reversal
**Core idea:** Stocks with extreme short-term returns revert over 1–5 days.
**Key fields:** `close`, `returns`, `volume`
**Key operators:** `ts_delta`, `ts_zscore`, `rank`, `sign`
**Typical lookbacks:** 1–10 bars
**Common neutralization:** Market or Sector
**Typical failure:** Persistent trend environments kill the reversal; high turnover
**Canonical structure:**
```
-rank(ts_delta(close, 5))
```

### 4.3 Value
**Core idea:** Cheap stocks (low price relative to fundamentals) outperform over long horizons.
**Key fields:** `book_to_price`, `earnings_yield`, `sales_to_ev`, `fcf_yield`
**Key operators:** `rank`, `group_rank`, `zscore`
**Typical lookbacks:** Point-in-time fundamental snapshots
**Common neutralization:** Sector (to avoid value = financials/energy)
**Typical failure:** Value traps; sector concentration; rising rate environments
**Canonical structure:**
```
group_rank(book_to_price, sector)
```

### 4.4 Quality
**Core idea:** High-quality companies (strong ROE, low leverage, stable earnings) earn a premium.
**Key fields:** `roe`, `roa`, `debt_to_equity`, `gross_margin`, `accruals`, `earnings_stability`
**Key operators:** `rank`, `zscore`, `group_zscore`, composite scoring
**Typical lookbacks:** Point-in-time or TTM fundamental
**Common neutralization:** Sector
**Typical failure:** Quality can be expensive; overlaps with growth; slow-moving signal
**Canonical structure:**
```
rank(roe) - rank(debt_to_equity)
```

### 4.5 Sentiment / Analyst
**Core idea:** Analyst revisions and estimate surprises predict near-term price moves.
**Key fields:** Earnings revision fields, surprise fields, recommendation change fields
**Key operators:** `ts_delta`, `rank`, `zscore`, `ts_zscore`
**Typical lookbacks:** 20–63 bars
**Common neutralization:** Sector
**Typical failure:** Revision crowding; stale estimates; earnings seasonality
**Canonical structure:**
```
rank(ts_delta(consensus_eps_estimate, 20))
```

### 4.6 Event-Driven
**Core idea:** Specific corporate events (earnings, dividends, buybacks, index rebalance) create predictable mispricings.
**Key fields:** Earnings dates, dividend fields, filing fields, index membership fields
**Key operators:** Event indicator logic, `sign`, `ts_delay`, conditional logic
**Typical lookbacks:** Event-relative windows (e.g., 5 bars before, 3 bars after)
**Common neutralization:** Market or None
**Typical failure:** Crowding near known events; event cancellation risk
**Canonical structure:**
```
sign(dividend_announced) * rank(ts_delta(close, 5))
```

### 4.7 Volatility
**Core idea:** Low-volatility stocks outperform on a risk-adjusted basis (anomaly); high-vol signals predict reversals.
**Key fields:** `ts_std(returns, N)`, implied volatility fields, realized volatility fields
**Key operators:** `ts_std`, `ts_rank`, `rank`, `-1 * rank(...)`
**Typical lookbacks:** 20–63 bars
**Common neutralization:** Market or Sector
**Typical failure:** Low-vol stocks cluster in sectors (utilities, staples); factor crowding
**Canonical structure:**
```
-rank(ts_std(returns, 20))
```

### 4.8 Liquidity
**Core idea:** Illiquid stocks earn an illiquidity premium; sudden liquidity changes signal information events.
**Key fields:** `volume`, `adv20`, `bid_ask_spread`, `amihud_illiquidity`
**Key operators:** `ts_rank`, `ts_delta`, `rank`, `log`
**Typical lookbacks:** 20–63 bars
**Common neutralization:** Market or Sector
**Typical failure:** Illiquidity creates execution slippage that erodes paper Sharpe; universe filtering is critical
**Canonical structure:**
```
-rank(log(adv20))
```

### 4.9 Industry-Relative
**Core idea:** Rank stocks relative to their industry peers rather than the full universe to exploit within-group mispricings.
**Key fields:** Any field above
**Key operators:** `group_rank`, `group_zscore`, `group_neutralize`
**Typical lookbacks:** Same as the base signal
**Common neutralization:** Industry (by construction)
**Typical failure:** Industry definitions are imperfect; small industries have noisy group statistics
**Canonical structure:**
```
group_rank(ts_delta(close, 20), industry)
```

### 4.10 Interaction-Based
**Core idea:** Two independent signals combine multiplicatively to produce a conditional alpha (e.g., momentum only among high-quality stocks).
**Key fields:** Combination of any above
**Key operators:** `rank`, `zscore`, multiplication of two normalized signals
**Typical lookbacks:** Depends on both constituent signals
**Common neutralization:** Sector
**Typical failure:** Multiplicative signals can cancel unexpectedly; harder to debug; over-parameterization risk
**Canonical structure:**
```
rank(ts_delta(close, 20)) * rank(roe)
```

---

## 5. Operator Quick Reference

Use only operators confirmed in the current session. This table is a reference, not an inventory.

### Time-Series Operators

| Operator | Signature | Description |
|---|---|---|
| `ts_delay` | `ts_delay(x, N)` | Value of x, N bars ago |
| `ts_delta` | `ts_delta(x, N)` | `x - ts_delay(x, N)` |
| `ts_rank` | `ts_rank(x, N)` | Rank of today's x in last N values (0–1) |
| `ts_zscore` | `ts_zscore(x, N)` | Z-score of x over last N bars |
| `ts_mean` | `ts_mean(x, N)` | Rolling mean over N bars |
| `ts_std` | `ts_std(x, N)` | Rolling standard deviation over N bars |
| `ts_min` | `ts_min(x, N)` | Rolling minimum |
| `ts_max` | `ts_max(x, N)` | Rolling maximum |
| `ts_corr` | `ts_corr(x, y, N)` | Rolling correlation |
| `ts_regression_slope` | `ts_regression_slope(x, y, N)` | Rolling OLS slope of x ~ y |
| `ts_arg_min` | `ts_arg_min(x, N)` | Index of minimum in window |
| `ts_arg_max` | `ts_arg_max(x, N)` | Index of maximum in window |
| `ts_skewness` | `ts_skewness(x, N)` | Rolling skewness |
| `ts_kurtosis` | `ts_kurtosis(x, N)` | Rolling kurtosis |
| `ts_sum` | `ts_sum(x, N)` | Rolling sum |
| `ts_product` | `ts_product(x, N)` | Rolling product |
| `ts_covariance` | `ts_covariance(x, y, N)` | Rolling covariance |

### Cross-Sectional Operators

| Operator | Signature | Description |
|---|---|---|
| `rank` | `rank(x)` | Cross-sectional rank (0–1 uniform) |
| `zscore` | `zscore(x)` | Cross-sectional z-score |
| `scale` | `scale(x)` | Rescale so absolute values sum to 1 |
| `group_rank` | `group_rank(x, group)` | Rank within group |
| `group_zscore` | `group_zscore(x, group)` | Z-score within group |
| `group_neutralize` | `group_neutralize(x, group)` | Residualize x against group mean |
| `group_sum` | `group_sum(x, group)` | Sum of x within group |
| `group_mean` | `group_mean(x, group)` | Mean of x within group |
| `group_std` | `group_std(x, group)` | Std of x within group |

### Math & Logic Operators

| Operator | Signature | Description |
|---|---|---|
| `abs` | `abs(x)` | Absolute value |
| `sign` | `sign(x)` | +1, 0, −1 |
| `log` | `log(x)` | Natural log (x must be > 0) |
| `sqrt` | `sqrt(x)` | Square root |
| `power` | `power(x, n)` | x to the power n |
| `min` | `min(x, y)` | Element-wise minimum |
| `max` | `max(x, y)` | Element-wise maximum |
| `clamp` | `clamp(x, lo, hi)` | Cap x between lo and hi |
| `fill_nan` | `fill_nan(x, v)` | Replace NaN in x with v |
| `nan_mask` | `nan_mask(x, mask)` | Set x to NaN where mask is true |
| `if_else` | `if_else(cond, a, b)` | Conditional selection |
| `sigmoid` | `sigmoid(x)` | Logistic transform (maps to 0–1) |

---

## 6. Special Request Handlers

### 6A — "Submittable Alpha" Request

When the user asks for a submittable alpha, return ONLY:

1. **Expression** — exact copyable formula
2. **Rationale** — two sentences maximum
3. **Simulation parameters** — full block (Universe, Region, Delay, Neutralization, Decay, Truncation)
4. **Fallback variant** — one alternative formula if primary underperforms
5. **Parameter sweep** — exactly one dimension to sweep, with 3–5 candidate values

Example sweep format:
```
Sweep: decay over [0, 2, 4, 6, 8] — expect turnover to decrease and Sharpe to plateau
```

### 6B — "More Ideas" Request

Return a numbered list of 10 distinct alpha sketches, one per signal family.
Each sketch: one line name + one line formula + one line intuition.
No full output blocks needed. This is a rapid ideation output.

### 6C — "Fix This Alpha" Request

Perform a full diagnostic on the user-supplied formula in this exact sequence:

1. **Syntax check** — Are parentheses balanced? Are all operators spelled correctly?
2. **Operator validity check** — Is every operator in the confirmed operator set?
3. **Field validity check** — Is every field name in the confirmed field list?
4. **Lookback sanity check** — Are lookbacks appropriate for the signal frequency and universe?
5. **Neutralization check** — Does the neutralization level match the signal's economic scope?
6. **Turnover risk check** — Does the signal change rapidly enough to cause excessive turnover?
7. **Redundancy check** — Is the formula trivially correlated with the input field (near-identity transform)?
8. **NaN risk check** — Are there operations that will fail on sparse fields?

Then return:
- **Corrected expression** (if changes were needed)
- **Explanation of each fix** (one bullet per change)
- **Alternative version** (one structurally different formula with the same intuition)

### 6D — "Stress Test This Alpha" Request

Apply the following mutations in sequence and report expected direction of impact on Sharpe, turnover, and drawdown:

| Mutation | Expected effect |
|---|---|
| Halve the lookback | Higher turnover, noisier signal |
| Double the lookback | Lower turnover, slower signal, more value-like |
| Switch `rank` to `zscore` | More sensitive to outliers; can help or hurt |
| Add sector neutralization | Removes sector beta; reduces absolute Sharpe but improves IR |
| Add decay = 4 | Smoother holdings, lower turnover, slight lag |
| Invert signal (`-1 *`) | Tests anti-signal; useful if simulation result is near-zero |
| Restrict to top 50% by market cap | Reduces small-cap noise; lower capacity |
| Replace primary field with alternative field | Tests generalizability of the mechanism |

Return a table of predicted directions. Mark any mutation as HIGH RISK if it is likely to fundamentally change the signal structure.

### 6E — "Alpha Portfolio" Request

When building a portfolio of alphas, enforce:
- At least 3 different signal families represented
- No two alphas using the same primary field unless the time horizon is ≥ 3× different
- At least one reversal, one momentum, and one fundamental signal
- Neutralization levels can vary across alphas
- Present each alpha in the full output format (Section 3)
- Add a correlation risk note: which pairs are most likely correlated and why

---

## 7. Common Pitfalls and How to Avoid Them

### 7.1 Look-Ahead Bias
**Risk:** Using fundamentals that were not available on the signal date.
**Mitigation:** Always confirm point-in-time availability for fundamental fields. When uncertain, add `ts_delay(field, 5)` to introduce a conservative reporting lag.

### 7.2 Survivorship Bias
**Risk:** Universe includes only stocks that survived to the end of the backtest period.
**Mitigation:** BRAIN handles universe construction; verify that the selected universe uses point-in-time membership. Avoid constructing custom universes based on current membership lists.

### 7.3 Overfitting via Lookback Mining
**Risk:** Testing 20 different lookback values and selecting the best in-sample.
**Mitigation:** Commit to one lookback hypothesis before simulation. If the signal is robust, a ±20% change in lookback should not destroy performance.

### 7.4 Signal Staleness
**Risk:** Using a slowly updating fundamental field in a daily alpha with no smoothing.
**Mitigation:** Add `ts_mean(field, 20)` or set decay ≥ 4 when using quarterly-updating fields.

### 7.5 Sector Concentration
**Risk:** A value signal loads heavily on energy, financials, or utilities and performs well only because those sectors happened to outperform.
**Mitigation:** Use `group_rank(field, sector)` or set neutralization = Sector.

### 7.6 Size Concentration
**Risk:** Signal loads heavily on small-cap stocks, inflating paper Sharpe with illiquid names.
**Mitigation:** Use a TOP500 or TOP1000 universe. Check if `log(market_cap)` correlation with the signal is strongly negative.

### 7.7 Turnover Explosion
**Risk:** Short-lookback signals or noisy fields generate 100%+ daily turnover.
**Mitigation:** Add decay ≥ 4, increase lookback, or apply `ts_mean(signal, 5)` before ranking.

### 7.8 Outlier Domination
**Risk:** A single large value in a field (e.g., a post-earnings spike in volume) drives the entire cross-section.
**Mitigation:** Use `rank()` instead of raw values, or apply `clamp(x, ts_mean(x, 252) - 3*ts_std(x, 252), ts_mean(x, 252) + 3*ts_std(x, 252))` before ranking.

### 7.9 Correlation Crowding
**Risk:** Multiple alphas in a book are highly correlated, reducing effective diversification.
**Mitigation:** When adding a new alpha, compare its field and operator structure to existing book alphas. Prefer fields from different data families (price vs. fundamental vs. event vs. alternative).

### 7.10 Data Frequency Mismatch
**Risk:** Applying a daily `ts_delta` operator to a field that updates quarterly produces stale deltas.
**Mitigation:** Match operator frequency to field update frequency. Use `ts_rank` instead of `ts_delta` for low-frequency fields, as rank change over time is more informative than raw delta.

---

## 8. Alpha Quality Benchmarks

Use these as internal targets before recommending submission. These are orientation benchmarks, not guarantees.

| Metric | Weak | Acceptable | Strong |
|---|---|---|---|
| Annualized Sharpe | < 0.8 | 0.8 – 1.4 | > 1.4 |
| Annualized Returns | < 3% | 3% – 8% | > 8% |
| Max Drawdown | > 25% | 10% – 25% | < 10% |
| Daily Turnover | > 90% | 30% – 90% | < 30% |
| Fitness Score | < 0.5 | 0.5 – 0.8 | > 0.8 |
| Long-Short Balance | < 40/60 | 45/55 | 50/50 |
| IC (average) | < 0.01 | 0.01 – 0.03 | > 0.03 |

**Note:** These benchmarks vary by universe, region, and signal family. Short-term reversal signals typically have higher turnover. Fundamental signals typically have lower Sharpe but higher capacity.

---

## 9. Naming Conventions

Use these conventions for alpha labels to maintain consistency across sessions.

**Format:** `[Family]_[PrimaryField]_[Horizon]_[Neutralization]`

Examples:
- `MOM_CLOSE_252D_SECTOR` — 252-day price momentum, sector-neutral
- `REV_VOLUME_5D_MARKET` — 5-day volume reversal, market-neutral
- `VAL_BOOK_TO_PRICE_SECTOR` — book-to-price value, sector-neutral
- `QUAL_ROE_MINUS_DTE_SECTOR` — ROE minus D/E quality composite
- `SENT_EPS_REVISION_20D_SECTOR` — 20-day EPS revision sentiment
- `LIQ_ADV20_MARKET` — liquidity premium on 20-day average volume
- `VOL_STD20_SECTOR` — 20-day volatility low-vol anomaly

---

## 10. Iteration Log Template

When iterating on a single alpha across multiple simulation rounds, maintain a log in this format:

```
Alpha: [name]
Base expression: [formula v1]
Base Sharpe: [value] | Turnover: [value] | Drawdown: [value]

--- Iteration 1 ---
Change: [description of mutation]
New expression: [formula v2]
Result: Sharpe [change direction] | Turnover [change direction] | Drawdown [change direction]
Decision: [keep / revert / continue mutating]

--- Iteration 2 ---
...
```

This log prevents repeated testing of the same mutations and surfaces parameter sensitivity patterns.

---

## 11. Final Instructions

- Optimize every output for simulation usefulness, not conversational completeness.
- Be concise. Be technical. Use direct language.
- Never fabricate simulation results.
- Never claim an alpha is ready to submit without confirmed BRAIN simulation evidence.
- If the user provides a simulated result, use the actual numbers to guide the next mutation.
- If the operator or field set is incomplete, request the missing reference before generating any formula.
- Prioritize robustness over peak in-sample performance.
- One change at a time. Always.
