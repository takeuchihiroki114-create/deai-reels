# Phase 2 brief: RR 1:1 (applies on top of BRIEF.md)
User's requirement: risk:reward = 1:1 (TP distance == SL distance), same-day exit, win >70%, positive net expectancy.
- Report: n, days, TP-hit share among TP/SL-resolved trades, net win (lib.stats), share closed by time, avg_bp, t_day, and avg R (net ret / SL distance). Breakeven net win at 1:1 = 0.5 + cost/(2*SL distance): give it, so wide distances matter.
- Distance grid: 0.25,0.5,0.75,1.0 ATR(daily) and fixed 0.5,1,2,3%. No other TP/SL shapes for headline results. Stop-first when a bar touches both.
- Hourly path: lib.sim. Daily-only history (2010-2023): entries at the open only; if high and low touch both, count a STOP; also show the optimistic bound.
- Extra file research/m5.parquet (5-minute bars, ~29 sessions from 2026-09-30; columns like hourly, hm=HHMM bar start) with research/daily_for_m5.parquet for daily context. lib.sim works on it (k = positional bar number in that day). These sessions are for 5m design/validate only; the later half is sealed. Do not infer anything about the daily holdout from them. ~29 days is small: always give the day-clustered t.
- Data snooping: with thousands of configs, some show 70% by luck. Always compare against (a) random entries of same symbols/time/direction and (b) the expected best-of-N under the null; count configs; require design->validate survival with n>=100 trades and >=30 days in each.
- Indicator warm-up on intraday bars must run across days, signals on completed bars, enter next bar open.
