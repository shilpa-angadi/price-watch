# Changelog

2026-12-12 | initial build | keyless price-drop monitor: below_target and pct_drop-from-peak alerts, edge-triggered with re-arm dedup (one ping per multi-day sale). Labelled synthetic history (4 items/60 days): precision 1.000, recall 1.000, f1 1.000 over 10 true alerts; near-miss item (Monitor-D) correctly silent. CI: lint / test (3.12+3.13) / eval / attribution / secrets.
