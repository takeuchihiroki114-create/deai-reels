"""ラウンド5: 寄り付きモメンタム (Opening Thrust)。両データ元の IS で確認
最初の m 本(5分足)の騰落 r が 直近20日の同じ値の標準偏差 × k を超えたら、その向きに順張り"""
import sys, numpy as np, pandas as pd
sys.path.insert(0, '../research')
from lib import load, simulate, stats
NB = 72; P = sys.argv[1]
EXITS = {'10:00': 11, '10:30': 17, '11:30': 29, '大引け': None}

def thrust(A, m, k, base='open'):
    O, C = A['Open'], A['Close']
    ref = O[:, 0] if base == 'open' else A['prevclose']
    r = C[:, m - 1] / ref - 1
    sd = pd.Series(r).shift(1).rolling(20, min_periods=10).std().values
    s = np.zeros_like(C); s[:, m - 1] = np.where(np.abs(r) > k * sd, np.sign(r), 0)
    return s

def main():
  rows = {}
  for src, since, until in [('oanda', '2013-01-01', '2017-01-01'), ('hist', '2011-01-01', '2017-01-01')]:
      A = load(f'{P}_{src}_5m.parquet', start_min=540, nb=NB, since=since, until=until)
      for m in [1, 3]:
          for k in [1.0, 1.5, 2.0]:
              s = thrust(A, m, k)
              for en, eb in EXITS.items():
                  t = simulate(A, s, cost_bp=1.0, exit_bar=eb); st = stats(t, split='2100-01-01').iloc[0]
                  rows.setdefault(f'最初{m*5}分 >{k}σ → {en}', {})[src] = f"n={st.n:>4} {st.avg_bp:+6.2f}bp t={st.t:+5.2f} Sh={st.Sharpe:+.2f}"
  print(pd.DataFrame(rows).T.to_string())


if __name__ == "__main__":
    main()
