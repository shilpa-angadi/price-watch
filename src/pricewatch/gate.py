"""The gate: catch every real alert, raise no false ones."""

from __future__ import annotations

from dataclasses import dataclass

from pricewatch.evaluate import EvalReport

MIN_PRECISION = 1.0
MIN_RECALL = 1.0


@dataclass(frozen=True)
class GateResult:
    passed: bool
    reason: str


def check_gate(
    report: EvalReport, *, min_precision: float = MIN_PRECISION, min_recall: float = MIN_RECALL
) -> GateResult:
    passed = report.precision >= min_precision and report.recall >= min_recall
    reason = (
        f"precision {report.precision:.3f} (false alarms {report.fp}), "
        f"recall {report.recall:.3f} (missed {report.fn}), f1 {report.f1:.3f} "
        f"[{report.tp} true alerts]"
    )
    return GateResult(passed=passed, reason=reason)
