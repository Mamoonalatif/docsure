"""CORD v2 (CC BY 4.0): download, ground truth, and a cache of OCR readings."""

import hashlib
import http.client
import json
import time
import urllib.request
from pathlib import Path

from .amounts import parse_amount

BASE = "https://huggingface.co/datasets/naver-clova-ix/cord-v2/resolve/main/data/"
FILES = [
    "train-00000-of-00004-b4aaeceff1d90ecb.parquet",
    "train-00001-of-00004-7dbbe248962764c5.parquet",
    "train-00002-of-00004-688fe1305a55e5cc.parquet",
    "train-00003-of-00004-2d0cd200555ed7fd.parquet",
    "validation-00000-of-00001-cc3c5779fe22e8ca.parquet",
    "test-00000-of-00001-9c204eb3f4e11791.parquet",
]
TRUTH_KEYS = {
    "total": ("total", "total_price"),
    "subtotal": ("sub_total", "subtotal_price"),
    "tax": ("sub_total", "tax_price"),
    "service": ("sub_total", "service_price"),
    "discount": ("sub_total", "discount_price"),
}


def truth_fields(gt_parse: dict) -> dict[str, float | None]:
    out: dict[str, float | None] = {}
    for field, (group, key) in TRUTH_KEYS.items():
        node = gt_parse.get(group) or {}
        node = node[0] if isinstance(node, list) else node
        raw = node.get(key)
        raw = raw[0] if isinstance(raw, list) else raw
        value = parse_amount(raw) if raw is not None else None
        out[field] = abs(value) if value else None  # zero and absent are the same thing
    return out


def fetch(url: str, target: Path, attempts: int = 200) -> None:
    """Download with resume: slow or flaky connections drop large files part-way."""
    part = target.with_suffix(".part")
    for attempt in range(attempts):
        have = part.stat().st_size if part.exists() else 0
        try:
            request = urllib.request.Request(
                url, headers={"Range": f"bytes={have}-", "User-Agent": "docsure"}
            )
            with urllib.request.urlopen(request, timeout=60) as response:
                resumed = response.status == 206
                total = (have if resumed else 0) + int(response.headers["Content-Length"])
                with part.open("ab" if resumed else "wb") as out:
                    while chunk := response.read(1 << 16):
                        out.write(chunk)
            if part.stat().st_size == total:
                part.replace(target)
                return
        except (OSError, http.client.HTTPException) as error:
            print(f"  retry {attempt + 1}: {error}", flush=True)
            time.sleep(min(30, attempt + 1))
    raise SystemExit(f"could not download {url}")


def download(raw: Path) -> None:
    raw.mkdir(parents=True, exist_ok=True)
    for name in FILES:
        target = raw / name
        if not target.exists() and not (raw.parent / "images" / (name + ".done")).exists():
            print("downloading", name, flush=True)
            fetch(BASE + name, target)
            print("done", name, flush=True)


def unpack(raw: Path, images: Path, delete_raw: bool = False) -> None:
    """Parquet -> one image file and one label file per receipt. The only step that needs pyarrow."""
    import pyarrow.parquet as pq

    images.mkdir(parents=True, exist_ok=True)
    missing = []
    for name in FILES:
        path, done = raw / name, images / (name + ".done")
        if done.exists():
            continue
        if not path.exists():
            missing.append(name)
            continue
        split, shard, i = name.split("-")[0], name.split("-")[1], 0
        with pq.ParquetFile(path) as parquet:
            for batch in parquet.iter_batches(batch_size=16, columns=["image", "ground_truth"]):
                for row in batch.to_pylist():
                    stem = f"{split}-{shard}-{i:04d}"
                    i += 1
                    blob = row["image"]["bytes"]
                    record = {
                        "id": stem,
                        "split": split,
                        "sha256": hashlib.sha256(blob).hexdigest(),
                        "truth": truth_fields(json.loads(row["ground_truth"])["gt_parse"]),
                    }
                    (images / (stem + ".img")).write_bytes(blob)
                    (images / (stem + ".json")).write_text(json.dumps(record), encoding="utf-8")
        print("unpacked", name, i, flush=True)
        done.touch()
        if delete_raw:
            path.unlink()
    if missing:
        print(f"not downloaded yet: {missing}; run `docsure download`, then `docsure unpack` again")


def cache_ocr(images: Path, cache: Path, delete_images: bool = False) -> None:
    """OCR every unpacked receipt in both views. Resumable: finished receipts are skipped."""
    from PIL import Image

    from . import ocr

    cache.mkdir(parents=True, exist_ok=True)
    todo = [p for p in sorted(images.glob("*.json")) if not (cache / p.name).exists()]
    for count, label in enumerate(todo, 1):
        record, path, out = (
            json.loads(label.read_text(encoding="utf-8")),
            label.with_suffix(".img"),
            cache / label.name,
        )
        with Image.open(path) as image:
            record["views"] = {v: ocr.read(image, v) for v in ocr.VIEWS}
        out.with_suffix(".tmp").write_text(json.dumps(record), encoding="utf-8")
        out.with_suffix(".tmp").replace(out)
        if delete_images:
            path.unlink()
        if count % 20 == 0 or count == len(todo):
            print(f"ocr {count}/{len(todo)}", flush=True)


def load_records(cache: Path) -> list[dict]:
    records = [json.loads(p.read_text(encoding="utf-8")) for p in sorted(cache.glob("*.json"))]
    if not records:
        raise SystemExit(f"no cached OCR in {cache}; run `docsure ocr` first")
    seen: set[str] = set()
    unique = []
    for r in records:  # the same photo in two splits would leak between training and testing
        if r["sha256"] not in seen and r["truth"]["total"] is not None:
            seen.add(r["sha256"])
            unique.append(r)
    return unique
