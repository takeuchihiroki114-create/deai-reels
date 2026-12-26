# Brief (all researchers)
Goal: Japanese-stock DAY TRADE rule (enter and exit same session) whose NET win rate is >70% AND expectancy after costs is positive, out of sample.
Win rate alone is trivial to fake (tiny TP, huge SL), so every result must report win, be_win (breakeven win rate), avg_bp, pf, t_day, n via lib.stats, at COST 0.10% and 0.20%.
- Work in dt/work_<team>/ . Import src/lib.py (sys.path). Read its docstrings. Only data dir allowed: dt/research (ends 2025-06-30).
- NEVER open dt/SEALED, dt/data, or download newer data. The lead scores finalists there once. Peeking voids your work.
- Splits. daily: design 2010-2019, validate 2020-01..2025-06. hourly (starts 2023-12-27): design to 2024-12, validate 2025-01..2025-06. Choose on design, confirm on validate; count every configuration tried and report the count.
- Universe: point-in-time only: to20>=1e9 (or higher), ok==True, price>=100. Data omits delisted names (survivorship bias): say when it could matter, notably for buying crashes.
- No lookahead: trade-day high/low/close/volume are unknown at entry. Overnight US data only through lib.index_prev. Rank only with info known at entry. A signal using the opening price cannot also fill in the opening auction in reality: test a delayed fill (09:00 hourly bar open or bar 1 open) and call out the difference.
- Hourly bars: 0=09:00,1=10:00,2=11:00(to 11:30),3=12:00(from 12:30),4=13:00,5=14:00,6=15:00. Hourly 09:00 open is often later than the auction; use daily open/close for auction fills. First-bar volume is often reported 0: do not rely on hourly volume of bar 0.
- Assume limit-up/limit-down days may be unfillable; shorts may be unborrowable (long side preferred, report separately).
- Prefer few-parameter rules with an economic reason, a broad parameter plateau, and stable years. Max ~5 trades/day for a retail trader: also report top-5-per-day selection.
- Scripts should finish in about a minute; machine has 4 cores/15GB shared by all teams, keep below 3GB and 1 process each.
- Negative results are valuable. Never dress up a failure. Total budget: be thorough, stop when ideas are exhausted.
Deliver: work_<team>/REPORT.md, plus work_<team>/finalist.py exposing `trades()` -> DataFrame(sym,date,side,px,ret GROSS,...) that reads only through lib (so lead can run with DT_DATA=SEALED) with all parameters FROZEN. At most 2 finalists (function argument variant=1/2). Final message: under 300 words, honest numbers.
