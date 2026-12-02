"""探索用の共通部品（30分足 UTC）

価格: px(T) = 開始時刻が T より前の最後の30分足の終値（T から60分以内）。
日次リターン系列は「各資産の現地の引け時刻」の価格から作る。
評価: 日次の損益系列（取引のない日は0）から 年率リターン・Sharpe・最大DD・t値、
     株の「時間を選ぶ」手法はバイ&ホールドへの回帰でアルファとその t 値も出す。
"""
import numpy as np, pandas as pd

SPLIT = '2019-01-01'
U30 = '/tmp/claude-0/-home-user-deai-reels/2327aba9-301f-5aee-b0fe-244b884d499f/scratchpad/u30'
H30 = '/tmp/claude-0/-home-user-deai-reels/2327aba9-301f-5aee-b0fe-244b884d499f/scratchpad/h30'

# 資産: (ファイル名, 現地タイムゾーン, 現地の寄り, 現地の引け, 片道コストbp, 区分)
ASSETS = {
    'spx': ('spx', 'America/New_York', (9, 30), (16, 0), 1.0, 'equity'),
    'nas': ('nas', 'America/New_York', (9, 30), (16, 0), 1.0, 'equity'),
    'dow': ('dow', 'America/New_York', (9, 30), (16, 0), 1.0, 'equity'),
    'rut': ('rut', 'America/New_York', (9, 30), (16, 0), 1.5, 'equity'),
    'jp225': ('jp225', 'Asia/Tokyo', (9, 0), (15, 0), 1.0, 'equity'),
    'dax': ('dax', 'Europe/Berlin', (9, 0), (17, 30), 1.0, 'equity'),
    'ftse': ('ftse', 'Europe/London', (8, 0), (16, 30), 1.0, 'equity'),
    'stoxx': ('stoxx', 'Europe/Berlin', (9, 0), (17, 30), 1.0, 'equity'),
    'cac': ('cac', 'Europe/Paris', (9, 0), (17, 30), 1.0, 'equity'),
    'asx': ('asx', 'Australia/Sydney', (10, 0), (16, 0), 1.5, 'equity'),
    'hsi': ('hsi', 'Asia/Hong_Kong', (9, 30), (16, 0), 1.5, 'equity'),
    'a50': ('a50', 'Asia/Shanghai', (9, 30), (15, 0), 2.0, 'equity'),
    'us2y': ('us2y', 'America/New_York', (8, 20), (15, 0), 1.0, 'bond'),
    'us10y': ('us10y', 'America/New_York', (8, 20), (15, 0), 1.0, 'bond'),
    'us30y': ('us30y', 'America/New_York', (8, 20), (15, 0), 1.0, 'bond'),
    'bund': ('bund', 'Europe/Berlin', (8, 0), (17, 15), 1.0, 'bond'),
    'gilt': ('gilt', 'Europe/London', (8, 0), (16, 15), 1.0, 'bond'),
    'gold': ('fx_xauusd', 'America/New_York', (8, 20), (13, 30), 1.0, 'commodity'),
    'silver': ('silver', 'America/New_York', (8, 25), (13, 25), 2.0, 'commodity'),
    'wti': ('wti', 'America/New_York', (9, 0), (14, 30), 2.0, 'commodity'),
    'brent': ('brent', 'America/New_York', (9, 0), (14, 30), 2.0, 'commodity'),
    'natgas': ('natgas', 'America/New_York', (9, 0), (14, 30), 4.0, 'commodity'),
    'copper': ('copper', 'America/New_York', (8, 10), (13, 0), 3.0, 'commodity'),
    'corn': ('corn', 'America/Chicago', (8, 30), (13, 20), 4.0, 'commodity'),
    'wheat': ('wheat', 'America/Chicago', (8, 30), (13, 20), 4.0, 'commodity'),
    'soy': ('soy', 'America/Chicago', (8, 30), (13, 20), 4.0, 'commodity'),
    'sugar': ('sugar', 'America/New_York', (3, 30), (13, 0), 5.0, 'commodity'),
    'btc': ('btc', 'UTC', (0, 0), (23, 59), 10.0, 'crypto'),
    'eth': ('eth', 'UTC', (0, 0), (23, 59), 10.0, 'crypto'),
}
for p, c in [('eurusd', .3), ('gbpusd', .3), ('audusd', .3), ('nzdusd', .4), ('usdjpy', .3), ('usdcad', .3), ('usdchf', .3),
             ('eurjpy', .3), ('gbpjpy', .5), ('audjpy', .4), ('eurgbp', .4)]:
    ASSETS[p] = (f'fx_{p}', 'America/New_York', (9, 0), (17, 0), c, 'fx')
