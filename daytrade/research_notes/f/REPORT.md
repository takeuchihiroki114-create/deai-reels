# Team F: technical indicators at risk:reward 1:1

**Verdict: nothing survives. No indicator, pair, triple, regime filter or vote reaches 70% net win on both design and validation with acceptable statistics. No finalist.py is submitted.**
Data: dt/research only. Net of 10bp unless stated. Win = net profit > 0. Stop counted first when a daily bar touches both. ATR = 14-day daily ATR known the day before.

## Best honest numbers (all miss 70%)
| Rule (1 ATR stop = 1 ATR target, exit at close) | Period | n / days | Net win | Breakeven win* | Avg | t (daily) | Avg R | TP share of resolved | Closed by time | At 20bp: win / avg |
|---|---|---|---|---|---|---|---|---|---|---|
| A. S&P < -2% overnight, buy 5 deepest gaps of -5% or more | 2010-19 | 184 / 51 | 66.3% | 42.7% (50.8%) | +165bp | 3.3 | +0.24 | 73.8% | 57% | 65.2% / +155 |
| A | 2020-25H1 | 181 / 48 | **61.9%** | 43.0% (50.7%) | **+135bp** | 2.2 | +0.17 | 65.6% | 65% | 61.3% / +125 |
| Team D V1, same exit | 2010-19 | 457 / 152 | 57.8% | 46.1% (50.7%) | +86bp | 1.1 | +0.11 | 62.5% | 58% | 56.2% / +76 |
| Team D V1 | 2020-25H1 | 315 / 87 | 60.3% | 43.6% (50.8%) | +118bp | 3.5 | +0.16 | 64.8% | 55% | 59.4% / +108 |
| Team D V2, same exit | 2010-19 | 600 / 120 | 57.7% | 46.3% (50.8%) | +68bp | 2.9 | +0.11 | 62.9% | 67% | 56.7% / +58 |
| Team D V2 | 2020-25H1 | 250 / 50 | 57.2% | 44.9% (50.8%) | +86bp | 2.0 | +0.13 | 66.3% | 63% | 56.4% / +76 |
| Control: random liquid names, long | 2010-19 / 2020-25H1 | 35k / 25k | 45.8 / 45.7% | 50.4 / 50.3% (51.7%) | -12bp | -6.6 / -5.3 | -0.04 | 52 / 49% | 84% | 42.7 / 42.6% |

*First figure uses actual average win and loss; brackets = 0.5 + cost/(2 x stop).
- A is a market-condition rule, not an indicator, and needs the opening gap (pre-open quotes / opening limit orders). 1 ATR is about 6.6-7% here, so most trades end at the close, not at target or stop.
- A was the highest-win no-indicator variant on design among those with n>=100, 30+ days and t>=2, from 48 regime/depth/selection variants x 8 distances. I saw validation figures for close neighbours at the same time, so its validation is not pristine. The 0.75 ATR version ties on design and validates at 61.3%, +121bp.
- Near-tie on design: S&P < -2%, buy EVERY gap of -7% or more, 1 ATR: 66.3% (258 trades, 31 days, +151bp, t 2.3) -> 77.6% (660 trades, 33 days, +235bp, t 1.7). It misses 70% on design, averages 20 names a day in validation, and falls to t<2 there. Not a pass.
- A fades with slippage: 50bp gives 61.4 / 57.5% win, +115 / +85bp, t 2.2 / 1.1. 12 of 15 years positive; about 6-7 days a year.
- Hourly path check of A, 2024-25H1: only 32 trades on 7 days, 56.2% win, +146bp, t 1.0. Too few to confirm.
- Optimistic daily-bar bound for A (target first): 67.9 / 61.9%. Bar ambiguity does not hide a 70% result.
- Delisted names are missing from the data, which flatters buying falls.

