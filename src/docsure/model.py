"""Logistic regression stored as plain JSON weights (no pickle)."""

from dataclasses import dataclass

import numpy as np
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.linear_model import LogisticRegression


@dataclass
class Logistic:
    weights: np.ndarray
    bias: float

    @classmethod
    def fit(cls, x: np.ndarray, y: np.ndarray, c: float = 1.0) -> "Logistic":
        if len(set(y.tolist())) < 2:  # degenerate split: predict the only class seen
            return cls(np.zeros(x.shape[1]), 10.0 if y[0] else -10.0)
        m = LogisticRegression(C=c, max_iter=5000).fit(x, y)
        return cls(m.coef_[0], float(m.intercept_[0]))

    def prob(self, x: np.ndarray) -> np.ndarray:
        return 1 / (1 + np.exp(-(x @ self.weights + self.bias)))

    def dump(self) -> dict:
        return {"weights": self.weights.tolist(), "bias": self.bias}

    @classmethod
    def load(cls, d: dict) -> "Logistic":
        return cls(np.array(d["weights"]), d["bias"])


@dataclass
class Trees:
    """Gradient-boosted trees, also stored as plain JSON."""

    base: float
    rate: float
    trees: list  # each: {"feature", "threshold", "left", "right", "value"} arrays

    @classmethod
    def fit(cls, x: np.ndarray, y: np.ndarray, n: int = 200, rate: float = 0.05) -> "Trees":
        if len(set(y.tolist())) < 2:
            return cls(10.0 if y[0] else -10.0, rate, [])
        m = GradientBoostingClassifier(n_estimators=n, learning_rate=rate, max_depth=3, random_state=0).fit(
            x, y
        )
        trees = [
            {
                "feature": t.feature.tolist(),
                "threshold": t.threshold.tolist(),
                "left": t.children_left.tolist(),
                "right": t.children_right.tolist(),
                "value": t.value[:, 0, 0].tolist(),
            }
            for t in (e.tree_ for e in m.estimators_[:, 0])
        ]
        prior = y.mean()
        return cls(float(np.log(prior / (1 - prior))), rate, trees)

    def prob(self, x: np.ndarray) -> np.ndarray:
        x = np.asarray(x, dtype=np.float32)  # sklearn splits on float32
        raw = np.full(len(x), self.base)
        for t in self.trees:
            feature, left, right = np.array(t["feature"]), np.array(t["left"]), np.array(t["right"])
            threshold, node = np.array(t["threshold"]), np.zeros(len(x), dtype=int)
            while (inner := left[node] >= 0).any():
                rows = np.flatnonzero(inner)
                at = node[rows]
                node[rows] = np.where(x[rows, feature[at]] <= threshold[at], left[at], right[at])
            raw += self.rate * np.array(t["value"])[node]
        return 1 / (1 + np.exp(-raw))

    def dump(self) -> dict:
        return {"base": self.base, "rate": self.rate, "trees": self.trees}

    @classmethod
    def load(cls, d: dict) -> "Trees":
        return cls(d["base"], d["rate"], d["trees"])
