"""Local web app: upload a receipt, fix the ones DocSure is unsure about."""

import base64
import io
from html import escape
from pathlib import Path
from typing import Annotated

from fastapi import FastAPI, File, HTTPException, Request, UploadFile
from fastapi.responses import HTMLResponse, RedirectResponse
from PIL import Image

from .amounts import parse_amount
from .predict import load_model, read_image
from .solve import FIELDS
from .store import Store
from .ui import frame, stat

MAX_BYTES = 10 * 1024 * 1024
TONES = {"auto-approved": "ok", "needs review": "warn", "reviewed": ""}
CSS = """
.drop{border:2px dashed var(--line);text-align:center;padding:1.5rem}
.doc{display:grid;grid-template-columns:11rem 1fr;gap:1rem}
.doc img{width:100%;max-height:14rem;object-fit:contain;background:#fff;
  border:1px solid var(--line);border-radius:.5rem}
.meter{width:9rem;height:.45rem;background:var(--line);border-radius:99px;overflow:hidden}
.meter i{display:block;height:100%;background:var(--accent)}
.fields{display:grid;grid-template-columns:repeat(auto-fit,minmax(8rem,1fr));gap:.6rem;margin:.75rem 0}
.fields label{font-size:.75rem;color:var(--muted);text-transform:uppercase}.fields input{width:100%}
@media (max-width:36rem){.doc{grid-template-columns:1fr}}
"""


def shown(value: float | None) -> str:
    return "" if value is None else format(value, ",.0f") if value == int(value) else format(value, "g")


def thumbnail(image: Image.Image) -> str:
    small = image.convert("RGB")
    small.thumbnail((360, 480))
    buffer = io.BytesIO()
    small.save(buffer, "JPEG", quality=80)
    return "data:image/jpeg;base64," + base64.b64encode(buffer.getvalue()).decode()


def card(d: dict) -> str:
    inputs = "".join(f'<label>{f}<input name="{f}" value="{shown(d["fields"][f])}"></label>' for f in FIELDS)
    notes = "".join(f"<div class='note warn'>{escape(n)}</div>" for n in d["notes"])
    if not d["notes"]:
        notes = "<div class='note ok'>Readings agree and the arithmetic checks out</div>"
    preview = f'<img src="{d["preview"]}" alt="receipt">' if d.get("preview") else "<div></div>"
    return (
        f"<section class='card doc'>{preview}<div><div class=row><b>{escape(d['name'])}</b>"
        f"<span class='badge {TONES[d['status']]}'>{d['status']}</span>"
        f"<span class='muted right'>trust {d['score']:.2f}</span>"
        f"<span class=meter><i style='width:{d['score']:.0%}'></i></span></div>{notes}"
        f'<form method="post" action="/review/{d["id"]}"><div class=fields>{inputs}</div>'
        "<button>Confirm</button></form></div></section>"
    )


def page(docs: list[dict], show: str = "") -> str:
    count = {status: sum(d["status"] == status for d in docs) for status in TONES}
    stats = stat(len(docs), "receipts read") + "".join(stat(n, s, TONES[s]) for s, n in count.items())
    cards = "".join(card(d) for d in docs if not show or d["status"] == show)
    cards = cards or "<div class='card empty'>Nothing here yet.</div>"
    nav = "<a href='/'>All</a><a href='/?show=needs+review'>Review queue</a>"
    body = (
        f"<div class=stats>{stats}</div><h2>Add a receipt</h2>"
        '<form class="card drop" method="post" action="/upload" enctype="multipart/form-data">'
        '<input type="file" name="file" accept="image/*" required> <button>Read receipt</button>'
        "<div class=muted>PNG or JPEG, up to 10 MB. It stays on this computer.</div></form>"
        f"<h2>Receipts</h2>{cards}"
    )
    return frame(body, nav=nav, extra_css=CSS)


def create_app(db: Path = Path("docsure.sqlite"), model: dict | None = None, reader=read_image) -> FastAPI:
    app = FastAPI(title="DocSure")
    store = Store(db)
    model = model if model is not None else load_model()

    @app.get("/", response_class=HTMLResponse)
    def home(show: str = ""):
        return page(store.all(), show)

    @app.post("/upload")
    def upload(file: Annotated[UploadFile, File()]):
        blob = file.file.read(MAX_BYTES + 1)
        if len(blob) > MAX_BYTES:
            raise HTTPException(413, "file too large")
        try:
            image = Image.open(io.BytesIO(blob))
            image.load()
        except Exception as error:  # Pillow raises many types on bad input
            raise HTTPException(400, "not a readable image") from error
        result = reader(image, model) | {"preview": thumbnail(image)}
        store.add(file.filename or "upload", result)
        return RedirectResponse("/", status_code=303)

    @app.post("/review/{doc_id}")
    async def review(doc_id: int, request: Request):
        form = await request.form()
        fields = {}
        for f in FIELDS:
            raw = str(form.get(f, "")).strip()
            fields[f] = parse_amount(raw) if raw else None
            if raw and fields[f] is None:
                raise HTTPException(422, f"{f} is not a number")
        if not store.confirm(doc_id, fields):
            raise HTTPException(404, "no such document")
        return RedirectResponse("/", status_code=303)

    return app
