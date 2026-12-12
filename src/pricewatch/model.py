"""Core types: a price series, a watch config, and an alert."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

AlertKind = Literal["below_target", "pct_drop"]


@dataclass(frozen=True)
class Series:
    item: str
    prices: tuple[float, ...]  # one price per day, index == day


@dataclass(frozen=True)
class Watch:
    item: str
    target: float  # below_target fires when price crosses down to <= target
    pct_drop: float  # pct_drop fires when price is this far below the trailing peak (0.15 == 15%)
    window: int = 10  # trailing-peak lookback, in days


@dataclass(frozen=True)
class Alert:
    day: int
    item: str
    kind: AlertKind
    price: float

    def key(self) -> tuple[int, str, str]:
        return (self.day, self.item, self.kind)
