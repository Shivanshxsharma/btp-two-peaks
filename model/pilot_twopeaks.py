"""Quick pilot: the real Pune homes have TWO yearly peaks (summer night = AC, winter morning = water heating).
How far can the yearly peak fall with AC DR only, water-heater DR only, or both?
Each day: LP that minimises that day's peak; the yearly peak is the worst day. Run: python pilot_twopeaks.py"""
import json, os
import numpy as np, pandas as pd
import scipy.sparse as sp
from scipy.optimize import linprog
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, '..', 'data', 'emarc')
SHARE, REB, RB = 0.5, 0.35, 8          # half of flexible load can move; 35% of cut AC energy returns over 2 h


def load(yr):
    info = pd.read_csv(os.path.join(D, 'household_info.tab'), sep='\t')
    df = pd.read_csv(os.path.join(D, 'load_blocks.csv'), encoding='utf-8-sig'); df.columns = ['d', 'b', 'date', 'kw']
    df = df.merge(info, left_on='d', right_on='deploymentid'); df['date'] = pd.to_datetime(df.date, format='%m/%d/%Y')
    df = df[(df.Deploymenttype == 'Mainline') & (df.Region == 'Pune city') & (df.date.dt.year == yr)]
    W = df.pivot_table(index=['date', 'b'], columns='d', values='kw'); W = W[W.notna().sum(axis=1) >= 15]
    typ = df.drop_duplicates('d').set_index('d').Householdtype
    # morning heater estimate: 5-11 am load above 1.0 kW over the home's own median at that clock time (a ~2 kW geyser)
    b = W.index.get_level_values(1); morn = (b >= 20) & (b < 44)
    med = W.groupby(b).transform('median'); G = (W - med).where((W - med) > 1.0, 0.0); G = G.where(pd.Series(morn, index=W.index), 0.0)
    # AC estimate in AC homes: night/summer load above the Dec-Jan median at the same clock time, only when above 0.5 kW
    mon = W.index.get_level_values(0).month; cold = W[mon.isin([12, 1])].groupby(W[mon.isin([12, 1])].index.get_level_values(1)).median().reindex(range(96))
    base = cold.loc[b].set_axis(W.index); A = (W - base).where((W - base) > 0.5, 0.0); A = A.where(pd.Series(mon.isin([3, 4, 5, 6]), index=W.index), 0.0)
    A.loc[:, [c for c in A if typ[c] != 'With Air Conditioners']] = 0.0
    n = W.notna().sum(axis=1)
    return pd.DataFrame(dict(L=W.sum(axis=1) / n * 150, A=A.sum(axis=1) / n * 150, G=G.sum(axis=1) / n * 150))


def day_peak(L, A, G):
    T = len(L); I = sp.identity(T, format='csr'); n = 3 * T + 1            # ac cut, geyser out, geyser in, P
    K = sp.diags([np.full(T - k, REB / RB) for k in range(1, RB + 1)], [-k for k in range(1, RB + 1)], shape=(T, T))
    Aub = sp.hstack([K - I, -I, I, -np.ones((T, 1))]).tocsr(); c = np.zeros(n); c[-1] = 1
    Aeq = sp.csr_matrix(np.r_[np.zeros(T), np.ones(T), -np.ones(T), 0][None]); win = np.zeros(T); win[20:44] = None if False else 1e3
    bd = [(0, SHARE * a) for a in A] + [(0, SHARE * g) for g in G] + [(0, w) for w in win] + [(0, None)]
    r = linprog(c, A_ub=Aub, b_ub=-L, A_eq=Aeq, b_eq=[0], bounds=bd, method='highs'); return r.fun


def main():
    out = {}
    for yr in (2018, 2019):
        x = load(yr); days = [g for _, g in x.groupby(level=0) if len(g) == 96]; Z = np.zeros(96); res = {}
        for nm, ua, ug in (('none', 0, 0), ('AC only', 1, 0), ('heater only', 0, 1), ('both', 1, 1)):
            p = np.array([day_peak(g.L.values, g.A.values * ua, g.G.values * ug) if (ua * g.A.values.sum() + ug * g.G.values.sum()) > 0 else g.L.max() for g in days])
            m = np.array([g.index[0][0].month for g in days]); mp = [p[m == k].max() for k in range(1, 13)]
            res[nm] = dict(year_peak=float(p.max()), monthly=np.round(mp, 1).tolist(), summer=float(p[np.isin(m, [3, 4, 5, 6])].max()), winter=float(p[np.isin(m, [11, 12, 1, 2])].max()),
                           bill_plain=float(sum(mp)), bill_ratchet=float(sum(np.maximum(mp, .75 * p.max()))))
            print(yr, nm, {k: (round(v, 1) if not isinstance(v, list) else v) for k, v in res[nm].items()}, flush=True)
        res['share'] = dict(ac_kwh=float(x.A.sum() / x.L.sum()), heater_kwh=float(x.G.sum() / x.L.sum())); print(yr, res['share']); out[yr] = res
    json.dump(out, open(os.path.join(HERE, '..', 'results', 'pilot_twopeaks.json'), 'w'), indent=1)


if __name__ == '__main__': main()
