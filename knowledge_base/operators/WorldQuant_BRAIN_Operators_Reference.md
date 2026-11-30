# WorldQuant BRAIN Platform - Complete Operators Reference

**Compiled**: March 19, 2026
**Sources**: Official BRAIN platform docs, "101 Formulaic Alphas" paper, community documentation, seminar notes

---

## 1. Arithmetic / Mathematical Operators

These perform basic mathematical transformations on individual data values.

| Operator | Signature | Description |
|----------|-----------|-------------|
| `+` (add) | `x + y` | Addition of two values or expressions |
| `-` (subtract) | `x - y` | Subtraction of two values or expressions |
| `*` (multiply) | `x * y` | Multiplication of two values or expressions |
| `/` (divide) | `x / y` | Division; be aware of units and division by zero |
| `abs` | `abs(x)` | Absolute value of x |
| `log` | `log(x)` | Natural logarithm of x |
| `sign` | `sign(x)` | Returns -1 if x < 0, 0 if x == 0, +1 if x > 0 |
| `power` | `power(x, e)` | Raises x to the power e (x^e) |
| `signed_power` | `signed_power(x, e)` | `sign(x) * abs(x)^e` -- preserves sign while raising to power |
| `max` | `max(x, y)` | Element-wise maximum of x and y |
| `min` | `min(x, y)` | Element-wise minimum of x and y |
| `ceiling` | `ceiling(x)` | Rounds x up to the nearest integer |
| `floor` | `floor(x)` | Rounds x down to the nearest integer |
| `round` | `round(x)` | Rounds x to the nearest integer |
| `fraction` | `fraction(x)` | Returns the fractional part of x (x - floor(x)) |

---

## 2. Cross-Sectional Operators

These operate **across all stocks in the universe** at a single point in time (i.e., across the cross-section).

| Operator | Signature | Description |
|----------|-----------|-------------|
| `rank` | `rank(x)` | Ranks x across all instruments; returns equally distributed values between 0.0 and 1.0 (percentile rank) |
| `zscore` | `zscore(x)` | Cross-sectional z-score: `(x - mean(x)) / std(x)` across all stocks at the given time |
| `normalize` | `normalize(x)` | Calculates the mean of all valid alpha values for the date, then subtracts that mean from each element. Centers the cross-section around zero |
| `scale` | `scale(x)` | Scales the cross-section so that `sum(abs(x)) = 1`. Normalizes portfolio weights to sum of absolute values equaling 1 |

---

## 3. Time-Series Operators

These operate on a **single stock across multiple time periods** (rolling window calculations). The parameter `d` denotes the lookback window in days.

### 3a. Basic Time-Series Statistics

| Operator | Signature | Description |
|----------|-----------|-------------|
| `ts_mean` | `ts_mean(x, d)` | Rolling mean (average) of x over the past d days |
| `ts_sum` | `ts_sum(x, d)` | Rolling sum of x over the past d days |
| `ts_std_dev` | `ts_std_dev(x, d)` | Rolling standard deviation of x over the past d days |
| `ts_product` | `ts_product(x, d)` | Rolling product of x over the past d days |
| `ts_median` | `ts_median(x, d)` | Rolling median of x over the past d days |
| `ts_zscore` | `ts_zscore(x, d)` | Time-series z-score: `(x - ts_mean(x,d)) / ts_std_dev(x,d)` |
| `ts_ir` | `ts_ir(x, d)` | Time-series information ratio: `ts_mean(x,d) / ts_std_dev(x,d)` |
| `ts_skewness` | `ts_skewness(x, d)` | Rolling skewness of x over the past d days |
| `ts_kurtosis` | `ts_kurtosis(x, d)` | Rolling kurtosis of x over the past d days |
| `ts_moment` | `ts_moment(x, d, k)` | k-th statistical moment of x over past d days |
| `ts_entropy` | `ts_entropy(x, d)` | Rolling entropy of x over the past d days (measures information content / randomness) |

