"""検証エンジン: 日 x 5分バーの2次元配列で、1日1回の売買ルールを高速に評価する。

約束事
- シグナルはバーの「終値で確定」→ 次のバーの始値で約定（先読みしない）
- 引け(15:55バーの終値)で必ず手仕舞い。オーバーナイトなし
- コストは片道 cost_bp（ベーシスポイント）を往復分差し引く
"""
import numpy as np, pandas as pd

NB = 78  # 9:30-16:00 の5分バー数


def load(path5, start_min=570, nb=NB, since=None, until=None):
    d = pd.read_parquet(path5)
    if since: d = d[d.index >= since]
    if until: d = d[d.index < until]
    d['date'] = d.index.date
    d['k'] = (d.index.hour * 60 + d.index.minute - start_min) // 5
    days = np.array(sorted(d.date.unique()))
    di = {x: i for i, x in enumerate(days)}
    D = len(days)
    A = {c: np.full((D, nb), np.nan) for c in ['Open', 'High', 'Low', 'Close', 'Volume']}
    r = d.date.map(di).values
    for c in A:
        A[c][r, d.k.values] = d[c].values
    # 半日立会いなど: 欠けたバーは直前値で埋めず NaN のまま。最後の有効バーを引けとする
    A['last'] = np.array([np.where(~np.isnan(row))[0].max() for row in A['Close']])
    A['days'] = pd.to_datetime(days)
    # 前日終値
    lastc = A['Close'][np.arange(D), A['last']]
    A['prevclose'] = np.r_[np.nan, lastc[:-1]]
    # VWAP (典型価格ベース)
    tp = (A['High'] + A['Low'] + A['Close']) / 3
    v = np.nan_to_num(A['Volume'])
    A['vwap'] = np.cumsum(np.nan_to_num(tp) * v, 1) / np.maximum(np.cumsum(v, 1), 1)
    return A


def simulate(A, sig, stop=None, target=None, trail=None, exit_bar=None, cost_bp=1.0, one_trade=True):
    """sig: (D,NB) 配列。+1/-1 をバー終値で出したら次バー始値でエントリー。
    stop/target: (D,NB) の価格配列（エントリー後のバーで高安にタッチしたら約定。
    同一バーで両方タッチは保守的に stop 優先）。
    trail: 関数 trail(A, d, k, side) -> 価格 or nan（バー終値で判定し次バー始値で決済）
    exit_bar: 強制手仕舞いバー index（その終値で決済）。None なら引け。
    戻り値: トレード DataFrame
    """
    O, H, L, C = A['Open'], A['High'], A['Low'], A['Close']
    D = O.shape[0]
    out = []
    for d in range(D):
        last = A['last'][d] if exit_bar is None else min(exit_bar, A['last'][d])
        ks = np.where((sig[d] != 0) & ~np.isnan(sig[d]))[0]
        ks = ks[ks < last]
        k0 = 0
        for k in ks:
            if k < k0:
                continue
            side = int(np.sign(sig[d, k]))
            ek = k + 1
            ep = O[d, ek]
            if np.isnan(ep):
                continue
            xp, xk, why = None, None, 'eod'
            for j in range(ek, last + 1):
                if stop is not None:
                    s = stop[d, k]
                    if not np.isnan(s):
                        if side > 0 and L[d, j] <= s:
                            xp = min(O[d, j], s) if j > ek else s; xk = j; why = 'stop'; break
                        if side < 0 and H[d, j] >= s:
                            xp = max(O[d, j], s) if j > ek else s; xk = j; why = 'stop'; break
                if target is not None:
                    tg = target[d, k]
                    if not np.isnan(tg):
                        if side > 0 and H[d, j] >= tg:
                            xp = max(O[d, j], tg) if j > ek else tg; xk = j; why = 'tgt'; break
                        if side < 0 and L[d, j] <= tg:
                            xp = min(O[d, j], tg) if j > ek else tg; xk = j; why = 'tgt'; break
                if trail is not None and j < last:
                    if trail(A, d, j, side):
                        xk = j + 1; xp = O[d, j + 1]; why = 'trail'; break
            if xp is None:
                xk = last
                while np.isnan(C[d, xk]) and xk > ek:   # 決済足が欠けていたら直前の有効な足
                    xk -= 1
                xp = C[d, xk]
                if np.isnan(xp):
                    continue
            ret = side * (xp / ep - 1) * 1e4 - 2 * cost_bp
            out.append((A['days'][d], side, ek, xk, ep, xp, ret, why))
            k0 = xk + 1
            if one_trade:
                break
    return pd.DataFrame(out, columns=['date', 'side', 'ek', 'xk', 'ep', 'xp', 'bp', 'why'])


def stats(t, split='2021-01-01', label=''):
    rows = []
    for name, x in [('IS', t[t.date < split]), ('OOS', t[t.date >= split])]:
        if len(x) == 0:
            rows.append((label, name, 0) + (np.nan,) * 6); continue
        r = x.bp.values
        daily = x.groupby('date').bp.sum()
        nd = 252 * (len(daily) / max(1, (x.date.max() - x.date.min()).days / 365.25 * 252))
        # 年率シャープ: トレードしない日を0として全営業日で計算
        span = pd.bdate_range(x.date.min(), x.date.max())
        full = daily.reindex(span, fill_value=0.0)
        sh = full.mean() / full.std() * np.sqrt(252) if full.std() > 0 else np.nan
        eq = np.cumsum(r)
        dd = (eq - np.maximum.accumulate(np.r_[0, eq])[1:]).min()
        pf = r[r > 0].sum() / -r[r < 0].sum() if (r < 0).any() else np.inf
        t_ = r.mean() / (r.std(ddof=1) / np.sqrt(len(r))) if len(r) > 1 else np.nan
        rows.append((label, name, len(r), round(r.mean(), 2), round(t_, 2), round((r > 0).mean() * 100, 1),
                     round(pf, 2), round(sh, 2), round(dd, 0)))
    return pd.DataFrame(rows, columns=['rule', 'set', 'n', 'avg_bp', 't', 'win%', 'PF', 'Sharpe', 'maxDD_bp'])
