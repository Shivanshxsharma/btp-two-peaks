"""Check: does the two-peak result survive when the microgrid also has a battery (charged/discharged inside each day, perfect forecast)?"""
import numpy as np, scipy.sparse as sp, json, os
from scipy.optimize import linprog
import pilot_twopeaks as T


def day_peak(L, A, G, E):
    n = len(L); I = sp.identity(n, format='csr'); p = E * .25; dt = .25
    K = sp.diags([np.full(n - k, T.REB / T.RB) for k in range(1, T.RB + 1)], [-k for k in range(1, T.RB + 1)], shape=(n, n)); O = sp.csr_matrix((n, n)); one = -np.ones((n, 1))
    Aub = sp.hstack([K - I, -I, I, I, -I, O, one]).tocsr()                                  # cut, out, in, ch, dis, e, P
    prev = sp.csr_matrix((np.ones(n), (np.arange(n), (np.arange(n) - 1) % n)), shape=(n, n))
    soc = sp.hstack([O, O, O, -.95 * dt * I, dt / .95 * I, I - prev, sp.csr_matrix((n, 1))])
    bal = sp.csr_matrix(np.r_[np.zeros(n), np.ones(n), -np.ones(n), np.zeros(3 * n), 0][None])
    c = np.zeros(6 * n + 1); c[-1] = 1; win = np.zeros(n); win[20:44] = 1e3
    bd = [(0, T.SHARE * a) for a in A] + [(0, T.SHARE * g) for g in G] + [(0, w) for w in win] + [(0, p)] * (2 * n) + [(.1 * E, .95 * E)] * n + [(0, None)]
    r = linprog(c, A_ub=Aub, b_ub=-L, A_eq=sp.vstack([soc, bal]).tocsr(), b_eq=np.zeros(n + 1), bounds=bd, method='highs'); assert r.status == 0; return r.fun


out = {}
for yr in (2018, 2019):
    x = T.load(yr); days = [g for _, g in x.groupby(level=0) if len(g) == 96]; top = max(g.L.max() for g in days); days = [g for g in days if g.L.max() > .5 * top]
    for E in (0, 25, 50, 100):
        r = {nm: max(day_peak(g.L.values, g.A.values * u, g.G.values * w, E) for g in days) for nm, u, w in (('none', 0, 0), ('ac', 1, 0), ('wh', 0, 1), ('both', 1, 1))}
        out[f'{yr}_{E}'] = r; print(yr, 'battery kWh', E, {k: round(v, 1) for k, v in r.items()}, 'DR cut: ac %.1f wh %.1f both %.1f' % (r['none'] - r['ac'], r['none'] - r['wh'], r['none'] - r['both']), flush=True)
json.dump(out, open(os.path.join(T.HERE, '..', 'results', 'pilot_twopeaks3.json'), 'w'), indent=1)
