"""Generate a labelled synthetic price history.

Each item sits near a base price with tiny daily noise, and has scripted sale
events (a deep discount for a few days, then recovery). The gold alerts are
derived from the *sale schedule and thresholds* — never by running the detector —
so the eval is an independent check.

One item (Monitor-D) has only a shallow near-miss dip that clears neither
threshold: its gold is empty, so the eval also tests that the watcher does not
over-fire.
"""

from __future__ import annotations

import random
from dataclasses import dataclass

from pricewatch.model import Alert, Series, Watch

N_DAYS = 60
NOISE = 0.003  # +/-0.3% daily; far too small to cross any threshold on its own
SALE_LEN = 3


@dataclass(frozen=True)
class ItemSpec:
    watch: Watch
    base: float
    sales: tuple[tuple[int, float], ...]  # (start_day, discount_factor)


SPECS: tuple[ItemSpec, ...] = (
    ItemSpec(Watch("GPU-A", target=850, pct_drop=0.15), 1000.0, ((20, 0.80), (42, 0.78))),
    ItemSpec(Watch("Laptop-B", target=1200, pct_drop=0.15), 1500.0, ((15, 0.79),)),
    ItemSpec(Watch("Phone-C", target=650, pct_drop=0.15), 800.0, ((30, 0.78), (50, 0.81))),
    # near-miss: dips to 0.906*base (290 vs target 280, ~9% drop) — must NOT alert.
    ItemSpec(Watch("Monitor-D", target=280, pct_drop=0.15), 320.0, ((25, 0.906),)),
)


def _series_for(spec: ItemSpec, seed: int) -> Series:
    rng = random.Random(seed)
    prices = [spec.base * (1 + rng.uniform(-NOISE, NOISE)) for _ in range(N_DAYS)]
    for start, disc in spec.sales:
        for d in range(start, min(start + SALE_LEN, N_DAYS)):
            prices[d] = spec.base * disc * (1 + rng.uniform(-NOISE, NOISE))
    return Series(item=spec.watch.item, prices=tuple(prices))


def _gold_for(spec: ItemSpec) -> list[Alert]:
    gold: list[Alert] = []
    for start, disc in spec.sales:
        price = spec.base * disc
        if price <= spec.watch.target:
            gold.append(Alert(start, spec.watch.item, "below_target", price))
        if price <= spec.base * (1 - spec.watch.pct_drop):
            gold.append(Alert(start, spec.watch.item, "pct_drop", price))
    return gold


def make_history(seed: int = 0) -> tuple[list[tuple[Series, Watch]], list[Alert]]:
    """Return (series+watch per item, gold alerts across all items)."""
    feeds: list[tuple[Series, Watch]] = []
    gold: list[Alert] = []
    for i, spec in enumerate(SPECS):
        feeds.append((_series_for(spec, seed + i), spec.watch))
        gold.extend(_gold_for(spec))
    return feeds, gold
