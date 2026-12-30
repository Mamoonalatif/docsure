"""Two independent field extractors over OCR lines: keyword rules and a learned ranker."""

import re
from dataclasses import dataclass

import numpy as np

from .amounts import find_amounts
from .layout import Line

FIELDS = ("total", "subtotal", "tax", "service", "discount")
KEYWORDS = {
    "total": r"total|ttl|jumlah|amount|due|tagihan",
    "subtotal": r"sub\s*-?\s*t[o0]|subtl|sbtl",
    "tax": r"tax|pb\s?[1i]|ppn|pajak|vat|p\.?b\.?1",
    "service": r"serv|srv|svc|s\.\s?charge",
    "discount": r"dis[ck]|diskon|hemat|voucher",
}
OTHER = {"cash": r"cash|tunai|bayar|debit|credit|card|bca", "change": r"change|kembali", "qty": r"qty|item"}
_PATTERNS = {k: re.compile(v, re.IGNORECASE) for k, v in {**KEYWORDS, **OTHER}.items()}


@dataclass
class Candidate:
    value: float
    conf: float
    features: np.ndarray


def has(name: str, text: str) -> bool:
    return bool(_PATTERNS[name].search(text))


def candidates(lines: list[Line]) -> list[Candidate]:
    """Every amount on the receipt, described by its context."""
    found = [
        (i, v, pos, len(vals))
        for i, ln in enumerate(lines)
        for vals in [find_amounts(ln.text)]
        for pos, v in enumerate(vals)
    ]
    if not found:
        return []
    values = [v for _, v, _, _ in found]
    biggest = max(values)
    picked = keyword_extract(lines)
    items = item_sum(lines)
    present = set(values)
    sums = {a + b for i, a in enumerate(values) for b in values[i + 1 :]}
    first_label = next(
        (i for i, ln in enumerate(lines) if has("total", ln.text) or has("subtotal", ln.text)), len(lines)
    )
    out = []
    for i, v, pos, n in found:
        line = lines[i]
        prev = lines[i - 1].text if i else ""
        prev_is_label = bool(prev) and not find_amounts(prev)
        f = [float(has(k, line.text)) for k in _PATTERNS]
        f += [float(prev_is_label and has(k, prev)) for k in _PATTERNS]
        f += [
            float(has("total", line.text) and not has("subtotal", line.text) and not has("qty", line.text)),
            line.y,
            float(pos == n - 1),
            line.conf,
            v / biggest,
            float(v == biggest),
            min(values.count(v), 4) / 4,
            np.log10(v) / 9,
            i / len(lines),
        ]
        nxt = lines[i + 1].text if i + 1 < len(lines) else ""
        f += [float(picked[k] == v) for k in FIELDS]
        f += [float(has(k, nxt) and not find_amounts(nxt)) for k in FIELDS]
        f += [
            float(items == v),
            float(v in sums),
            float(any(v + o in present for o in values)),
            float(i >= first_label),
            sum(o > v for o in values) / len(values),
            v / items if items and v <= 2 * items else 0.0,
        ]
        out.append(Candidate(v, line.conf, np.array(f, dtype=float)))
    return out


def keyword_extract(lines: list[Line]) -> dict[str, float | None]:
    """Extractor A: the last amount on (or just below) the last line naming the field."""
    result: dict[str, float | None] = dict.fromkeys(FIELDS)
    for i, line in enumerate(lines):
        for field in FIELDS:
            if not has(field, line.text):
                continue
            if field == "total" and (
                has("subtotal", line.text)
                or has("qty", line.text)
                or has("discount", line.text)
                or has("tax", line.text)
            ):
                continue
            vals = find_amounts(line.text)
            if not vals and i + 1 < len(lines):
                vals = find_amounts(lines[i + 1].text)
            if vals:
                result[field] = vals[-1]
    return result


def item_sum(lines: list[Line]) -> float | None:
    """Sum of the right-most amount on each line above the first totals line."""
    prices = []
    for line in lines:
        if any(has(k, line.text) for k in ("total", "subtotal", "tax")) and not has("qty", line.text):
            break
        vals = find_amounts(line.text)
        if vals:
            prices.append(-vals[-1] if has("discount", line.text) else vals[-1])
    else:
        return None  # no totals line found, so the item block has no known end
    return sum(prices) if prices else None
