"""Money parsing. Receipts use both '45.000' and '45,000' for forty-five thousand."""

import re

_TOKEN = re.compile(r"(?<![\w.,])(-?\s?(?:\d{1,3}(?:[.,]\s?\d{3})+|\d+)(?:[.,]\d{1,2})?)(?![\w%]|[.,]\d)")


def parse_amount(text: str) -> float | None:
    s = re.sub(r"(?i)rp\.?|idr|\s", "", str(text))
    negative = s.startswith("-") or (s.startswith("(") and s.endswith(")"))
    s = s.strip("()-:@= ")
    if s.endswith((".-", ",-")):
        s = s[:-2]
    if not re.fullmatch(r"\d+(?:[.,]\d+)*", s):
        return None
    decimals = ""
    m = re.fullmatch(r"(.*\d)[.,](\d{1,2})", s)
    if m:  # a final group of 1-2 digits is a decimal part, 3 digits is a thousands group
        s, decimals = m.group(1), m.group(2)
    value = float(re.sub(r"[.,]", "", s) + ("." + decimals if decimals else ""))
    return -value if negative else value


def find_amounts(text: str, minimum: float = 100) -> list[float]:
    """All money-like numbers in a line. Small integers are quantities, so they are skipped."""
    text = re.sub(r"(?i)rp\.?\s*|idr\s*", " ", text)
    text = re.sub(r"\d{1,4}[-/]\d{1,2}[-/]\d{1,4}|\d{1,2}:\d{2}(?::\d{2})?", " ", text)  # dates, times
    text = re.sub(r"(?<=[A-Za-z])(?=\d{1,3}(?:[.,]\d{3})+(?!\d))", " ", text)  # "TOTAL25.000"
    out = []
    for m in _TOKEN.finditer(text):
        v = parse_amount(m.group(1))
        # >9 digits is a phone, tax or card number, not a receipt amount
        if v is not None and minimum <= abs(v) < 1e9:
            out.append(abs(v))
    return out
