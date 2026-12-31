"""Repeated-split evaluation of the accept/review decision, with baselines and ablations."""

import hashlib
import json
from pathlib import Path

import numpy as np

from .calibrate import aurc, crc_threshold, selective_threshold
from .model import Logistic
from .pipeline import GROUPS, NAMES, is_wrong, read_document, single_reading, train_ranker

ALPHAS = (0.05, 0.10, 0.20)
DELTA = 0.1
# method -> (uses repaired multi-view reading?, feature names for a fitted scorer or None, repair on?)
METHODS = {
    "baseline: model confidence": ("confidence",),
    "baseline: arithmetic check only": ("arithmetic",),
    "docsure (full)": ("fitted", NAMES, True),
    "ablation: no joint solving": ("fitted", NAMES, False),
    "ablation: no agreement": ("fitted", GROUPS["confidence"] + GROUPS["arithmetic"], True),
    "ablation: no arithmetic features": ("fitted", GROUPS["confidence"] + GROUPS["agreement"], True),
    "ablation: no mismatch rule": ("fitted", NAMES, True),
}
# DocSure and its other ablations never auto-approve a receipt whose total does not add up.
NO_RULE = "ablation: no mismatch rule"


def blocked_for(method: str, prep: dict) -> np.ndarray:
    """Receipts the hard rule sends to review whatever their score. Baselines do not use the rule."""
    spec = METHODS[method]
    if spec[0] != "fitted" or method == NO_RULE:
        return np.zeros(len(prep["full"]), dtype=bool)
    return np.array([d["identity"] is False for d in prep["full" if spec[2] else "norep"]])


def thresholds(scores, wrong, blocked, alpha: float) -> dict[str, float]:
    """Calibrate with the rule in place: a blocked receipt is never approved, so it cannot slip through."""
    return {
        # error AMONG approved receipts: only approvable ones can be in that set
        "ltt": selective_threshold(scores[~blocked], wrong[~blocked], alpha, DELTA),
        # share of ALL receipts that are approved and wrong: blocked ones stay in the count with zero loss
        "crc": crc_threshold(scores, wrong & ~blocked, alpha),
    }


def split_ranker_pool(records: list[dict], ranker_size: int) -> tuple[list[dict], list[dict]]:
    """The extractor's training receipts come from the train split only and are never evaluated on."""
    order = sorted(records, key=lambda r: (r["split"] != "train", hashlib.sha1(r["id"].encode()).hexdigest()))
    return order[:ranker_size], order[ranker_size:]


def prepare(pool: list[dict], ranker: dict) -> dict:
    """Run every method's reading once; only the splits change between repeats."""
    full = [read_document(r["views"], ranker, True) for r in pool]
    norep = [read_document(r["views"], ranker, False) for r in pool]
    single = [single_reading(r["views"], ranker) for r in pool]
    truth = [r["truth"] for r in pool]
    def wrong(docs):
        return np.array([is_wrong(d["values"], t) for d, t in zip(docs, truth, strict=False)])
    return {
        "full": full,
        "norep": norep,
        "single": single,
        "wrong": {"full": wrong(full), "norep": wrong(norep), "single": wrong(single)},
    }


def matrix(docs: list[dict], names: list[str]) -> np.ndarray:
    return np.array([[d["features"][n] for n in names] for d in docs])


def scores_for(method: str, prep: dict, fit: np.ndarray) -> tuple[np.ndarray, np.ndarray, Logistic | None]:
    spec = METHODS[method]
    if spec[0] != "fitted":
        return np.array([d[spec[0]] for d in prep["single"]]), prep["wrong"]["single"], None
    key = "full" if spec[2] else "norep"
    x, wrong = matrix(prep[key], spec[1]), prep["wrong"][key]
    scorer = Logistic.fit(x[fit], (~wrong[fit]).astype(int))
    return scorer.prob(x), wrong, scorer


def one_split(prep: dict, n: int, seed: int) -> dict:
    order = np.random.default_rng(seed).permutation(n)
    fit, cal, test = np.split(order, [int(0.3 * n), int(0.65 * n)])
    out = {}
    for method in METHODS:
        scores, wrong, _ = scores_for(method, prep, fit)
        blocked = blocked_for(method, prep)
        s, w, b = scores[test], wrong[test], blocked[test]
        # for ranking, blocked receipts go to the back of the queue
        row = {"accuracy": float(1 - w.mean()), "aurc": aurc(np.where(b, -1.0, s), w)}
        for alpha in ALPHAS:
            for name, threshold in thresholds(scores[cal], wrong[cal], blocked[cal], alpha).items():
                approved = (s >= threshold) & ~b
                k = f"{name}@{alpha}"
                row[k + " coverage"] = float(approved.mean())
                row[k + " joint"] = float((approved & w).mean())
                row[k + " error"] = float(w[approved].mean()) if approved.any() else None
        out[method] = row
    return out


