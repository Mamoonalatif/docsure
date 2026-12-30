"""RapidOCR (PaddleOCR models on ONNX Runtime, CPU). Two image views give two readings."""

import math
from functools import lru_cache
from statistics import median

import numpy as np
from PIL import Image, ImageFilter, ImageOps

VIEWS = ("plain", "enhanced")


@lru_cache(maxsize=1)
def engine():
    from rapidocr_onnxruntime import RapidOCR

    return RapidOCR()


def prepare(image: Image.Image, view: str) -> Image.Image:
    image = ImageOps.exif_transpose(image).convert("RGB")
    long_side = 1280 if view == "plain" else 1600
    scale = long_side / max(image.size)
    if scale < 1:
        image = image.resize((round(image.width * scale), round(image.height * scale)), Image.LANCZOS)
    if view == "enhanced":
        image = ImageOps.autocontrast(image.convert("L"), cutoff=1).filter(ImageFilter.SHARPEN).convert("RGB")
    return image


def straighten(quads: list) -> list[list[float]]:
    """Rotate all boxes by the typical text angle, so a tilted receipt still groups into lines.

    Each quad is [top-left, top-right, bottom-right, bottom-left]. Returns [x0, y0, x1, y1] boxes.
    """
    angles = [
        math.atan2(q[1][1] - q[0][1], q[1][0] - q[0][0])
        for q in quads
        if math.dist(q[0], q[1]) > 2 * math.dist(q[0], q[3])
    ]  # short boxes give noisy angles
    angle = median(angles) if angles else 0.0
    cos, sin = math.cos(-angle), math.sin(-angle)
    boxes = []
    for q in quads:
        xs = [x * cos - y * sin for x, y in q]
        ys = [x * sin + y * cos for x, y in q]
        boxes.append([min(xs), min(ys), max(xs), max(ys)])
    if boxes:  # keep coordinates non-negative
        left, top = min(b[0] for b in boxes), min(b[1] for b in boxes)
        boxes = [[b[0] - left, b[1] - top, b[2] - left, b[3] - top] for b in boxes]
    return boxes


def read(image: Image.Image, view: str) -> list[dict]:
    result, _ = engine()(np.array(prepare(image, view))[:, :, ::-1])
    result = result or []
    boxes = straighten([[(float(x), float(y)) for x, y in box] for box, _, _ in result])
    return [
        {"text": text, "conf": float(score), "box": box}
        for (_, text, score), box in zip(result, boxes, strict=True)
    ]
