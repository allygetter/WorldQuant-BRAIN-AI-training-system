"""Rule-based alpha diagnostics, mutation suggestions, maturity levels and comparison.

IMPORTANT: thresholds are ORIENTATION benchmarks taken from the research skill, not platform rules.
Edit them in Settings, and always verify real submission requirements in the BRAIN documentation.
Nothing here predicts that a change will work: every suggestion must be simulated.
"""
from __future__ import annotations

from dataclasses import dataclass

from . import linter

DEFAULT_BENCH = {
    "sharpe_weak": 0.8, "sharpe_strong": 1.4,
    "returns_weak": 3.0, "returns_strong": 8.0,
    "drawdown_ok": 10.0, "drawdown_bad": 25.0,
    "turnover_low": 30.0, "turnover_high": 90.0,
    "fitness_weak": 0.5, "fitness_strong": 0.8,
    "ic_weak": 0.01,
    "balance_min": 40.0, "balance_max": 60.0,
    "max_weight_warn": 10.0,
    "self_corr_limit": 0.7,
    "suspicious_sharpe": 2.5,
}

MUTATIONS = {
    "invert": "Invert the signal (test the anti-signal).",
    "lengthen_lookback": "Lengthen lookbacks (x2) to cut noise and turnover.",
    "shorten_lookback": "Shorten lookbacks (x0.5) for responsiveness.",
    "add_decay": "Add or increase decay (simulation setting).",
    "add_neutralization": "Add a group neutralization such as Sector (simulation setting).",
    "tighten_truncation": "Lower the max single-name weight cap (truncation setting).",
    "alt_field": "Replace the primary field with a related alternative field.",
    "restrict_subuniverse": "Test a more liquid / larger-cap universe.",
    "fix_syntax": "Fix syntax / unverified items before simulating.",
}


@dataclass
class Diagnosis:
    tag: str
    severity: str  # high | medium | low
    issue: str
    evidence: str
    likely_cause: str
    mutation: str = ""
    next_experiment: str = ""


def _f(exp: dict, k: str):
    v = exp.get(k)
    return None if v in (None, "") else float(v)


def has_results(exp: dict) -> bool:
    return any(_f(exp, k) is not None for k in ("sharpe", "fitness", "returns_pct", "turnover_pct"))


def _decay_value(exp: dict):
    try:
        return float(str(exp.get("decay", "")).strip())
    except ValueError:
        return None


