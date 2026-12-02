import numpy as np, pandas as pd
def is_gotobi(days):
    """東京の営業日 days のうち五十日（5,10,15,20,25日・月末。休日なら前営業日に繰り上げ）"""
    g = np.zeros(len(days), bool)
    for i, d in enumerate(days):
        nxt = days[i + 1] if i + 1 < len(days) else d + pd.Timedelta(days=1)
        for c in pd.date_range(d, nxt - pd.Timedelta(days=1)):
            if c.day in (5, 10, 15, 20, 25) or c.is_month_end: g[i] = True
    return g