### 3b. Time-Series Position / Extrema

| Operator | Signature | Description |
|----------|-----------|-------------|
| `ts_min` | `ts_min(x, d)` | Minimum value of x over the past d days |
| `ts_max` | `ts_max(x, d)` | Maximum value of x over the past d days |
| `ts_argmin` | `ts_argmin(x, d)` | Number of days since the minimum value of x occurred within the past d days |
| `ts_argmax` | `ts_argmax(x, d)` | Number of days since the maximum value of x occurred within the past d days |
| `ts_rank` | `ts_rank(x, d)` | Percentile rank of the current value of x within its own past d-day history |
| `ts_quantile` | `ts_quantile(x, d, q)` | The q-th quantile of x over the past d days |
| `ts_percentage` | `ts_percentage(x, d, percentage)` | Percentage rank/threshold of x over the past d days |
| `ts_count_nans` | `ts_count_nans(x, d)` | Count of NaN (missing) values in x over the past d days |

### 3c. Time-Series Change / Delay

| Operator | Signature | Description |
|----------|-----------|-------------|
| `ts_delta` | `ts_delta(x, d)` | Change in x: `x(today) - x(d days ago)` |
| `ts_delay` | `ts_delay(x, d)` | Value of x from d days ago (lag operator) |
| `ts_step` | `ts_step(d)` | Returns d (the number of days since the start); acts as a time counter |
| `ts_av_diff` | `ts_av_diff(x, d)` | Average difference: `x - ts_mean(x, d)`. Current value minus its rolling average |
| `last_diff_value` | `last_diff_value(x, d)` | Returns the last value of x that was different from its current value, looking back d days |
| `days_from_last_change` | `days_from_last_change(x)` | Number of trading days since x last changed value |

### 3d. Time-Series Relationship (Two Variables)

| Operator | Signature | Description |
|----------|-----------|-------------|
| `ts_corr` | `ts_corr(x, y, d)` | Rolling Pearson correlation between x and y over the past d days |
| `ts_covariance` | `ts_covariance(x, y, d)` | Rolling covariance between x and y over the past d days |
| `ts_regression` | `ts_regression(y, x, d, lag, rettype)` | Linear regression `y(t) = a + b * x(t-lag)` fitted over past d days. `rettype` selects return value: residual, slope, intercept, etc. |

### 3e. Time-Series Decay / Smoothing

| Operator | Signature | Description |
|----------|-----------|-------------|
| `ts_decay_linear` | `ts_decay_linear(x, d, dense=false)` | Weighted sum with linearly decaying weights over past d days. Recent values get higher weight: `(d*x_0 + (d-1)*x_1 + ... + x_{d-1}) / (d + (d-1) + ... + 1)`. The `dense` parameter controls NaN handling (false = treat NaN as 0) |
| `ts_decay_exp_window` | `ts_decay_exp_window(x, d, factor)` | Exponentially decaying weighted average over past d days. `factor` controls the decay rate |
| `ts_backfill` | `ts_backfill(x, d)` | Forward-fills (carries forward) missing/NaN values in x for up to d days |

---

## 4. Technical / Signal Operators

These replicate common technical analysis indicators. Many are composites of the operators above.