def diagnose(exp: dict, lint: linter.LintResult | None = None, bench: dict | None = None) -> list[Diagnosis]:
    b = {**DEFAULT_BENCH, **(bench or {})}
    out: list[Diagnosis] = []
    sharpe, fit, ret = _f(exp, "sharpe"), _f(exp, "fitness"), _f(exp, "returns_pct")
    turn, dd = _f(exp, "turnover_pct"), _f(exp, "drawdown_pct")
    longp, maxw = _f(exp, "long_pct"), _f(exp, "max_weight_pct")
    subs, corr, ic = _f(exp, "subuniverse_sharpe"), _f(exp, "self_corr"), _f(exp, "ic")
    neut = (exp.get("neutralization") or "").strip().lower()

    if exp.get("error_message"):
        out.append(Diagnosis("simulation_error", "high", "Simulation returned an error",
                             exp["error_message"][:300], "See Alpha Doctor -> Simulation error mode.",
                             "fix_syntax", "Fix the error, change nothing else, re-run."))
    if lint is not None and not lint.ok:
        out.append(Diagnosis("invalid_expression", "high", "Expression fails the structural check",
                             "; ".join(f.message for f in lint.errors[:3]),
                             "Syntax problem, not a research problem.", "fix_syntax",
                             "Correct the syntax without changing the hypothesis."))

    if sharpe is not None:
        if sharpe <= -0.5:
            out.append(Diagnosis("inverted_signal", "high", "Strongly negative Sharpe",
                                 f"Sharpe {sharpe:.2f}",
                                 "Signal direction may be reversed, or the hypothesis is wrong.",
                                 "invert", "Simulate the inverted expression with identical settings. "
                                 "Only keep it if an economic reason supports the flipped direction."))
        elif sharpe < b["sharpe_weak"]:
            hi_turn = turn is not None and turn > b["turnover_high"]
            out.append(Diagnosis("weak_predictive_power", "high", "Weak predictive power",
                                 f"Sharpe {sharpe:.2f} < {b['sharpe_weak']}",
                                 "Noise dominates the signal, wrong horizon, or the field carries little information.",
                                 "lengthen_lookback" if hi_turn else "alt_field",
                                 "One change only; compare Sharpe, turnover and drawdown together."))
        if sharpe >= b["suspicious_sharpe"]:
            out.append(Diagnosis("suspiciously_strong", "medium", "Unusually high Sharpe",
                                 f"Sharpe {sharpe:.2f} >= {b['suspicious_sharpe']} (heuristic)",
                                 "Possible look-ahead, data leakage, sparse-data artefacts or overfitting.",
                                 "", "Audit field delay / point-in-time availability before trusting this."))
    if turn is not None and turn > b["turnover_high"]:
        d = _decay_value(exp)
        out.append(Diagnosis("excessive_turnover", "high", "Excessive turnover", f"Turnover {turn:.1f}%",
                             "Short lookbacks or noisy field; trading cost would erase paper edge.",
                             "add_decay" if (d is None or d < 6) else "lengthen_lookback",
                             "Change one thing and confirm turnover falls without collapsing Sharpe."))
    if fit is not None and fit < b["fitness_weak"]:
        out.append(Diagnosis("low_fitness", "medium", "Low fitness", f"Fitness {fit:.2f} < {b['fitness_weak']}",
                             "Usually low returns relative to turnover or Sharpe (confirm the exact "
                             "definition in the official docs).", "", "Examine returns vs turnover first."))
    if dd is not None and dd > b["drawdown_bad"]:
        out.append(Diagnosis("unstable_returns", "medium", "Large drawdown", f"Drawdown {dd:.1f}%",
                             "Unhedged factor/sector exposure or regime dependence.",
                             "add_neutralization" if neut in ("", "none", "market") else "lengthen_lookback",
                             "Check yearly performance for a single bad period."))
    if ret is not None and ret < b["returns_weak"]:
        out.append(Diagnosis("low_returns", "low", "Low returns", f"Returns {ret:.1f}%",
                             "Small edge per unit of risk or heavy neutralization.", "",
                             "Compare against a less-neutralized version only as a diagnostic."))
    if maxw is not None and maxw > b["max_weight_warn"]:
        out.append(Diagnosis("concentrated_positions", "medium", "Concentrated positions",
                             f"Max weight {maxw:.1f}%", "A few names dominate; outlier values in the field.",
                             "tighten_truncation", "Lower truncation or rank the input to tame outliers."))
    if longp is not None and not (b["balance_min"] <= longp <= b["balance_max"]):
        out.append(Diagnosis("long_short_imbalance", "medium", "Long/short imbalance",
                             f"Long share {longp:.0f}%", "Residual market or group bias in the signal.",
                             "add_neutralization", "Apply a group neutralization and re-check balance."))
    if subs is not None and sharpe is not None and sharpe > 0 and (subs < 0 or subs < 0.5 * sharpe):
        out.append(Diagnosis("subuniverse_weakness", "high", "Weak sub-universe performance",
                             f"Sub-universe Sharpe {subs:.2f} vs {sharpe:.2f} (heuristic 50% rule)",
                             "Edge may live in small / illiquid names.", "restrict_subuniverse",
                             "Re-test on a more liquid universe; verify the platform's sub-universe test."))
    if corr is not None and corr > b["self_corr_limit"]:
        out.append(Diagnosis("redundant_signal", "medium", "High correlation with existing alpha",
                             f"Correlation {corr:.2f} > {b['self_corr_limit']} (configurable)",
                             "Same underlying information as an existing alpha.", "alt_field",
                             "Use a different data family rather than a parameter tweak."))
    if ic is not None and ic < b["ic_weak"]:
        out.append(Diagnosis("low_ic", "low", "Low information coefficient", f"IC {ic:.3f}",
                             "Weak cross-sectional rank correlation with future returns.", "", ""))
    if lint is not None and lint.ok:
        if lint.free_params > 4:
            out.append(Diagnosis("overfitting_risk", "medium", "Many free parameters",
                                 f"{lint.free_params} numeric parameters",
                                 "Over-parameterised expressions fit noise.", "",
                                 "Simplify to one dominant idea before further tuning."))
        if any(f.code == "sparse_unhandled" for f in lint.findings):
            out.append(Diagnosis("nan_risk", "medium", "Sparse field without NaN handling", "see linter",
                                 "Missing values silently shrink the effective universe.", "",
                                 "Add explicit fill_nan and record the choice."))
        if not lint.fully_verified:
            out.append(Diagnosis("unverified_items", "low", "Unverified operators/fields",
                                 "Some items are not VERIFIED in your registry.",
                                 "Syntax is only known to be valid once confirmed in official docs.", "", ""))
    if sharpe is not None and sharpe >= b["sharpe_strong"]:
        bad = [n for n, c in (("turnover", turn is not None and turn > b["turnover_high"]),
                              ("drawdown", dd is not None and dd > b["drawdown_bad"]),
                              ("sub-universe", subs is not None and subs < 0.5 * sharpe)) if c]
        if bad:
            out.append(Diagnosis("single_metric_trap", "medium", "Attractive Sharpe hides other problems",
                                 "Weak: " + ", ".join(bad), "Do not judge by one metric.", "", ""))
    rank = {"high": 0, "medium": 1, "low": 2}
    return sorted(out, key=lambda d: rank[d.severity])


