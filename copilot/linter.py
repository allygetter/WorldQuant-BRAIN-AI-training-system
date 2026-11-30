"""Static linter for BRAIN-style alpha expressions.

It checks structure (parentheses, operand/operator order, argument counts) and compares every
operator / field against YOUR registry. Anything not marked VERIFIED is reported as such: the
linter never claims an operator exists on the platform, only that it is (or is not) in your
registry. Heuristic checks come from the research rules in the BRAIN research skill.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field

TOKEN_RE = re.compile(
    r"""
    (?P<ws>\s+)
   |(?P<num>(?:\d+\.\d*|\.\d+|\d+)(?:[eE][-+]?\d+)?)
   |(?P<id>[A-Za-z_][A-Za-z0-9_]*)
   |(?P<str>"[^"]*"|'[^']*')
   |(?P<op>==|!=|<=|>=|&&|\|\||[-+*/<>=!?:(),;%^&|])
    """,
    re.X,
)

CROSS_SECTIONAL = {"rank", "zscore", "scale", "group_rank", "group_zscore", "group_neutralize"}
BINARY_OPS = {"+", "-", "*", "/", "<", ">", "<=", ">=", "==", "!=", "&&", "||", "%", "^", "&", "|", "?", ":"}
UNARY_OPS = {"+", "-", "!"}
CONSTANTS = {"true", "false", "nan", "inf"}


@dataclass
class Token:
    kind: str
    text: str
    start: int
    end: int


@dataclass
class Finding:
    severity: str  # ERROR | WARNING | INFO
    code: str
    message: str
    hint: str = ""


@dataclass
class Lookback:
    operator: str
    value: float
    start: int
    end: int


@dataclass
class LintResult:
    expression: str
    findings: list[Finding] = field(default_factory=list)
    operators: list[str] = field(default_factory=list)
    fields: list[str] = field(default_factory=list)
    lookbacks: list[Lookback] = field(default_factory=list)
    free_params: int = 0
    depth: int = 0
    fully_verified: bool = False

    @property
    def errors(self) -> list[Finding]:
        return [f for f in self.findings if f.severity == "ERROR"]

    @property
    def ok(self) -> bool:
        return not self.errors

    def add(self, severity: str, code: str, message: str, hint: str = "") -> None:
        self.findings.append(Finding(severity, code, message, hint))


@dataclass
class _Arg:
    tokens: list = field(default_factory=list)
    kw: bool = False


@dataclass
class _Frame:
    name: str | None
    start: int
    open_tok: Token
    args: list = field(default_factory=lambda: [_Arg()])


def tokenize(src: str) -> tuple[list[Token], list[tuple[int, str]]]:
    tokens, bad, pos = [], [], 0
    while pos < len(src):
        m = TOKEN_RE.match(src, pos)
        if not m:
            bad.append((pos, src[pos]))
            pos += 1
            continue
        if m.lastgroup != "ws":
            tokens.append(Token(m.lastgroup, m.group(), m.start(), m.end()))
        pos = m.end()
    return tokens, bad


def _is_literal(tokens: list[Token]) -> Token | None:
    if len(tokens) == 1 and tokens[0].kind == "num":
        return tokens[0]
    if len(tokens) == 2 and tokens[0].text in "+-" and tokens[1].kind == "num":
        return tokens[1]
    return None


def lint(expression: str, operators: dict | None = None, fields: dict | None = None,
         max_free_params: int = 4) -> LintResult:
    ops, flds = operators or {}, fields or {}
    res = LintResult(expression=expression or "")
    src = expression or ""
    if not src.strip():
        res.add("ERROR", "empty", "Expression is empty.")
        return res

    tokens, bad = tokenize(src)
    for pos, ch in bad:
        res.add("ERROR", "bad_char", f"Unexpected character {ch!r} at position {pos}.")
    if bad:
        return res

    stack: list[_Frame] = []
    calls: list[dict] = []
    ids: list[Token] = []
    nums: list[Token] = []
    local_vars: set[str] = set()
    pending_assign: str | None = None
    expecting, stmt_start, stmt_has = True, True, False
    prev: Token | None = None
    max_depth = 0
    n = len(tokens)

    def add_tok(t: Token) -> None:
        if stack:
            stack[-1].args[-1].tokens.append(t)

    def need_operand_slot(t: Token) -> None:
        if not expecting:
            res.add("ERROR", "missing_operator",
                    f"Missing operator before '{t.text}' at position {t.start}.")

    i = 0
    while i < n:
        t = tokens[i]
        nxt = tokens[i + 1] if i + 1 < n else None
        stmt_has = True

        if t.kind == "id":
            if not stack and stmt_start and nxt and nxt.text == "=":
                pending_assign = t.text
                prev, i, expecting, stmt_start = nxt, i + 2, True, False
                continue
            if stack and stack[-1].name and expecting and prev and prev.text in ("(", ",") \
                    and nxt and nxt.text == "=":
                stack[-1].args[-1].kw = True
                prev, i, expecting = nxt, i + 2, True
                continue
            if nxt and nxt.text == "(":
                need_operand_slot(t)
                add_tok(Token("sub", "", t.start, t.start))
                stack.append(_Frame(t.text, t.start, nxt))
                max_depth = max(max_depth, len(stack))
                prev, i, expecting, stmt_start = nxt, i + 2, True, False
                continue
            need_operand_slot(t)
            ids.append(t)
            add_tok(t)
            expecting = False
        elif t.kind in ("num", "str"):
            need_operand_slot(t)
            if t.kind == "num":
                nums.append(t)
            add_tok(t)
            expecting = False
        elif t.text == "(":
            need_operand_slot(t)
            add_tok(Token("sub", "", t.start, t.start))
            stack.append(_Frame(None, t.start, t))
            max_depth = max(max_depth, len(stack))
            expecting = True
        elif t.text == ")":
            if not stack:
                res.add("ERROR", "unbalanced", f"Unmatched ')' at position {t.start}.")
            else:
                fr = stack[-1]
                zero_arg = prev is fr.open_tok
                if expecting and not (zero_arg and fr.name):
                    res.add("ERROR", "missing_operand",
                            f"Missing operand before ')' at position {t.start}.")
                stack.pop()
                if fr.name:
                    args = [] if (zero_arg and len(fr.args) == 1) else fr.args
                    pos_args = [a for a in args if not a.kw]
                    last = pos_args[-1] if pos_args else None
                    calls.append(dict(name=fr.name, start=fr.start, positional=len(pos_args),
                                      kwargs=len([a for a in args if a.kw]),
                                      last=_is_literal(last.tokens) if last else None))
            expecting = False
        elif t.text == ",":
            if not stack or not stack[-1].name:
                res.add("ERROR", "stray_comma", f"Comma outside a function call at position {t.start}.")
            else:
                if expecting:
                    res.add("ERROR", "empty_arg", f"Empty argument before ',' at position {t.start}.")
                stack[-1].args.append(_Arg())
            expecting = True
        elif t.text == ";":
            if stack:
                res.add("ERROR", "unbalanced", f"';' inside parentheses at position {t.start}.")
            elif expecting and stmt_has and prev is not None and prev.text != ";":
                res.add("ERROR", "incomplete", f"Incomplete statement before ';' at position {t.start}.")
            if pending_assign:
                local_vars.add(pending_assign)
                pending_assign = None
            expecting, stmt_start = True, True
        elif t.text in BINARY_OPS or t.text in UNARY_OPS or t.text == "=":
            if t.text == "=":
                res.add("ERROR", "bad_assign", f"Unexpected '=' at position {t.start}.",
                        "Assignments are only recognised as `name = expression;` at statement start. "
                        "Use `==` to compare.")
                expecting = True
            elif expecting:
                if t.text in UNARY_OPS:
                    add_tok(t)
                else:
                    res.add("ERROR", "missing_operand",
                            f"Operator '{t.text}' at position {t.start} has no left operand.")
            else:
                add_tok(t)
                expecting = True
        if t.text != ";":
            stmt_start = False
        prev = t
        i += 1

    for fr in stack:
        res.add("ERROR", "unbalanced", f"Unclosed '(' opened at position {fr.open_tok.start}.")
    if expecting and tokens and not stmt_start and not stack:
        res.add("ERROR", "incomplete", "Expression ends with an operator or incomplete term.")
    if pending_assign:
        local_vars.add(pending_assign)

    res.depth = max_depth
    res.operators = sorted({c["name"] for c in calls})
    res.fields = sorted({t.text for t in ids if t.text not in local_vars and t.text not in CONSTANTS})
    res.free_params = len([t for t in nums if float(t.text) not in (0.0, 1.0)])

    for c in calls:
        if c["name"].startswith("ts_") and c["last"] is not None:
            tk = c["last"]
            res.lookbacks.append(Lookback(c["name"], float(tk.text), tk.start, tk.end))

    if not res.ok:
        return res

    # ------------------------------------------------------------- registry checks
    all_verified = True
    for name in res.operators:
        row = ops.get(name)
        if row is None:
            all_verified = False
            res.add("WARNING", "operator_not_in_registry",
                    f"Operator `{name}` is NOT in your registry.",
                    "Confirm it in the official operator documentation. Do not assume it exists.")
            continue
        if row.get("status") != "VERIFIED":
            all_verified = False
            res.add("INFO", "operator_unverified", f"Operator `{name}` is UNVERIFIED in your registry.",
                    "Check its syntax in the official docs, then mark it VERIFIED in the Knowledge Centre.")
        lo, hi = row.get("min_args"), row.get("max_args")
        for c in (c for c in calls if c["name"] == name):
            if c["kwargs"]:
                continue
            bad_n = (lo is not None and c["positional"] < lo) or (hi is not None and c["positional"] > hi)
            if bad_n:
                exp = f"{lo}" if lo == hi else f"{lo}-{hi if hi is not None else '...'}"
                sev = "ERROR" if row.get("status") == "VERIFIED" else "WARNING"
                res.add(sev, "arity", f"`{name}` called with {c['positional']} argument(s); "
                        f"registry expects {exp}.",
                        "Registry arity is " + ("from verified docs." if sev == "ERROR"
                                                else "UNVERIFIED - check the official signature."))
                break

    for name in res.fields:
        row = flds.get(name)
        if row is None:
            all_verified = False
            res.add("WARNING", "field_not_in_registry", f"Identifier `{name}` is NOT in your field registry.",
                    "If it is a data field, confirm it in the data catalogue; if it is a typo, fix it. "
                    "Do not assume it exists.")
        elif row.get("status") != "VERIFIED":
            all_verified = False
            res.add("INFO", "field_unverified", f"Field `{name}` is UNVERIFIED in your registry.",
                    "Confirm the definition, coverage and delay in the data catalogue.")
    res.fully_verified = all_verified and res.ok

    # ------------------------------------------------------------- research-rule heuristics
    for lb in res.lookbacks:
        if lb.value != int(lb.value):
            res.add("WARNING", "lookback_fraction", f"{lb.operator} lookback {lb.value} is not an integer.")
        elif lb.operator not in ("ts_delay", "ts_delta") and lb.value < 2:
            res.add("INFO", "lookback_tiny", f"{lb.operator} window of {int(lb.value)} is degenerate for a "
                    "rolling statistic.")
        elif lb.value > 504:
            res.add("INFO", "lookback_long", f"{lb.operator} window of {int(lb.value)} bars exceeds ~2 years; "
                    "check history coverage and turnover.")
    if res.free_params > max_free_params:
        res.add("WARNING", "overparameterized", f"{res.free_params} numeric parameters (> {max_free_params}).",
                "Rule 10: expressions with many free parameters are easier to overfit.")
    ops_set = set(res.operators)
    if not (ops_set & CROSS_SECTIONAL):
        res.add("INFO", "no_cross_section", "No cross-sectional normalisation (rank/zscore/group_*/scale).",
                "Rule 3: raw levels carry regime-dependent scale; consider ranking unless the field is "
                "already normalised.")
    if "/" in src and "ts_std" in src and "max(" not in src:
        res.add("WARNING", "div_by_std", "Division with ts_std and no max() floor detected.",
                "Rule 9: floor the denominator, e.g. max(ts_std(x, N), 0.0001).")
    elif "/" in src:
        res.add("INFO", "division", "Expression divides; make sure the denominator cannot be zero or NaN.")
    if "log" in ops_set and "abs" not in ops_set:
        res.add("INFO", "log_domain", "log() needs positive input; check the argument cannot be <= 0.")
    for name in res.fields:
        row = flds.get(name) or {}
        if (row.get("sparse") or "").lower() == "yes" and "fill_nan" not in ops_set:
            res.add("WARNING", "sparse_unhandled", f"Field `{name}` is marked sparse but there is no fill_nan.",
                    "Rule 8: handle sparse fields explicitly and record the imputation choice.")
        if (row.get("category") or "").lower() == "fundamental" and "ts_delay" not in ops_set:
            res.add("INFO", "pit_check", f"`{name}` is fundamental: confirm point-in-time availability.",
                    "Rule 6: consider a conservative reporting lag.")
    if res.depth > 6:
        res.add("INFO", "deep_nesting", f"Nesting depth {res.depth}; deep expressions are hard to debug.")
    stripped = re.sub(r"\s+", "", src)
    if re.fullmatch(r"-?(rank|zscore)\([A-Za-z_][A-Za-z0-9_]*\)", stripped) or \
            re.fullmatch(r"-?[A-Za-z_][A-Za-z0-9_]*", stripped):
        res.add("INFO", "near_identity", "Expression is a near-identity transform of a single field.",
                "Likely highly correlated with every other alpha built on this field.")
    return res


def scale_lookbacks(expression: str, factor: float, result: LintResult) -> str:
    """Return the expression with every ts_* literal lookback multiplied by `factor` (min 2)."""
    out = expression
    for lb in sorted(result.lookbacks, key=lambda x: x.start, reverse=True):
        if lb.operator in ("ts_delay",):
            continue
        new = max(2, int(round(lb.value * factor)))
        out = out[: lb.start] + str(new) + out[lb.end:]
    return out
