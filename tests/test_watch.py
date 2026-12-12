"""Detector behaviour: edge-triggering, dedup, re-arm, and silence on near-misses."""

from __future__ import annotations

from pricewatch.data import SPECS, _series_for
from pricewatch.model import Series, Watch
from pricewatch.watch import scan


def _counts(series: Series, watch: Watch) -> dict[str, int]:
    out: dict[str, int] = {}
    for a in scan(series, watch):
        out[a.kind] = out.get(a.kind, 0) + 1
    return out


def test_three_day_sale_fires_once_per_kind() -> None:
    prices = tuple([100.0] * 10 + [80.0, 80.0, 80.0] + [100.0] * 10)
    counts = _counts(Series("X", prices), Watch("X", target=85, pct_drop=0.15))
    assert counts == {"below_target": 1, "pct_drop": 1}


def test_two_separate_sales_fire_twice() -> None:
    prices = tuple([100.0] * 5 + [80.0, 80.0] + [100.0] * 10 + [80.0, 80.0] + [100.0] * 5)
    counts = _counts(Series("X", prices), Watch("X", target=85, pct_drop=0.15))
    assert counts == {"below_target": 2, "pct_drop": 2}


def test_near_miss_is_silent() -> None:
    # Monitor-D only dips to 0.906*base: above target, under 15% drop -> no alert.
    monitor = next(s for s in SPECS if s.watch.item == "Monitor-D")
    assert scan(_series_for(monitor, 3), monitor.watch) == []


def test_shallow_dip_above_target_does_not_fire_below_target() -> None:
    prices = tuple([100.0] * 10 + [90.0] + [100.0] * 5)  # 10% dip, target 85
    counts = _counts(Series("X", prices), Watch("X", target=85, pct_drop=0.15))
    assert counts.get("below_target", 0) == 0  # 90 > 85
