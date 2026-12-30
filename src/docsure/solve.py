"""Constraint-aware repair: pick the field values that best explain both the reading and the arithmetic.

total = subtotal + tax + service - discount, and the line items should add up to the subtotal.
"""

import math
from dataclasses import dataclass
from itertools import product

FIELDS = ("total", "subtotal", "tax", "service", "discount")
TOP_K = 4
BONUS = 2.0  # log-odds reward per satisfied equation (hand-set, not tuned on evaluation data)
EDIT_PENALTY = 1.5  # cost of changing a digit the OCR reported
CONFUSIONS = {("0", "8"), ("1", "7"), ("5", "6"), ("3", "8"), ("6", "8"), ("8", "9"), ("0", "6"), ("5", "9")}
CONFUSIONS |= {(b, a) for a, b in CONFUSIONS}


@dataclass
class Solution:
    values: dict
    probs: dict
    score: float
    margin: float  # gap to the best solution with a different total/subtotal/tax
    repaired: bool


def is_near(seen: float, wanted: float) -> bool:
    """True if `wanted` is one plausible OCR mistake away from `seen`."""
    a, b = str(int(seen)), str(int(wanted))
    if len(a) == len(b):
        diff = [(x, y) for x, y in zip(a, b, strict=False) if x != y]
        return len(diff) == 1 and diff[0] in CONFUSIONS
    short, long = sorted((a, b), key=len)
    return len(long) - len(short) == 1 and long == short + "0"


def close(a: float, b: float) -> bool:
    return abs(a - b) <= 1.0


def identity(v: dict) -> bool | None:
    """Does the total equation hold? None when there is nothing to check."""
    if v["total"] is None or v["subtotal"] is None:
        return None
    return close(v["total"], v["subtotal"] + (v["tax"] or 0) + (v["service"] or 0) - (v["discount"] or 0))


def items_match(v: dict, items: float | None) -> bool | None:
    target = v["subtotal"] if v["subtotal"] is not None else v["total"]
    if items is None or target is None:
        return None
    return close(items, target)


def solve(probs: dict[str, dict[float, float]], items: float | None, repair: bool = True) -> Solution:
    """probs[field][value] = probability that `value` is that field."""
    options: dict[str, list[tuple[float | None, float, bool]]] = {}
    for field in FIELDS:
        ranked = sorted(probs.get(field, {}).items(), key=lambda kv: -kv[1])[:TOP_K]
        best = ranked[0][1] if ranked else 0.0
        absent = min(max(1 - best, 0.02), 0.98)
        options[field] = [(v, p, False) for v, p in ranked if p > 0.01] + [(None, absent, False)]

    if not repair:  # independent argmax: the no-repair ablation
        picks = {f: max(o, key=lambda t: t[1]) for f, o in options.items()}
        values = {f: p[0] for f, p in picks.items()}
        return Solution(values, {f: p[1] for f, p in picks.items()}, 0.0, 0.0, False)

    # Repairs: values implied by the equation that are one OCR mistake from something actually read.
    for field in ("total", "subtotal", "tax"):
        others = [options[f][:2] for f in FIELDS if f != field]
        names = [f for f in FIELDS if f != field]
        known = {v for v, _, _ in options[field]}
        for combo in product(*others):
            v = {n: c[0] for n, c in zip(names, combo, strict=False)}
            extra = (v.get("tax") or 0) + (v.get("service") or 0) - (v.get("discount") or 0)
            if field == "total" and v["subtotal"] is not None:
                wanted = v["subtotal"] + extra
            elif field == "subtotal" and v["total"] is not None:
                wanted = v["total"] - extra
            elif field == "tax" and v["total"] is not None and v["subtotal"] is not None:
                wanted = v["total"] - v["subtotal"] - (v["service"] or 0) + (v["discount"] or 0)
            else:
                continue
            if wanted <= 0 or wanted in known:
                continue
            near = [
                p
                for seen, p, edited in options[field]
                if seen is not None and not edited and is_near(seen, wanted)
            ]
            if near:
                options[field].append((wanted, max(near), True))
                known.add(wanted)

    ranked_solutions = []
    for combo in product(*(options[f] for f in FIELDS)):
        values = {f: c[0] for f, c in zip(FIELDS, combo, strict=False)}
        if values["total"] is None and any(c[0] is not None for c in options["total"]):
            continue
        score = sum(math.log(max(p, 1e-6)) for _, p, _ in combo) - EDIT_PENALTY * sum(e for _, _, e in combo)
        score += BONUS * (identity(values) is True) + BONUS * (items_match(values, items) is True)
        ranked_solutions.append((score, combo, values))
    ranked_solutions.sort(key=lambda t: -t[0])
    def head(v):
        return (v["total"], v["subtotal"], v["tax"])

    def margin_of(entry) -> float:
        rival = next((s for s, _, v in ranked_solutions if head(v) != head(entry[2])), entry[0] - 10)
        return max(entry[0] - rival, 0.0)

    chosen = ranked_solutions[0]
    # If two different repairs explain the receipt equally well, the arithmetic cannot say which digit is
    # wrong. Keep what the OCR read and let the failed check send the document to a person.
    if any(c[2] for c in chosen[1]) and margin_of(chosen) < 1e-9:
        chosen = next(e for e in ranked_solutions if not any(c[2] for c in e[1]))
    score, combo, values = chosen
    return Solution(
        values,
        {f: c[1] for f, c in zip(FIELDS, combo, strict=True)},
        score,
        margin_of(chosen),
        any(c[2] for c in combo),
    )
