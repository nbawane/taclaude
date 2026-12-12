# PARKED: first Bollinger Bands rules (v1)

> **Parked on 2026-12-12.** The strategy tester now uses the video course rules, with the books' rules where the two
> disagree: [`../bbands_spec.md`](../bbands_spec.md). These rules are kept for reference and comparison only.

## Rules

- Bands: 20-day simple moving average ± 2 standard deviations (`config/indicators.yaml`, `bbands`).
- Buy when the close moves back above the lower band (it closed below it the day before).
- Sell when the close moves back below the upper band (it closed above it the day before).
- Signals at the close, orders at the next open, through the shared portfolio engine.

## Why it was parked

It treats every touch of a band as a reversal. Bollinger says tags of the bands "are just that, tags not signals", and
that closes outside the bands are at first continuation signals, not reversal signals
([bollingerbands.com rules](https://www.bollingerbands.com/bollinger-band-rules)). The video course trades the bands
in context instead: after a squeeze, at a W bottom, or with a higher timeframe.

## Where the code still lives

`backtest/strategies.bbands_signals` is still used by the plain-English prompt page (`nl/parse`), the Pine Script
generator (`pine/generator`, `scripts/pine.py`), the older research runner (`backtest/runner`) and their tests. The
config block `bbands` in `config/strategies.yaml` is marked PARKED.
