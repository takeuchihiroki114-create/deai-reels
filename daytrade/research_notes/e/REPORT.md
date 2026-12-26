# Team E: ICT / Smart Money / price action at RR 1:1

## Verdict
**Nothing survived. No concept, filter, or 2-3 way confluence gives net win >70% with positive expectancy at 1:1 in both design and validation in a way that holds up. There is no finalist.py.**
Without filters (1% target, followed), concepts win 29-56% net, mostly within a few points of random entries in the same names at the same clock time. In design all of them lose (-4 to -30bp a trade at 0.10%). In validation the best is +4bp.

## Best honest number (not a finalist)
Fade of three white soldiers: 15m bars, short the next bar open, first 5 signals a day (ties: most liquid), TP 1% / SL 1%.

| | n / days | net win | breakeven win | avg bp | avg R | t_day |
|---|---|---|---|---|---|---|
| first half (D) | 70 / 14 | 68.6% | 52.9% | +27 | +.27 | 3.1 |
| second half (V) | 75 / 15 | 70.7% | 51.1% | +31 | +.31 | 3.3 |
| all, cost 0.10% | 145 / 29 | 69.7% | 52.0% | +29 | +.29 | 4.6 |
| all, cost 0.20% | 145 / 29 | 66.9% | 55.0% | +19 | +.19 | 3.0 |

TP hit in 73% of TP/SL-resolved trades, 27% closed by time. Random shorts on the same day and minute: 51.8% (best of 1,000 draws 62.8%).

Why I reject it:
- I found it by looking at D and V TOGETHER in the top-5 table. Neither half is an untouched validation.
- **The D result is a spike in one parameter.** Candle body threshold .3/.4/**.5**/.6/.7/.9 gives D win 44/54/**69**/57/57/56 (V: 72/73/71/65/60/60).
- **The D result depends on the tie-break.** Random choice among simultaneous signals: D 50-59%, V 64-71%. Taking 20 a day: D 50%, V 61%.
- Same pattern on 5m: D 52%, V 63%. On hourly bars over 18 months: 47% / 44%, -2 / -16bp.
- Closest long test, "first hour up strongly, short the most liquid at 10:00", 18 months: 40-51%, negative in every setting.
- Mirror image (buying three black crows) fails in V: 40%, -25bp.
- 29 sessions in one market phase. Short only; borrow not modelled.
- In its favour: 12 date-shuffled top-5 scans on 15m gave a best min(D t, V t) of 2.13 against 3.1 here. That does not count that I searched three timeframes, or the parameter spike above.

It is frozen in watchlist.py so it can be scored once on unseen 5m sessions. Treat it as a coin with a story until then.

## Method
- Signal on a completed bar, entry at the next bar's open, first signal per symbol, day and side. My outcome engine matches lib.sim exactly on 4,000 sampled entries for each timeframe and 4 settings.
- Hourly: design 2024, validate 2025H1. 5m and 15m: first 15 sessions design, last 15 validate. Daily patterns: 2010-19 / 2020-25H1.
- Each concept: long and short, followed and faded, 4 bias settings (none, with/against MA20, prev close in the right half of its range), all kill zones, 8 distances.
- Control win rate = same symbol, clock time, side and distance on all days of the same split.
- Chance level: the scan is repeated with the days shuffled (one permutation for all symbols), which keeps same-day clustering and destroys any signal.
- Breakeven net win at 1:1 and 0.10% cost: 60% at a 0.5% distance, 55% at 1%, 52.5% at 2%, 51.7% at 3%. Wide distances mostly time out (about 85-90% on hourly at 2%), so win is then close to 45-50%.

## Configurations tried: about 347,000
| step | configs |
|---|---|
| single concepts: h1 50,848; 15m 60,528; 5m 63,792 | 175,168 |
| 2-3 way confluence: h1 20,064; 15m 23,624; 5m 29,032 | 72,720 |
| resting limit entries: h1 21,016; 15m 17,392; 5m 18,176 | 56,584 |
| daily patterns at the open | 11,488 |
| 5 trades/day selection, three timeframes | 30,704 |
| models, neighbourhood checks | about 300 |

## Real scan against shuffled days
| scan | | best D win -> its V win | D and V t>2 | D/V rank corr of bp |
|---|---|---|---|---|
| h1 single | real | 64.1 -> 47.4 | 0 | -0.00 |
| | 5 shuffles | 57.9 to 68.9 | 0 | |
| 15m single | real | 74.2 -> 44.4 | 0 | -0.15 |
| | 5 shuffles | 73.2 to 80.9 | 0 | |
| 5m single | real | 74.2 -> 42.0 | 0 | -0.31 |
| | 5 shuffles | 71.6 to 78.3 | 0 | |
| h1 confluence | real | 74.9 -> 44.4 | 0 | |
| | 3 shuffles | 61.3 to 69.8 | 0 | |
| 15m confluence | real | 77.0 -> 43.7 | 0 | |
| | 3 shuffles | 79.3 to 81.1 | 0-1 | |
| 5m confluence | real | 77.3 -> 47.6 | 0 | |
| | 3 shuffles | 75.7 to 82.5 | 0-6 | |

- 70% design wins are normal luck on 5m/15m: the real scans are no better than shuffled ones. On h1 confluence the real scan does produce more high-win cells than 3 shuffles did, but its 31 cells at 70%+ average only 40% in V.
- **No confluence cell reached 70% in both halves** on any timeframe.
- Shuffled top-5 scans (15m, 12 runs): best min(D win, V win) 61.4 to 68.0, best min(D t, V t) 1.28 to 2.13. Real: 68.6 and 3.1 (the pattern above).

## h1 cells above 60% in both halves are two crash rebounds
FVG retrace faded short at 13:00 below MA20: 62.4 / 62.4% win, +36 / +71bp, but day t 1.8 / -0.4. With price also >0.5 ATR above the open: 66.4 / 69.3%, +45 / +97bp, day t 1.0 / 0.1.
In that version 93 of 220 design trades fall on 2024-08-07 and 59 of 127 validation trades on 2025-04-07. Random shorts at the same minute on the same days won 60 / 68%, so the pattern adds little. This is Team B's panic-rebound short, not ICT.
Limit shorts 1.5 ATR above the open after a gap down (64-67% win, day t about 0) are the same effect.

