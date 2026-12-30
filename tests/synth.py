"""Tiny synthetic receipts for tests only. No number in the README comes from these."""

import random


def word(text, y, x=0, conf=0.99):
    return {"text": text, "conf": conf, "box": [x, y * 20, x + 100, y * 20 + 14]}


def receipt(seed: int, total_text: str | None = None) -> dict:
    rng = random.Random(seed)
    prices = [rng.randrange(10, 90) * 1000 for _ in range(rng.randint(2, 4))]
    subtotal = sum(prices)
    tax = subtotal // 10
    total = subtotal + tax
    words = [word("CAFE TEST", 0)]
    for i, p in enumerate(prices):
        words += [word(f"item{i}", i + 1), word(f"{p:,}", i + 1, 200)]
    y = len(prices) + 1
    words += [
        word("SUBTOTAL", y),
        word(f"{subtotal:,}", y, 200),
        word("TAX", y + 1),
        word(f"{tax:,}", y + 1, 200),
        word("TOTAL", y + 2),
        word(total_text or f"{total:,}", y + 2, 200),
        word("CASH", y + 3),
        word(f"{(total // 50000 + 1) * 50000:,}", y + 3, 200),
    ]
    return {
        "id": f"synth-{seed}",
        "split": "train",
        "sha256": str(seed),
        "truth": {"total": total, "subtotal": subtotal, "tax": tax, "service": None, "discount": None},
        "views": {"plain": words, "enhanced": words},
    }