| Operator / Concept | Implementation on BRAIN | Description |
|---------------------|------------------------|-------------|
| **Moving Average** | `ts_mean(close, d)` | Simple moving average of closing price over d days |
| **Exponential MA** | `ts_decay_exp_window(close, d, factor)` | Exponentially weighted moving average |
| **Linear Decay MA** | `ts_decay_linear(close, d)` | Linearly weighted moving average (more weight on recent) |
| **RSI-like** | Use conditional sums of up/down moves: `ts_sum(max(ts_delta(close,1),0), d) / ts_sum(abs(ts_delta(close,1)), d)` | Relative strength approximation |
| **Bollinger Band upper** | `ts_mean(close, d) + 2 * ts_std_dev(close, d)` | Mean + 2 standard deviations |
| **Bollinger Band lower** | `ts_mean(close, d) - 2 * ts_std_dev(close, d)` | Mean - 2 standard deviations |
| **MACD-like** | `ts_decay_exp_window(close, 12, f) - ts_decay_exp_window(close, 26, f)` | Difference of two exponential moving averages |
| **Volatility** | `ts_std_dev(returns, d)` | Rolling standard deviation of returns |
| **Momentum** | `ts_delta(close, d) / ts_delay(close, d)` | Percentage change over d days |
| **Mean Reversion** | `(vwap - close) / close` or `ts_zscore(close, d)` | Deviation from average |

> **Note**: BRAIN does not have dedicated single-function technical indicators like "RSI()" or "MACD()". Users construct these from the primitive time-series operators listed above.

---

## 5. Grouping / Group Operators

These perform cross-sectional operations **within defined groups** (sector, industry, subindustry, or custom buckets). The `group` parameter is typically `sector`, `industry`, `subindustry`, or a custom grouping expression.

| Operator | Signature | Description |
|----------|-----------|-------------|
| `group_rank` | `group_rank(x, group)` | Ranks x within each group. Returns the percentile rank within the specified grouping |
| `group_neutralize` | `group_neutralize(x, group)` | Subtracts the group mean from x within each group, removing group-level exposure. Makes the alpha market-neutral within each group |
| `group_zscore` | `group_zscore(x, group)` | Z-score of x within each group: `(x - group_mean) / group_std` |
| `group_normalize` | `group_normalize(x, group)` | Normalizes x within each group (centers around zero within group) |
| `group_scale` | `group_scale(x, group)` | Scales x within each group so values fall between 0 and 1 |
| `group_mean` | `group_mean(x, weight, group)` | Weighted mean of x within each group |
| `group_max` | `group_max(x, group)` | Maximum value of x within each group |
| `group_sum` | `group_sum(x, group)` | Sum of x within each group |
| `group_count` | `group_count(group)` | Number of instruments in each group |
| `group_backfill` | `group_backfill(x, group, d, std=4.0)` | Fills missing values with the winsorized mean of all non-NaN values in the group over the last d days. Winsorization at `std` standard deviations reduces outlier effects |
| `group_vector_neut` | `group_vector_neut(x, y, group)` | Within each group, neutralizes x against y by removing the component of x that is explained by y. Returns the orthogonal residual |

### Group Identifiers (used as `group` parameter)

| Identifier | Description |
|-----------|-------------|
| `sector` | GICS Sector classification |
| `industry` | GICS Industry classification |
| `subindustry` | GICS Sub-industry classification (most granular) |
| `market` | Entire market (equivalent to cross-sectional) |
| Custom expression | e.g., `bucket(rank(x), range="0,1,0.1")` for custom groups |

### Industry Classification (from "101 Alphas" paper)

| Operator | Signature | Description |
|----------|-----------|-------------|
| `IndClass.sector` | `IndClass.sector` | Returns the sector classification of each stock |
| `IndClass.industry` | `IndClass.industry` | Returns the industry classification of each stock |
| `IndClass.subindustry` | `IndClass.subindustry` | Returns the sub-industry classification of each stock |
| `indneutralize` | `indneutralize(x, IndClass.industry)` | Neutralizes x against the specified industry classification (from 101 Alphas paper; on BRAIN use `group_neutralize`) |

---

## 6. Conditional / Logical Operators

These provide control flow and conditional logic within alpha expressions.

### Conditional

| Operator | Signature | Description |
|----------|-----------|-------------|
| `if_else` / ternary | `(condition ? value_if_true : value_if_false)` | Ternary conditional operator. Returns one value if condition is true, another if false |
| `trade_when` | `trade_when(condition, alpha, exit_value)` | Activates the alpha signal only when `condition` is true. When condition is false, holds the position at `exit_value` (typically -1 to exit). Reduces turnover by limiting trading to specific conditions |

