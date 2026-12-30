"""Local web app: upload a receipt, fix the ones DocSure is unsure about."""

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

MAX_BYTES = 10 * 1024 * 1024
STYLE = """body{font-family:system-ui;max-width:44rem;margin:2rem auto;padding:0 1rem}
section{border:1px solid #ccc;border-radius:8px;padding:1rem;margin:1rem 0}
label{display:inline-block;margin:.25rem .75rem .25rem 0}input{width:8rem}"""


def shown(value: float | None) -> str:
    return "" if value is None else format(value, "g")


def page(docs: list[dict]) -> str:
    cards = []
    for d in docs:
        inputs = "".join(
            f'<label>{f} <input name="{f}" value="{shown(d["fields"][f])}">'
            "</label>"
            for f in FIELDS
        )
        notes = "".join(f"<li>{escape(n)}</li>" for n in d["notes"])
        cards.append(
            f"<section><b>{escape(d['name'])}</b> — {d['status']} "
            f"(trust score {d['score']:.2f})<ul>{notes}</ul>"
            f'<form method="post" action="/review/{d["id"]}">{inputs}'
            "<button>Confirm</button></form></section>"
        )
    return (
        f"<!doctype html><meta charset=utf-8><title>DocSure</title><style>{STYLE}</style><h1>DocSure</h1>"
        '<form method="post" action="/upload" enctype="multipart/form-data">'
        '<input type="file" name="file" accept="image/*" required style="width:auto"> <button>Read receipt'
        "</button></form>" + "".join(cards)
    )


def create_app(db: Path = Path("docsure.sqlite"), model: dict | None = None, reader=read_image) -> FastAPI:
    app = FastAPI(title="DocSure")
    store = Store(db)
    model = model if model is not None else load_model()

    @app.get("/", response_class=HTMLResponse)
    def home():
        return page(store.all())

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
        store.add(file.filename or "upload", reader(image, model))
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
