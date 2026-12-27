# FX3: flow, event, cross-pair, ML day trades at 1:1 (D = 2007-15, V = 2016-23; all net)
349,981 configurations logged (both directions; + about 90 delay/slippage checks), 187,801 with n>=200 and >=100 days in design.
Null best-of-N over all of them (day-level side flips, 200 draws): max design win 61.8% median / 65.0% 95th; max t 3.64 / 4.34.
**Nothing reaches 70%, or even 65%, in both halves.** Best min(win D, win V) of any config = 61.9%.
t = day-clustered t of the trade mean. fxlib's t_day (equal weight per day) is biased when the number of signals per day depends on the path: it gave t=+12 on shock fades with avgR<0. Do not trust it for multi-signal-per-day rules.

## Survivors (finalist.py)
| variant | D | V | SLIP 1.0 D / V | years + |
|---|---|---|---|---|
| fix: USDJPY short 09:55 JST, gotobi or Friday, 20p, out 12:00 JST | n834 59.4% +0.129 t5.5 | n756 55.3% +0.117 t4.8 | +0.089 t3.8 / +0.077 t3.1 | 17/17 |
| open: EURJPY 09:00 JST, fade 07:00-09:00 move >0.2 ATR, 20p, 120 min | n257 61.1% +0.197 t3.4 | n215 57.7% +0.179 t3.2 | +0.157 t2.7 / +0.139 t2.5 | 14/17 |

Caveats
- fix: 60% of trades end on the clock, so "win" is mostly sign of the noon exit. Resolved trades: TP share about 61%. Exits 10:15-15:00 and all six distances stay positive with t>2.4 in both halves.
- fix: timing is tight. V avgR at 20p/12:00: 09:54 +0.092, 09:55 +0.117, 09:56 +0.083, 09:57 +0.066, 10:00 +0.057.
- fix: random Japanese business days at the same clock time give avgR +0.076 D / +0.042 V; the gotobi/Friday choice beats that with p=0.003 / 0.0002. Other days: V about zero.
- fix: the gotobi-or-Friday union and the 20p/12:00 choice were made with validate figures for its parts already on screen. V is not a pristine test; SEALED is. 10p/15:00 alternative: D 59.1% +0.156, V 59.7% +0.173, but slippage 1.0 cuts it to t 2.3/2.8.
- open: design t is BELOW the all-config null median, so its support is the validate repeat. The 240/60-minute versions were top of the design list in s1_anchor; the 120-minute exit came from the later s7 neighbour scan. Edge lives in the first 1-4 minutes: 1 min late +0.164/+0.149 (240-min exit), 5 min late +0.050/-0.006. USDJPY same sign but V t1.4; GBPJPY fails V.
- Spread in fxlib is an hourly median; the real spread at 09:55 and 09:00 may be wider.

## One line per concept
(1) Flow / clock
- Tokyo fix, short after: survives (above). All days: D t5.2, V +0.043 t2.8 (20p/12:00). Crosses: same sign on gotobi for EURJPY, t about 2; GBPJPY, AUDJPY, CHFJPY weak or failing.
- Tokyo fix, long into it: USDJPY Fridays 08:30->09:55 1.0 ATR 58.8%/61.2%, t 3.5/3.6 but only +0.026/+0.032 R; at 0.25 ATR +0.064/+0.098 t 2.3/3.0. All days: about zero after cost.
- Month-end: USDJPY short 10:00 JST last 2 days 67.4% D -> 55.7% V (t1.9). Fails.
- London 16:00 fix follow/fade, month-end, last 3 days, quarter-end: best D t about 3, V about 0. Fails.
- ECB 14:15 CET: fails. NY 10:00 cut follow EURUSD: D t3.5, V negative. Fails.
- Tokyo open fade of early move: weak survivor (above). Tokyo lunch / 12:30: V negative.
- Hour x pair x weekday drift, turn of month, 20 Dec+: 59,616 configs, none with t>3 in both. Year-end/early January, quarter-end: mostly too few trades, nothing holds.
(2) News
- Surprise continuation/reversal 1-60 min, z>1, z>2, agree/disagree, by family: none. NFP +15m follow 59.0% D -> 44.4% V; rate decisions follow 57-59% -> 45%.
- First-move follow EURUSD +15m: D t4.1, V +0.049 t1.0 (decayed). First-move fade: negative.
- Pre-release drift: D t3.1, V negative. No-news days: none.
- Only high-impact releases can trigger most rules; entries within 5 min carry +3 pips. CPI/NFP single-pair cells often have n<200 and are untestable alone.
(3) Gaps, shocks
- Gap fill/go: EURUSD fill 63.4% D (n213) -> 47.3% V. Fails.
- Big prior day, wide range, streaks: JPY-cross fade at 09:00 JST t4.4 D -> 0 V. Fails.
- Shock follow: EURUSD 15m move >0.5 ATR, +5 min, 20p: 60.4% +0.206 t4.0 -> 56.5% +0.105 t2.1. Best near miss.
- Shock fade / flash-crash / intervention-like JPY drops: about zero to negative; >1 ATR in 60 min too rare to test (n<200).
(4) Cross-pair
- Lead-lag: EURJPY after EURUSD t4.3 D -> t-2.6 V. Catch-up: about zero.
- Triangular residual: 99% of residuals under 5 pips; converge trades V negative.
- Strength ranks: EURUSD 10:00 NY, 60m, 59.9% -> 53.6% (t1.4). Fails.
- Relative value: one 70.2% D cell (EURJPY vs USDJPY, follow, overlapping trades on <100 days) -> 55.4% V t1.0. Fails.
(5) ML: walk-forward 2010-2023, yearly expanding refit, 49 features, 856k rows, gradient boosting and logistic, 0.25/0.5 ATR.
- AUC 0.50-0.53. Not calibrated: predicted 58-60% -> realised 51-53% D and 47-57% V; boosting 0.5 ATR predicted 60-65% -> 35.5% V.
- Best V with real size: boosting 0.5 ATR p>0.55 first signal per pair-day, D 51.5% +0.006, V 53.8% +0.050 t2.1. No edge. Logistic 0.25 ATR p>0.65 won 75% in V but on 57 trades; its p>0.62 group is 53.9% D (n482), 66.4% V (n128).
(6) Confluences: fix + prior day down, 10p/15:00: 62.2% +0.215 t4.6 -> 61.9% +0.209 t4.3 (n397/354), the highest two-half win rate; one of 583 variants, not promoted. Open fade + same direction as prior day: 66% D -> 54-57% V.
Not run: a pre-specified ML on news-only samples; finer than 1-minute execution.