## Does any indicator improve the panic-gap setup at 1:1? No.
- 82,136 configs: 24 panic/depth pools x every indicator x all / 5 deepest x 8 distances, plus 9,136 on D's own pools.
- Best design win with t>=2: 82.2%, which validates at **62.5%**. The top 100 design picks fall from **75.0% to 60.4%**, about the level of the setup without an indicator.
- Placebo: shuffle which stock carries which indicator value within each day and repeat. Best design win is 76.3-80.2% over 6 runs. Real 82.2% is barely above noise.
- 24 configs (15 signals) do show >=70% in both periods. Placebo gives 1-17 (mean 5.4, 10 runs). **None of the 24 has t>=2 in both periods**, and they were found by looking at validation.
- Example: V1 + close crossed above Hull MA9 the day before: 76.0 / 73.0%, but t 1.1 / 1.2. It means buying every match, up to 79 stocks in a day. Without its 5 best-populated days the win rate is 63%.
- The same pattern (stock was strong before the panic gap) shows in roc1, Connors RSI and Hull deviation. A hypothesis for fresh data, not a result.

## Single indicators, daily (17,056 configs)
- 1,066 signals (103 continuous indicators at low/high 1, 5, 20% and the 5 most extreme per day; 218 events; 23 calendar signals; 1 baseline) x long/short x 8 distances. Long and short on the same signal cover the trend and contrarian readings.
- Best design win: **56.4%** (short the top 1% by ATR%), validate 56.5%. Null best-of-N (signals shifted in time, 12 runs): mean 54.6%, max 57.7%. So the best win rate is within luck.
- Best design t 3.1 (short after extreme negative force index): validate -17bp.
- Best long: 54.0% design, 49.9% validate.
- **Only repeatable effect: shorting the most volatile stocks.** 5 highest ATR% per day, 1 ATR: 55.2 / 55.3% win, +16 / +27bp, t 2.5 / 3.1. After S&P > +1.5%: 60.6 / 61.0%, +80 / +124bp, t 2.7 / 3.4 (105 / 102 days). It is short-only in names that are often unborrowable or limit-locked, and is a volatility ranking, not timing.

## Combinations and voting, daily (74,944 + 1,256 configs)
- 27 regimes (Nikkei futures, S&P, VIX, breadth, prior-day market), signal x regime, pairs, triples.
- Best design win 78.4% -> 57.8% validate. Of design picks with t>=2, the top 50 fall from 66.9% to 55.4%. **Zero configs have >=70% in both periods.**
- High wins come from the days, not the indicator: random stocks of the same day and volatility already win 73.3% where the best combo wins 78.4%.
- Null of the entire combination search (19 time shifts): best win mean 61% long / 65% short, max 65 / 75%. Real design wins exceed this because oversold extremes cluster on genuine rebound days, but the day-level t is only 0-2 and the win rate does not hold.
- Voting (10 or 30 best signals) and ridge on all 103 indicators: best 70.7% -> 62.3% with t about 0. Steadiest is a ridge short of 5 a day: 53.8 -> 52.5%, +16 -> +8bp, t 4.6 -> 1.6.

## Hourly (11,744 single + 33,552 combination + 256 vote configs)
- Design 2024, validate 2025H1. Best single 64.6% -> 62.1%, +16 / +11bp, but t -1.3 / -1.3 (a few crash days). None has t>2 in both.
- Best combination 79.2% -> 48.2%. Null best-of-N: mean 71.2%, max 79.5%. With t>=2 the top 50 go from 53.9% to 44.6%, +43 to -12bp. None reaches 70% in both.

## 5-minute (11,104 single + 15,152 combination + 256 vote configs)
- 29-30 sessions only, split 14/15, so the 30-days-per-side rule **cannot** be met. Exploratory.
- Best single 80.7% -> **24.3%** (short after extreme 60-bar fall). Best combination 92.0% -> 22.4%. Null best-of-N: mean 84.2%, max 93.8%.
- The first two weeks trended down and the next two rebounded. This is how a "90% indicator" appears on a short backtest.

## Method and limits
- About 257,000 configurations in total. A 70% design win is expected by luck at this scale.
- Every indicator uses completed bars only (prefix test passed on three stocks). Intraday warm-up runs across days, entry at next bar open. The intraday path engine matches lib.sim to 1e-8 on 9,000 trades.
- Null for the combination search keeps the original signal shortlist, so it is slightly too easy to beat.
- Hourly/5m stock-days whose first bar differs over 5% from the daily open were dropped (split mismatch).
- Not run: ICT, candlestick systems beyond six basic patterns, and order-flow ideas. Hurst and 200-bar+ lookbacks were skipped intraday.

