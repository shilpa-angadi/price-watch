# Results — price-drop detection on a labelled synthetic history

**Detector:** `pricewatch.watch.scan` (edge-triggered, deduplicated). **Data:** 4 items × 60 days with
scripted sales from `pricewatch.data`; gold alerts derived from the sale schedule, not from the
detector. **Measured with** `uv run pricewatch eval`; deterministic.

| metric | value |
|--------|-------|
| true alerts | 10 |
| precision (no false alarms) | 1.000 (0 false alarms) |
| recall (real alerts caught) | 1.000 (0 missed) |
| F1 | 1.000 |

Alerts: GPU-A (2 sales), Laptop-B (1), Phone-C (2) each fire one `below_target` + one `pct_drop` =
10 total. **Monitor-D** dips only to 0.906×base (above its target, under a 15% drop) → zero alerts,
which is correct and keeps precision honest.

## How to read this

Synthetic, scripted sales with tiny noise: 1.0 precision/recall shows the crossing and dedup logic is
correct, not that noisy real feeds are easy. The near-miss item is the precision test (the watcher
must stay silent); the deep sales are the recall test; multi-day sales test dedup (one ping, not three).

## Gate

`pricewatch eval --check` fails below 1.0 precision or 1.0 recall. Current: PASS (0 false alarms, 0 missed).
