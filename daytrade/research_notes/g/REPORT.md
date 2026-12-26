# Team G: lead-lag, pairs, limit moves, calendar, panic-gap conditioning at risk:reward 1:1

**Verdict: nothing survives. No finalist.py.** No implementable rule reaches 70% net win on design and validation. Data: dt/research only. Net of 10bp (pairs 20bp = two legs). Stop first on daily bars. ATR = 20-day, prior day. D = design 2010-19, V = 2020-25H1 (hourly: 2024 / 2025H1).

## Best honest number (misses 70%)
S&P last session < -2%; stocks trading >= 5bn yen/day gapping -5% to -15%; buy the 5 deepest at the open; TP = SL = 1 ATR (median 4.35%); else close.

| | n / days | Net win | Breakeven win (actual / formula) | Avg | t (daily) | TP share of resolved | Closed by time | Avg R |
|---|---|---|---|---|---|---|---|---|
| D | 118 / 39 | 68.6% | 43.9 / 51.3% | +153bp | 2.6 | 77.2% | 52% | +0.29 |
| V | 102 / 34 | 68.6% | 48.6 / 51.1% | +130bp | 2.1 | 73.3% | 56% | +0.26 |
| D / V at 20bp | | 64.4 / 67.6% | | +143 / +120bp | 2.4 / 1.9 | | | |
| D / V, 30bp worse entry | | 62.7 / 61.8% | | +123 / +100bp | 2.0 / 1.5 | | | |

- This is the known panic-gap trade, not a new edge. Without the liquidity condition: 65.2 / 61.9%, +164 / +123bp.
- **The liquidity gain is not distinguishable from luck.** Shuffling the "liquid" flag within each day gives 67.6 / 66.4% on average, and both halves >= 68.6% in 12% of shuffles. Expect 60-65%, not 69%.
- I picked it because it is balanced across D and V, so V was used in the choice. The predeclared pick rule (highest design win, t >= 2) gives "breadth >= 80% and not below the 60-day low": 71.5% -> **67.4%** (144 / 92 trades, 33 / 20 days, +228 / +179bp, t 4.8 / 1.9).
- Hourly path, 2024-25H1: only 35 trades on 7 days, 60.0% win, t 1.0.

## Scoreboard
"Best design win" needs n >= 100, 30 days and t >= 2. Null = same search with signals rotated in time (parts 1, 3, 4), condition labels shuffled (5), or random side (pairs); best design win at any t.

| Area | Configs | Best design win -> validate | Real best, any t | Null best-of-N: mean / max |
|---|---|---|---|---|
| 1a Lead-lag and overnight sensitivity, daily | 8,256 | 66.2 -> 55.1% | 66.2% | 59.1 / 63.9% (20 runs) |
| 1b First-hour lead-lag, entry 10:00 | 5,488 | none with t >= 2 | 55.5% | 60.2 / 64.4% (20) |
| 2 Pairs, hourly bracket | 3,056 | 74.2 -> 70.3%, see below | 74.3% | 60.3 / 68.3% (5) |
| 2 Pairs, open to close | 192 | 72.2 -> 52.7% | 72.2% | not run |
| 3 Limit / huge moves / volume explosions | 2,240 | 60.6 -> 51.7% | 77.6% (t 0.5) | 63.1 / 77.3% (20) |
| 4 Calendar | 6,048 | 65.8 -> 55.5% | 65.8% | 61.1 / 66.3% (20) |
| 5 Panic-gap conditions | 3,488 | 71.5 -> 67.4% | 71.5% | 72.5 / 77.0% (20) |

About 28,800 configurations, plus 6,112 pair path bounds and about 250 robustness checks.

## 1. Lead-lag
- Peers = 10 highest trailing 250-day correlations of market-adjusted returns, refreshed monthly.
- Laggards after peers moved the previous day: no useful edge. After the first hourly bar: nothing, highest t 1.1.
- Implied gap = trailing 250-day regression on S&P, SOX, USDJPY, Nikkei futures. It correlates 0.43 with the actual gap out of sample. Its residual has no edge at 1:1 on ordinary days.
- **One repeatable effect:** SOX < -3% overnight, buy the 5 names that gapped down most versus their peers (peer correlation >= 0.5), 1 ATR: 65.3 / 62.3% win, +49 / +45bp, t 2.5 / 3.6 (49 / 111 days). A panic relative. With gaps capped at 15%, 30bp of slippage cuts it to +19 / +14bp and 50bp kills it. From 10:00 it is 58.8%, +21bp, t 1.1. Not close to 70%.

