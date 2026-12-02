"""バイナリーオプション: 「判定時刻に上か下か」の的中率を測る。
エントリー価格 = シグナル足の終値、判定価格 = h 分後の終値。同値は負け扱い。
損益分岐: 払い戻し1.85倍 → 54.05% / 1.95倍 → 51.28%
"""
import sys, os, numpy as np, pandas as pd
from fxlib import load, SPLIT
D = sys.argv[1]; SRC = os.path.basename(D.rstrip('/'))
PAIRS = ['eurusd', 'gbpusd', 'usdjpy', 'audusd', 'usdcad', 'usdchf', 'eurjpy', 'gbpjpy']
IS0, END = '2010-01-01', '2026-12-31'

def rsi(c, n=14):
    d = np.diff(c, prepend=np.nan); up = pd.Series(np.where(d > 0, d, 0.0)).ewm(alpha=1 / n).mean()
    dn = pd.Series(np.where(d < 0, -d, 0.0)).ewm(alpha=1 / n).mean(); return (100 - 100 / (1 + up / dn)).values

def signals(c):
    """c: 等間隔の終値配列 → {名前: +1(High)/-1(Low)/0}"""
    S = {}
    r = rsi(c)
    S['RSI<30→High / >70→Low'] = np.where(r < 30, 1, np.where(r > 70, -1, 0))
    S['RSI<20→High / >80→Low'] = np.where(r < 20, 1, np.where(r > 80, -1, 0))
    m = pd.Series(c).rolling(20).mean().values; sd = pd.Series(c).rolling(20).std().values
    S['BB(20,2)外→逆張り'] = np.where(c < m - 2 * sd, 1, np.where(c > m + 2 * sd, -1, 0))
    S['BB(20,3)外→逆張り'] = np.where(c < m - 3 * sd, 1, np.where(c > m + 3 * sd, -1, 0))
    d = np.sign(np.diff(c, prepend=np.nan))
    for n in [4, 6]:
        run_up = pd.Series(d == 1).rolling(n).sum().values == n; run_dn = pd.Series(d == -1).rolling(n).sum().values == n
        S[f'{n}連続→逆張り'] = np.where(run_up, -1, np.where(run_dn, 1, 0))
        S[f'{n}連続→順張り'] = np.where(run_up, 1, np.where(run_dn, -1, 0))
    ret = np.diff(np.log(c), prepend=np.nan); vol = pd.Series(ret).shift(1).rolling(60).std().values
    S['急変(3σ)→逆張り'] = np.where(ret > 3 * vol, -1, np.where(ret < -3 * vol, 1, 0))
    S['急変(3σ)→順張り'] = -S['急変(3σ)→逆張り']
    return S

def main():
  rows = []
  for tf in [1, 5]:
      for p in PAIRS:
          df = load(f'{D}/{p}.parquet')[IS0:END].close
          s = df.resample(f'{tf}min').last().dropna()            # 実在する足だけ（週末を含まない）
          c = s.values; t = s.index
          S = signals(c)
          for h_min in [1, 5, 15]:
              k = h_min // tf
              if k < 1: continue
              # k 本先が「ちょうど h 分後」の足だけ使う（欠け・週末をまたぐものは除外）
              fut = np.r_[c[k:], np.full(k, np.nan)]
              ok_time = np.r_[(t[k:] - t[:-k]) == pd.Timedelta(minutes=h_min), np.zeros(k, bool)]
              move = np.sign(fut - c)
              for nm, sig in S.items():
                  m = (sig != 0) & ok_time & np.isfinite(move)
                  win = (move[m] == sig[m]); per = np.where(t[m] < SPLIT, 'IS', 'OOS')
                  for ph in ['IS', 'OOS']:
                      w = win[per == ph]
                      rows.append((tf, h_min, p, nm, ph, len(w), w.sum()))
  R = pd.DataFrame(rows, columns=['tf', 'h', 'pair', 'sig', 'per', 'n', 'wins'])
  R.to_csv(f'binary_{SRC}.csv', index=False)
  g = R.groupby(['tf', 'h', 'sig', 'per'])[['n', 'wins']].sum().reset_index()
  g['勝率%'] = (g.wins / g.n * 100).round(2)
  pv = g.pivot_table(index=['tf', 'h', 'sig'], columns='per', values=['勝率%', 'n']).round(2)
  pd.set_option('display.width', 200); pd.set_option('display.max_rows', 200)
  print(f'===== {SRC}: 全8ペア合算の的中率（同値は負け） 損益分岐 54.05%(1.85倍) / 51.28%(1.95倍) =====')
  print(pv.to_string())
  best = R.groupby(['tf', 'h', 'pair', 'sig', 'per'])[['n', 'wins']].sum().reset_index()
  best['wr'] = best.wins / best.n * 100
  b_is = best[best.per == 'IS'].sort_values('wr', ascending=False).head(10)
  print('\nIS で的中率が高かった ペア×サイン 上位10 → その OOS')
  for _, r in b_is.iterrows():
      o = best[(best.per == 'OOS') & (best.tf == r.tf) & (best.h == r.h) & (best.pair == r.pair) & (best.sig == r.sig)].iloc[0]
      print(f'  {r.tf}分足 判定{r.h:>2}分 {r.pair} {r.sig:<24} IS {r.wr:5.2f}% (n={r.n})  →  OOS {o.wr:5.2f}% (n={o.n})')


if __name__ == "__main__":
    main()
