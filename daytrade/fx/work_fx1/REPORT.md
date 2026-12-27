# FX1 technical indicators, RR 1:1, 9 pairs, design 2007-2015 / validate 2016-2023
**No rule reaches 70%.** Nothing in the screen (259,200 configs) or the combos (348,480) has t>3 in both halves. One post-hoc candidate survives a robustness check (finalist.py); treat it as a hypothesis for SEALED, not a proven edge.

t = trade-weighted, day-clustered (lead's formula) for real data and null alike; fxlib t_day was not used for selection. A first 4h pass that used t_day was discarded (it gave t up to 11 with avgR<=0). Net of measured spread + 0.2 pip; +3 pips for entries within 5 min after high-impact news (screen, combo and vote; NOT in finalist.py, which has no calendar in SEALED). Entries 16:00-18:00 NY excluded. Trend sign = continuation, '*' signals use the textbook direction, '_exit' = leaving the extreme zone; both readings tested. Screen entries may overlap; finalist is one trade at a time per pair.

## Null (same clock time, side and pair, days shuffled inside each half)
|stage|configs|real max win D / max t D / best min(t D,t V)|null, max over replicates|
|---|---|---|---|
|4h pooled|43,200|60.6 / 3.21 / 1.80|60.1 / 3.59 / 2.08 (5 reps)|
|1h pooled|43,200|64.1 / 4.57 / 1.92|60.7 / 3.46 / 1.85|
|15m pooled|43,200|61.6 / 3.44 / 2.30|63.3 / 4.10 / 1.70|
|5m pooled|43,200|61.8 / 3.24 / 1.57|58.7 / 2.41 / 1.46|
|per pair, 4 timeframes|86,400|59.3 / 4.19 / 2.08|61.4 / 3.98 / 1.91|
|event + 1-2 state filters (60 design-chosen bases)|348,480|67.5 / 5.01 / 2.73|60.9 / 3.58 / 2.75 (bases not re-chosen, so its design columns are too lenient; compare the min-t)|
|RSI follow-up grid|8,064|64.8 / 3.69 / 3.09|64.5 / 3.92 / 2.74 (20 reps)|
Of 334 pooled configs with design t>2, only 28% stay positive in validate (mean +0.083R -> -0.018R). Of 3,012 combos with design t>3, 27% do (+0.084R -> -0.009R, win 50.3%).

## Best per concept (chosen on design only)
|concept|configs|best on DESIGN|design n/win/avgR/t|validate n/win/avgR/t|t>3 both|
|---|---|---|---|---|---|
|MA deviation (kairi)|13764|kairi75_3 60m contra lateNY vol:low 40p|1062/56.5/+0.049/2.8|893/48.3/-0.031/-2.1|0|
|Hull MA|6852|hma55_turn 240m trend lateNY vol:high .25A|363/54.8/+0.105/2.4|274/43.4/-0.035/-0.8|0|
|EMA cross|2244|ema5x20 240m trend Tokyo vol:low 40p|691/54.6/+0.077/2.1|546/50.0/+0.022/0.6|0|
|SMA cross|1488|sma5x25 240m trend Tokyo vol:any 40p|1836/53.8/+0.073/3.0|1685/49.8/+0.010/0.4|0|
|Price vs EMA|1728|price_ema200 240m contra Tokyo vol:high 1A|278/57.2/+0.072/2.4|249/49.8/-0.024/-0.8|0|
|Perfect order|792|perfect_order 240m trend Tokyo vol:low 40p|317/55.5/+0.086/1.6|274/48.9/-0.024/-0.5|0|
|EMA20 pullback|864|pullback_ema20 60m contra lateNY vol:high .25A|2225/51.9/+0.038/1.8|1467/47.4/-0.029/-1.4|0|
|KAMA|1728|kama_slope 240m contra lateNY vol:low 1A|1015/51.7/+0.009/1.3|811/45.9/-0.019/-2.3|0|
|ZLEMA|864|zlema12x26 240m trend Tokyo vol:low 40p|1280/53.9/+0.076/2.4|992/48.2/-0.053/-1.8|0|
|ALMA|1728|alma50_turn 60m trend Tokyo vol:any .5A|6038/51.3/+0.024/1.9|5638/49.6/-0.009/-0.7|0|
|MACD|4680|macd_sig_counter 60m trend London vol:low .5A|1864/53.2/+0.065/2.8|1560/50.6/+0.003/0.1|0|
|RSI(14)|3672|rsi14_70_exit 60m contra lateNY vol:high .5A|977/55.7/+0.061/3.3|715/45.7/-0.024/-1.2|0|
|RSI(2)|3384|rsi2_98 60m contra lateNY vol:low 40p|716/58.2/+0.072/3.3|560/50.7/-0.005/-0.3|0|
|Connors RSI|3300|crsi_92 60m contra lateNY vol:low 40p|554/60.1/+0.087/3.1|522/51.3/-0.021/-1.0|0|
|StochRSI|1728|stochrsi_95 240m trend overlap vol:high 1A|384/54.7/+0.074/2.5|295/45.1/-0.020/-0.8|0|
|Stochastics|4080|stoch_95 15m contra lateNY vol:any 40p|3867/55.5/+0.044/3.4|5533/49.3/-0.007/-1.0|0|
|Williams %R|3228|wpr_1 60m contra lateNY vol:high 20p|454/63.2/+0.233/4.6|386/49.7/+0.018/0.4|0|
|CCI|3180|cci_100 240m trend London vol:high .5A|463/55.7/+0.093/2.0|320/48.8/-0.012/-0.2|0|
|RCI|5916|rci3_align 5m contra lateNY vol:any 40p|5010/54.9/+0.041/3.2|5530/50.3/-0.000/-0.1|0|
|Bollinger %b|4560|bb20_3 60m trend overlap vol:any 40p|1630/52.5/+0.074/3.0|1517/50.2/-0.008/-0.3|0|
|Band walk|852|bandwalk 240m trend Tokyo vol:high .25A|663/54.3/+0.072/1.5|548/48.4/-0.039/-0.8|0|
|BB squeeze break|792|squeeze_break 5m trend Tokyo vol:high 1A|11339/50.8/+0.019/2.0|7133/48.6/-0.010/-1.1|0|
|BB-in-Keltner squeeze|792|ttm_squeeze 240m trend London vol:any 1A|467/53.5/+0.057/2.2|428/50.9/+0.042/1.7|0|
|Keltner|3204|kelt_2 240m trend overlap vol:any 1A|1160/54.1/+0.046/3.0|958/48.9/-0.000/-0.0|0|
|Donchian|2568|donch55 5m contra lateNY vol:low 40p|9037/54.8/+0.032/3.2|8975/49.6/-0.010/-1.3|0|
|Donchian false break|2592|turtlesoup55* 240m contra lateNY vol:high 40p|532/54.3/+0.083/2.1|454/45.8/-0.050/-1.5|0|
|Supertrend|2412|supertrend10_3 240m trend Tokyo vol:low 40p|279/60.2/+0.192/3.2|246/50.4/+0.007/0.1|0|
|Parabolic SAR|1728|psar 240m trend NY vol:high 1A|1390/50.2/+0.024/1.9|1239/47.3/-0.022/-1.9|0|
|ADX/DMI|3096|adx_peak 5m trend London vol:high 1A|4083/52.5/+0.038/2.6|3188/49.9/-0.004/-0.3|0|
|Aroon|1716|aroon25 60m trend London vol:high 1A|1509/52.6/+0.035/2.2|1224/48.7/+0.001/0.1|0|
|Ichimoku|3360|ichi_3 240m trend Tokyo vol:high 40p|503/53.9/+0.077/1.7|415/53.5/+0.053/1.1|0|
|Heikin-Ashi|3360|ha_run8_exit 240m contra London vol:low .5A|317/58.0/+0.148/2.9|265/53.2/-0.010/-0.2|0|
|Regression channel|7812|regch100_3_exit 60m contra NY vol:high .5A|726/55.1/+0.086/3.1|585/47.0/-0.024/-0.8|0|
|z-score|6624|z50_3.5_exit 5m contra NY vol:high 40p|2463/53.3/+0.078/3.2|1716/46.4/-0.045/-1.7|0|
|Efficiency ratio|1344|er20_0.7 60m contra lateNY vol:any 40p|255/58.0/+0.089/2.2|240/49.6/+0.041/1.3|0|
|Variance ratio/Hurst|1272|vr_low_bb2 240m trend Tokyo vol:any 40p|326/59.2/+0.174/3.0|293/52.2/+0.023/0.4|0|
|Fisher|2544|fisher_2.5 240m contra London vol:low .5A|262/56.9/+0.091/1.7|210/50.0/-0.019/-0.3|0|
|TSI|3192|tsi_30 15m contra lateNY vol:low 20p|988/55.7/+0.064/2.2|865/49.0/-0.062/-2.5|0|
|Vortex|864|vortex14 240m contra Tokyo vol:high 1A|1033/52.6/+0.044/2.1|839/47.1/-0.028/-1.3|0|
|Choppiness|1560|chop61_break 5m trend Tokyo vol:high 1A|5822/50.5/+0.017/1.9|5937/47.9/-0.020/-2.4|0|
|TD Sequential|1488|td13 240m trend Tokyo vol:any .25A|266/56.8/+0.139/2.2|243/50.2/-0.005/-0.1|0|
|FX-day mean (VWAP-like)|3888|daymean_dev.4_exit 5m contra lateNY vol:high 1A|4476/51.1/+0.020/2.6|3140/44.3/-0.019/-2.7|0|
|London-anchored mean|2892|lonmean_dev.4_exit 60m contra lateNY vol:high 1A|1038/54.4/+0.025/2.4|837/43.0/-0.026/-2.2|0|
|Move since 17:00 NY / ATR|3744|dayret_1.5 60m contra all vol:high 20p|301/64.1/+0.253/4.2|280/49.3/-0.036/-0.5|0|
|Divergence|2328|div_macdh* 60m trend London vol:high 40p|517/54.9/+0.098/1.9|440/48.2/-0.029/-0.6|0|
|Hidden divergence|2280|hdiv_rsi* 240m trend Tokyo vol:any .25A|500/57.2/+0.145/2.9|444/50.2/-0.009/-0.2|0|
|ATR expansion bar|1308|atrx3 15m trend London vol:high 40p|564/58.5/+0.161/3.2|409/49.4/-0.017/-0.3|0|
|NR7 break|828|nr7_break 240m contra lateNY vol:any 1A|779/53.0/+0.018/1.7|605/48.6/-0.016/-1.9|0|
|Donchian after contraction|492|contract_donch20 240m trend all vol:any .25A|377/54.1/+0.090/1.8|256/57.4/+0.135/2.1|0|
|Donchian after expansion|672|expand_donch20 5m contra lateNY vol:low 1A|929/55.4/+0.023/1.6|722/49.0/-0.013/-0.9|0|
|Candle streak|1416|streak5 60m contra lateNY vol:low .5A|710/55.4/+0.051/3.3|658/51.2/-0.010/-0.6|0|
|Multi-timeframe|3552|mtf_align 60m trend Tokyo vol:low .5A|289/57.8/+0.179/3.4|253/53.8/+0.037/0.7|0|
|Currency strength|7164|csi48_one2.5 5m contra lateNY vol:high .5A|1092/54.8/+0.059/3.1|985/50.2/+0.003/0.1|0|

## Voting
* Unweighted vote of 22 states (|sum|>=12/15/18, both directions): fails everywhere, avgR -0.01..-0.05.
* Ridge vote (weights and threshold from design only), 1h, top 1%, 0.25 ATR: design n=4511 win 56.9 +0.129R t 5.99; validate n=3900 win 53.4 +0.063R t 2.83 (null best validate t 1.88). Half the edge is lost, validate t<3, and it leans on entries 18:00-20:00 NY just after rollover, where bid-only data and hourly median spreads are least reliable. Without those: validate +0.045R t 1.7. Not a finalist.

## Late-NY fade (Williams %R 1h extreme, 12-16 NY)
Win 55-56% in both halves but only +0.01..+0.03R at ATR distances: the win rate comes from small time-exit gains. About zero at SLIP=1.0. Not tradeable.

## Candidate: RSI-extreme continuation (finalist.py)
15m RSI14 leaves >TH -> buy (mirror for sell), entry 08:00-12:00 NY, ATR20 < 0.9 x its 250-day median, TP=SL=0.25 ATR (about 20 pips).
|variant|SLIP|design n/days/win/avgR/t|validate|
|---|---|---|---|
|A TH82|0.2|427/237/57.6/+0.161/3.37|386/251/59.6/+0.168/3.38|
|A|1.0|56.7/+0.122/2.54|59.1/+0.122/2.44|
|B TH85|0.2|182/111/62.1/+0.257/3.36|168/107/64.3/+0.263/3.51|
|B|1.0|61.5/+0.217/2.84|63.7/+0.215/2.86|
A: 15/17 years positive. Dose-response in both halves: TH 70/75/78/80/82/85 = -.03/.00/+.03/+.08/+.16/+.25 (D), -.03/-.02/+.06/+.11/+.16/+.26 (V). RSI9 and RSI21 show the same shape. finalist.py is a separate implementation that reproduces the table.
Against it:
1. **Found by looking at both halves**: it was picked from a list sorted by min(t D,t V), and TH 82/85 came after that. Validate is therefore NOT out of sample; only SEALED is.
2. The low-vol and NY-morning filters are essential: any vol +0.039/+0.011R (TH80), London +0.02/-0.01, 12-16 NY -0.12/-0.13. 60m bars fail; onset instead of exit is weak. 
3. B has under 200 trades per half. A's first-trade-of-day-only t is 2.85/2.04. t falls below 3 at SLIP=1.0. 
4. About 48 trades a year for A over 9 pairs, clustered on few days; 2022 had 9 trades and lost.
SEALED note: loads 2022-06..2023 research days only to warm up the ATR median; the SEALED path itself is untested.