## Five trades a day
Best h1 design cell: 52.7% -> 45.5% (nothing reached 60% in D or V). 15m: 77.1 -> 50.7%. 5m: 74.7 -> 34.7%.

## Counting confluence, and a model using all flags (top 5/day by score)
- Net number of agreeing concepts, bought in their direction: 15m/5m 27-55% win in D, 36-56% in V. Fading it: up to 64% in D, 33-56% in V.
- Gradient boosting on all flags plus context, walk-forward, V: 15m 29-41% win, 5m 32-47%, h1 42-52% (best +2bp, t 0.2).
- On h1, counting confluence wins 39-44% in V.
- This ranking uses the best scores of the whole day, which is optimistic; it still loses.

## Every concept, one line each
Cells: net win % (control win %) avg net bp, following the signal, no filter, TP=SL=1%, long and short pooled, cost 0.10%. Subtract 10bp for cost 0.20%.
Best cells are chosen on D only (n>=100). TP share, time-exit share, avg R and n are in concepts.csv.

| concept (long side; short = mirror) | h1 D | h1 V | 15m D | 15m V | 5m D | 5m V | best h1 design cell: D win -> V win / V bp | best 5m-15m design cell: D win -> V win / V bp |
|---|---|---|---|---|---|---|---|---|
| **swp_pdl** sweep of prev-day low, close back above | 45(45) -10 | 45(45) -10 | 45(45) -13 | 45(47) -17 | 44(46) -14 | 43(48) -22 | 51 -> 50 / -7 (fade S MA20- 11:00 .5%) | 60 -> 43 / -28 (m5 follow L MA20+ open<=0930 .75A) |
| **swp_pdl_deep** same, at least 0.1 ATR deep | 46(46) -10 | 46(45) -9 | 45(46) -15 | 46(48) -15 | 41(47) -23 | 41(48) -24 | 57 -> 44 / -12 (fade S none 11:00 .25A) | 61 -> 51 / -12 (m15 follow L MA20+ open<=0930 .25A) |
| **reclaim_pdl** bar closed below prev-day low, next closes back above | 37(38) -12 | 44(43) -8 | 45(44) -9 | 49(47) -7 | 46(45) -8 | 46(47) -12 | 51 -> 40 / -16 (fade L MA20+ 12:30 .5%) | 68 -> 30 / -22 (m15 fade S PDcl+ 14:30- .5%) |
| **swp_or1** sweep of opening range (5m:15min, 15m:15min, h1:1h) | 42(42) -12 | 43(44) -12 | 49(47) -6 | 46(48) -13 | 46(47) -12 | 48(48) -10 | 51 -> 48 / -11 (fade S PDcl+ 11:00 .5%) | 64 -> 48 / -11 (m15 follow L PDcl+ 10:30-11:30 .5%) |
| **swp_or2** sweep of opening range (30min / 30min / 2h) | 41(39) -9 | 43(43) -10 | 47(46) -10 | 47(47) -12 | 44(46) -15 | 46(48) -14 | 51 -> 42 / -16 (follow L MA20- 12:30 .5%) | 65 -> 44 / -17 (m5 fade L MA20- 10:30-11:30 .25A) |
| **swp_or3** sweep of opening range (60min / 60min / 3h) | 38(37) -9 | 42(42) -11 | 46(45) -11 | 42(47) -20 | 44(45) -13 | 41(46) -22 | 49 -> 41 / -14 (follow S PDcl+ 13:00 .5%) | 62 -> 58 / -1 (m5 fade L PDcl+ 12:30-13:00 .5%) |
| **reclaim_or2** opening-range breakdown that fails (false break) | 32(31) -9 | 41(40) -8 | 41(45) -17 | 45(46) -13 | 43(45) -14 | 45(47) -13 | 55 -> 46 / -10 (follow S MA20+ 13:00 .5%) | 61 -> 46 / -8 (m15 fade S MA20- 14:30- .5%) |
| **swp_swing** sweep of last 2-2 fractal swing low | 42(42) -11 | 44(44) -10 | 47(45) -9 | 43(46) -15 | 45(45) -11 | 46(46) -13 | 52 -> 44 / -14 (fade S PDcl+ 11:00 .5%) | 62 -> 42 / -18 (m5 follow L PDcl+ 10:30-11:30 .5%) |
| **swp_eqlow** sweep of equal lows (within 0.1 ATR) | 41(42) -12 | 44(44) -9 | 47(45) -8 | 43(45) -16 | 44(44) -10 | 45(45) -14 | 56 -> 38 / -21 (fade S PDcl+ 11:00 .5%) | 62 -> 33 / -41 (m15 follow L MA20+ open<=0930 1%) |
| **swp_wkl** sweep of 5-day low (weekly liquidity) | 44(44) -11 | 46(44) -9 | 43(43) -17 | 43(45) -20 | 44(45) -15 | 43(46) -22 | 55 -> 43 / -15 (fade S PDcl+ 11:00 .5%) | 64 -> 37 / -103 (m5 follow L PDcl+ open<=0930 .5A) |
| **turtle_soup20** new 20-bar low, close back inside | 42(42) -11 | 45(44) -9 | 45(46) -13 | 44(46) -14 | 45(45) -11 | 45(46) -13 | 54 -> 48 / -9 (fade S MA20- 11:00 .5%) | 61 -> 64 / +5 (m15 fade L MA20- 13:05-14:25 .5%) |
| **fvg_mom** fair value gap just formed after displacement | 38(38) -13 | 42(42) -12 | 47(45) -8 | 52(47) -1 | 47(46) -8 | 48(47) -9 | 55 -> 44 / -14 (fade L PDcl+ 12:30 .5%) | 61 -> 49 / -11 (m5 fade L MA20- 10:30-11:30 .5%) |
| **fvg_retrace** FVG retraced and held | 38(38) -11 | 41(43) -15 | 45(45) -11 | 48(47) -8 | 46(45) -10 | 47(47) -10 | 54 -> 47 / -13 (fade S none 11:00 .5%) | 63 -> 44 / -15 (m15 fade L PDcl+ 12:30-13:00 .5%) |
| **ifvg** bearish FVG closed through (inversion) | 40(42) -15 | 42(44) -15 | 44(44) -12 | 50(46) -4 | 46(45) -10 | 47(47) -10 | 56 -> 43 / -16 (fade S MA20- 13:00 1%) | 68 -> 42 / -17 (m15 follow L MA20+ 12:30-13:00 .5%) |
| **ifvg_retest** inversion FVG retested | 40(41) -12 | 45(44) -10 | 43(43) -13 | 46(45) -10 | 45(45) -9 | 47(46) -10 | 53 -> 41 / -24 (fade L MA20+ 11:00 .25A) | 63 -> 32 / -15 (m15 fade S MA20+ 14:30- .5%) |
| **ob_retest** order block retested after structure break | 41(42) -11 | 45(44) -11 | 46(45) -8 | 45(46) -15 | 45(44) -9 | 47(46) -9 | 51 -> 46 / -12 (fade S MA20+ 10:00 .25A) | 63 -> 54 / +11 (m15 follow L MA20- 10:30-11:30 2%) |
| **breaker_retest** failed order block retested from the other side | 41(41) -11 | 44(44) -10 | 42(44) -14 | 47(46) -10 | 44(44) -11 | 46(46) -10 | 52 -> 37 / -16 (follow L PDcl+ 14:00 1%) | 65 -> 37 / -21 (m15 fade L none 12:30-13:00 .5%) |
| **mss_choch** swing-high break against prior down structure (MSS/CHoCH) | 40(42) -13 | 44(44) -12 | 43(44) -13 | 48(45) -8 | 44(45) -11 | 47(47) -9 | 60 -> 43 / -3 (fade L MA20+ 14:00 3%) | 69 -> 29 / -31 (m15 fade L MA20+ 09:35-10:25 .5%) |
| **bos** swing-high break with prior up structure | 42(42) -11 | 42(44) -15 | 44(45) -9 | 51(46) -3 | 44(45) -11 | 50(46) -3 | 57 -> 35 / -28 (follow S MA20+ 14:00 3%) | 69 -> 32 / -25 (m15 fade L PDcl+ 12:30-13:00 .5%) |
| **mss_after_sweep** structure break within 6 bars of a sweep | 40(41) -12 | 43(44) -12 | 45(46) -10 | 49(46) -6 | 44(44) -12 | 47(46) -9 | 54 -> 42 / -27 (fade L PDcl+ 14:00 .75A) | 63 -> 43 / -17 (m5 fade L PDcl+ 09:35-10:25 .5%) |
| **displ** displacement: body >1.5x avg range, close near high | 43(44) -12 | 45(45) -11 | 48(47) -9 | 46(47) -14 | 46(46) -11 | 45(47) -16 | 59 -> 39 / -24 (follow S MA20+ 14:00 .5A) | 74 -> 44 / -33 (m15 fade S MA20- 14:30- .25A) |
| **displ_big** displacement: body >2.5x avg range | 45(45) -13 | 45(45) -11 | 49(47) -7 | 45(47) -18 | 45(47) -14 | 42(47) -22 | 57 -> 53 / +14 (fade S MA20- 11:00 2%) | 68 -> 44 / -16 (m5 follow L MA20- 12:30-13:00 .5%) |
| **discount_rev** up bar in lower 30% of prev-day range (discount) | 40(40) -10 | 44(43) -9 | 45(45) -10 | 46(47) -11 | 46(45) -9 | 45(47) -15 | 53 -> 41 / -18 (fade S PDcl+ 10:00 .5%) | 61 -> 46 / -18 (m15 fade L MA20- 10:30-11:30 .25A) |
| **ote** 62-79% retrace of a leg >=0.6 ATR | 42(42) -11 | 45(44) -10 | 46(46) -11 | 44(46) -17 | 47(47) -9 | 49(47) -10 | 52 -> 45 / -16 (fade S MA20+ 10:00 .25A) | 68 -> 38 / -13 (m15 fade S none 14:30- 1%) |
| **ote_after_mss** OTE after MSS | 41(42) -13 | 46(44) -5 | 44(45) -12 | 45(45) -16 | 49(45) -5 | 50(47) -8 | 53 -> 42 / -19 (fade S MA20+ 10:00 .25A) | 60 -> 69 / +46 (m5 follow S none open<=0930 .5A) |
| **judas30** 0.3 ATR drop below open, then back above open (Judas) | 38(38) -11 | 42(42) -13 | 44(45) -11 | 48(46) -10 | 45(46) -10 | 49(47) -9 | 53 -> 42 / -13 (fade S MA20- 12:30 .25A) | 67 -> 59 / +6 (m15 fade S MA20+ open<=0930 .25A) |
| **judas15** same with 0.15 ATR | 38(39) -11 | 42(43) -11 | 45(46) -10 | 48(47) -9 | 46(46) -10 | 48(48) -10 | 51 -> 42 / -16 (fade S MA20- 12:30 .25A) | 61 -> 40 / -16 (m15 follow L PDcl+ 09:35-10:25 .25A) |
| **po3** power of 3: narrow range, false break down, close above range | 29(25) -10 | 35(40) -15 | 43(44) -9 | 47(46) -9 | 45(44) -7 | 43(46) -14 | 47 -> 37 / -16 (follow L none 14:00 .5%) | 66 -> 33 / -58 (m5 follow L PDcl+ 10:30-11:30 .25A) |
| **smt_strength** SMT: market new low, stock not | 40(40) -10 | 43(43) -11 | 44(47) -14 | 47(45) -12 | 41(47) -20 | 41(48) -24 | 49 -> 48 / -9 (fade S MA20- 13:00 .5%) | 62 -> 52 / -10 (m5 fade L MA20- all .25A) |
| **smt_sweep** SMT: stock sweeps low, market does not | 41(41) -10 | 41(43) -14 | 48(45) -5 | 46(46) -11 | 45(45) -11 | 47(46) -11 | 52 -> 40 / -16 (follow S MA20+ 13:00 .5A) | 64 -> 42 / -18 (m5 follow L PDcl+ 10:30-11:30 .5%) |
| **spring** Wyckoff spring (short side = upthrust) | 43(42) -10 | 45(44) -9 | 46(45) -11 | 44(46) -16 | 46(44) -10 | 44(46) -14 | 53 -> 38 / -17 (follow L MA20- 12:30 .5%) | 59 -> 54 / +8 (m15 fade L MA20- 10:30-11:30 3%) |
| **spring_lowvol** spring on below-average volume | 42(42) -10 | 44(45) -10 | 46(45) -10 | 44(47) -15 | 46(45) -9 | 43(46) -18 | 53 -> 38 / -18 (follow L MA20- 12:30 .5%) | 67 -> 43 / -22 (m5 follow L MA20+ open<=0930 1%) |
| **inside_brk** inside bar breakout | 43(43) -11 | 43(44) -11 | 46(45) -8 | 49(46) -5 | 46(46) -9 | 48(47) -10 | 50 -> 46 / -11 (follow S PDcl+ 13:00 .5%) | 66 -> 46 / -6 (m15 follow S PDcl+ open<=0930 1A) |
| **outside_bull** outside bar | 42(43) -11 | 43(44) -12 | 45(44) -9 | 48(46) -7 | 45(45) -10 | 46(46) -11 | 60 -> 53 / +5 (fade S MA20- 11:00 .25A) | 65 -> 43 / -18 (m15 follow L PDcl+ 10:30-11:30 .5%) |
| **pin** pin bar | 41(42) -13 | 46(44) -8 | 47(46) -10 | 46(46) -13 | 45(45) -11 | 48(46) -10 | 53 -> 44 / -12 (fade S PDcl+ 12:30 .25A) | 64 -> 40 / -17 (m15 follow L MA20+ 12:30-13:00 .25A) |
| **pin_at_low** pin bar at 20-bar low | 42(43) -13 | 47(44) -6 | 46(45) -11 | 46(47) -13 | 44(45) -11 | 46(46) -11 | 55 -> 40 / -21 (fade S MA20+ 11:00 .25A) | 66 -> 42 / -17 (m5 fade L PDcl+ 09:35-10:25 .5%) |
| **engulf** engulfing | 37(38) -13 | 42(44) -14 | 46(45) -9 | 46(48) -12 | 45(45) -10 | 45(46) -12 | 54 -> 44 / -11 (fade S MA20- 13:00 .25A) | 70 -> 45 / -12 (m15 fade S MA20- 14:30- 3%) |
| **engulf_at_low** engulfing at 20-bar low | 39(40) -13 | 42(43) -12 | 44(45) -13 | 42(47) -18 | 45(44) -11 | 42(45) -19 | 57 -> 44 / -15 (follow S MA20+ 10:00 .5%) | 65 -> 31 / -27 (m5 follow L none 12:30-13:00 .5%) |
| **nr7_brk** NR7 breakout | 46(46) -11 | 42(44) -13 | 45(45) -9 | 46(46) -10 | 47(46) -8 | 48(47) -9 | 50 -> 44 / -12 (follow S MA20+ 13:00 .25A) | 62 -> 56 / -9 (m5 follow S MA20+ open<=0930 .25A) |
| **soldiers3** three white soldiers / black crows | 33(37) -17 | 45(43) -7 | 46(46) -8 | 54(48) +3 | 43(45) -13 | 50(47) -4 | 64 -> 47 / -11 (follow L none 11:00 .5%) | 68 -> 52 / +7 (m5 fade L PDcl+ 10:30-11:30 .25A) |
| **morningstar** morning / evening star | 39(42) -15 | 39(43) -18 | 48(46) -5 | 49(48) -9 | 45(45) -9 | 45(46) -12 | 58 -> 43 / -17 (fade L PDcl+ 10:00 .75A) | 67 -> 35 / -24 (m5 follow L MA20- 12:30-13:00 .5%) |
| **threebar_rev** three-bar reversal | 38(39) -11 | 42(43) -13 | 46(45) -9 | 48(47) -10 | 47(47) -9 | 47(48) -13 | 52 -> 40 / -26 (follow S PDcl+ 10:00 .25A) | 61 -> 53 / -6 (m15 follow L MA20+ 12:30-13:00 .5%) |
| **dbl_bottom** double bottom, neckline break | 43(43) -10 | 43(44) -12 | 41(44) -14 | 46(45) -11 | 44(45) -10 | 47(46) -7 | 55 -> 43 / -16 (follow S MA20+ 10:00 .5%) | 74 -> 28 / -50 (m15 fade L none 09:35-10:25 1%) |
| **inv_hns** inverse head and shoulders | 42(42) -11 | 42(44) -13 | 46(44) -6 | 46(44) -11 | 42(45) -14 | 50(47) -4 | 59 -> 37 / -24 (follow S MA20+ 14:00 .25A) | 68 -> 43 / -13 (m5 fade S none 14:30- .5%) |
| **round_bounce** round-number bounce | 39(39) -12 | 44(44) -11 | 49(46) -6 | 46(46) -13 | 49(47) -7 | 47(47) -12 | 53 -> 50 / -5 (fade S PDcl+ 11:00 .25A) | 58 -> 47 / -16 (m5 fade L PDcl+ 09:35-10:25 1%) |
| **round_break** round-number break | 39(39) -12 | 44(43) -12 | 46(47) -11 | 49(47) -7 | 47(47) -11 | 49(48) -9 | 56 -> 45 / -8 (follow S PDcl+ 13:00 1%) | 63 -> 36 / -24 (m15 fade L MA20+ 09:35-10:25 .5%) |
| **S1_bounce** pivot S1 bounce | 39(39) -10 | 44(43) -8 | 46(45) -9 | 43(46) -17 | 46(45) -10 | 45(47) -15 | 49 -> 49 / -8 (follow L MA20- 12:30 .5%) | 64 -> 39 / -21 (m15 follow L MA20- 10:30-11:30 .5%) |
| **R1_break** pivot R1 break | 37(39) -13 | 40(43) -14 | 46(46) -9 | 52(47) -1 | 46(47) -10 | 51(47) -4 | 52 -> 52 / -5 (fade S MA20- 12:30 .25A) | 62 -> 49 / -10 (m5 fade L PDcl+ 12:30-13:00 .5%) |
| **P_bounce** pivot P bounce | 38(39) -11 | 42(43) -11 | 45(45) -10 | 46(46) -10 | 47(46) -9 | 48(46) -9 | 50 -> 45 / -13 (fade S PDcl+ 11:00 .5%) | 62 -> 48 / -11 (m15 follow L MA20+ 12:30-13:00 .5%) |
| **P_cross** pivot P cross | 37(39) -12 | 42(43) -11 | 45(46) -11 | 49(47) -5 | 46(46) -10 | 49(47) -7 | 50 -> 40 / -17 (fade S MA20- 12:30 .25A) | 62 -> 39 / -20 (m15 follow L MA20+ 12:30-13:00 .5%) |
| **R2_break** pivot R2 break | 37(38) -13 | 40(43) -14 | 47(46) -7 | 47(47) -9 | 46(47) -9 | 49(47) -6 | 55 -> 38 / -18 (fade L MA20+ 12:30 .5%) | 64 -> 41 / -19 (m15 fade L PDcl+ 10:30-11:30 .5%) |
| **S2_bounce** pivot S2 bounce | 40(39) -10 | 47(43) -7 | 46(43) -11 | 44(46) -17 | 46(44) -12 | 45(47) -16 | 53 -> 53 / -3 (follow S PDcl+ 12:30 .25A) | 65 -> 31 / -31 (m15 follow L PDcl+ 10:30-11:30 .5%) |
| **cpr_narrow_brk** narrow CPR, prev-day high break | 36(39) -14 | 40(43) -13 | 44(45) -9 | 56(48) +4 | 46(46) -7 | 56(48) +3 | 58 -> 43 / -13 (fade L MA20+ 12:30 .5%) | 66 -> 49 / -10 (m5 follow L none 12:30-13:00 .5%) |
| **pdc_magnet** >0.5 ATR below prev close, up bar (magnet) | 42(41) -9 | 49(44) -4 | 46(46) -11 | 43(48) -19 | 44(46) -15 | 44(48) -19 | 57 -> 60 / +9 (follow L PDcl+ 10:00 .25A) | 67 -> 44 / -11 (m5 fade S MA20+ 14:30- .5%) |
| **pdc_bounce** prev close as support | 38(39) -12 | 41(43) -13 | 46(45) -8 | 46(46) -12 | 45(45) -11 | 47(47) -10 | 51 -> 46 / -9 (fade S PDcl+ 11:00 .25A) | 61 -> 36 / -30 (m15 follow L MA20- open<=0930 .25A) |
| **pdc_cross** prev close cross | 37(39) -12 | 42(43) -11 | 44(45) -11 | 48(47) -7 | 46(46) -11 | 49(48) -8 | 50 -> 46 / -12 (fade S PDcl+ 11:00 .5%) | 62 -> 44 / -13 (m15 fade L MA20- 10:30-11:30 .25A) |
| **gapfill_confirm** gap down >0.3 ATR, first bar up (gap fill) | 47(46) -9 | 51(46) -4 | 44(47) -17 | 42(47) -24 | 40(48) -23 | 42(48) -24 | 51 -> 63 / +16 (follow L MA20- 10:00 .25A) | 62 -> 54 / +1 (m5 fade L MA20- all 1%) |
| **gapfill_any** gap down >0.3 ATR, any first bar | 47(46) -10 | 49(46) -7 | 44(47) -16 | 44(49) -20 | 44(48) -17 | 49(48) -10 | 49 -> 57 / +4 (follow L MA20- 10:00 .25A) | 59 -> 30 / -30 (m5 fade S MA20- open<=0930 .5%) |
| **gapfill_big** gap down >1 ATR | 52(46) -4 | 54(46) +2 | 44(49) -19 | 39(45) -29 | 39(50) -30 | 51(47) -7 | 60 -> 42 / -23 (follow S MA20+ 10:00 2%) | 72 -> 78 / +120 (m15 fade S MA20+ all 3%) |
| **halfgap_cross** half of the gap filled | 38(39) -13 | 45(43) -8 | 44(45) -13 | 44(47) -17 | 45(46) -11 | 43(48) -20 | 57 -> 51 / +14 (fade S PDcl+ 11:00 1A) | 74 -> 42 / -18 (m5 follow L none 12:30-13:00 .5%) |
| **orb1** opening range breakout (shortest range) | 39(41) -13 | 42(43) -12 | 46(46) -9 | 48(47) -9 | 47(46) -9 | 47(47) -11 | 54 -> 44 / -15 (fade S MA20- 12:30 .25A) | 61 -> 51 / -8 (m5 follow L MA20- 12:30-13:00 .5%) |
| **orb2** ORB (middle range) | 36(37) -14 | 42(42) -10 | 47(46) -7 | 51(48) -4 | 47(46) -7 | 51(48) -4 | 55 -> 43 / -15 (fade S MA20- 12:30 .25A) | 60 -> 40 / -19 (m15 follow L PDcl+ 09:35-10:25 .5A) |
| **orb3** ORB (longest range) | 34(35) -12 | 41(41) -10 | 45(45) -11 | 51(47) -3 | 45(45) -10 | 51(48) -3 | 48 -> 42 / -19 (fade S MA20- 13:00 .25A) | 69 -> 43 / -9 (m15 follow L PDcl+ 09:35-10:25 .5A) |
| **orb1_narrow** ORB after narrow range | 38(41) -14 | 42(44) -10 | 47(46) -8 | 51(49) -4 | 47(46) -10 | 50(49) -6 | 55 -> 51 / -4 (fade L MA20- 12:30 .5%) | 64 -> 45 / -34 (m15 follow L PDcl+ 10:30-11:30 .25A) |
| **pdh_break** prev-day high break | 37(39) -13 | 40(43) -13 | 43(46) -12 | 51(47) -3 | 44(47) -12 | 51(48) -5 | 53 -> 49 / -10 (fade S MA20- 11:00 .5%) | 66 -> 34 / -32 (m15 fade L MA20- 10:30-11:30 1%) |
| **wkh_break** 5-day high break | 37(38) -12 | 41(43) -13 | 47(48) -7 | 52(48) -3 | 47(48) -9 | 51(48) -4 | 54 -> 45 / -15 (fade S MA20- 11:00 .25A) | 70 -> 37 / -30 (m15 fade L MA20- 10:30-11:30 1%) |
| **donch20_break** 20-bar high close break | 43(43) -12 | 43(45) -13 | 46(46) -9 | 49(46) -9 | 46(46) -10 | 48(47) -9 | 57 -> 45 / -14 (fade S MA20- 12:30 .25A) | 65 -> 32 / -27 (m15 fade L PDcl+ 12:30-13:00 .5%) |
| **va80** value area 80% rule | 41(43) -12 | 43(44) -9 | 42(44) -15 | 48(48) -8 | 44(45) -12 | 46(48) -13 | 51 -> 43 / -14 (fade S MA20- 13:00 .75A) | 67 -> 40 / -24 (m15 follow L PDcl+ 10:30-11:30 .25A) |
| **val_bounce** value area low bounce | 38(39) -11 | 42(43) -11 | 47(45) -7 | 45(46) -13 | 46(46) -8 | 47(47) -11 | 52 -> 44 / -14 (fade S PDcl+ 11:00 .5%) | 65 -> 40 / -13 (m15 fade S MA20+ 14:30- .25A) |
| **poc_magnet** >0.5 ATR below POC, up bar | 42(41) -10 | 48(43) -5 | 46(45) -12 | 44(48) -16 | 45(46) -14 | 44(48) -18 | 58 -> 64 / +16 (follow L PDcl+ 10:00 .25A) | 66 -> 44 / -10 (m5 fade S MA20+ 14:30- .5%) |
| **vah_break** value area high break | 37(39) -12 | 41(43) -12 | 44(46) -12 | 48(47) -6 | 46(46) -11 | 49(47) -7 | 51 -> 46 / -11 (fade S PDcl+ 11:00 .25A) | 63 -> 64 / +31 (m15 follow S MA20+ open<=0930 .25A) |
| **poc_cross** POC cross | 37(39) -12 | 42(43) -10 | 44(45) -12 | 48(47) -7 | 45(46) -12 | 49(47) -8 | 51 -> 45 / -13 (fade S MA20+ 11:00 .5%) | 62 -> 70 / +47 (m15 fade S PDcl+ open<=0930 .25A) |
| **time_only** no signal: kill-zone time alone | 46(46) -11 | 46(46) -11 | 47(47) -11 | 47(48) -13 | 48(48) -10 | 49(49) -11 | 49 -> 47 / -12 (fade S MA20+ 10:00 .25A) | 59 -> 42 / -24 (m5 follow L PDcl+ 10:30-11:30 .25A) |
| **hammer_lod** new day low, close at bar top | 37(39) -13 | 42(43) -11 | 48(45) -7 | 46(47) -14 | 45(46) -13 | 47(47) -12 | 55 -> 49 / -8 (follow S PDcl+ 12:30 .25A) | 65 -> 62 / +2 (m15 follow S MA20+ open<=0930 .5%) |
| **am_low_sweep** afternoon sweep of morning low | 38(37) -9 | 42(42) -11 | 44(43) -11 | 40(45) -20 | 43(43) -11 | 42(45) -17 | 49 -> 41 / -14 (follow S PDcl+ 13:00 .5%) | 61 -> 48 / +10 (m5 fade S PDcl+ 13:05-14:25 .25A) |
| **am_high_break** afternoon break of morning high | 34(35) -12 | 41(41) -10 | 44(43) -7 | 47(44) -7 | 46(43) -6 | 49(45) -4 | 48 -> 42 / -19 (fade S MA20- 13:00 .25A) | 65 -> 38 / -21 (m5 follow L MA20- 12:30-13:00 .5%) |
| **orb2_with_displ** ORB with displacement | 34(34) -12 | 42(42) -11 | 48(47) -8 | 52(49) -3 | 47(46) -5 | 50(47) -2 | 58 -> 45 / -12 (fade L MA20- 13:00 .5%) | 64 -> 40 / -20 (m5 follow L MA20- 12:30-13:00 .25A) |
| **pdl_sweep_mss** prev-day low sweep then MSS | 39(40) -12 | 42(43) -11 | 48(45) -10 | 50(49) -5 | 42(46) -18 | 49(49) -10 | 57 -> 47 / -11 (follow S MA20+ 10:00 .25A) | 61 -> 45 / -17 (m5 fade L MA20- all 1%) |
| **sweep_fvg** sweep, then FVG entry | 38(37) -9 | 41(42) -15 | 44(45) -12 | 49(47) -8 | 45(44) -10 | 45(47) -12 | 54 -> 55 / +27 (fade S MA20- 13:00 .75A) | 61 -> 51 / -9 (m5 follow L MA20- 13:05-14:25 .5%) |
| **silver_bullet_like** FVG retrace closing up | 39(39) -11 | 38(43) -20 | 45(45) -12 | 49(47) -8 | 47(45) -6 | 48(46) -6 | 62 -> 62 / +72 (fade S MA20- 13:00 1A) | 71 -> 39 / -53 (m15 follow L MA20- 10:30-11:30 .75A) |

