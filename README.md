# price-watch

[![CI](https://github.com/shilpa-angadi/price-watch/actions/workflows/ci.yml/badge.svg)](https://github.com/shilpa-angadi/price-watch/actions/workflows/ci.yml) [![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

A **keyless** price-drop monitor. It scans a price history and raises two kinds of alert —
**below a target price** and a **percent drop from the recent peak** — each *edge-triggered* and
deduplicated, so a multi-day sale pings you once, not every day. Measured on a **labelled synthetic
price history** so detection is a number, not a claim. No network, no API keys, deterministic.

## Demo

<img src="assets/demo.svg" alt="price-watch demo" width="720">

```console
$ uv run pricewatch watch
day 20  GPU-A      below_target $801.51
day 20  GPU-A      pct_drop     $801.51
day 42  GPU-A      below_target $780.48
day 42  GPU-A      pct_drop     $780.48
day 15  Laptop-B   below_target $1,182.68
day 15  Laptop-B   pct_drop     $1,182.68
day 30  Phone-C    below_target $624.84
day 30  Phone-C    pct_drop     $624.84
day 50  Phone-C    below_target $647.32
day 50  Phone-C    pct_drop     $647.32
```

Edge-triggered price alerts across a synthetic feed (below-target and drop-from-peak).


## The two alerts

| kind | fires when | re-arms when |
|------|-----------|--------------|
| `below_target` | price crosses down to ≤ your target | price goes back above target |
| `pct_drop` | price is ≥ *pct* below the peak of the prior *window* days | price recovers near the peak |

Edge-triggering is the whole point: without it a three-day sale would fire three identical alerts.
The detector fires on the day the condition first becomes true and stays silent until it clears.

## Results

Synthetic history of 4 items over 60 days with scripted sales, measured by `uv run pricewatch eval`:

| metric | value |
|--------|-------|
| true alerts | 10 |
| **precision** (no false alarms) | **1.000** (0 false alarms) |
| **recall** (real alerts caught) | **1.000** (0 missed) |
| F1 | 1.000 |

The gold alerts are derived from the **sale schedule**, not by running the detector, so the eval is an
independent check. One item (**Monitor-D**) has only a shallow near-miss dip that clears neither
threshold — its gold is empty, so the eval also proves the watcher **does not over-fire** (precision),
not just that it catches drops (recall).

## Run it

```bash
uv sync
uv run pricewatch watch          # scan the synthetic feed, print every alert
uv run pricewatch eval --check   # the CI gate: precision & recall must be 1.0
```

## Scope and honesty

- **Synthetic feed.** The history is generated here with tiny noise and scripted sales, so 1.0
  precision/recall means the detector's **crossing and dedup logic is correct**, not that real feeds
  are easy. On a noisy real feed, thresholds trade precision against recall and need tuning.
- **Keyless by design.** No scraper and no store API — plugging in a real feed (a retailer API, a
  scraper) is the obvious extension and is deliberately out of scope here.
- **Two alert kinds only.** Back-in-stock, price-history percentiles, and per-user targets are not
  covered.