## 2. Pairs: looks superb, exists only at the auction print
- Correlation >= 0.6, long the one that gapped less, short the other, hold to close, at 0.5 ATR gap difference, each stock used once a day, max 5: 58.1 / 57.4% win, +24 / +20bp, **t 8.6 / 7.1**. At 40bp cost: +4 / 0bp.
- A narrow version **literally meets the pass rule**: gap difference >= 1 ATR, correlation >= 0.7, 0.25 ATR, monitored hourly: 74.2 -> 70.3%, +154 / +89bp, t 3.6 / 1.2, n 240 / 101. I reject it:
  - Entry at 10:00: 51.7 / 53.5% win, -5 / +1bp.
  - Without the Aug 2024 and Apr 2025 crash days: 67.0 / 50.0%, +44 / -22bp.
  - Mostly the same few bank stocks: each stock once a day leaves 88 / 45 trades, 72.7 / 68.9%.
  - Not truly 1:1. Hourly monitoring overshoots a 0.65% target; average win is 245bp, average loss 164bp. If the stop is assumed hit first inside the bar: 13.3 / 9.9% win.
- **Deciding test, 5-minute bars** (30 separate 2026 sessions, correlation >= 0.6, gap difference >= 0.5 ATR, 0.25 ATR): auction fill 72% win, +58bp, t 6.3. **09:05 fill 50%, -14bp.** 09:10 49%, -21bp. All delayed fills lose in this group. The signal needs both opening prices, so it cannot be traded at them.

## 3. Limit moves and earnings proxy
- Limit-lock is a proxy (move >= 12% and close at the extreme), since adjusted prices hide the yen limits.
- Best real pattern: short after +8% yesterday and a gap up > 0.5 ATR: 60.6 -> 51.7%, +90 -> +34bp. Needs borrow.
- **Trap:** buy after +8% yesterday and a gap down > 1 ATR shows 73.8 / 75.6% win, +205 / +167bp. The daily t is 0.0 / -1.6 and the day-weighted win is 43%. A few crash days hold most trades.
- Consecutive limit days and first or second day after 3x / 5x / 10x volume: nothing above 60% on design with t >= 2.

## 4. Calendar
- SQ, month and quarter turns, ex-dividend, holidays, weekdays, year-end: nothing near 70%.
- Best that repeats: short the 5 highest-ATR names the day after ex-dividend day: 61.8 / 62.7%, +59 / +147bp, t 2.0 / 3.5. This is the known high-volatility short, which also works on Thursdays. Often unborrowable.
- Major SQ, buy the 5 deepest gaps, 3%: 58.5 / 65.5%, t 2.8 / 2.2, but only 22 validation days.

## 5. Panic-gap conditions (list fixed in PREDECLARED.md before testing)
- Deepest 5, 1 ATR, S&P < -2% pool, yes D/V versus no D/V:

| Condition | Yes | No |
|---|---|---|
| Gap larger than implied | 66.7 / 61.8 | 56.4 / 64.9 (13 / 22 days) |
| Weaker than peers, prior 5 days | 65.2 / 68.5 | 66.7 / 61.2 |
| Breadth of gaps >= 80% | 67.7 / 67.7 | 45.0 / 55.7 (13 / 27 days) |
| First panic day | 61.7 / 61.7 | 70.1 / 62.2 |
| Liquid >= 5bn yen | 68.6 / 68.6 | 66.3 / 60.4 |
| Below 60-day low | 60.2 / 63.2 | 68.8 / 61.0 |

- No condition moves the win rate beyond the null: 71.5% best versus 72.5% average best by luck.
- **Breadth is the most credible.** Design t 4.5, and the best t in the search (4.8, breadth plus not-new-low) beats all 20 null runs (max 4.0). It improves the return, not the win rate to 70%. V has 21 days.
- Post hoc, after seeing V: liquidity >= 10bn yen gives 70.4 / 74.7%, +160 / +161bp, t 3.7 / 2.5, but n = 81 / 79 and 33 / 29 days, below the minimum. At 20bp it is 64.2 / 73.4%. In 60 neighbouring cells (liquidity x depth x S&P threshold) **none** has >= 70% in both with enough trades. On other panic days (futures down, S&P not) it gives 59.1%, -23bp on design. A hypothesis for fresh data only.

## Limits
- Delisted names are missing, which flatters buying falls. The panic trade needs a fill at or near the open.
- In 2026 only 2 sessions had a market gap below -1%, too few to test delayed fills on it. On those two, 09:05 matched the auction, unlike the pairs.
- Time-rotated nulls break the link between panic days and volatility, so they are slightly too easy to beat.

## Files
prep.py, feat.py, core.py (engine), sigs.py + scan.py (1a, 3, 4), hprep.py + hscan.py (1b), pairs.py, pdig.py, legs.py, pcheck.py (2), p5.py, near.py, liqp.py, last.py (5 and checks).
