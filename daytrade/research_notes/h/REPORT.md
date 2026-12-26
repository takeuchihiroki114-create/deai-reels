# Team H: futures state, ADRs, intraday panic, foreign ETFs, panic-gap conditions at risk:reward 1:1

**Verdict: nothing survives. No finalist.py.** No rule reaches 70% net win on design and validation. Test plan was written first (PREDECLARED.md).
Data: dt/research plus downloaded non-JP-single-stock series; every downloaded row after 2025-06-30 was dropped inside the downloader (get.py), before saving or viewing. Net of 10bp. Stop first on daily bars. ATR = 20-day, prior day. D = 2010-19, V = 2020-25H1 (hourly: 2024 / 2025H1).

## Best honest number (misses 70%)
Unchanged panic trade: S&P last session < -2%, stocks opening -5% to -15%, buy 5 deepest at the open, TP = SL = 1 ATR, else close.

| | n / days | Net win | Breakeven (actual / formula) | Avg | t (daily) | TP share of resolved | Closed by time | Avg R |
|---|---|---|---|---|---|---|---|---|
| D | 184 / 51 | 65.2% | 41.0 / 50.8% | +164bp | 2.6 | 73.0% | 52% | +0.25 |
| V | 181 / 48 | 61.9% | 44.9 / 50.7% | +123bp | 2.1 | 64.9% | 59% | +0.17 |

None of the new information improves this beyond luck. Expect 60-65%.

## Scoreboard
"Best" needs n >= 100, 30 days and t >= 2 on design. Null = same search, day labels rotated (part 5: condition labels shuffled), 20 runs, best design win at any t.

| Area | Configs | Best design win -> validate | Real best, any t | Null best-of-N mean / max |
|---|---|---|---|---|
| 1 Futures / USDJPY before the open | 2,000 | 58.7 -> 52.7% | 58.7% | 59.2 / 61.1% * |
| 2 ADRs | 14,592 | 68.9 -> 56.2% | 68.9% | 63.3 / 67.1% |
| 3 Intraday panic / melt-up | 3,456 + 5,616 | 60.0 -> 40.9% | 60.0% | 59.4 / 65.2% and 58.4 / 64.2% |
| 4 Foreign ETFs | 30,208 | 68.1 -> 54.9% | 68.1% | 63.5 / 69.6% |
| 5 Panic-gap conditions | 3,504 | 70.6 -> 67.1% | 74.6% | 75.4 / 85.0% |

59,376 configurations plus about 70 checks. Passes: 0. *The part 1 null keeps the "no condition" case unrotated, so it cannot fall below 58.7%.

## 1. Futures and USDJPY at 08:00 / 09:00 JST
- Hourly NKD=F covers only 2024-08-05 to 2025-06-30 (USDJPY from 2024-03-11): 193 usable mornings, 87 D / 106 V. Most condition pairs are below 30 days, so only 288 configs were eligible.
- Stocks already open where futures say: median opening gap correlates 0.95 with the 08:00 futures move and 0.97 with 09:00.
- The leftover over/undershoot does not predict open-to-close: correlation +0.20 D, -0.07 V. Futures path position (-0.17 / -0.22) and size of the move (-0.18 / -0.15) show faint reversal; no config has t >= 1.5 in both halves.
- V-shape on panic mornings is rare: of 19 mornings with futures down 1.5%+, only one was above the middle of its overnight range by 08:00.

## 2. ADRs (56 of 60 names had data; 9 NYSE-listed; about 48 usable a day)
- Fair price = ADR last US close x USDJPY / 60-day median ratio. Real reversal exists: Tokyo open 3%+ below fair earns +42 / +19bp gross to close (NYSE names), 3%+ above loses 44 / 72bp.
- As a 1:1 trade it is weak: S&P < -1%, buy the one cheapest versus its ADR: 62.0 / 56.2%, +42 / +35bp, t 3.4 / 2.2.
- **It is gone by 10:00.** Open 2% below fair, 2024-25H1: 09:00 entry 51.5%, +19bp; 10:00 entry 45.4%, -6bp. Short side: +16bp becomes -10bp. Same auction-print trap as team G's pairs. The hourly 09:00 open is close to the auction, so it is not an independent fill test.
- ADR names inside the panic pool: 65.5 -> 79.5% (87 / 190 trades, 29 / 22 days, t 1.0 / 3.0). **Fails the minimums and design significance.** The ADR price adds little: 90% of these stocks are below fair, and large non-ADR names (10bn+ yen a day) give 67.7 / 70.1%. This is the liquidity effect team G already found, not new evidence.

