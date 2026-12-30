"""From OCR readings to field values plus the features that say how far to trust them."""

import numpy as np

from .extract import candidates, item_sum, keyword_extract
from .layout import to_lines
from .model import Trees
from .solve import FIELDS, Solution, identity, items_match, solve

SCORED = ("total", "subtotal", "tax")
GROUPS = {
    "confidence": ["p_total", "p_subtotal", "p_tax", "ocr_conf"],
    "agreement": ["views_agree", "keyword_agrees_total", "keyword_agrees_all", "margin"],
    "arithmetic": ["identity_ok", "identity_fail", "items_ok", "items_fail", "repaired"],
}
NAMES = [n for g in GROUPS.values() for n in g]


def train_ranker(records: list[dict]) -> dict[str, Trees]:
    """Extractor B: one classifier per field over amount candidates, labelled by value matching."""
    xs, labels = [], {f: [] for f in FIELDS}
    for r in records:
        for words in r["views"].values():
            for c in candidates(to_lines(words)):
                xs.append(c.features)
                for f in FIELDS:
                    labels[f].append(int(r["truth"][f] == c.value))
    x = np.array(xs)
    return {f: Trees.fit(x, np.array(labels[f])) for f in FIELDS}


def field_probs(cands, ranker) -> tuple[dict, dict]:
    probs: dict[str, dict[float, float]] = {f: {} for f in FIELDS}
    confs: dict[float, float] = {}
    if cands:
        x = np.array([c.features for c in cands])
        for f in FIELDS:
            for c, p in zip(cands, ranker[f].prob(x), strict=False):
                probs[f][c.value] = max(probs[f].get(c.value, 0.0), float(p))
        for c in cands:
            confs[c.value] = max(confs.get(c.value, 0.0), c.conf)
    return probs, confs


def ocr_confidence(values: dict, confs: dict) -> float:
    return min((confs.get(v, 0.5) for f, v in values.items() if f in SCORED and v is not None), default=0.0)


def read_document(views: dict[str, list[dict]], ranker: dict[str, Trees], repair: bool = True) -> dict:
    per_view = {}
    for name, words in views.items():
        lines = to_lines(words)
        probs, confs = field_probs(candidates(lines), ranker)
        per_view[name] = (lines, probs, confs, item_sum(lines))

    merged: dict[str, dict[float, float]] = {f: {} for f in FIELDS}
    confs: dict[float, float] = {}
    for _, probs, view_confs, _ in per_view.values():
        for f in FIELDS:
            for v, p in probs[f].items():
                merged[f][v] = merged[f].get(v, 0.0) + p / len(per_view)
        for v, c in view_confs.items():
            confs[v] = max(confs.get(v, 0.0), c)

    all_items = [v[3] for v in per_view.values() if v[3] is not None]
    items = all_items[0] if all_items else None
    best: Solution = solve(merged, items, repair)
    alone = [solve(p, i, repair).values for _, p, _, i in per_view.values()]
    keyword = keyword_extract(per_view["plain"][0])
    ident, matched = identity(best.values), items_match(best.values, items)
    features = {
        "p_total": best.probs["total"],
        "p_subtotal": best.probs["subtotal"],
        "p_tax": best.probs["tax"],
        "ocr_conf": ocr_confidence(best.values, confs),
        "views_agree": float(all(a[f] == b[f] for f in SCORED for a in alone for b in alone)),
        "keyword_agrees_total": float(keyword["total"] == best.values["total"]),
        "keyword_agrees_all": float(all(keyword[f] == best.values[f] for f in SCORED)),
        "margin": min(best.margin, 10.0) / 10,
        "identity_ok": float(ident is True),
        "identity_fail": float(ident is False),
        "items_ok": float(matched is True),
        "items_fail": float(matched is False),
        "repaired": float(best.repaired),
    }
    return {"values": best.values, "features": features, "identity": ident, "items": matched}


def single_reading(views: dict[str, list[dict]], ranker: dict[str, Trees]) -> dict:
    """What a plain system does: one OCR pass, one extractor, no repair. Used by both baselines."""
    lines = to_lines(views["plain"])
    probs, confs = field_probs(candidates(lines), ranker)
    items = item_sum(lines)
    best = solve(probs, items, repair=False)
    present = [best.probs[f] for f in SCORED if best.values[f] is not None]
    ident, matched = identity(best.values), items_match(best.values, items)
    return {
        "values": best.values,
        "confidence": min(present, default=0.0) * ocr_confidence(best.values, confs),
        "arithmetic": float(ident is True or (ident is None and matched is True)),
    }


def is_wrong(values: dict, truth: dict) -> bool:
    """A document is wrong if total, subtotal or tax differs, including invented or missed fields."""
    return any((values[f] or None) != (truth[f] or None) for f in SCORED)
