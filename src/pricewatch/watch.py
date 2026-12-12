"""The detector: scan a price series and emit deduplicated alerts.

Both alert kinds are *edge-triggered*: they fire on the day the condition first
becomes true and then stay silent until it clears (the price recovers above the
target / back near its trailing peak), so a three-day sale yields one alert, not
three. This is the behaviour a useful price watcher needs — one ping per event.
"""

from __future__ import annotations

from pricewatch.model import Alert, Series, Watch


def scan(series: Series, watch: Watch) -> list[Alert]:
    prices = series.prices
    alerts: list[Alert] = []

    # below_target: fire on the downward crossing; re-arm once price is above target again.
    armed = True
    for day, price in enumerate(prices):
        if armed and price <= watch.target:
            alerts.append(Alert(day, series.item, "below_target", price))
            armed = False
        elif not armed and price > watch.target:
            armed = True

    # pct_drop: fire when price falls >= pct below the trailing peak of the prior `window`
    # days; re-arm once it is no longer that far below.
    armed = True
    for day, price in enumerate(prices):
        lo = max(0, day - watch.window)
        prior = prices[lo:day]
        peak = max(prior) if prior else price
        dropped = peak > 0 and price <= peak * (1 - watch.pct_drop)
        if armed and dropped:
            alerts.append(Alert(day, series.item, "pct_drop", price))
            armed = False
        elif not armed and not dropped:
            armed = True

    return sorted(alerts, key=lambda a: (a.day, a.kind))