def primary_mutation(diags: list[Diagnosis]) -> str | None:
    """Exactly ONE mutation: the first (highest severity) diagnosis that proposes one."""
    for d in diags:
        if d.mutation:
            return d.mutation
    return None


def apply_mutation(exp: dict, key: str, lint: linter.LintResult | None = None) -> dict:
    """Return {'expression': str|None, 'settings': str|None, 'text': str}."""
    expr = exp.get("expression") or ""
    text = MUTATIONS.get(key, key)
    res = {"expression": None, "settings": None, "text": text}
    simple = ";" not in expr and "=" not in expr.replace("==", "").replace("<=", "").replace(">=", "") \
        .replace("!=", "")
    if key == "invert":
        res["expression"] = f"-1 * ({expr})" if simple else None
        if not simple:
            res["settings"] = "Multi-statement expression: negate the final statement manually."
    elif key in ("lengthen_lookback", "shorten_lookback"):
        lr = lint if lint is not None else linter.lint(expr)
        factor = 2 if key == "lengthen_lookback" else 0.5
        new = linter.scale_lookbacks(expr, factor, lr)
        res["expression"] = new if new != expr else None
        if new == expr:
            res["settings"] = "No literal ts_* lookback found to scale; edit lookbacks manually."
    elif key == "add_decay":
        d = _decay_value(exp)
        nxt = 2 if d is None or d < 2 else (4 if d < 4 else 6)
        res["settings"] = f"Set decay to {nxt} (was {exp.get('decay') or 'unset'}); keep everything else identical."
    elif key == "add_neutralization":
        res["settings"] = "Set neutralization to Sector (check the exact option name available to you)."
    elif key == "tighten_truncation":
        res["settings"] = "Lower the truncation cap (e.g. one step lower than now); confirm allowed values."
    elif key == "restrict_subuniverse":
        res["settings"] = "Re-run on a more liquid / larger universe if available to your account."
    elif key == "alt_field":
        res["settings"] = "Pick a related VERIFIED field from the same dataset; keep the operator structure."
    return res


def maturity(exp: dict, lint: linter.LintResult | None, bench: dict | None = None) -> str:
    """Three distinct levels - they are NOT interchangeable."""
    b = {**DEFAULT_BENCH, **(bench or {})}
    if lint is None or not lint.ok:
        return "Unchecked / invalid expression"
    if not has_results(exp):
        return ("Valid expression (registry-verified)" if lint.fully_verified
                else "Syntax-clean, registry UNVERIFIED")
    sharpe, fit = _f(exp, "sharpe"), _f(exp, "fitness")
    turn, dd = _f(exp, "turnover_pct"), _f(exp, "drawdown_pct")
    promising = (sharpe is not None and sharpe >= b["sharpe_weak"]
                 and (fit is None or fit >= b["fitness_weak"])
                 and (turn is None or turn <= b["turnover_high"])
                 and (dd is None or dd <= b["drawdown_bad"]))
    if promising and int(exp.get("platform_checks_passed") or 0) == 1:
        return "Submission candidate (platform checks confirmed by YOU)"
    if promising:
        return "Promising alpha (simulated; platform checks not confirmed)"
    return "Simulated - needs improvement"


# ----------------------------------------------------------------------------- comparison
COMPARE_METRICS = [
    ("sharpe", "Sharpe", 1), ("fitness", "Fitness", 1), ("returns_pct", "Returns %", 1),
    ("turnover_pct", "Turnover %", -1), ("drawdown_pct", "Drawdown %", -1),
    ("max_weight_pct", "Max weight %", -1), ("subuniverse_sharpe", "Sub-universe Sharpe", 1),
    ("self_corr", "Self-correlation", -1), ("ic", "IC", 1),
]


def compare(a: dict, b: dict) -> tuple[list[dict], str]:
    rows, better, worse = [], 0, 0
    for key, label, direction in COMPARE_METRICS:
        va, vb = _f(a, key), _f(b, key)
        if va is None and vb is None:
            continue
        delta = None if (va is None or vb is None) else vb - va
        verdict = ""
        if delta is not None and abs(delta) > 1e-9:
            good = (delta > 0) == (direction > 0)
            verdict = "better" if good else "worse"
            better += good
            worse += not good
        rows.append({"metric": label, "original": va, "modified": vb, "change": delta, "verdict": verdict})
    if better + worse == 0:
        text = "Not enough overlapping metrics to compare."
    elif worse == 0:
        text = f"Improved on all {better} comparable metrics. Still check robustness across sub-universes."
    elif better == 0:
        text = f"Worse on all {worse} comparable metrics. Revert and try a different mutation."
    else:
        text = (f"Mixed: {better} metrics better, {worse} worse. Do not call this a success from one "
                "attractive metric; decide based on the trade-off and robustness.")
    return rows, text
