"""FX 検証エンジン（イベント型）

価格の定義: price_at(T) = 開始時刻が T より前の最後の1分足の終値（= 時刻 T 直前の価格）。
T から tol 以上離れていたら欠損扱い。シグナルは必ず T より前の情報だけで作る。
"""
import numpy as np, pandas as pd

COST = {'usdjpy': .25, 'eurusd': .25, 'gbpusd': .3, 'audusd': .3, 'usdcad': .3, 'usdchf': .3, 'nzdusd': .4,
        'eurjpy': .3, 'gbpjpy': .5, 'audjpy': .4, 'eurgbp': .4, 'xauusd': .75, 'spxusd': .5}
SPLIT = '2019-01-01'


def load(path):
    d = pd.read_parquet(path)
    idx = pd.DatetimeIndex(d.ts).tz_convert('UTC')
    if '/hist/' in path:
        # HF 版 Histdata は米国夏時間の期間だけ 60 分遅れている（Oanda との相関で確認）→ 補正
        off = idx.tz_convert('America/New_York').tz_localize(None) - idx.tz_localize(None)
        dst = np.asarray(off == pd.Timedelta(hours=-4))
        idx = idx - pd.to_timedelta(np.where(dst, 60, 0), unit='min')
    d = d.set_index(idx)[['open', 'high', 'low', 'close']]
    return d[~d.index.duplicated()].sort_index()


class Px:
    def __init__(self, df):
        self.df = df
        self.t = df.index.as_unit('s').asi8 // 60          # 分単位の整数（pandas の時刻単位に依存しない）
        self.c = df.close.values; self.o = df.open.values; self.h = df.high.values; self.l = df.low.values

    def at(self, times, tol=5):
        """times: DatetimeIndex(UTC)。時刻直前の価格"""
        q = np.asarray(pd.DatetimeIndex(times).as_unit('s').asi8 // 60)
        nat = pd.isna(pd.DatetimeIndex(times))
        i = np.searchsorted(self.t, q, side='left') - 1      # 開始 < T の最後の足
        ok = (i >= 0) & (q - self.t[np.clip(i, 0, None)] <= tol) & ~nat
        out = np.full(len(q), np.nan); out[ok] = self.c[i[ok]]
        return out

    def window(self, t0, t1):
        a = np.searchsorted(self.t, int(pd.Timestamp(t0).timestamp()) // 60); b = np.searchsorted(self.t, int(pd.Timestamp(t1).timestamp()) // 60)
        return a, b


def trades(px, entry, exit_, side, cost_bp, label_dates=None):
    """entry/exit_: DatetimeIndex, side: +1/-1 配列。戻り: date, side, bp"""
    side = np.asarray(side, float)
    pe, px_ = px.at(entry), px.at(exit_)
    bp = side * (px_ / pe - 1) * 1e4 - 2 * cost_bp
    t = pd.DataFrame({'date': pd.DatetimeIndex(entry).tz_localize(None) if label_dates is None else label_dates,
                      'side': side, 'bp': bp, 'gross': bp + 2 * cost_bp})
    return t[np.isfinite(t.bp) & (t.side != 0)].reset_index(drop=True)


def summarize(t, split=SPLIT):
    rows = {}
    for nm, x in [('IS', t[t.date < split]), ('OOS', t[t.date >= split])]:
        if len(x) < 2:
            rows[nm] = dict(n=len(x)); continue
        r = x.bp.values; daily = x.groupby(x.date.dt.normalize()).bp.sum()
        full = daily.reindex(pd.bdate_range(daily.index.min(), daily.index.max()), fill_value=0)
        rows[nm] = dict(n=len(r), avg=round(r.mean(), 2), t=round(r.mean() / r.std(ddof=1) * np.sqrt(len(r)), 2),
                        win=round((r > 0).mean() * 100, 1), sharpe=round(full.mean() / full.std() * np.sqrt(252), 2),
                        total=round(r.sum(), 0))
    return rows


def fmt(rows, keys=('IS', 'OOS')):
    s = []
    for k in keys:
        r = rows.get(k, {})
        s.append(f"{k} n={r.get('n',0):>5} {r.get('avg',np.nan):+6.2f}bp t={r.get('t',np.nan):+5.2f} Sh={r.get('sharpe',np.nan):+5.2f}")
    return ' | '.join(s)


def local_days(px, tz, start='2005-01-01', end='2026-12-31'):
    """取引のある平日（現地日付）"""
    idx = px.df.index.tz_convert(tz)
    d = pd.DatetimeIndex(np.unique(idx.normalize().tz_localize(None)))
    d = d[(d >= start) & (d <= end) & (d.dayofweek < 5)]
    return d


def at_local(days, hhmm, tz):
    """現地日付 days の現地時刻 hh:mm → UTC の DatetimeIndex（夏時間対応）"""
    h, m = hhmm
    return (pd.DatetimeIndex(days) + pd.Timedelta(hours=h, minutes=m)).tz_localize(tz, ambiguous='NaT', nonexistent='NaT').tz_convert('UTC')
