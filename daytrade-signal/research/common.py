import numpy as np, pandas as pd
from lib import NB
def features(A):
    O,H,L,C,V = A['Open'],A['High'],A['Low'],A['Close'],A['Volume']
    f = {}
    mv = np.abs(C / O[:, [0]] - 1)
    f['sigma'] = pd.DataFrame(mv).shift(1).rolling(14).mean().values
    f['ub'] = np.maximum(O[:, [0]], A['prevclose'][:, None]) * (1 + f['sigma'])
    f['lb'] = np.minimum(O[:, [0]], A['prevclose'][:, None]) * (1 - f['sigma'])
    # 相対出来高: 寄りからの累積出来高 / 過去14日の同時刻平均（先読みなし）
    cv = np.nancumsum(V, 1)
    f['rvol'] = cv / pd.DataFrame(cv).shift(1).rolling(14).mean().values
    # 日足ボラ: 前日までの10日実現ボラ / 60日実現ボラ
    lastc = C[np.arange(len(C)), A['last']]
    dr = pd.Series(np.log(lastc)).diff()
    f['volratio'] = (dr.rolling(10).std() / dr.rolling(60).std()).shift(1).values
    f['vol20'] = dr.rolling(20).std().shift(1).values
    return f
