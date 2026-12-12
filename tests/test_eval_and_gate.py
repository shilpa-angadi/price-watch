"""The eval matches gold exactly; the gate rejects misses and false alarms."""

from __future__ import annotations

from pricewatch.evaluate import EvalReport, run_eval
from pricewatch.gate import check_gate


def test_eval_matches_gold() -> None:
    report = run_eval(0)
    assert report.fp == 0
    assert report.fn == 0
    assert report.precision == 1.0
    assert report.recall == 1.0
    assert report.tp == 10


def test_gate_fails_on_a_miss() -> None:
    assert not check_gate(EvalReport(tp=9, fp=0, fn=1, detected=(), gold=())).passed


def test_gate_fails_on_a_false_alarm() -> None:
    result = check_gate(EvalReport(tp=10, fp=1, fn=0, detected=(), gold=()))
    assert not result.passed
    assert "false alarms 1" in result.reason