### Logical

| Operator | Signature | Description |
|----------|-----------|-------------|
| `and` | `x && y` or `and(x, y)` | Logical AND: true when both conditions are true |
| `or` | `x \|\| y` or `or(x, y)` | Logical OR: true when either condition is true |
| `not` | `!x` or `not(x)` | Logical NOT: negates the condition |

### Comparison

| Operator | Signature | Description |
|----------|-----------|-------------|
| `<` | `x < y` | Less than |
| `>` | `x > y` | Greater than |
| `<=` | `x <= y` | Less than or equal |
| `>=` | `x >= y` | Greater than or equal |
| `==` | `x == y` | Equal to |
| `!=` | `x != y` | Not equal to |

---

## 7. Special / Transformative Operators

These handle data cleaning, turnover control, outlier management, and other specialized transformations.

### Data Cleaning / Filtering

| Operator | Signature | Description |
|----------|-----------|-------------|
| `pasteurize` | `pasteurize(x)` | Restricts calculation to stocks within the defined universe. Removes out-of-universe stocks from group calculations. Use for small universes (TOP200); can skip for TOP3000 |
| `densify` | `densify(x)` | Converts sparse categorical data to dense numeric encoding for use in group operations. E.g., `densify((industry+1)*10 + exchange)` |

### Outlier Control / Position Limiting

| Operator | Signature | Description |
|----------|-----------|-------------|
| `truncate` | `truncate(x, maxPercent)` | Caps the maximum weight any single stock can have in the portfolio. Applied as a simulation parameter (0.01 = max 1% per stock) |
| `clamp` | `clamp(x, lower, upper)` | Limits x to the range [lower, upper]. Values below lower are set to lower; values above upper are set to upper |
| `tail` | `tail(x, lower, upper, newval)` | Winsorizes values: replaces values outside [lower, upper] bounds with `newval` |
| `left_tail` | `left_tail(x, threshold)` | Handles left-tail outliers; clips or transforms values below the threshold |
| `right_tail` | `right_tail(x, threshold)` | Handles right-tail outliers; clips or transforms values above the threshold |

### Turnover Reduction / Position Smoothing

| Operator | Signature | Description |
|----------|-----------|-------------|
| `decay_linear` | `decay_linear(x, d)` | Same as `ts_decay_linear`. Applies linearly decaying weights over past d days to smooth the signal |
| `hump` | `hump(x, hump_value)` | Limits the amount and magnitude of changes in the alpha signal. Only updates the position when the change exceeds the hump threshold, reducing unnecessary turnover |
| `humpdecay` | `humpdecay(x, threshold)` | Toggle-based turnover reduction: holds position until price change exceeds threshold, then updates |
| `keep` | `keep(x, f, period)` | Holds a position for a specified period once entered. Prevents frequent flipping of positions |
| `ts_target_tvr_hump` | `ts_target_tvr_hump(x, d, target_tvr)` | Adjusts the hump parameter dynamically to target a specific turnover rate |

### Neutralization / Orthogonalization

| Operator | Signature | Description |
|----------|-----------|-------------|
| `vector_neut` | `vector_neut(a, b)` | Returns `a - (a*b)*b`, the component of a that is orthogonal to b. Used to remove a risk factor from the alpha |

### Bucket / Discretization

| Operator | Signature | Description |
|----------|-----------|-------------|
| `bucket` | `bucket(x, range="lo,hi,step")` or `bucket(x, buckets="v1,v2,...")` | Converts continuous values into discrete bucket indices. Can specify equal-width ranges or custom bucket boundaries. Useful for creating custom groupings |

---

## 8. Vector Operators

These operate on **intra-day vector data** (multi-point-per-day data fields like news sentiment vectors, social buzz vectors, or intraday price vectors).

