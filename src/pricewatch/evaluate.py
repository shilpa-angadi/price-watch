"""Score detected alerts against gold: precision, recall, F1 on alert events."""

from __future__ import annotations

from dataclasses import dataclass

from pricewatch.data import make_history
from pricewatch.model import Alert
from pricewatch.watch import scan


@dataclass(frozen=True)
class EvalReport:
    tp: int
    fp: int
    fn: int
    detected: tuple[Alert, ...]
    gold: tuple[Alert, ...]

    @property
    def precision(self) -> float:
        d = self.tp + self.fp
        return self.tp / d if d else 1.0

    @property
    def recall(self) -> float:
        d = self.tp + self.fn
        return self.tp / d if d else 1.0

    @property
    def f1(self) -> float:
        p, r = self.precision, self.recall
        return 2 * p * r / (p + r) if (p + r) else 0.0


def run_eval(seed: int = 0) -> EvalReport:
    feeds, gold = make_history(seed)
    detected: list[Alert] = []
    for series, watch in feeds:
        detected.extend(scan(series, watch))

    gold_keys = {a.key() for a in gold}
    det_keys = {a.key() for a in detected}
    tp = len(gold_keys & det_keys)
    fp = len(det_keys - gold_keys)
    fn = len(gold_keys - det_keys)
    return EvalReport(tp=tp, fp=fp, fn=fn, detected=tuple(detected), gold=tuple(gold))