# 別ソース(Histdata)で照合できるもの
HIST = {'spx': 'spxusd', 'nas': 'nsxusd', 'jp225': 'jpxjpy', 'dax': 'grxeur', 'ftse': 'ukxgbp', 'gold': 'xauusd',
        'silver': 'xagusd', 'wti': 'wtiusd', 'brent': 'bcousd', 'stoxx': 'etxeur'}


class Bars:
    def __init__(self, name, source='oanda'):
        f = f'{U30}/{ASSETS[name][0]}_30m.parquet' if source == 'oanda' else f'{H30}/{HIST[name]}_30m.parquet'
        d = pd.read_parquet(f)
        self.df = d; self.name = name
        self.t = d.index.as_unit('s').asi8 // 60; self.c = d.close.values
        self.tz, self.open_t, self.close_t, self.cost, self.kind = ASSETS[name][1:]

    def at(self, times, tol=60):
        q = np.asarray(pd.DatetimeIndex(times).as_unit('s').asi8 // 60); nat = pd.isna(pd.DatetimeIndex(times))
        i = np.searchsorted(self.t, q, side='left') - 1
        ok = (i >= 0) & (q - self.t[np.clip(i, 0, None)] <= tol) & ~nat
        out = np.full(len(q), np.nan); out[ok] = self.c[i[ok]]; return out

    def days(self, start='2005-01-01', end='2026-12-31'):
        idx = self.df.index.tz_convert(self.tz)
        d = pd.DatetimeIndex(np.unique(idx.normalize().tz_localize(None)))
        d = d[(d >= start) & (d <= end)]
        return d if self.kind == 'crypto' else d[d.dayofweek < 5]

    def local(self, days, hhmm):
        h, m = hhmm
        return (pd.DatetimeIndex(days) + pd.Timedelta(hours=h, minutes=m)).tz_localize(
            self.tz, ambiguous='NaT', nonexistent='NaT').tz_convert('UTC')

    def daily_close(self, start='2005-01-01', end='2026-12-31'):
        """現地の引け時刻の価格（日次）。実際に足がある日だけ"""
        d = self.days(start, end); p = self.at(self.local(d, self.close_t))
        s = pd.Series(p, index=d).dropna()
        return s[~s.index.duplicated()]


def perf(daily, label='', bench=None, split=SPLIT):
    """daily: 日次の損益(小数, コスト込み)。bench: 同じ日付のバイ&ホールド日次リターン"""
    out = {}
    for nm, x in [('IS', daily[daily.index < split]), ('OOS', daily[daily.index >= split])]:
        x = x.dropna()
        if len(x) < 30:
            out[nm] = {}; continue
        ann = x.mean() * 252; vol = x.std() * np.sqrt(252); sh = ann / vol if vol > 0 else np.nan
        eq = (1 + x).cumprod(); dd = (eq / eq.cummax() - 1).min()
        r = dict(ann=ann * 100, sh=sh, dd=dd * 100, t=x.mean() / x.std() * np.sqrt(len(x)), n=len(x))
        if bench is not None:
            b = bench.reindex(x.index).fillna(0)
            X = np.c_[np.ones(len(b)), b.values]; beta, *_ = np.linalg.lstsq(X, x.values, rcond=None)
            res = x.values - X @ beta; se = np.sqrt(res.var(ddof=2) / len(x) * np.linalg.inv(X.T @ X)[0, 0] * len(x))
            r['alpha'] = beta[0] * 252 * 100; r['alpha_t'] = beta[0] / se
            bb = b[b != 0] if False else b
            r['bh_sh'] = bb.mean() / bb.std() * np.sqrt(252)
        out[nm] = r
    return out


def line(label, o, bench=False):
    s = f'{label:<40}'
    for nm in ['IS', 'OOS']:
        r = o.get(nm, {})
        if not r:
            s += f' | {nm} -'; continue
        s += f" | {nm} 年{r['ann']:+5.1f}% Sh{r['sh']:+5.2f} DD{r['dd']:5.0f}% t{r['t']:+5.2f}"
        if bench: s += f" α{r['alpha']:+5.1f}%(t{r['alpha_t']:+4.1f}) BH_Sh{r['bh_sh']:+4.2f}"
    return s