## 3. Intraday panic and melt-up (2024-25H1 only; no older hourly data)
- Trigger = equal-weight universe, or the 30 most liquid names as a futures proxy, down/up 0.5-3% from the open at a completed bar. Buy or short hardest hit, strongest, most liquid, highest ATR, or all at the next bar.
- No edge. No config with 20+ validation days has t >= 1.5 in both halves.
- Second half after a -1% morning, hardest-hit 5 long: 75.6% D (9 days) -> 40.0% V (4 days); futures proxy 51.0 -> 40.0% (20 / 10 days).
- After a +1% morning, shorting is positive in several baskets (hardest-hit 5: 56.4 / 80.0%) but on 11 / 4 days only; with the proxy trigger 51.5 / 66.0% on 26 / 10 days.
- Falls of 1%+ from the open are too rare here to reach 30 days per half. This area is unproven rather than refuted for large falls.

## 4. Foreign ETFs (SMH, XLF, XLE, XLY, XLU, KRE, EWJ, EWT, EWY, HYG, copper, oil, KOSPI, TAIEX, US 10y, USDJPY, S&P, NKD)
- Trailing 250-day ridge per stock predicts the opening gap (correlation 0.46 out of sample; team G's four-factor model had 0.43) but barely open-to-close (0.04). The open has already used the information.
- Best design: oil < -5%, short oil-sensitive laggards: 68.1 -> 54.9%.
- 87 configs have t >= 2 in both halves (null mean 1.0), so there is real signal, but all the strongest are the panic reversal again. Highest: NKD < -3%, buy the 5 futures-sensitive names furthest below their implied gap: 63.0 / 65.0%, +69 / +97bp, t 2.4 / 2.4 (230 / 160 trades, 46 / 32 days); at 20bp 60.4 / 62.5%; at 40bp t falls to 1.3 / 1.6. Selected using V.

## 5. Panic-gap conditions
Full-history proxies from daily bars, since hourly futures cover only about 20 panic mornings. 5 deepest, 1 ATR, S&P < -2% pool, win D / V for yes versus no:

| Condition | Yes | No |
|---|---|---|
| Opened below futures-implied | 67.2 / 54.5 | 61.8 / 67.3 (20 / 29 days) |
| S&P closed on its lows | 64.5 / 60.0 | 69.0 / 68.3 (7 / 12 days) |
| EWJ rose during US hours | 70.0 / 81.5 (2 / 6 days) | 64.9 / 58.4 |
| Yen not surging | 65.0 / 65.9 | 65.6 / 48.8 (16 / 9 days) |
| Stock gap beyond its ETF-implied gap | 63.8 / 61.4 | 65.0 / 61.3 |
| Futures closed in upper half of range | 1 / 0 days | - |

- Predeclared pick (highest design win, t >= 2): opened below futures-implied AND stock beyond its implied gap, buy all, 3%: 70.6 -> **67.1%**, t 2.2 / 1.1, 422 / 538 trades, 30 / 18 days. One V day has 317 trades; without the 3 fullest days V is 42.4%. Five deepest only: 64.9 / 58.5%.
- **Near miss that is an illusion:** S&P < -2%, stock NOT beyond its implied gap, buy all, 1 ATR: 67.6 / 70.7%, t 2.8 / 2.3 (272 / 543 trades, 31 / 36 days). Up to 176 stocks a day; five at random win 64.6 / 61.5%, day-weighted 59.6 / 64.3%. Shuffling the label within days does as well 64% of the time.
- The overshoot idea points the wrong way in V: opening further below futures was worse. In the pool "median gap < -1.5%", opening NOT below futures gives 64.3 / 67.0%, +137 / +136bp, t 3.9 / 2.1 (230 / 115 trades, 46 / 23 days) versus 53.0 / 48.9%. Opposite to my hypothesis, under 30 V days, and within the null. A question for fresh data only.
- Exact 08:00 futures state, 20 panic mornings: undercut 56.2% (4 days), not 58.1% (16 days). No help.
- Delayed entry at 10:00, hourly 2024-25H1: S&P pool 75.0%, +200bp, but 7 days; futures pool 56.2%, +49bp, t 1.1 (30 days); breadth pool 57.6% (13 days).

## Limits
- Delisted names are missing, which flatters buying falls. The ADR list is today's survivors.
- Opening-gap signals need pre-open indicative quotes and a fill in the auction.
- US and futures daily bars are used only when dated strictly before the Tokyo day. The 09:00 futures price was used only with 10:00 entries.
- The V period has been seen by several teams; no validation number here is pristine.

## Files
get.py (download, cut at 2025-06-30), pre.py, p4feat.py, hp.py (hourly outcomes, matches lib.sim), p1h.py, p2h.py, p3h.py, p3b.py, p4h.py, p5h.py (scans), chk.py, chk2.py (checks). Uses work_g/core.py, w.npz and f.npz.