## Resting limit orders at the level (fill needs a trade-through; stop active in the fill bar)
"stop-hunt" = limit placed beyond the level. Cells: net win %, avg net bp at 1%.

| resting limit at | h1 D | h1 V | 15m D | 15m V | 5m D | 5m V | best h1 design cell -> V |
|---|---|---|---|---|---|---|---|
| fvg_top | 41 -16 | 40 -19 | 45 -11 | 48 -10 | 44 -14 | 46 -12 | 52 -> 33 / -42 (L gapDn(with side) MA20- pm .25A) |
| fvg_50%CE | 41 -14 | 41 -16 | 44 -14 | 47 -12 | 44 -15 | 45 -15 | 50 -> 42 / -19 (L gapDn(with side) none all .25A) |
| orderblock | 42 -15 | 43 -14 | 47 -10 | 42 -21 | 44 -14 | 45 -15 | 48 -> 49 / -17 (S gapDn(with side) PDcl+ all 3%) |
| ote62 | 42 -13 | 43 -12 | 46 -11 | 43 -20 | 47 -12 | 46 -15 | 57 -> 41 / -15 (L gapUp(with side) MA20- 10-1130 .75A) |
| ote70.5 | 42 -13 | 45 -11 | 49 -7 | 42 -23 | 46 -12 | 47 -14 | 51 -> 39 / -19 (L gapUp(with side) MA20- all 3%) |
| breaker | 42 -16 | 41 -16 | 41 -18 | 43 -18 | 44 -15 | 46 -14 | 50 -> 42 / -11 (L gapUp(with side) MA20- 10-1130 1A) |
| pdl | 42 -19 | 42 -20 | 44 -14 | 39 -28 | 46 -11 | 42 -22 | 54 -> 49 / -19 (S gapUp(with side) MA20- k0-1h 1A) |
| week | 42 -20 | 42 -21 | 45 -14 | 41 -26 | 46 -12 | 43 -22 | 53 -> 50 / -23 (S gapUp(with side) MA20- k0-1h 1A) |
| VA | 43 -17 | 42 -19 | 45 -15 | 42 -22 | 46 -11 | 45 -17 | 52 -> 50 / -9 (S gapDn(with side) MA20- k0-1h 3%) |
| POC | 43 -17 | 42 -18 | 44 -16 | 44 -18 | 46 -12 | 47 -13 | 49 -> 45 / -7 (L gapUp(with side) MA20- all .5A) |
| S1/R1 | 44 -17 | 44 -17 | 45 -13 | 41 -24 | 47 -10 | 44 -19 | 54 -> 42 / -24 (S gapUp(with side) none 10-1130 1A) |
| S2/R2 | 44 -14 | 44 -16 | 45 -15 | 43 -21 | 45 -13 | 45 -18 | 52 -> 44 / -24 (L gapDn(with side) MA20+ k0-1h 3%) |
| Pivot | 43 -17 | 42 -18 | 44 -16 | 44 -18 | 46 -12 | 46 -14 | 50 -> 53 / +5 (S gapDn(with side) PDcl+ k0-1h 1A) |
| OR | 42 -14 | 42 -14 | 42 -18 | 43 -21 | 42 -17 | 42 -22 | 51 -> 55 / +19 (S gapUp(with side) MA20+ 10-1130 1A) |
| AMrange | 41 -14 | 41 -16 | 40 -18 | 40 -22 | 40 -18 | 40 -22 | 47 -> 40 / -14 (L gapUp(with side) MA20- all 1A) |
| prevclose | 42 -19 | 42 -16 | 45 -14 | 43 -19 | 45 -13 | 44 -17 | 48 -> 48 / -18 (S gapUp(with side) MA20- k0-1h 1A) |
| pdl-0.1A stop-hunt | 44 -16 | 43 -17 | 46 -12 | 41 -25 | 47 -9 | 43 -20 | 55 -> 51 / +7 (S gapUp(with side) MA20- k0-1h 1A) |
| pdl-0.25A stop-hunt | 45 -14 | 44 -17 | 45 -13 | 43 -21 | 46 -11 | 45 -17 | 54 -> 48 / -4 (S gapUp(with side) none 10-1130 1A) |
| pdl-0.5A stop-hunt | 45 -14 | 45 -17 | 44 -17 | 44 -21 | 45 -14 | 45 -18 | 53 -> 47 / -20 (L gapDn(with side) MA20- k0-1h 1A) |
| week-0.1A stop-hunt | 44 -17 | 43 -19 | 47 -11 | 42 -22 | 48 -9 | 44 -18 | 49 -> 53 / +1 (S gapDn(with side) MA20- k0-1h 3%) |
| week-0.25A stop-hunt | 44 -16 | 44 -18 | 45 -13 | 42 -23 | 46 -13 | 44 -19 | 49 -> 52 / -0 (S gapDn(with side) PDcl+ k0-1h 1A) |
| week-0.5A stop-hunt | 44 -15 | 44 -17 | 44 -16 | 42 -25 | 45 -15 | 44 -22 | 53 -> 44 / -27 (L any MA20- k0-1h .75A) |
| OR-0.1A stop-hunt | 44 -11 | 43 -13 | 44 -15 | 42 -22 | 44 -14 | 42 -23 | 62 -> 56 / +31 (S gapUp(with side) MA20+ 10-1130 .75A) |
| OR-0.25A stop-hunt | 43 -11 | 43 -14 | 44 -14 | 39 -25 | 44 -14 | 40 -24 | 61 -> 50 / -4 (S gapUp(with side) none 10-1130 1A) |
| OR-0.5A stop-hunt | 43 -14 | 42 -17 | 46 -9 | 38 -28 | 47 -7 | 39 -27 | 56 -> 51 / -10 (L gapUp(with side) PDcl+ all 1A) |
| AMrange-0.1A stop-hunt | 43 -11 | 43 -13 | 40 -18 | 40 -21 | 40 -17 | 41 -21 | 51 -> 40 / -11 (L gapUp(with side) MA20- all 1A) |
| AMrange-0.25A stop-hunt | 43 -11 | 42 -15 | 39 -17 | 41 -20 | 39 -17 | 41 -18 | 55 -> 43 / -13 (L gapUp(with side) MA20- pm 3%) |
| AMrange-0.5A stop-hunt | 40 -18 | 44 -15 | 44 -13 | 43 -16 | 45 -12 | 45 -13 | 58 -> 36 / -26 (L gapUp(with side) MA20- pm 3%) |
| S2/R2-0.1A stop-hunt | 45 -13 | 44 -17 | 45 -14 | 44 -21 | 46 -12 | 45 -17 | 52 -> 46 / -21 (L gapDn(with side) MA20- k0-1h 2%) |
| S2/R2-0.25A stop-hunt | 45 -14 | 44 -17 | 44 -15 | 44 -21 | 44 -14 | 45 -18 | 51 -> 42 / -26 (L gapDn(with side) MA20+ k0-1h 1A) |
| S2/R2-0.5A stop-hunt | 44 -16 | 44 -19 | 41 -21 | 45 -20 | 43 -18 | 46 -17 | 52 -> 49 / -17 (L any MA20- 10-1130 .5A) |
| open-0.5A | 44 -17 | 43 -17 | 45 -15 | 44 -18 | 46 -12 | 47 -14 | 50 -> 47 / +0 (L gapUp(with side) MA20- all 1A) |
| open-1A | 42 -19 | 44 -18 | 45 -15 | 38 -29 | 47 -12 | 41 -24 | 55 -> 46 / -0 (L gapUp(with side) MA20- pm 3%) |
| open-1.5A | 41 -22 | 41 -22 | 52 -8 | 41 -25 | 53 -7 | 43 -21 | 65 -> 70 / +74 (S gapUp(with side) MA20+ all 1A) |
| open-2A | 38 -31 | 42 -23 | 0 +0 | 44 -22 | 0 +0 | 46 -17 | 60 -> 57 / +14 (S any none 10-1130 3%) |