## One line per indicator (including failures)
Best config by DESIGN win in each column (n>=300 and 60 days daily; n>=100 and 30 days hourly; n>=100 and 10 days 5-min).
Format: side, condition, indicator, distance: design win%/avg bp -> validate win%/avg bp. L = long, S = short; A = ATR; low1% = lowest 1% of values; bot5/top5 = 5 lowest/highest per day. Last column: >=70% in both periods with positive average and 30+ validation days.

| Indicator | Daily long | Daily short | Hourly | 5-min | 70% both |
|---|---|---|---|---|---|
| Kairi (MA deviation) 5/25/75/200 | L low1% kairi5 1A: 50/+9 -> 49/+5 | S high1% kairi200 1A: 55/+19 -> 52/+3 | S low1% kairi25 1A: 53/+57 -> 53/+2 | S low1% kairi75 .75A: 79/+117 -> 27/-179 | fail |
| SMA cross / perfect order / slope | L low1% sma25:slope .75A: 48/+2 -> 49/-2 | S sma_cross:25x75_dn 1A: 49/-5 -> 47/-13 | S low1% sma25:slope 3%: 44/+2 -> 43/-21 | S low1% sma25:slope .75A: 59/+30 -> 40/-57 | fail |
| Hull MA | L low1% hull9:slope 1A: 52/+18 -> 52/+22 | S bot5 hull55:slope 1A: 49/-7 -> 50/-5 | S low1% hull9:slope 1A: 51/+13 -> 46/-4 | S low1% hull55:slope .5A: 64/+47 -> 41/-59 | fail |
| EMA | L low1% ema20:dev 1A: 51/+12 -> 50/+7 | S high1% ema20:dev 1A: 50/-5 -> 49/-12 | S low1% ema20:slope 1A: 53/+42 -> 48/-7 | S low1% ema20:slope .25A: 60/+11 -> 44/-26 | fail |
| DEMA | L low1% dema20:dev 1A: 51/+7 -> 49/+1 | S top5 dema20:dev 1A: 49/-6 -> 49/-12 | S low1% dema20:slope 1A: 52/+33 -> 48/-6 | S low1% dema20:slope .25A: 58/+6 -> 44/-24 | fail |
| TEMA | L low1% tema20:dev 1A: 51/+9 -> 49/+2 | S top5 tema20:dev 1A: 50/-5 -> 50/-14 | S low1% tema20:slope 1A: 52/+25 -> 48/-1 | S low1% tema20:slope .25A: 56/+2 -> 44/-21 | fail |
| KAMA | L low1% kama10:slope 1A: 50/+9 -> 52/+11 | S high1% kama10:slope 1A: 50/-4 -> 48/-10 | S low1% kama10:slope 1A: 49/+22 -> 46/-6 | S low1% kama10:slope .25A: 54/-1 -> 47/-15 | fail |
| ZLEMA | L low1% zlema20:dev 1A: 52/+11 -> 50/+5 | S top5 zlema20:dev 1A: 49/-7 -> 50/-10 | S low1% zlema20:slope 1A: 50/+22 -> 49/+2 | S low1% zlema20:slope .25A: 60/+9 -> 45/-23 | fail |
| ALMA | L low1% alma9:slope 1A: 52/+20 -> 52/+20 | S top5 alma9:dev 1A: 49/-7 -> 49/-15 | S low1% alma9:slope 1A: 52/+20 -> 48/-0 | S low1% alma9:slope .25A: 56/+2 -> 48/-14 | fail |
| Ehlers filters | L low1% ehlers_ss10:slope 1A: 53/+25 -> 51/+17 | S bot5 ehlers_roof 1A: 49/-4 -> 50/-5 | S low1% ehlers_decycler:slope 1A: 52/+40 -> 47/-6 | S low1% ehlers_itrend(ema7-19) .5A: 65/+51 -> 38/-76 | fail |
| MACD | L low1% macd:hist 1A: 48/+3 -> 48/-10 | S bot5 macd:line 1A: 50/-10 -> 50/-7 | S low1% macd:line 3%: 46/+9 -> 45/-16 | S low1% macd:line .75A: 62/+46 -> 33/-102 | fail |
| RSI 2/9/14 | L low1% rsi2 1A: 51/+17 -> 49/-3 | S top5 rsi14 1A: 50/-1 -> 48/-16 | S rsi14:<20 1A: 49/+23 -> 44/-16 | S low1% rsi14 .25A: 60/+12 -> 48/-20 | fail |
| StochRSI | L low5% stochrsi 1A: 49/+3 -> 48/-5 | S stochrsi:x80_up 1A: 49/-7 -> 48/-5 | S stochrsi:x80_up .25A: 43/-9 -> 45/-12 | S high1% stochrsi .25A: 48/-5 -> 42/-19 | fail |
| Connors RSI | L low1% connors_rsi 1A: 52/+16 -> 52/+14 | S high20% connors_rsi 1A: 49/-6 -> 49/-8 | S connors_rsi:>90 .25A: 45/-9 -> 45/-15 | S high1% connors_rsi .25A: 50/-5 -> 44/-24 | fail |
| Stochastics | L low1% stoch_k 1A: 51/+12 -> 48/-4 | S bot5 stoch_k .75A: 49/-12 -> 51/-6 | L low1% stoch_k .5A: 42/-6 -> 46/-3 | S high1% stoch_k .25A: 50/-4 -> 40/-25 | fail |
| Williams %R | L low1% williams_r 1A: 50/+12 -> 48/-7 | S high20% williams_r 1A: 48/-7 -> 49/-8 | S williams_r:>-5 .25A: 41/-9 -> 46/-11 | S high5% williams_r .25A: 49/-5 -> 43/-17 | fail |
| CCI | L low1% cci20 1A: 48/-4 -> 51/+6 | S top5 cci20 1A: 49/-5 -> 50/-9 | S low1% cci20 .25A: 46/-13 -> 45/-14 | S low1% cci20 .25A: 54/-1 -> 45/-16 | fail |
| MFI | L low1% mfi14 .5A: 47/-9 -> 45/-21 | S high1% mfi14 1A: 50/-1 -> 49/-15 | S low5% mfi14 1A: 43/-1 -> 44/-12 | S low1% mfi14 .5%: 54/-3 -> 52/-6 | fail |
| OBV | L low1% obv:20chg .75A: 48/-6 -> 46/-10 | S top5 obv:20chg 1A: 49/-6 -> 49/-7 | S low1% obv:20chg .75A: 47/+2 -> 41/-13 | S low1% obv:20chg .5%: 54/-3 -> 48/-9 | fail |
| CMF / Chaikin osc | L low1% chaikin_osc 1A: 48/+0 -> 48/+0 | S bot5 cmf20 1A: 50/-4 -> 50/-8 | S low1% cmf20 3%: 43/-7 -> 42/-11 | S low1% chaikin_osc .5%: 58/+1 -> 50/-7 | fail |
| Volume Ratio (VR) | L low1% volume_ratio25 .75A: 47/-4 -> 46/-8 | S top5 volume_ratio25 1A: 49/-6 -> 49/-5 | S low1% volume_ratio25 2%: 44/-3 -> 42/-10 | S low5% volume_ratio25 .75A: 54/+16 -> 46/-9 | fail |
| Bollinger %b/squeeze/walk | L low1% bollinger:z20 1A: 49/-3 -> 51/+7 | S top5 bollinger:z20 1A: 49/-5 -> 50/-8 | S low1% bollinger:z20 1A: 46/-6 -> 46/-4 | S high1% bollinger:width_rank .25A: 55/+2 -> 56/-1 | fail |
| Keltner | L low1% keltner:pos 1A: 50/+9 -> 50/+7 | S top5 keltner:pos 1A: 49/-5 -> 48/-16 | S low1% keltner:pos 1A: 52/+33 -> 47/-6 | S low1% keltner:pos .25A: 59/+6 -> 43/-26 | fail |
| TTM squeeze | L top5 ttm:mom .75A: 47/-14 -> 48/-14 | S bot5 ttm:mom 1A: 50/-6 -> 50/-4 | S low1% ttm:mom 1A: 47/+20 -> 48/-19 | S low1% ttm:mom .5A: 62/+37 -> 45/-33 | fail |
| Donchian | L low1% donchian55:pos 1A: 50/+4 -> 52/+6 | S donchian55:brk_up 1A: 49/-7 -> 49/-6 | S low1% donchian20:pos 1A: 48/+2 -> 47/-4 | S low1% donchian20:pos .25A: 50/-5 -> 46/-12 | fail |
| Turtle soup | L turtle_soup55:low .75A: 46/-14 -> 46/-17 | S turtle_soup55:low 1A: 49/-6 -> 49/-2 | S turtle_soup55:low .25A: 44/-9 -> 43/-15 | S turtle_soup55:low .5%: 50/-9 -> 56/-4 | fail |
| Supertrend | L low1% supertrend:dist 1A: 54/+17 -> 50/+6 | S high1% supertrend:dist 1A: 50/-9 -> 50/-10 | S high1% supertrend:dist .25A: 48/-7 -> 47/-13 | S high1% supertrend:dist .25A: 51/-5 -> 55/-3 | fail |
| Parabolic SAR | L low1% psar:dist 1A: 50/+5 -> 50/+4 | S psar:flip_up 1A: 49/-6 -> 48/-11 | S low1% psar:dist 1A: 48/+19 -> 46/-11 | S low1% psar:dist .25A: 57/+6 -> 45/-26 | fail |
| ADX/DMI | L low1% dmi:diff 1A: 50/+12 -> 49/+6 | S high1% dmi:diff 1A: 50/-2 -> 48/-16 | S low1% dmi:diff 1A: 53/+47 -> 51/+6 | S low1% dmi:diff .25A: 61/+12 -> 43/-30 | fail |
| Aroon | L low1% aroon25 .75A: 48/-4 -> 47/-7 | S top5 aroon25 1A: 50/-4 -> 48/-9 | S low5% aroon25 .25A: 43/-11 -> 43/-12 | S low1% aroon25 .75A: 48/+8 -> 44/-28 | fail |
| Ichimoku | L low5% ichimoku:cloud_dev .5A: 48/-6 -> 46/-18 | S high5% ichimoku:cloud_dev 1A: 49/-5 -> 47/-12 | S low1% ichimoku:kijun_dev 1A: 45/+9 -> 42/-24 | S low1% ichimoku:cloud_dev .75A: 61/+33 -> 33/-74 | fail |
| Heikin-Ashi | L low1% heikin:run .75A: 49/+1 -> 46/-14 | S high20% heikin:body 1A: 49/-5 -> 48/-8 | S low1% heikin:body 1A: 50/+7 -> 47/-10 | S low1% heikin:body .25A: 54/-0 -> 47/-13 | fail |
| Linear regression channel/slope | L low1% linreg60:chan_z 1A: 50/+9 -> 51/+7 | S linreg:pullback_dn .75A: 51/-0 -> 47/-13 | S low1% linreg60:chan_z 3%: 50/+15 -> 49/-1 | S low1% linreg60:slope 1A: 66/+42 -> 38/-48 | fail |
| Z-score 60 | L low1% zscore60 1A: 50/+7 -> 49/+2 | S top5 zscore60 1A: 49/-7 -> 49/-10 | S low1% zscore60 3%: 52/+33 -> 48/-3 | S low1% zscore60 .25A: 54/-3 -> 50/-12 | fail |
| Efficiency ratio | L low1% eff_ratio10 1A: 49/+10 -> 49/-3 | S high1% eff_ratio10 1A: 49/-3 -> 48/-10 | S low5% eff_ratio10 1A: 43/-1 -> 44/-11 | S low1% eff_ratio10 .5%: 50/-8 -> 49/-9 | fail |
| Hurst | L hurst<.4&z>1.5 .75A: 47/-9 -> 47/-12 | S top5 hurst100 1A: 51/+0 -> 49/-6 | - | - | fail |
| Fisher transform | L low5% fisher10 .75A: 48/-1 -> 47/-11 | S bot5 fisher10 1A: 48/-14 -> 51/-6 | S low1% fisher10 1A: 47/+15 -> 41/-25 | S high1% fisher10 .5%: 49/-8 -> 44/-13 | fail |
| Elder ray | L low5% elder:bear 1A: 48/-4 -> 47/-10 | S top5 elder:bull 1A: 49/-7 -> 49/-13 | S low1% elder:bear 1A: 54/+39 -> 49/-1 | S low1% elder:bull .25A: 61/+11 -> 44/-26 | fail |
| Force index | L low5% force2 1A: 48/-9 -> 48/-9 | S low1% force2 1A: 50/+9 -> 47/-17 | S low1% force13 1A: 53/+23 -> 44/-8 | S low1% force13 .25A: 59/+9 -> 49/-11 | fail |
| TSI | L low1% tsi .75A: 48/+1 -> 46/-15 | S bot5 tsi 1A: 49/-10 -> 50/-7 | S low1% tsi 3%: 48/+10 -> 46/-9 | S low1% tsi .75A: 61/+45 -> 32/-129 | fail |
| Coppock | L low5% coppock .75A: 47/-10 -> 46/-17 | S high1% coppock 1A: 54/+11 -> 51/-10 | S low1% coppock 3%: 51/+40 -> 50/-6 | S low1% coppock 1A: 69/+84 -> 38/-98 | fail |
| Vortex | L low1% vortex14 .75A: 48/-4 -> 46/-17 | S bot5 vortex14 1A: 48/-11 -> 50/-6 | S vortex:x_up .25A: 43/-9 -> 44/-13 | L low1% vortex14 .5%: 52/-6 -> 41/-18 | fail |
| Choppiness | L chop<38&dn .75A: 47/-8 -> 47/-10 | S high20% choppiness14 1A: 48/-8 -> 48/-10 | S low1% choppiness14 1A: 46/+19 -> 48/-5 | S low1% choppiness14 .25A: 58/+4 -> 50/-13 | fail |
| TD Sequential | L td:buy9 .75A: 48/-1 -> 47/-17 | S td:sell13 .75A: 49/-6 -> 47/-15 | S td:sell13 .25A: 42/-11 -> 46/-10 | L td:buy13 .5%: 48/-8 -> 45/-12 | fail |
| Psychological line | L low5% psycho12 .75A: 47/-6 -> 47/-12 | S high20% psycho12 1A: 48/-7 -> 48/-8 | S low1% psycho12 1A: 43/-4 -> 43/-13 | S high1% psycho12 .5%: 49/-9 -> 43/-15 | fail |
| RCI | L low1% rci9 1A: 51/+13 -> 47/-11 | S bot5 rci26 1A: 50/-7 -> 50/-5 | S rci:9&26<-80 1A: 43/+4 -> 42/-16 | S low1% rci26 .75A: 54/+18 -> 40/-47 | fail |
| Volume spike/dry/climax | L high20% volume:rel 1A: 46/-13 -> 47/-12 | S volume:spike3_dn 1A: 52/+16 -> 50/-1 | S high1% volume:rel 2%: 48/-4 -> 45/-14 | S high1% volume:rel .5%: 52/-6 -> 46/-12 | fail |
| ATR expansion / level / NR7 / inside | L atr:exp2_dn 1A: 47/-17 -> 48/-4 | S high1% atr:pct 1A: 56/+35 -> 57/+47 | S high1% atr:tr_exp 3%: 52/+9 -> 50/-2 | S high1% atr:pct 1A: 63/+84 -> 42/-68 | fail |
| Divergence (RSI/MACD/OBV/stoch) | L diverg_macd:bull .75A: 48/-6 -> 47/-11 | S diverg_macd:bear 1A: 49/-8 -> 49/-8 | S diverg_stoch:bull .25A: 45/-9 -> 44/-11 | S diverg_rsi:bull .5A: 51/+4 -> 50/+1 | fail |
| Momentum ROC 1-250 | L low1% roc3 1A: 52/+23 -> 50/+12 | S high1% roc250 1A: 55/+20 -> 53/+13 | S low1% roc5 1A: 57/+61 -> 48/-9 | S low1% roc60 1A: 81/+125 -> 24/-194 | fail |
| Streak | L low1% streak 1A: 50/+4 -> 47/-13 | S high20% streak 1A: 49/-6 -> 48/-8 | S high5% streak .25A: 42/-9 -> 43/-14 | L low1% streak .5%: 50/-8 -> 45/-14 | fail |
| IBS (close location) | L low20% ibs .75A: 47/-9 -> 46/-13 | S high20% ibs 1A: 48/-6 -> 49/-5 | S high5% ibs .5A: 39/-8 -> 44/-9 | L low1% ibs .5%: 46/-9 -> 44/-13 | fail |
| 52-week high | L low20% 52w_high .75A: 47/-10 -> 47/-11 | S bot5 52w_high 1A: 52/-4 -> 51/-4 | - | - | fail |
| Awesome osc | L low1% awesome .5A: 47/-7 -> 44/-29 | S bot5 awesome 1A: 50/-8 -> 50/-6 | S low1% awesome 3%: 47/+17 -> 46/-15 | S low1% awesome .75A: 63/+55 -> 33/-108 | fail |
| TRIX | L low5% trix15 .75A: 47/-7 -> 47/-12 | S high1% trix15 1A: 54/+11 -> 53/+10 | S low5% trix15 .75A: 46/+1 -> 48/-5 | S low1% trix15 1A: 75/+98 -> 27/-189 | fail |
| CMO | L low1% cmo14 .75A: 48/-3 -> 46/-15 | S high20% cmo14 1A: 48/-7 -> 49/-7 | S low1% cmo14 1A: 44/+2 -> 44/-17 | S low1% cmo14 .25A: 52/-2 -> 52/-3 | fail |
| Ultimate osc | L low1% ultimate 1A: 51/+15 -> 47/-5 | S bot5 ultimate 1A: 50/-3 -> 51/-0 | S low1% ultimate 1A: 43/-2 -> 42/-21 | S high1% ultimate .25A: 54/-1 -> 45/-17 | fail |
| Mass index | L high20% mass_index .75A: 46/-16 -> 47/-12 | S high1% mass_index 1A: 54/+11 -> 51/+8 | S high1% mass_index 2%: 49/+9 -> 49/-6 | S high1% mass_index .5%: 55/-5 -> 61/+1 | fail |
| GMMA | L gmma:dn .75A: 46/-9 -> 47/-10 | S gmma:up 1A: 48/-7 -> 48/-7 | S gmma:dn .25A: 41/-11 -> 44/-11 | L gmma:dn .5%: 47/-10 -> 43/-15 | fail |
| Rolling VWAP deviation | L low1% vwap5:dev 1A: 52/+12 -> 51/+8 | S high20% vwap5:dev 1A: 49/-5 -> 49/-8 | S low1% vwap20:dev 1A: 52/+41 -> 48/-2 | S low1% vwap20:dev .25A: 55/+2 -> 52/-9 | fail |
| Session VWAP dev / band | - | - | S high1% sess:vwap_dev/atr@bar2 .75A: 63/+46 -> 61/+23 | S high1% sess:vwap_dev/atr .5%: 52/-6 -> 43/-14 | fail |
| Session change / range position | - | - | S low1% sess:chg_from_pc/atr@bar4 .25A: 65/+16 -> 62/+11 | S low1% sess:chg_from_pc/atr .75A: 66/+43 -> 37/-34 | fail |
| Candles | L candle:3dn 1A: 48/-3 -> 48/-2 | S candle:3up 1A: 49/-4 -> 49/-5 | S candle:hammer .25A: 43/-8 -> 45/-12 | L candle:3dn .5%: 49/-8 -> 45/-13 | fail |
| Season: weekday | L season:weekday1 .75A: 47/-10 -> 46/-13 | S season:weekday3 1A: 50/-3 -> 48/-5 | - | - | fail |
| Season: month | L season:month9 1A: 47/-10 -> 47/-9 | S season:month12 1A: 49/-5 -> 50/-2 | - | - | fail |
| Season: month turn | L season:last_day3 1A: 51/+6 -> 49/-12 | S season:last_day1 1A: 51/-1 -> 52/+9 | - | - | fail |
| Time of day | - | - | S time:bar1 .25A: 49/-9 -> 47/-13 | L time:bar25 .5%: 56/-2 -> 46/-14 | fail |