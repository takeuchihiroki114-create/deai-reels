# Team A: mean reversion. Result: one real-looking but thin edge; win >70% reachable only at low frequency
Costs are round trip. D = design 2010-19, V = validation 2020-01..2025-06. Data: dt/research only, via lib. SEALED and dt/data were not opened.

## Finalists (finalist.py, `trades(variant)`, frozen): "capitulation gap" long
Yesterday closed in the bottom 20% of its range, then today's open is 2 ATR(20) or more below the previous close (but not more than 12% below: limit-down risk).
Buy the opening auction, max 5/day. Take profit 0.8 ATR (variant 1) / 0.6 ATR (variant 2, also needs RSI2<20). Otherwise sell at the close. No stop.

| | n | win | breakeven win | avg bp | day bp | PF | t_day |
|---|---|---|---|---|---|---|---|
| v1 D 0.10% | 326 | 73.9 | 60.8 | +56 | +52 | 1.83 | 3.61 |
| v1 V 0.10% | 314 | 66.6 | 57.8 | +36 | +34 | 1.46 | 2.13 |
| v1 V 0.20% | 314 | 65.6 | 59.2 | +26 | +24 | 1.31 | 1.50 |
| v2 D 0.10% | 211 | 80.6 | 72.8 | +37 | +41 | 1.55 | 2.33 |
| v2 V 0.10% | 156 | 77.6 | 68.1 | +40 | +38 | 1.62 | 1.66 |
| v2 V 0.20% | 156 | 76.3 | 69.0 | +30 | +28 | 1.45 | 1.23 |

v2 is the only one above 70% in both halves. About 24 trades/yr (v1 about 42).

## Why it is not proven
- **Validation is not clean.** About 1,700 configurations were tried and I saw D and V side by side while choosing (the clv filter, the RSI2 filter, TP sizes, the 12% floor). A t of 3.6 does not survive a Bonferroni correction for that count. SEALED is the only clean test.
- **Recent period is weak.** Hourly check on 2023-12-27..2025-06: v1 n=102, win 64.7, -1 bp. v2 n=54, win 74.1, +11 bp, t 0.06. 2024 lost: -69 / -67 bp per trade.
- **It needs the opening auction fill.** 09:00 hourly bar open is about the same as the auction (v2 +9 bp). At the 10:00 open v1 is -21 bp and v2 +1 bp. Most take-profits hit in the first hour.
- **Order feasibility.** The -2 ATR condition can be a limit-on-open order (yori-sashi), so no lookahead there. The 12% floor and the top-5 choice among all gappers need the pre-open indicative quote. Before the open there are about 75 (v1) / 35 (v2) candidates a day. Blindly placing only 5-20 orders gives v2 V of +10 to +40 bp with t <= 0.3 (measured without the floor).
- **Limit-down.** Without the floor, assuming an unsold limit-down close is exited at the next open cuts v1 V from +43 to +4 bp and v2 V from +39 to -10 bp. With the floor the same stress changes little (v1 V +33, v2 V +40). TSE limits are approximated on split-adjusted prices.
- **Tail and clustering.** Worst days -10.7% (D) and -11.8% (V) average per trade; 2011-03-15 and 2024-08-05 are among the worst. Capping matters: uncapped v1 (no floor) V is -20 bp because of mass-signal days.
- **Survivorship.** Delisted names are missing. This flatters any crash-buying rule; size unknown.
- Prices are not dividend-adjusted, so a few gaps are ex-dividend days. Not removed.

## What supports it
- Neighbours are positive in both halves: clv .1/.2/.3 x gap 1.5/1.75/2/2.5 ATR x TP .5-1.0 ATR (clv .2/gap 1.5/TP .5 is -4 day bp in V, the weakest area is gap 1.5).
- Control: same gap but yesterday closed in the upper half of its range: -2 bp D, -10 bp V (no floor, 0.8 ATR).
- 864-config grid: D/V rank correlation of average return 0.46. But of 391 configs with D win>=70 and profit, only 203 repeated that in V.

## Frontier (cap 5/day, no floor, clv<.2, gap<=-2 ATR, 0.10%), D | V
| TP | win | avg bp |
|---|---|---|
| 0.5 ATR | 75 / 74 | +22 / +22 |
| 0.6 ATR | 74 / 72 | +36 / +35 |
| 0.8 ATR | 71 / 66 | +58 / +43 |
| 1.0 ATR | 66 / 62 | +52 / +52 |

More trades means less edge: gap 1.5 ATR gives 69/yr D, 112/yr V, but V at TP 0.8 ATR is 61% win, +25 bp, t 0.7.
Machine-learning ceiling (gradient boosting, walk-forward, top 5/day): trading daily, V +7 bp with 49% win (no TP). Pickier threshold .002 with TP 2%: V 64% win, +26 bp, about 240/yr. No 70%+ rule with frequent trades and a solid edge was found.

## Failed
- Plain gap-down (1 ATR, no other filter): V about zero or negative. Relative-to-market gap: decile scan on D only, weaker than the combination. Sector-peer gap: NOT tested (no sector data; market median only).
- Yesterday's fall alone (open-to-close <= -1 ATR) with gap 1 ATR, TP 2%: D 69% win, +50 bp; V 53%, -61 bp uncapped. Clear failure out of sample.
- Up-trend filter (60-day return > 0): best on D (up to 80% win), about zero on V. Overfit.
- Resting day limits below previous close, exit at close: win 39-60%. Day-average edge on D (t up to 5-6), mostly gone in V per trade. With daily bars TP on these is path-ambiguous: conservative bound loses at TP <=1%, optimistic bound looks superb (96% win), so do not trust the latter. I did not resolve these paths on hourly bars.
- Tight stops hurt: a 1 ATR stop takes v1 without floor to 54% win, 0 bp in V (stop-first assumption). In the short hourly sample 3-5% stops helped slightly; not adopted.
- Market panic (futures -2%/-3%, US -2%, VIX jumps, decliners >90%): signs differ between D and V or n is 11-60 days. Weekday and month-end: every bucket negative after cost. ETF 1321 dip buying: negative.
- Shorts were not researched.

## Files
feat.py (features; run first), s1-s13 (experiments), ml.py, grid_loo.csv, finalist.py.
