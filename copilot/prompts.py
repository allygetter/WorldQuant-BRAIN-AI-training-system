"""Prompt builders. Retrieval-augmented: registry + docs + past experiments are injected."""
from __future__ import annotations

from . import config, db, knowledge

MODES = {
    "Generate alpha candidates": "Produce {n} independent candidates using the full output format. Rank them "
        "on robustness, simplicity, diversification, simulability and mechanism strength; present the top 3 "
        "as primary targets.",
    "More ideas (10 sketches)": "Return a numbered list of 10 distinct sketches, one per signal family where "
        "possible: one-line name, one-line formula, one-line intuition. No full blocks.",
    "Submittable-alpha format": "Return ONLY: expression, two-sentence rationale, full simulation-parameter "
        "block, one fallback variant, and exactly one parameter dimension to sweep (3-5 values). Do NOT "
        "claim it is submission-ready; that requires platform results.",
    "Stress test an expression": "Apply the standard mutations (halve/double lookback, rank<->zscore, add "
        "sector neutralization, add decay, invert, restrict universe, swap field) and give a table of the "
        "EXPECTED direction of impact on Sharpe, turnover and drawdown. Mark HIGH RISK mutations.",
    "Alpha portfolio": "Build a small portfolio: >=3 signal families, no two alphas on the same primary "
        "field unless horizons differ >=3x, include a reversal, a momentum and a fundamental-type signal if "
        "verified fields allow. Full format for each, plus a correlation-risk note.",
}


def system_prompt(modules: list[str] | None = None) -> str:
    text = (config.PROMPTS_DIR / "system_prompt.md").read_text(encoding="utf-8")
    for m in modules or []:
        p = config.PROMPTS_DIR / "modules" / f"{m}.md"
        if p.exists():
            text += "\n\n" + p.read_text(encoding="utf-8")
    return text


def registry_block(max_items: int = 250) -> str:
    ops, flds = db.list_registry("operators"), db.list_registry("fields")

    def fmt(rows, kind):
        ver = [r for r in rows if r["status"] == "VERIFIED"]
        unv = [r for r in rows if r["status"] != "VERIFIED"]
        lines = [f"{kind} VERIFIED ({len(ver)}):"]
        lines += [f"  - {r['name']}" + (f"  [{r['signature']}]" if r.get("signature") and kind == "OPERATORS"
                                          else (f"  [{r['description']}]" if r.get("description") else ""))
                  for r in ver[:max_items]]
        lines.append(f"{kind} UNVERIFIED (names only, do not rely on them) ({len(unv)}): "
                     + ", ".join(r["name"] for r in unv[:max_items]))
        return "\n".join(lines)

    return "## Researcher's registry\n" + fmt(ops, "OPERATORS") + "\n\n" + fmt(flds, "FIELDS")


def context_block(query: str, k: int = 5) -> str:
    hits = knowledge.search(query, k=k)
    if not hits:
        return "## Retrieved context\n(none: no matching documents or past experiments yet)"
    parts = [f"[{h['category']} | {h['source']}]\n{h['text'][:900]}" for h in hits]
    return "## Retrieved context (documents / past experiments / notes)\n" + "\n\n".join(parts)


def _settings_block(s: dict) -> str:
    keys = ["region", "universe", "delay", "neutralization", "decay", "truncation", "pasteurization",
            "other_settings"]
    return "\n".join(f"- {k}: {s.get(k) or '(not provided)'}" for k in keys)


def research_prompt(mode: str, family: str, seed: str, settings: dict, fields: list[str],
                    operators: list[str], constraints: str, n: int, extra: str = "") -> str:
    ctx = context_block(" ".join([family, seed, " ".join(fields)]))
    return f"""# Task: {mode}
{MODES[mode].format(n=n)}

## Research brief
- Signal family: {family}
- Idea / hypothesis seed: {seed or '(none, propose your own)'}
- Constraints: {constraints or '(none stated)'}
{extra}

## Simulation settings given by the researcher
{_settings_block(settings)}

## Data fields selected
{', '.join(fields) or '(none)'}

## Operators selected
{', '.join(operators) or '(none)'}

{registry_block()}

{ctx}

Remember: use only VERIFIED items in final formulas, tag everything else UNVERIFIED, never invent
operators/fields/results, one dominant idea per alpha, and finish each alpha with exactly one next test."""


def doctor_prompt(exp: dict, lint, diags, notes: str = "") -> str:
    metrics = {k: exp.get(k) for k in ["sharpe", "fitness", "returns_pct", "turnover_pct", "drawdown_pct",
                                       "long_pct", "max_weight_pct", "subuniverse_sharpe", "self_corr", "ic"]}
    ctx = context_block(f"{exp.get('expression','')} {exp.get('hypothesis','')} {exp.get('problems','')}")
    lint_txt = "\n".join(f"- [{f.severity}] {f.message}" for f in lint.findings) if lint else "(not run)"
    diag_txt = "\n".join(f"- ({d.severity}) {d.issue}: {d.evidence}" for d in diags) or "(none)"
    return f"""# Task: Alpha Doctor - structured diagnosis
Diagnose this alpha using the diagnosis procedure. For each real problem: issue, likely cause, ONE
specific modification, improved expression, why it could help, next experiment. End with exactly ONE
recommended next mutation. Do not claim improvements until simulated.

## Experiment {exp.get('exp_code','')}
- Hypothesis: {exp.get('hypothesis') or '(not recorded)'}
- Expression: {exp.get('expression')}
- Fields: {exp.get('fields')}
- Settings:
{_settings_block(exp)}
- Metrics (percent units where named *_pct): {metrics}
- Sub-universe notes: {exp.get('subuniverse_notes') or '-'}
- Other diagnostics: {exp.get('other_diagnostics') or '-'}
- Researcher-observed problems: {exp.get('problems') or '-'}
- Error message: {exp.get('error_message') or '-'}
{notes}

## Automated linter findings
{lint_txt}

## Automated rule-based diagnoses (verify, extend or challenge them)
{diag_txt}

{registry_block()}

{ctx}"""


def error_prompt(error: str, expression: str, settings: dict, lint, notes: str = "") -> str:
    lint_txt = "\n".join(f"- [{f.severity}] {f.message}" for f in lint.findings) if lint else "(not run)"
    return f"""# Task: Simulation error diagnosis
Interpret the exact error, find the likely source, check syntax / argument counts / field availability /
input types / grouping requirements / settings, then give a corrected expression and explain the fix so
the researcher learns. Do NOT change the underlying hypothesis.

## Error message
{error}

## Expression
{expression}

## Settings
{_settings_block(settings)}
{notes}

## Linter findings
{lint_txt}

{registry_block()}

{context_block(error + ' ' + expression)}"""


def coach_prompt(summary: str) -> str:
    return f"""# Task: Research progress coach
Using ONLY the data below (do not invent targets or platform requirements), identify skill gaps, recurring
weaknesses, under-explored signal families, and recommend the next 5 experiments in priority order, each
with the single change to make and what to look at in the results.

{summary}

{context_block('lessons learned recurring weaknesses', k=4)}"""
