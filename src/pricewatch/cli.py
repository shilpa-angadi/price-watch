"""Command line: show alerts for the synthetic feed, or run the eval."""

from __future__ import annotations

import sys

import typer

from pricewatch.data import make_history
from pricewatch.evaluate import run_eval
from pricewatch.gate import check_gate
from pricewatch.watch import scan

app = typer.Typer(add_completion=False, help="A keyless price-drop monitor over a price history.")


@app.callback()
def main() -> None:
    """Below-target and percent-drop-from-peak alerts with dedup."""


@app.command()
def watch(seed: int = 0) -> None:
    """Scan the synthetic feed and print every alert."""
    feeds, _ = make_history(seed)
    any_alert = False
    for series, w in feeds:
        for a in scan(series, w):
            any_alert = True
            typer.echo(f"day {a.day:>2}  {a.item:<10} {a.kind:<12} ${a.price:,.2f}")
    if not any_alert:
        typer.echo("no alerts")


@app.command()
def eval(check: bool = False, seed: int = 0) -> None:
    """Score detected alerts against gold on the labelled synthetic history."""
    report = run_eval(seed)
    gate = check_gate(report)
    typer.echo(gate.reason)
    if check:
        typer.echo(f"GATE: {'PASS' if gate.passed else 'FAIL'}")
        if not gate.passed:
            sys.exit(1)


if __name__ == "__main__":
    app()