def summarise(runs: list[dict]) -> dict:
    summary = {}
    for method in METHODS:
        row = {}
        for key in runs[0][method]:
            vals = [r[method][key] for r in runs if r[method][key] is not None]
            row[key] = {
                "mean": float(np.mean(vals)) if vals else None,
                "std": float(np.std(vals)) if vals else None,
                "runs": len(vals),
            }
        # how often the guarantee's target was exceeded on held-out data
        for alpha in ALPHAS:
            errs = [r[method][f"ltt@{alpha} error"] for r in runs]
            row[f"ltt@{alpha} violations"] = sum(e is not None and e > alpha for e in errs)
        summary[method] = row
    base = [r["baseline: model confidence"]["aurc"] for r in runs]
    for method in METHODS:
        diff = np.array([b - r[method]["aurc"] for b, r in zip(base, runs, strict=False)])
        summary[method]["aurc gain over confidence"] = {
            "mean": float(diff.mean()),
            "std": float(diff.std()),
            "wins": int((diff > 0).sum()),
        }
    return summary


def table(result: dict) -> str:
    def cell(row, key):
        m = row[key]["mean"]
        return "n/a" if m is None else f"{m:.3f} ± {row[key]['std']:.3f}"

    n = result["meta"]
    lines = [
        (
            f"Extractor trained on {n['ranker']} receipts; {n['pool']} others split {n['seeds']} times "
            "into fit 30% / calibrate 35% / test 35%."
        ),
        "",
        "| method | document accuracy | AURC (lower is better) |",
        "|---|---|---|",
    ]
    for method, row in result["methods"].items():
        lines.append(f"| {method} | {cell(row, 'accuracy')} | {cell(row, 'aurc')} |")
    for alpha in ALPHAS:
        lines += [
            "",
            f"Target error among auto-approved <= {alpha:.0%} (Learn-then-Test, delta={DELTA}):",
            "",
            "| method | share auto-approved | error among approved | runs approving any | runs over target |",
            "|---|---|---|---|---|",
        ]
        for method, row in result["methods"].items():
            lines.append(
                f"| {method} | {cell(row, f'ltt@{alpha} coverage')} | {cell(row, f'ltt@{alpha} error')} "
                f"| {row[f'ltt@{alpha} error']['runs']}/{n['seeds']} "
                f"| {row[f'ltt@{alpha} violations']}/{n['seeds']} |"
            )
        lines += [
            "",
            f"Target wrong-and-approved share of all documents <= {alpha:.0%} (conformal risk control):",
            "",
            "| method | share auto-approved | wrong and approved |",
            "|---|---|---|",
        ]
        for method, row in result["methods"].items():
            lines.append(
                f"| {method} | {cell(row, f'crc@{alpha} coverage')} | {cell(row, f'crc@{alpha} joint')} |"
            )
    return "\n".join(lines) + "\n"


def run(
    records: list[dict], out: Path, seeds: int = 20, ranker_size: int = 500, save_model: Path | None = None
) -> dict:
    ranker_set, pool = split_ranker_pool(records, ranker_size)
    ranker = train_ranker(ranker_set)
    prep = prepare(pool, ranker)
    runs = [one_split(prep, len(pool), seed) for seed in range(seeds)]
    repaired = [i for i, d in enumerate(prep["full"]) if d["features"]["repaired"]]
    result = {
        "meta": {"records": len(records), "ranker": len(ranker_set), "pool": len(pool), "seeds": seeds},
        "repair": {
            "documents with a repaired digit": len(repaired),
            "repaired and correct": int(sum(not prep["wrong"]["full"][i] for i in repaired)),
            "fixed by joint solving": int((prep["wrong"]["norep"] & ~prep["wrong"]["full"]).sum()),
            "broken by joint solving": int((~prep["wrong"]["norep"] & prep["wrong"]["full"]).sum()),
        },
        "methods": summarise(runs),
    }
    out.mkdir(parents=True, exist_ok=True)
    (out / "results.json").write_text(json.dumps(result, indent=1), encoding="utf-8")
    (out / "results.md").write_text(
        table(result) + "\nRepair: " + json.dumps(result["repair"]) + "\n", encoding="utf-8"
    )
    if save_model:
        order = np.random.default_rng(0).permutation(len(pool))
        fit, cal = order[: len(pool) // 2], order[len(pool) // 2 :]
        scores, wrong, scorer = scores_for("docsure (full)", prep, fit)
        blocked = blocked_for("docsure (full)", prep)
        threshold = thresholds(scores[cal], wrong[cal], blocked[cal], 0.10)["ltt"]
        save_model.write_text(
            json.dumps(
                {
                    "ranker": {f: m.dump() for f, m in ranker.items()},
                    "scorer": scorer.dump(),
                    "features": NAMES,
                    "threshold": threshold if np.isfinite(threshold) else None,
                    "alpha": 0.10,
                    "delta": DELTA,
                }
            ),
            encoding="utf-8",
        )
    return result
