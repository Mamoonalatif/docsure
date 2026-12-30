"""Turn OCR segments into reading-order lines."""

from dataclasses import dataclass
from statistics import median


@dataclass
class Line:
    text: str
    conf: float
    y: float  # vertical position, 0 (top) to 1 (bottom)


def to_lines(words: list[dict]) -> list[Line]:
    """words: [{"text", "conf", "box": [x0, y0, x1, y1]}]"""
    if not words:
        return []
    height = median(w["box"][3] - w["box"][1] for w in words) or 1
    bottom = max(w["box"][3] for w in words) or 1
    groups: list[list[dict]] = []
    def centre(w):
        return (w["box"][1] + w["box"][3]) / 2
    for w in sorted(words, key=centre):
        if groups and centre(w) - sum(map(centre, groups[-1])) / len(groups[-1]) < 0.6 * height:
            groups[-1].append(w)
        else:
            groups.append([w])
    lines = []
    for g in groups:
        g.sort(key=lambda w: w["box"][0])
        lines.append(
            Line(
                " ".join(w["text"] for w in g),
                min(w["conf"] for w in g),
                sum(map(centre, g)) / len(g) / bottom,
            )
        )
    return lines
