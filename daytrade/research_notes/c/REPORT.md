# Team C - machine learning day trades (research data to 2025-06-30 only; SEALED and data never opened)
**Verdict: no model makes "predicted >70% wins" both true and profitable for plain open-to-close trades. >70% net wins with positive expectancy appears only with a small take-profit on very volatile names, mostly on the short side, and the recent hourly check (2023-12 on) does not confirm it. Neither finalist is ready for live money.**

## Method
Universe to20>=1e9, ok, prev close>=100. 50 pre-open features (`feat.py`), 5 more for the gap variant. Yearly refit, first out-of-sample year 2013, expanding window (3-year rolling also tried), no shuffled CV. HistGB (120 trees, 15 leaves) and ridge/logistic; training rows capped at a random 250k. Design = 2013-2019 predictions, validate = 2020-01..2025-06. Same-day price corruption test: features unchanged (max diff 0). About 39 base models plus ~27 pool models and roughly **1,200 model/threshold/TP/universe combinations** were looked at. Validate was printed beside design throughout, so it is NOT untouched; finalist choice may have been influenced by it.

## Findings (net of 0.10%)
| idea (top 5/day) | design win/BE/bp/t | validate win/BE/bp/t |
|---|---|---|
| every stock long, open-close | 45.8/50.4/-11.9/-5.3 | 46.0/50.3/-11.5/-5.3 |
| P(win) GBM long | 48.4/48.7/-0.8/-0.2 | 47.0/49.2/-7.4/-2.0 |
| P(win) logistic long | 47.8/49.6/-5.5/-1.7 | 46.1/49.9/-14.1/-3.4 |
| return relative to market, GBM, SHORT worst names | 57.7/53.1/+38.9/4.9 | 55.0/51.5/+28.2/3.5 |
| resting short limit prev close+1 ATR, exit close | 54.6/39.0/+88/7.0 | 50.2/40.7/+72/4.7 |
| resting buy limit prev close-1 ATR, P model | 53.6/44.5/+33/3.5 | 48.9/45.2/+17/2.5 |
| gap features, long, TP 0.5 ATR, p>0.70 | 78.5/64.0/+49/4.6 | 68.3/63.8/+15/1.2 |

- **Calibration fails for open-to-close.** Long model, all stocks with predicted 70-75%: actual 45% (design), 6% (validate, 298 rows on few days). AUC 0.52. Market-day features make the model overconfident: one day is one bet, not hundreds.
- TP-0.25-ATR models are roughly calibrated (predicted 72% -> 69-71%; >80% -> 81%) because the small TP creates the win rate; breakeven rises with it, so buckets below 80% lose or are flat after costs.
- Resting-limit edge disappears in the hourly period (2024: -17 to +15bp for shorts held to close). Limit + TP was negative for shorts; buy limit (1 ATR, TP 0.5 ATR) made +27bp in 2024 and +10bp in 2025H1, but with only ~50% wins (n 138).
- Gap model needs the open price, so it cannot fill at the auction. 2023-12 on, p>0.70: auction +21bp, 09:00 bar +12bp, 10:00 -17bp.

## Finalists (`finalist.py`, `models.joblib`): entry opening auction from pre-open data, no stop, TP else close
Both train only inside the pool ATR14>5%, top 5/day.
| | cost | design n/win/BE/bp/t | validate n/win/BE/bp/t |
|---|---|---|---|
| **1 SHORT**, predicted >0.8%, TP 0.2 ATR | 0.10% | 3449/75.1/70.4/+42.9/3.13 | 2623/73.8/70.1/+33.7/2.09 |
| | 0.20% | 3449/74.9/71.3/+32.9/2.22 | 2623/73.8/71.2/+23.7/1.29 |
| **2 LONG**, P>0.75, TP 0.3 ATR | 0.10% | 988/73.5/64.0/+52.6/3.73 | 339/72.0/66.0/+31.9/1.40 (101 days) |
| | 0.20% | 988/73.3/65.5/+42.6/3.00 | 339/71.4/67.3/+21.9/0.98 |

1 (short): broad plateau (ATR cut 4-6%, threshold 0.6-1.0%, 3 seeds: 73-76% wins, positive in both periods). Weak points: median pick has ATR 14% and +56% in 20 days (log 0.44), so shares are often unborrowable or restricted; 340 of 6072 trades lose >10%, worst -46%; 394 closed at the day's adverse extreme after a >=13% move, where covering may fail; 2025H1 is negative (-21bp). No borrow fee included.
2 (long): buys names that fell sharply (median -11% in 5 days) after weak markets. Few independent days; other seeds give validate +14/+31bp with t -0.1/+0.3; top-1 pick is negative in validate (-37bp). Survivorship bias flatters it.

**Hourly check, 2023-12-27..2025-06 (only names with hourly data)**: short 09:00 bar 71.3% vs BE 73.2, -19bp; 10:00 entry 65.4 vs 62.3, +22bp, t 1.6. Long 09:00 bar 60.0 vs 64.6, -24bp; 10:00 -0.1bp (27 days). A 0.6-ATR stop made most cases worse.

## Simple rule (4 conditions, Pine-ready)
SHORT at open when, on the prior bar: (1) SMA(TR/prev close,14)>10%, (2) ln(close/close[20])>0.20, (3) close>close[1], (4) 20-day median turnover>=5bn yen. Top 5 by ATR; cover at open*(1-0.2*ATR%) or close.
- Design (2011-2019) n740 75.5% vs BE 70.7, +44bp, t1.73. Validate n290 71.7 vs 68.2, +29bp, t1.63. At 0.20%: +34/+19bp, t 1.24/1.25. 2025: 63.5%, -46bp.
- Without the turnover condition validate is negative (-22bp). That condition was picked after seeing both periods.
- Without the TP: 60.4/59.3% wins, +101/+140bp, t 2.5/3.6. The TP buys win rate by giving up most of the profit.
- Hourly 09:00 bar: 65.9 vs 69.6, -30bp; 10:00: +19bp, t 0.8.
Long distillation (fell >8-16% in 5 days, weak US night): about 70% in design at best, 59-66% in validate. Failed.

## Files
feat.py, wf.py (walk-forward), ev.py (thresholds, calibration), tpgrid.py, sh.py, meta.py, fin.py/fin2.py (plateaus), rule.py, dist.py, dist2.py, last.py (hourly, limit-lock and leak checks). f.parquet and pred/ are caches; finalist.py does not need them. `DT_DATA=SEALED python3 finalist.py` scores 2025-07+ with the model frozen on data to 2025-06-30.
