# Team B: intraday patterns

## Verdict
**No rule met "win >70% net AND positive expectancy" robustly.** Hourly pattern trades have no usable edge after 0.10%.
One real-looking positive edge exists (short a spike during a panic rebound). Its headline win is 70-72%, but that comes from a few crash days; for a 5-trades/day account it is about 59-65%.

## Tried (about 32,700 configurations)
| Step | Configs | Script |
|---|---|---|
| Feature deciles, bars 1-5 | 250 | scan1.py |
| Hourly signal x filter x exit x side | 28,634 | scan2.py |
| Resting order at open +/- x ATR, daily 2010-2025 | 598 | daily1.py |
| Same fades, two-way filters | 2,774 | daily2.py |
| TP/SL grid, hourly | 312 | frontier.py |
| Neighbourhood of finalist, exits, entry variants | ~120 | dig.py, hourly_check.py, extra.py |

## Hourly result: negative
- Covered: ORB break/fresh break/failure, VWAP-proxy deviation, first-hour momentum/reversal, am/pm combinations, lunch gap, last-hour, drop from open, strength vs market, trend, 52w high, prior volume surge; long and short.
- Best decile effects are ~4-6 bp gross against 10 bp cost (lunch reversal 12:30-13:00 bar: t -6.3 in 2024, +0.2 in 2025H1).
- Design vs validation rank correlation of rule day-returns: 0.007. Of 22,954 rules with enough days, 74 had design t>2 (fewer than chance on zero-mean rules, because costs drag them); only 35% of those had positive day-mean in validation.
- Pooled wins above 80% in the scan are single crash days (Aug 2024): the day-mean return there is negative or about 0.
- Any bar-1 long: TP 0.1 ATR/no SL wins 76.0% (breakeven 85.2%), -12.3 bp. Frontier for no-signal entries is about -11 to -15 bp everywhere (design).
- Best hourly high-win cell: short stock >1.5 ATR above market at 10:00, TP 0.35 ATR, no SL: 74.9% (be 63.9), +25.7 bp in 2024; 64.7% (be 69.4), -12.7 bp in 2025H1. Failed.

## Daily result (2010-2025, order sequence exact)
- Breakouts at open +/- x ATR lose, both sides, all x: ORB-style momentum is negative (t -9 to -19 design, except x=0).
- Fades have positive equal-day means but negative pooled means: on days with many fills the whole market is trending against you.
- Long dips after bad days: design wins up to 66%, validation 31-54%. Failed. Survivorship would make it worse.
- Spike shorts after market stress hold up.

## Finalist (finalist.py, frozen)
Prior day: equal-weight universe < M1 and the stock < -3%. Sell-short limit at open + X*ATR20, cover at official close. No stop.
**variant 1**: X=2, M1=-1.5%. **variant 2**: X=1.5, M1=-1.0%.

| variant, period | cost | n | days | win | be_win | avg bp | pf | t_day | cap-5 win / avg bp |
|---|---|---|---|---|---|---|---|---|---|
| 1, 2010-19 | .10 | 432 | 68 | 72.2 | 33.4 | 174.4 | 5.19 | 3.59 | 58.9 / 65.1 |
| 1, 2010-19 | .20 | 432 | 68 | 69.9 | 33.1 | 164.4 | 4.69 | 3.14 | 55.4 / 55.1 |
| 1, 2020-25 | .10 | 361 | 45 | 70.4 | 39.6 | 107.8 | 3.62 | 2.82 | 65.0 / 94.3 |
| 1, 2020-25 | .20 | 361 | 45 | 67.6 | 39.4 | 97.8 | 3.21 | 2.49 | 61.5 / 84.3 |
| 2, 2010-19 | .10 | 1378 | 197 | 60.0 | 38.2 | 75.8 | 2.43 | 2.29 | 56.4 / 42.9 |
| 2, 2010-19 | .20 | 1378 | 197 | 57.0 | 38.2 | 65.8 | 2.15 | 1.79 | 52.9 / 32.9 |
| 2, 2020-25 | .10 | 1064 | 118 | 60.7 | 41.9 | 64.8 | 2.14 | 2.99 | 56.0 / 56.3 |
| 2, 2020-25 | .20 | 1064 | 118 | 58.5 | 42.5 | 54.8 | 1.90 | 2.58 | 52.0 / 46.3 |

cap-5 = average over which 5 of the day's fills you get (weight min(n,5)/n).

### Against it
- **Concentration**: 3 days give 51% / 47% of variant 1's trades. Without them win is 53.8% (be 43.4, +33 bp) in design, 66.8% (be 42.4, +90 bp) in validation. Day-bootstrap 90% CI of pooled win: 59-80%.
- **Validation is not pristine.** Design and validation columns were printed side by side while I picked parameters, and it is the best of thousands. Only SEALED is a clean test.
- Rare: ~7 days/year (variant 1), ~20 (variant 2). SEALED may hold too few days to judge; an empty or tiny sample proves nothing.
- Short only: borrow, reverse stock-loan fees and short restrictions after panics are not modelled. Worst trade -16% (v1), -26% (v2). A 0.5 ATR stop cuts v1's hourly win to 52%.
- Signal uses the auction open only to set a later limit, so no auction-fill problem.

### For it
- Broad plateau: across X=1.5-2.5, M1=-1..-2%, R1=-2..-4%, average is positive in both periods in every cell; day t is weak (<2) in some design cells, mostly M1=-1%.
- Hourly replay 2024-25H1 (v1: 109 fills confirmed of 116, only 14 days): limit fill 72.5%, +168 bp; first 5 fills of each day 73.0%, +190 bp (n=37); short at next bar's open after the touch 78.3%, +182 bp. So not a limit-fill artefact.
- v1 with TP 0.5 ATR, no SL (hourly): 86.2% win, be 57.1, +94 bp, t 1.8. The one >70% frontier point with positive expectancy, but 14 days only, not checkable on daily data, looked at after the fact. Not a finalist.
