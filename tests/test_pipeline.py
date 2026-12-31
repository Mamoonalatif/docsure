import io
import json

from PIL import Image
from synth import receipt

from docsure import evaluate
from docsure.extract import keyword_extract
from docsure.layout import to_lines
from docsure.predict import decide, load_model
from docsure.store import Store


def test_keyword_extractor_reads_a_clean_receipt():
    r = receipt(1)
    got = keyword_extract(to_lines(r["views"]["plain"]))
    assert {k: got[k] for k in ("total", "subtotal", "tax")} == {
        k: r["truth"][k] for k in ("total", "subtotal", "tax")
    }


def test_end_to_end_evaluation_saves_a_usable_model(tmp_path):
    records = [receipt(i) for i in range(200)]
    model_path = tmp_path / "model.json"
    result = evaluate.run(records, tmp_path, seeds=2, ranker_size=60, save_model=model_path)
    assert result["meta"]["pool"] == 140
    assert set(result["methods"]) == set(evaluate.METHODS)
    assert json.loads((tmp_path / "results.json").read_text())["meta"]["seeds"] == 2
    fresh = receipt(999)
    decision = decide(fresh["views"], load_model(model_path))
    assert decision["fields"]["total"] == fresh["truth"]["total"]


def test_total_that_does_not_add_up_is_never_auto_approved(tmp_path):
    model_path = tmp_path / "model.json"
    evaluate.run([receipt(i) for i in range(200)], tmp_path, seeds=2, ranker_size=60, save_model=model_path)
    model = load_model(model_path) | {"threshold": 0.0}  # approve any score, so only the rule can stop it
    assert decide(receipt(999)["views"], model)["auto_approved"]
    bad = receipt(999, total_text="999,000")
    decision = decide(bad["views"], model)
    assert not decision["auto_approved"]
    assert any("does not equal the total" in n for n in decision["notes"])


def test_ranker_receipts_are_never_evaluated():
    records = [receipt(i) for i in range(20)]
    train, pool = evaluate.split_ranker_pool(records, 8)
    assert not {r["id"] for r in train} & {r["id"] for r in pool}


def test_web_upload_and_review(tmp_path):
    from fastapi.testclient import TestClient

    from docsure.web import create_app

    fields = dict.fromkeys(["total", "subtotal", "tax", "service", "discount"])
    def fake(image, model):
        return {"fields": fields, "score": 0.1, "auto_approved": False, "notes": ["<x>"]}
    db = tmp_path / "q.sqlite"
    client = TestClient(create_app(db, model={}, reader=fake))
    buffer = io.BytesIO()
    Image.new("RGB", (10, 10)).save(buffer, "PNG")
    page = client.post("/upload", files={"file": ("<b>.png", buffer.getvalue(), "image/png")})
    assert "needs review" in page.text and "<b>.png" not in page.text and "<x>" not in page.text
    assert client.post("/upload", files={"file": ("a.png", b"junk", "image/png")}).status_code == 400
    assert client.post("/review/1", data={"total": "abc"}).status_code == 422
    assert client.post("/review/99", data={"total": "5"}).status_code == 404
    assert "reviewed" in client.post("/review/1", data={"total": "45.000"}).text
    assert Store(db).all()[0]["fields"]["total"] == 45000


def test_json_trees_match_sklearn():
    import numpy as np
    from sklearn.ensemble import GradientBoostingClassifier

    from docsure.model import Trees

    rng = np.random.default_rng(0)
    x, y = rng.random((300, 5)), rng.random(300) < 0.3
    y |= x[:, 0] > 0.8
    ours = Trees.load(json.loads(json.dumps(Trees.fit(x, y.astype(int), n=20).dump())))
    theirs = GradientBoostingClassifier(n_estimators=20, learning_rate=0.05, max_depth=3, random_state=0)
    assert np.allclose(ours.prob(x), theirs.fit(x, y.astype(int)).predict_proba(x)[:, 1])
