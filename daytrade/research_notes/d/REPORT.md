# Team D: portfolio win rate, ETFs, exit engineering
Data: dt/research only. Design 2010-2019, validate 2020-2025-06. Net = after 10bp round trip (20bp also shown).

## Result
One real effect survives: **buy the deepest opening gap-downs on market-panic mornings, sell at +2% or at the close, no stop.** Everything else fails 70% win with positive expectancy.

| variant | period | trades/days | TRADE win | breakeven | net/trade | PF | t (daily) | DAY win | at 20bp: win / net |
|---|---|---|---|---|---|---|---|---|---|
| 1 | design | 457/152 | 80.1% | 65.2% | +78bp | 2.15 | 3.1 | 75.0% | 79.2% / +68 |
| 1 | validate | 316/87 | 79.7% | 62.6% | +84bp | 2.36 | 4.2 | 71.3% | 78.5% / +74 |
| 2 | design | 600/120 | 74.3% | 57.9% | +69bp | 2.11 | 5.8 | 75.8% | 73.8% / +59 |
| 2 | validate | 250/50 | 78.4% | 61.3% | +82bp | 2.29 | 4.4 | 76.0% | 77.2% / +72 |

- V1: Nikkei futures (NKD=F) last session < -1.5%; liquid names opening -5% to -15%; 5 deepest. All 16 years positive. About 15 days/yr, 50 trades/yr.
- V2: median opening gap of the liquid universe < -1.5%; 5 deepest gaps. All 16 years positive. About 11 days/yr.
- The two overlap heavily: treat them as one idea, not two independent confirmations.
- Plateau (V1): depth 3/4/5/6/7% gives design win 74/77/80/83/86, validate 76/77/80/81/82, net +63 to +108bp. TP 1.5-3% keeps win above 71%.
- Control: same -5% gaps when futures are not down (> -0.5%): win 67/63%, net -4/-17bp. The market condition is the edge; single-name gaps are news.
- Same exit, random name, all days: 48% win, -11/-14bp. Random name on panic days: 54/57%, +1/+5bp. Random high-vol name on panic days: 65/69%, +19/+42bp.

### Weak points
1. **Execution decides it.** The gap is known only when the auction prints. Implementable form: opening-only limit buy at -5%, names chosen from pre-open indicative quotes. Ranking on a gap with 1% noise still gives 79/80% win, +67/+77bp.
2. Slippage of 30bp on entry: 77/75% win, +59/+67bp. 50bp: 74/74%, +46/+57. 100bp: 68/65%, +14/-2 (dead).
3. The bounce is fast: most TP hits fall in the 09:00 bar. Hourly sample 2024-2025H1 (112 trades, 30 days): auction 79.5%, +70bp; entry at 10:00 66.1%, +39bp (t 1.6); auction entry but no TP credit in the first hour 67.9%, +7bp. The sell limit must be live right after the fill. The 09:00 bar open equals the auction price in this data, so it is NOT an independent delay test.
4. No stop: worst trade -13%, worst day -9.1% (5 correlated names). Avg loser about -3.3%. Size for that.
5. V1's -5% depth was set after its validation numbers for neighbouring depths had been printed, so its validation is not pristine. V2 was picked on design before validation was opened.
6. Data omits delisted names, which flatters buying falls; size of the bias unknown.
7. The daily t for V1 design weakens to 2.0 at +30bp slippage and 1.1 at +50bp.

## 1. Portfolio-level win rate: negative
- 7 anomalies, 2 hand combos, 4 walk-forward models; N=5/10/20; raw and code-group neutral; long/short, hedged with 1306, or unhedged: 312 configurations.
- **Best DAY win: 54.1% design, 56.3% validate. Best TRADE win: 56.0 / 56.4%.** (Best = short 5 highest-vol names, hedged: day 52.6/56.3%, trade 56.0/56.4%.)
- Reason: 70% winning days needs net mean = 0.524 daily sd, an annual Sharpe of about 8.2. The best basket had 1.5 in validation. More names cut noise but also cut the edge (+4/+7bp at N=5, about -1bp at N=20 for the combo).
- Gross edge sits on the SHORT side (overheated, high-vol, prior-day winners, 15-40bp); long side of ordinary days is under 7bp gross, below cost. Shorts may be unborrowable.
- Hedging the finalist with 1306 LOWERS day win (V2 76 to 64%): part of the profit is the market bounce itself.
- "Sector neutral" here is only first digit of the stock code; no sector file was available.

## 2. ETFs 1306/1321/1570/1357: no finalist
- 162 condition tests. Highest win 64% design (1357 short after a >2% intraday rise; 57% validate). No condition had t>2 in both periods; design and validate t correlate only 0.14.
- Weekday, turn of month, VIX level and gap direction: nothing stable.
- Most coherent: buy after S&P < -2%: 1306 +21/+27bp gross, win 56/56%, t 1.8/1.8; 1321 +22/+25bp, win 52/59%. Same panic effect, weaker.

## 3. Exit engineering
- No drift: P(TP first) = SL/(TP+SL). Any win rate is available, gross expectancy stays 0, net = -cost.
- Breakeven net win = (SL+c)/(TP+SL). The needed gain over random is c/(TP+SL): tiny targets make cost dominate.
- An exit cannot create edge. Gross edge per trade must exceed cost whatever the win rate.
- Hold to close at 2% daily vol: 70% net wins needs 115bp gross drift. Simulated drift needed to break even: TP1%/no SL 25bp (win 67%); TP0.5%/no SL 46bp (83%); TP0.3%/SL3% 84bp (91%).
- 60,000 random real entries, 10bp cost:

| TP / SL | win | breakeven | net |
|---|---|---|---|
| none | 46.8 | 50.9 | -11 |
| 1% / 1% | 45.5 | 54.5 | -16 |
| 1% / 3% | 55.9 | 62.3 | -13 |
| 0.5% / none | 71.6 | 78.5 | -13 |
| 0.3% / 3% | 78.4 | 89.2 | -20 |
| 0.3% / none | 80.5 | 88.7 | -14 |

- So 80% wins from random entries still loses 14bp a trade.
- Best exit for the real signal: limit +2%, no stop, close at end. V1 hold to close: 58/60% win, +115/+124bp. TP2%: 80/80%, +78/+84bp. The TP gives up about a third of the profit in exchange for 20 points of win rate and a higher t in both periods.
- Stops hurt. V2 on daily bars (stop assumed first): SL 3% gives 59/58% win, +4/-6bp. Hourly bars, wider sample: SL 5% 70.6%, +12bp versus 77.8%, +65bp without.

## Near miss: overheated short
Prior day >+10%, gap >+3%, short 5, TP2%: win 84.6/81.4%, net +40/+23bp, but validate t 1.2, worst day -25%/-17%, needs borrow and limit-up risk. Held to close it is stronger (+194/+121bp, t 6.0/3.3) with only 64/58% wins. Not submitted.

## Configurations tried
Baskets 84 + 312; events 250; ETF 162; panic/short plateau about 70; pre-open-only 40; fills, stops, checks about 100. **About 1,000 in total**, roughly 200 of them on the panic-open family.

## Files
feat.py builds f.parquet; scan1, ml, port (part 1); etf (part 2); exitmath, exitreal (part 3); ev, plat, preopen, fill, yorisashi, final_plat, checks (finalist path); finalist.py (frozen).