| Operator | Signature | Description |
|----------|-----------|-------------|
| `vec_avg` | `vec_avg(v)` | Average of all elements in the vector |
| `vec_sum` | `vec_sum(v)` | Sum of all elements in the vector |
| `vec_count` | `vec_count(v)` | Number of non-NaN elements in the vector |
| `vec_max` | `vec_max(v)` | Maximum element in the vector |
| `vec_min` | `vec_min(v)` | Minimum element in the vector |
| `vec_range` | `vec_range(v)` | Range (max - min) of elements in the vector |
| `vec_norm` | `vec_norm(v)` | L2 norm (Euclidean length) of the vector |
| `vec_stddev` | `vec_stddev(v)` | Standard deviation of elements in the vector |
| `vec_ir` | `vec_ir(v)` | Information ratio of the vector: `vec_avg(v) / vec_stddev(v)` |
| `vec_skewness` | `vec_skewness(v)` | Skewness of the vector elements |
| `vec_kurtosis` | `vec_kurtosis(v)` | Kurtosis of the vector elements |
| `vec_percentage` | `vec_percentage(v, pct)` | Returns the value at the given percentile of the vector |
| `vec_powersum` | `vec_powersum(v, p)` | Sum of elements raised to the p-th power |
| `vec_choose` | `vec_choose(v, index)` | Selects a specific element from the vector by index |

---

## 9. Data Fields Quick Reference

### Price & Volume

| Field | Description |
|-------|-------------|
| `open` | Daily opening price |
| `high` | Daily high price |
| `low` | Daily low price |
| `close` | Daily closing price |
| `vwap` | Volume-weighted average price |
| `volume` | Daily trading volume |
| `returns` | Daily returns: `(close_today - close_yesterday) / close_yesterday` |
| `adv{N}` | Average daily volume over past N days (adv5, adv10, adv15, adv20, adv30, adv40, adv50, adv60, adv81, adv120, adv150, adv180) |
| `sharesout` | Shares outstanding |
| `cap` | Market capitalization |

### Fundamental Data

| Field | Description |
|-------|-------------|
| `sales`, `revenue` | Total revenue |
| `net_income` | Net income |
| `gross_income` | Gross profit |
| `ebit` | Earnings before interest and taxes |
| `eps` | Earnings per share |
| `est_eps` | Analyst estimated EPS |
| `assets`, `total_assets` | Total assets |
| `liabilities`, `liabilities_curr` | Liabilities / current liabilities |
| `debt`, `debt_st` | Total debt / short-term debt |
| `cashflow_op` | Operating cash flow |
| `capex` | Capital expenditure |
| `retained_earnings` | Retained earnings |
| `inventory` | Inventory |
| `accounts_receivable` | Accounts receivable |
| `cash_st` | Short-term cash |
| `cogs` | Cost of goods sold |
| `ppent` | Property, plant, and equipment (net) |
| `enterprise_value` | Enterprise value |
| `ebitda` | EBITDA |
| `sales_ps` | Sales per share |
| `operating_income` | Operating income |

### Analyst / Model Data

| Field | Description |
|-------|-------------|
| `mdf_oey` | Operating earnings yield |
| `mdf_pec` | Price-to-earnings metric |
| `mdf_pbk` | Price-to-book metric |
| `mdf_eg3` | 3-year earnings growth estimate |
| `mdf_sg3` | 3-year sales growth estimate |
| `mdf_rds` | Research data source metric |
| `mdf_nps` | Net promoter score metric |
| `fam_roe_rank` | Return on equity ranking |
| `fam_est_eps_rank` | Estimated EPS ranking |
| `fam_earn_surp_pct` | Earnings surprise percentage |
| `est_epsr` | EPS revision |

### Sentiment / News / Social

