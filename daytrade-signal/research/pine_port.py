"""Pine Script (nbm_strategy.pine) と同じロジックを 1本ずつ逐次処理で再現する。
Pine 版の数字の根拠はこのファイル。lib.py のベクトル版と突き合わせて取り違えを防ぐ。

約定: シグナル足の次の足の始値。引けは最終足の終値で全決済（Pine の close_all(immediately=true)）。
"""
import sys, numpy as np, pandas as pd

LOOKBACK, MULT, CHECK_MIN, TF_MIN, SESS_MIN = 14, 1.0, 30, 5, 390


def run(df, cost_bp=1.0, lookback=LOOKBACK, mult=MULT, check_min=CHECK_MIN):
    ncols = SESS_MIN // TF_MIN
    hist = np.full((lookback, ncols), np.nan); ptr = 0; stored = 0
    today = None; day_open = prev_close = last_close = np.nan
    pos = 0; pending = None; entry = None; trades = []
    dates = df.index.date
    last_of_day = np.r_[dates[1:] != dates[:-1], True]
    O, H, L, C, V = (df[c].values for c in ['Open', 'High', 'Low', 'Close', 'Volume'])
    tmin = df.index.hour.values * 60 + df.index.minute.values - 570
    for i in range(len(df)):
        new = i == 0 or dates[i] != dates[i - 1]
        if new:
            if today is not None:
                hist[ptr] = today; ptr = (ptr + 1) % lookback; stored += 1
            prev_close = last_close; day_open = O[i]; cpv = cv = 0.0
            today = np.full(ncols, np.nan)
        # 前の足で出た注文をこの足の始値で約定
        if pending is not None:
            kind, side = pending; pending = None
            if kind == 'entry':
                entry = (dates[i], side, O[i])
            elif entry is not None:
                trades.append(entry + (O[i], 'trail')); entry = None
        cpv += (H[i] + L[i] + C[i]) / 3 * V[i]; cv += V[i]
        vwap = cpv / cv if cv > 0 else (H[i] + L[i] + C[i]) / 3
        idx = tmin[i] // TF_MIN
        sigma = np.nan
        if 0 <= idx < ncols:
            today[idx] = abs(C[i] / day_open - 1)
            if stored >= lookback:
                col = hist[:, idx]; n = (~np.isnan(col)).sum()
                if n >= (lookback + 1) // 2:
                    sigma = np.nanmean(col)
        ub = max(day_open, prev_close) * (1 + mult * sigma) if not np.isnan(prev_close) else np.nan
        lb = min(day_open, prev_close) * (1 - mult * sigma) if not np.isnan(prev_close) else np.nan
        mins_close = tmin[i] + TF_MIN
        is_check = mins_close >= check_min and mins_close % check_min == 0
        is_last = last_of_day[i] or mins_close >= SESS_MIN
        if is_last:
            if entry is not None:
                trades.append(entry + (C[i], 'eod')); entry = None
            pending = None; pos = 0
        elif is_check:
            if pos == 1:
                if C[i] < (vwap if np.isnan(ub) else max(ub, vwap)):
                    pending = ('exit', 0); pos = 0
            elif pos == -1:
                if C[i] > (vwap if np.isnan(lb) else min(lb, vwap)):
                    pending = ('exit', 0); pos = 0
            elif not np.isnan(ub):
                if C[i] > ub:
                    pending = ('entry', 1); pos = 1
                elif C[i] < lb:
                    pending = ('entry', -1); pos = -1
        last_close = C[i]
    t = pd.DataFrame(trades, columns=['date', 'side', 'ep', 'xp', 'why'])
    t['date'] = pd.to_datetime(t.date)
    t['bp'] = t.side * (t.xp / t.ep - 1) * 1e4 - 2 * cost_bp
    return t


if __name__ == '__main__':
    from lib import stats
    df = pd.read_parquet(sys.argv[1])
    pd.set_option('display.width', 200)
    res = []
    for c in [0.0, 0.5, 1.0, 2.0]:
        t = run(df, cost_bp=c); res.append(stats(t, label=f'NBM cost{c}bp'))
        if c == 1.0:
            t.to_csv('trades_pine_port.csv', index=False)
            tt = t
    print(pd.concat(res).to_string(index=False))
    print('\n年別 (cost1bp):'); print(tt.groupby(tt.date.dt.year).bp.agg(['count', 'sum', 'mean']).round(1).to_string())
    print('\nロング/ショート別 (cost1bp):'); print(tt.groupby('side').bp.agg(['count', 'sum', 'mean']).round(1).to_string())
    # パラメータ近傍の頑健性 (全期間, cost1bp)
    print('\n近傍パラメータ (全期間 Sharpe / 平均bp):')
    for lb_ in [10, 14, 20]:
        for m in [0.8, 1.0, 1.2]:
            for ck in [15, 30, 60]:
                x = run(df, 1.0, lb_, m, ck); s = stats(x, split='2100-01-01')
                print(f'  日数{lb_:>2} 倍率{m} 判定{ck:>2}分: Sharpe {s.Sharpe[0]:5.2f}  平均 {s.avg_bp[0]:5.2f}bp  n={s.n[0]}')
