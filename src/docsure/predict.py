"""Read one receipt image with the shipped model."""

import json
from pathlib import Path

import numpy as np

from .model import Logistic, Trees
from .pipeline import read_document

MODEL_PATH = Path(__file__).with_name("model.json")


def load_model(path: Path = MODEL_PATH) -> dict:
    if not path.exists():
        raise SystemExit(f"no model at {path}; run `docsure eval --save-model` first")
    m = json.loads(path.read_text(encoding="utf-8"))
    m["ranker"] = {f: Trees.load(d) for f, d in m["ranker"].items()}
    m["scorer"] = Logistic.load(m["scorer"])
    return m


def decide(views: dict, model: dict) -> dict:
    doc = read_document(views, model["ranker"])
    score = float(model["scorer"].prob(np.array([doc["features"][n] for n in model["features"]])))
    approved = model["threshold"] is not None and score >= model["threshold"]
    reasons = []
    if doc["identity"] is False:  # a hard rule: a total that does not add up is never auto-approved
        approved = False
        reasons.append("subtotal + tax + service - discount does not equal the total")
    if doc["identity"] is None:
        reasons.append("no subtotal found, so the total cannot be checked")
    if doc["items"] is False:
        reasons.append("line items do not add up")
    if not doc["features"]["views_agree"]:
        reasons.append("two OCR readings disagree")
    if doc["features"]["repaired"]:
        reasons.append("a digit was repaired using the arithmetic")
    if doc["values"]["total"] is None:
        approved = False
        reasons.append("no total found")
    return {"fields": doc["values"], "score": score, "auto_approved": bool(approved), "notes": reasons}


def read_image(image, model: dict) -> dict:
    from . import ocr

    return decide({v: ocr.read(image, v) for v in ocr.VIEWS}, model)
