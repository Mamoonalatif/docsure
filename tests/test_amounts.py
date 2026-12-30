import pytest

from docsure.amounts import find_amounts, parse_amount
from docsure.layout import to_lines
from docsure.ocr import straighten


@pytest.mark.parametrize(
    "text,value",
    [
        ("45.000", 45000),
        ("45,000", 45000),
        ("Rp 1.234.567", 1234567),
        ("12,50", 12.5),
        ("1,234.00", 1234),
        ("-5.000", -5000),
        ("abc", None),
        ("", None),
    ],
)
def test_parse(text, value):
    assert parse_amount(text) == value


def test_find_skips_quantities_dates_and_long_numbers():
    assert find_amounts("2x Latte 12/03/2019 14:05 Rp.50,000") == [50000]
    assert find_amounts("TEL 081234567890 disc 10%") == []
    assert find_amounts("TOTAL:25.000") == [25000]
    assert find_amounts("TOTAL25.000") == [25000]


def test_tilted_receipt_still_groups_into_lines():
    slope = 0.08
    def quad(x, y, w):
        return [
            (x, y + slope * x),
            (x + w, y + slope * (x + w)),
            (x + w, y + 14 + slope * (x + w)),
            (x, y + 14 + slope * x),
        ]
    boxes = straighten([quad(0, 0, 100), quad(400, 0, 60), quad(0, 30, 100), quad(400, 30, 60)])
    words = [
        {"text": t, "conf": 1.0, "box": b} for t, b in zip(["SUBTOTAL", "5,000", "TOTAL", "5,500"], boxes,
                        strict=True)
    ]
    assert [line.text for line in to_lines(words)] == ["SUBTOTAL 5,000", "TOTAL 5,500"]