## Daily patterns, entry at the opening auction, 2010-2025
Stop assumed first when both are touched. Gap filters use the auction price, so those fills are optimistic.

| daily pattern, entry at the open | 2010-19 | 2020-25H1 | best design cell -> V |
|---|---|---|---|
| inside_day | 42 -23 | 42 -24 | 55 -> 59 / +31, optimistic V win 61 (fade L gapDn<-1A MA+ .75A) |
| outside_day_up | 39 -29 | 40 -27 | 60 -> 52 / -2, optimistic V win 54 (fade L gapDn<-1A none 3%) |
| nr7 | 43 -21 | 42 -22 | 57 -> 59 / +28, optimistic V win 59 (fade L gapDn<-1A MA- 1A) |
| nr4+inside | 42 -23 | 42 -23 | 57 -> 59 / +36, optimistic V win 59 (follow L gapDn<-1A MA+ 1A) |
| pin | 40 -28 | 41 -26 | 62 -> 41 / -25, optimistic V win 42 (fade S gapUp>1A MA- 3%) |
| engulf | 40 -27 | 40 -28 | 61 -> 50 / -13, optimistic V win 55 (fade L gapDn<-1A MA- .75A) |
| soldiers3 | 38 -30 | 38 -33 | 58 -> 59 / +35, optimistic V win 61 (fade L gapDn<-1A none 1A) |
| morningstar | 41 -25 | 41 -24 | 61 -> 55 / +15, optimistic V win 56 (follow L gapDn<-1A MA+ 1A) |
| threebar_rev | 41 -24 | 41 -25 | 60 -> 70 / +98, optimistic V win 71 (follow L gapDn<-1A MA- 1A) |
| sweep_pdl_closeback | 42 -23 | 41 -24 | 59 -> 47 / -15, optimistic V win 49 (fade S gapUp>1A MA- 3%) |
| spring20 | 42 -23 | 41 -24 | 58 -> 51 / +0, optimistic V win 53 (fade L gapDn<-1A MA- 1A) |
| spring20_lowvol | 44 -19 | 44 -19 | 64 -> 51 / +5, optimistic V win 52 (fade L gapDn<-1A none 1A) |
| bos20 | 38 -31 | 38 -33 | 55 -> 41 / -56, optimistic V win 49 (fade L gapDn<-1A none 3%) |
| displacement | 37 -33 | 37 -34 | 67 -> 54 / +36, optimistic V win 58 (fade S gapUp>1A MA- 3%) |
| fvg_daily | 40 -28 | 40 -27 | 58 -> 52 / +23, optimistic V win 63 (fade S gapUp>1A MA- .5A) |
| discount20 | 43 -21 | 42 -24 | 53 -> 54 / +9, optimistic V win 55 (fade L gapDn<-1A none 1A) |
| ote_up_leg | 40 -27 | 41 -25 | 53 -> 50 / +0, optimistic V win 51 (fade S gapUp>1A none 3%) |
| close_top | 40 -27 | 40 -27 | 60 -> 49 / -6, optimistic V win 51 (fade S gapUp>1A MA- 3%) |
| narrow_CPR | 41 -24 | 41 -24 | 53 -> 54 / +19, optimistic V win 55 (follow L gapDn<-1A MA+ 1A) |
| wide_CPR | 39 -31 | 37 -34 | 59 -> 41 / -54, optimistic V win 47 (follow L gapDn<-1A MA- 3%) |
| open_above_pdh | 40 -27 | 38 -31 | 52 -> 50 / -12, optimistic V win 52 (fade S gapUp>1A MA+ 3%) |
| open_below_pdl | 38 -31 | 39 -30 | 53 -> 53 / +11, optimistic V win 55 (fade L gapDn<-1A MA- 1A) |
| open_above_P | 39 -27 | 39 -28 | 60 -> 63 / +83, optimistic V win 66 (follow L gapUp>1A MA- 1A) |
| open_below_P | 41 -24 | 41 -25 | 49 -> 47 / -13, optimistic V win 48 (fade L gapDn<-.3A MA- .75A) |
| near_round | 41 -25 | 41 -26 | 57 -> 59 / +21, optimistic V win 61 (follow L gapDn<-1A MA+ .75A) |
| any | 41 -25 | 40 -26 | 52 -> 51 / -8, optimistic V win 55 (follow L gapDn<-1A MA- 3%) |
| open_sweeps_20low(gap thru) | 40 -27 | 38 -32 | 52 -> 47 / -25, optimistic V win 53 (follow L gapDn<-1A MA- 3%) |
| open_sweeps_20high | 45 -18 | 42 -24 | 52 -> 48 / -18, optimistic V win 52 (follow S gapUp>1A MA- 3%) |

301 cells have positive average bp in both halves; 174 of them are buys after a gap down beyond 1 ATR, the gap effect Teams A and D already report. Highest win in both halves: 60 / 63% (day t -1.6 / -1.0, so a few big days). Cells with day t above 1 in both halves win 50-62%. None is near 70%.

## Limits
- The intraday symbol list was built from 2024+ liquidity, a mild look-ahead; controls use the same names. Delisted names are missing.
- 1306 has no intraday data here, so SMT uses the equal-weight average of the liquid universe.
- Volume is missing in some bars, so value area and low-volume springs are approximate.
- Fixed definitions; other traders' discretionary versions may differ. 5m/15m evidence is only 30 sessions.
- The first h1 model run used about 4.3GB and several cores, over the shared limit. I stopped it and reran it leaner.

## Files
prep.py, sig.py (definitions), scan.py, core.py, combo.py, limit.py, dly.py, top5.py, top5n.py, ml.py, conc.py, an.py, an2.py, sold.py, h1an.py, wl_ctl.py, watchlist.py, concepts.csv, scan/combo/limit parquet files.