| Field | Description |
|-------|-------------|
| `snt_social_volume` | Social media mention volume |
| `snt_social_value` | Social media sentiment value |
| `snt_bullish` | Bullish sentiment score |
| `snt_bearish` | Bearish sentiment score |
| `snt_buzz_ret` | Buzz-adjusted returns |
| `scl12_alltype_buzzvec` | Social buzz volume vector (intraday) |
| `scl12_alltype_sentvec` | Social sentiment vector (intraday) |
| `scl12_buzz` | Social buzz scalar |
| `scl15_d1_sentiment` | Daily sentiment score vector |
| `nws12_afterhsz_sl` | Post-news sentiment vector |
| `nws12_prez_result2` | News result vector |

### Other

| Field | Description |
|-------|-------------|
| `pcr_oi_all` | Put-call open interest ratio |
| `days_until_earnings_announcement` | Days to next earnings announcement |
| `rel_num_cust` | Relative number of customers |
| `rel_ret_cust` | Relative return of customers |
| `rel_num_comp` | Relative number of competitors |
| `mdl175_volatility` | Volatility of daily turnover (20-day) |
| `mdl175_revenuettm` | Trailing twelve-month revenue |
| `inventory_turnover` | Inventory turnover ratio |
| `debt/equity` | Debt-to-equity ratio |

---

## 10. Simulation Parameters (Not Operators, but Critical)

These are set in the BRAIN simulation interface and affect alpha behavior:

| Parameter | Values | Description |
|-----------|--------|-------------|
| **Region** | USA, CHN, etc. | Market region for the alpha |
| **Universe** | TOP200, TOP500, TOP1000, TOP3000 | Stock pool size |
| **Delay** | 0, 1, 2 | Execution delay in days (1 = standard) |
| **Decay** | 0-20+ | Applies ts_decay_linear smoothing to the final alpha signal over N days |
| **Truncation** | 0.01-0.15 | Max position weight per stock |
| **Neutralization** | None, Market, Sector, Industry, Subindustry | Balances long/short within groups |
| **Pasteurization** | On/Off | Restricts to universe for group calculations |

---

## 11. Operator Access by Genius Level

WorldQuant BRAIN gates some advanced operators behind Genius levels:

| Level | Operators Unlocked |
|-------|-------------------|
| **Consultant** | All basic arithmetic, cross-sectional, time-series, group operators |
| **Expert** | Additional time-series operators, vector operators |
| **Master** | Advanced group operators, vector neutralization, regression |
| **Grandmaster** | Full operator set including specialized turnover reduction tools |

> **Note**: Exact tier assignments may change. Check the BRAIN platform for current access levels.

---

## Sources

- [WorldQuant BRAIN Platform - Learn: Operators](https://platform.worldquantbrain.com/learn/operators)
- [WorldQuant BRAIN Platform - Detailed Operator Descriptions](https://platform.worldquantbrain.com/learn/data-and-operators/detailed-operator-descriptions)
- ["101 Formulaic Alphas" - Zura Kakushadze (arXiv)](https://arxiv.org/pdf/1601.00991)
- [James Glazar - WorldQuant IQC Notes](https://github.com/jglazar/notes/blob/main/quant_interview/worldquant_seminar.md)
- [James Glazar - Alpha Ideas](https://github.com/jglazar/notes/blob/main/quant_interview/alpha_ideas.md)
- [James Glazar - WQ Project Page](https://jglazar.github.io/projects/wq_project/)
- [Alexisdpc - WorldQuant Alpha Trading (GitHub)](https://github.com/alexisdpc/WorldQuant-alpha-trading)
- [QuantJourney - Decoding Successful Alphas](https://quantjourney.substack.com/p/decoding-successful-alphas-the-combinatory)
- [DolphinDB - WorldQuant 101 Alphas](https://docs.dolphindb.com/en/Tutorials/wq101alpha.html)
- [WorldQuant BRAIN Operators Guide (Scribd)](https://www.scribd.com/document/964633851/WorldQuant-BRAIN)
- [WQ Operator Reference (Scribd)](https://www.scribd.com/document/873353214/WQ-Operator)
