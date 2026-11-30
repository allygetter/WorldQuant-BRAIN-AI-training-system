# WorldQuant BRAIN Platform - Complete Dataset & Data Fields Reference

**Document Date**: March 19, 2026
**Platform**: WorldQuant BRAIN (platform.worldquantbrain.com)
**Total Data Fields**: 200,000+ (as of 2026; was 125,000+ in 2025, 85,000+ earlier)

---

## Table of Contents
1. [Price-Volume Data (Built-in)](#1-price-volume-data)
2. [Fundamental Data (fnd6\_ prefix & direct fields)](#2-fundamental-data)
3. [Model Data (mdf\_ prefix)](#3-model-data-mdf-prefix)
4. [Analyst Estimates & Family Rankings (fam\_ prefix)](#4-analyst-estimates--family-rankings)
5. [News Data (nws12\_ prefix)](#5-news-data-nws12-prefix)
6. [Sentiment & Social Media (scl12\_, scl15\_, snt\_ prefixes)](#6-sentiment--social-media-data)
7. [Options Data](#7-options-data)
8. [Relationship / Supply-Chain Data (rel\_ prefix)](#8-relationship--supply-chain-data)
9. [China-Specific Model Data (mdl175\_ prefix)](#9-china-specific-model-data)
10. [Classification & Grouping Fields](#10-classification--grouping-fields)

---

## 1. Price-Volume Data

**Dataset**: Built-in (no prefix required)
**Update Frequency**: Daily
**Typical Turnover Impact**: 40-60%

These are the core market data fields available directly in alpha expressions without any dataset prefix.

| Field Name | Definition | Notes |
|-----------|-----------|-------|
| `close` | Daily closing price | Adjusted for splits/dividends |
| `open` | Daily opening price | |
| `high` | Daily high price | |
| `low` | Daily low price | |
| `vwap` | Volume-Weighted Average Price | Key field for mean-reversion alphas |
| `volume` | Daily trading volume (shares) | |
| `returns` | Daily total return (close-to-close) | Fractional (e.g., 0.02 = 2%) |
| `cap` | Market capitalization | price x shares outstanding |
| `sharesout` | Shares outstanding | |
| `adv5` | Average daily volume, 5-day | Rolling average |
| `adv10` | Average daily volume, 10-day | Rolling average |
| `adv20` | Average daily volume, 20-day | Most commonly used ADV |
| `adv30` | Average daily volume, 30-day | |
| `adv40` | Average daily volume, 40-day | |
| `adv50` | Average daily volume, 50-day | |
| `adv60` | Average daily volume, 60-day | |
| `adv81` | Average daily volume, 81-day | ~1 quarter |
| `adv120` | Average daily volume, 120-day | ~6 months |
| `adv150` | Average daily volume, 150-day | |
| `adv180` | Average daily volume, 180-day | |

**Usage examples**:
```
rank(vwap - close)                          # Simple mean reversion
volume / adv20                              # Relative volume spike
ts_delta(close, 5) / close                  # 5-day return
```

---

## 2. Fundamental Data

Fundamental data comes from two main sources:
- **Direct fields** (simple names like `sales`, `ebit`) -- core financial statement items
- **fnd6\_ prefixed fields** -- detailed Compustat-style fundamental dataset (Dataset ID: fundamental6)

**Update Frequency**: Quarterly (some annual items)
**Typical Turnover Impact**: 5-25% (major advantage for fitness)

### 2a. Direct Fundamental Fields

| Field Name | Definition | Notes |
|-----------|-----------|-------|
| `sales` | Total revenue / net sales | Quarterly |
| `earnings` | Net earnings | |
| `eps` | Earnings per share | |
| `net_income` | Net income | |
| `ebit` | Earnings before interest and taxes | |
| `ebitda` | EBIT + depreciation & amortization | |
| `operating_income` | Operating income | |
| `assets` | Total assets | |
| `liabilities` | Total liabilities | |
| `equity` | Stockholders' equity / book value | |
| `debt` | Total debt (long-term) | |
| `debt_st` | Short-term debt | |
| `cash_st` | Short-term cash & equivalents | |
| `retained_earnings` | Retained earnings | |
| `inventory` | Total inventory | |
| `inventory_turnover` | Inventory turnover ratio | |
| `goodwill` | Goodwill (intangible assets) | |
| `ppent` | Property, plant & equipment (net) | |
| `cogs` | Cost of goods sold | |
| `capex` | Capital expenditures | |
| `cashflow_op` | Operating cash flow | |
| `enterprise_value` | Enterprise value | Market cap + debt - cash |
| `roe` | Return on equity | |
| `income` | Income (general) | |
| `current_ratio` | Current ratio (current assets / current liabilities) | |
| `return_assets` | Return on assets | |
| `sales_ps` | Sales per share | |
| `sales_growth` | Sales growth rate | |
| `headcount` | Number of employees | |

### 2b. Detailed Fundamental Fields (fnd6\_ prefix, Dataset: fundamental6)

These are granular Compustat-derived fields with specific version identifiers. The naming convention is:
- `fnd6_newqv1300_XXX` = quarterly data, version 1300
- `fnd6_newa1v1300_XXX` = annual data, version 1300
- `fnd6_cptXXX` = computed/derived items
- `fnd6_mfmXXX` = cash flow statement items

| Field Name | Definition | Notes |
|-----------|-----------|-------|
| `fnd6_newa1v1300_epspi` | Annual EPS (primary, including extraordinary items) | Annual |
| `fnd6_newa1v1300_ibc` | Annual income before extraordinary items | Annual |
| `fnd6_newa1v1300_dv` | Annual dividends | Annual |
| `fnd6_newqv1300_invfgq` | Quarterly finished goods inventory | Quarterly |
| `fnd6_newqv1300_recdq` | Quarterly receivables (decrease) | Quarterly |
| `fnd6_newqv1300_drltq` | Quarterly deferred revenue (long-term) | Quarterly |
| `fnd6_newqv1300_rcpq` | Quarterly restructuring charges | Quarterly |
| `fnd6_cptnewqv1300_opepsq` | Computed quarterly operating EPS | Quarterly |
| `fnd6_cptmfmq_oibdpq` | Computed quarterly operating income before depreciation | Quarterly |
| `fnd6_mfma1_invch` | Annual inventory change (cash flow) | Annual |
| `fnd6_txtubend` | Unrecognized tax benefits (ending balance) | |
| `fnd6_dcvt` | Convertible debt | |
| `fnd6_optvol` | Option volume (granted) | |
| `fnd6_sppiv` | S&P issuer credit rating (value) | |
| `fnd6_optdrq` | Options exercised during quarter | Quarterly |
| `fnd6_mibn` | Minority/noncontrolling interest (balance sheet) | |
| `fnd6_newqeventv110_optrfrq` | Risk-free rate (used in CAPM models) | |
| `fnd6_eg3` | 3-year earnings growth estimate | |
| `fnd6_sg3` | 3-year sales growth estimate | |

**Usage examples**:
```
rank(fnd6_newa1v1300_ibc / cap)             # Earnings yield
ts_delta(fnd6_newqv1300_invfgq, 63)         # Quarterly inventory change
```

---

## 3. Model Data (mdf\_ prefix)

**Dataset**: Pre-built quantitative model outputs
**Update Frequency**: Varies (daily recalculation using quarterly inputs = moderate turnover)
**Typical Turnover Impact**: 10-25%

These are pre-computed factor scores and model outputs provided by WorldQuant. The `mdf_` prefix stands for "model data field."

| Field Name | Definition | Notes |
|-----------|-----------|-------|
| `mdf_oey` | Operating Earnings Yield | Operating income / enterprise value. Top-tier value factor |
| `mdf_gry` | Growth Rate and Dividend Yield | Combined growth + yield score |
| `mdf_pbk` | Price-to-Book ratio (model) | Valuation factor |
| `mdf_nps` | Net Profit Sentiment | Profit quality/sentiment indicator |
| `mdf_rds` | R&D Spending (scaled) | Innovation/R&D intensity |
| `mdf_pec` | Price-to-Earnings (computed) | P/E model output |
| `mdf_eg3` | 3-Year Earnings Growth | Forward earnings growth estimate |
| `mdf_sg3` | 3-Year Sales Growth | Forward sales growth estimate |
| `mdf_pva` | Price-Value-Alpha | Combined valuation signal |
| `mdf_ite_q` | Income Tax Expense (quarterly) | Tax burden indicator |
| `mdf_rnd` | R&D Intensity | Research spending factor |
| `mdf_avi` | Asset Value Indicator | Asset-based valuation |
| `mdf_rec` | Analyst Recommendation score | Consensus recommendation |
| `mdf_val` | Value composite score | Multi-factor value signal |
| `mdf_bkv` | Book Value (model) | Book value factor |
| `mdf_bet` | Beta (model) | Systematic risk measure |
| `mdf_eda` | Earnings-to-Debt-Adjusted | Leverage-adjusted earnings |
| `mdf_qe6` | Quality-Earnings composite (6-factor) | Earnings quality |
| `mdf_sic` | SIC code-based classification factor | Industry classification model |
| `mdf_cex_q` | Capital Expenditure (quarterly, model) | CapEx intensity |
| `mdf_opi` | Operating Profitability Indicator | Profitability signal |
| `mdf_com` | Composite model score | Multi-factor composite |
| `mdf_cap` | Capitalization model factor | Size factor |
| `mdf_pnrsho` | Price-Normalized Shares Outstanding | Share dilution factor |
| `mdf_sq5` | Sales Quality (5-factor) | Revenue quality indicator |
| `mdf_xad` | Excess Analyst Dispersion | Analyst disagreement signal |

**Usage examples**:
```
ts_rank(mdf_oey, 252)                       # 1-year rank of operating earnings yield
group_rank(mdf_oey, subindustry)            # Subindustry-relative value
ts_delta(mdf_gry, 63)                       # Quarterly change in growth+yield
rank(mdf_val) + rank(mdf_oey)              # Combined value signal
```

---

## 4. Analyst Estimates & Family Rankings (fam\_ prefix)

**Dataset**: Analyst consensus estimates and family-based rankings
**Update Frequency**: Updated as analyst reports are published (irregular, roughly weekly/monthly)
**Typical Turnover Impact**: 15-30%

| Field Name | Definition | Notes |
|-----------|-----------|-------|
| `fam_est_eps_rank` | Rank of consensus EPS estimate | Cross-sectional rank of analyst EPS forecasts |
| `fam_roe_rank` | Rank of return on equity | Cross-sectional ROE ranking |
| `fam_earn_surp_pct` | Earnings surprise percentage | Actual vs. expected earnings (% difference) |

**Relationship to mdf\_ fields**: Some analyst-related signals also appear under the `mdf_` prefix:
- `mdf_rec` -- analyst recommendation consensus score
- `mdf_xad` -- excess analyst dispersion (disagreement among analysts)
- `mdf_eg3` / `mdf_sg3` -- 3-year earnings/sales growth estimates (analyst-derived)

**Usage examples**:
```
ts_delta(fam_est_eps_rank, 20)              # Change in EPS estimate rank (revision momentum)
rank(fam_earn_surp_pct)                     # Post-earnings drift signal
group_rank(fam_roe_rank, subindustry)       # Relative quality within subindustry
```

---

## 5. News Data (nws12\_ prefix)

**Dataset ID**: news12
**Update Frequency**: Daily (event-driven, intraday data aggregated)
**Data Type**: Vector (multiple events per day; requires `vec_sum`, `vec_avg`, `vec_count` to convert to matrix)
**Typical Turnover Impact**: 30-50%

News data is derived from financial news sources including earnings announcements, analyst recommendations, company product news, and legal/regulatory events. NLP is used to process and score the news.

| Field Name | Definition | Notes |
|-----------|-----------|-------|
| `nws12_afterhsz_sl` | After-hours signal direction (long/short indicator) | Whether long or short is beneficial post-news |
| `nws12_afterhsz_maxupamt` | Maximum upward price movement amount after news | Magnitude of positive reaction |
| `nws12_afterhsz_s1` | After-hours signal type 1 | News impact signal |
| `nws12_afterhsz_1_minute` | Percent price change within 1 minute after news release | Immediacy of market reaction |
| `nws12_prez_result2` | Presidential/political event result | Political news impact |

**News event categories covered**:
- Financial reports (earnings, investments, dividends)
- Analyst recommendations (expectations, ratings, opinions)
- Company products (new products, regulatory approvals)
- Legal events (investigations, lawsuits, bankruptcies)
- M&A activity
- Management changes

**Usage examples**:
```
vec_avg(nws12_afterhsz_sl)                 # Average news direction signal
ts_decay_linear(vec_sum(nws12_afterhsz_sl), 10)  # Decayed news momentum
vec_count(nws12_afterhsz_sl) > 0           # Has news flag (for trade_when)
```

---

## 6. Sentiment & Social Media Data

### 6a. Social Media Buzz (scl12\_ prefix, Dataset: scl12)

**Update Frequency**: Daily
**Data Type**: Vector (multiple data points per day)
**Typical Turnover Impact**: 30-50%

Social media and online mention data, quantifying company discussion volume and sentiment across various platforms using NLP. The dataset accounts for similarity and repetition of content on the same topic.

| Field Name | Definition | Notes |
|-----------|-----------|-------|
| `scl12_alltype_buzzvec` | Aggregated buzz volume vector (all mention types) | Volume of online mentions; vector type |
| `scl12_alltype_sentvec` | Aggregated sentiment vector (all mention types) | Positive/negative sentiment score; vector type |
| `scl12_buzz` | Buzz score (scalar) | Simplified buzz metric |

### 6b. Event Sentiment (scl15\_ prefix, Dataset: scl15)

| Field Name | Definition | Notes |
|-----------|-----------|-------|
| `scl15_d1_sentiment` | Daily sentiment score for each event | Per-event sentiment |

### 6c. Sentiment Indicators (snt\_ prefix)

| Field Name | Definition | Notes |
|-----------|-----------|-------|
| `snt_buzz_ret` | Buzz-based return prediction | Uses magnitude of buzz to predict returns |
| `snt_social_volume` | Social media mention volume | Total social mention count |
| `snt_social_value` | Social media mention value/impact | Weighted social impact |
| `snt_bullish` | Bullish sentiment indicator | Proportion/score of bullish mentions |
| `snt_bearish` | Bearish sentiment indicator | Proportion/score of bearish mentions |

**Usage examples**:
```
buzz = ts_backfill(-vec_sum(scl12_alltype_buzzvec), 20)
ts_av_diff(buzz, 60)                        # Short stocks with rising buzz

rank(snt_bullish - snt_bearish)             # Net sentiment signal
ts_delta(vec_avg(scl12_alltype_sentvec), 5) # Sentiment momentum
```

---

## 7. Options Data

**Update Frequency**: Daily
**Typical Turnover Impact**: 30-40%

Options-derived data fields provide implied volatility, put-call ratios, and breakeven analysis across multiple time horizons.

### 7a. Implied Volatility Fields

| Field Name | Definition | Notes |
|-----------|-----------|-------|
| `implied_volatility_call_60` | Implied volatility of call options (60-day) | |
| `implied_volatility_call_120` | Implied volatility of call options (120-day) | |
| `implied_volatility_call_720` | Implied volatility of call options (720-day) | |
| `implied_volatility_put_720` | Implied volatility of put options (720-day) | |

### 7b. Put-Call Ratios

| Field Name | Definition | Notes |
|-----------|-----------|-------|
| `pcr_vol_10` | Put-call ratio by volume (10-day) | Higher = more bearish options activity |
| `pcr_oi_all` | Put-call ratio by open interest (all expirations) | |

### 7c. Breakeven Analysis

| Field Name | Definition | Notes |
|-----------|-----------|-------|
| `call_breakeven_10` | Call option breakeven price (10-day) | |
| `call_breakeven_720` | Call option breakeven price (720-day) | |

### 7d. Realized Volatility

| Field Name | Definition | Notes |
|-----------|-----------|-------|
| `parkinson_volatility_120` | Parkinson volatility estimator (120-day) | Range-based vol (uses high/low) |

**Usage examples**:
```
ts_decay_linear(ts_delta(implied_volatility_call_60, 25) > 0, 20)  # Rising IV signal
ts_arg_max(pcr_vol_10, 7)                   # Days since peak put-call ratio
implied_volatility_call_120 / parkinson_volatility_120  # IV vs realized vol ratio
```

---

## 8. Relationship / Supply-Chain Data (rel\_ prefix)

**Update Frequency**: Varies (quarterly to semi-annually)
**Typical Turnover Impact**: 15-30%

Relationship data maps supply chain, customer, and competitor links between companies.

| Field Name | Definition | Notes |
|-----------|-----------|-------|
| `rel_num_cust` | Number of known customers | Supply chain breadth |
| `rel_ret_cust` | Average return of customers | Customer health signal |
| `rel_num_comp` | Number of known competitors | Competitive landscape |
| `rel_ret_comp` | Average return of competitors | Competitive momentum |

**Usage examples**:
```
rank(rel_ret_cust)                          # Long companies whose customers are performing well
ts_delta(rel_ret_comp, 20)                  # Competitor momentum shift
```

---

## 9. China-Specific Model Data (mdl175\_ prefix)

**Dataset**: China market proprietary model outputs
**Update Frequency**: Daily
**Region**: CHN only

| Field Name | Definition | Notes |
|-----------|-----------|-------|
| `mdl175_volatility` | Volatility of daily turnover during the last 20 days | Liquidity volatility |
| `mdl175_revenuettm` | Trailing twelve months revenue | TTM revenue figure |
| `mdl175_02amvt` | 2-asset minute volume trading metric | Intraday volume pattern |

**Usage examples**:
```
rank(-mdl175_volatility)                    # Low turnover-volatility signal (CHN)
ts_rank(mdl175_revenuettm, 252)             # Revenue growth ranking (CHN)
```

---

## 10. Classification & Grouping Fields

These fields are used for neutralization, group operations, and universe filtering.

| Field Name | Definition | Usage |
|-----------|-----------|-------|
| `sector` | GICS sector classification | `group_neutralize(alpha, sector)` |
| `industry` | GICS industry classification | `group_rank(alpha, industry)` |
| `subindustry` | GICS sub-industry classification | Most granular grouping |
| `exchange` | Stock exchange listing | |
| `market` | Market identifier (USA, CHN, etc.) | |

---

## Summary: Dataset Prefix Quick Reference

| Prefix | Dataset Name | Description | Data Type | Frequency |
|--------|-------------|-------------|-----------|-----------|
| (none) | Price-Volume | Core market data | Matrix | Daily |
| `fnd6_` | fundamental6 | Detailed Compustat fundamentals | Matrix | Quarterly/Annual |
| `mdf_` | model | Pre-built factor model outputs | Matrix | Daily (recalc) |
| `fam_` | family | Analyst estimates & rankings | Matrix | Irregular |
| `nws12_` | news12 | Financial news events | Vector | Daily (event) |
| `scl12_` | scl12 | Social media buzz & sentiment | Vector | Daily |
| `scl15_` | scl15 | Event-level sentiment | Vector | Daily |
| `snt_` | sentiment | Sentiment indicators | Matrix | Daily |
| `rel_` | relationship | Supply chain/competitor data | Matrix | Quarterly |
| `mdl175_` | model175 | China-specific model data | Matrix | Daily |
| (various) | options | Options-derived metrics | Matrix | Daily |

---

## Data Type Notes

### Matrix vs. Vector Fields

- **Matrix fields**: One value per stock per day. Can be used directly in expressions (e.g., `close`, `mdf_oey`, `snt_bullish`).
- **Vector fields**: Multiple values per stock per day (e.g., multiple news events). Must be aggregated before use with:
  - `vec_sum(field)` -- sum all intraday values
  - `vec_avg(field)` -- average intraday values
  - `vec_count(field)` -- count of events
  - `vec_max(field)` / `vec_min(field)` -- extremes

### Backfilling Missing Data

Many fields have missing values (NaN). Use `ts_backfill(field, N)` to carry forward the last known value for up to N days.

---

## Strategic Notes for IQC 2026

### Low-Turnover Advantage
Fundamental data (`fnd6_`, `mdf_`) updates quarterly, producing 5-25% turnover vs. 40-60% for price-volume. This dramatically improves **fitness** scores.

### Uncorrelated Alpha Sources
Sentiment (`snt_`, `scl12_`) and relationship (`rel_`) data are less commonly used by participants, offering better chances of producing **uncorrelated** alphas.

### Combining Data Types
The highest-scoring alphas often combine multiple data categories:
```
value_signal = rank(mdf_oey)
momentum_signal = ts_rank(returns, 60)
sentiment_boost = rank(snt_bullish - snt_bearish)
value_signal + 0.5 * momentum_signal + 0.3 * sentiment_boost
```

---

**Document Version**: 1.0
**Last Updated**: March 19, 2026
**Sources**: WorldQuant BRAIN platform documentation, community research, GitHub repositories, public alpha examples
**Compiled for**: IQC 2026 Stage 1 Participants
