"""Same strict test on HOURLY averages (short spikes smoothed away). Run: python pilot_twopeaks6.py"""
import json, os, numpy as np, scipy.sparse as sp
from scipy.optimize import linprog
import pilot_twopeaks as T
n = 24; I = sp.identity(n, format='csr'); O = sp.csr_matrix((n, n)); Lw = sp.csr_matrix(np.tril(np.ones((n, n)))); L2 = sp.csr_matrix(np.tril(np.ones((n, n)), 2)); Z1 = sp.csr_matrix((n, 1)); K = sp.diags([np.full(n - k, T.REB / 2) for k in (1, 2)], [-1, -2], shape=(n, n))
def solve(L, A, G):
    Aub = sp.vstack([sp.hstack([K - I, -I, I, -np.ones((n, 1))]), sp.hstack([O, Lw, -Lw, Z1]), sp.hstack([O, -L2, Lw, Z1])]).tocsr(); c = np.zeros(3 * n + 1); c[-1] = 1
    r = linprog(c, A_ub=Aub, b_ub=np.r_[-L, np.zeros(2 * n)], A_eq=sp.csr_matrix(np.r_[np.zeros(n), np.ones(n), -np.ones(n), 0][None]), b_eq=[0], bounds=[(0, T.SHARE * a) for a in A] + [(0, T.SHARE * g) for g in G] + [(0, None)] * (n + 1), method='highs'); return r.fun
out = {}
for yr in (2018, 2019):
    x = T.load(yr); h = x.groupby([x.index.get_level_values(0), x.index.get_level_values(1) // 4]).mean(); D = [(g.index[0][0], g.L.values, g.A.values, g.G.values) for _, g in h.groupby(level=0) if len(g) == 24]; mon = np.array([d[0].month for d in D])
    for nm, u, w in (('none', 0, 0), ('ac', 1, 0), ('wh', 0, 1), ('both', 1, 1)):
        p = np.array([d[1].max() if nm == 'none' else solve(d[1], d[2] * u, d[3] * w) for d in D]); mp = np.array([p[mon == k].max() for k in range(1, 13)]); Y = p.max()
        out[f'{yr}_{nm}'] = dict(year=float(Y), plain=float(mp.sum()), rat=float(np.maximum(mp, .75 * Y).sum()), day=str(D[int(p.argmax())][0].date()), monthly=mp.round(1).tolist()); print(yr, nm, out[f'{yr}_{nm}'], flush=True)
json.dump(out, open(os.path.join(T.HERE, '..', 'results', 'pilot_twopeaks6.json'), 'w'), indent=1)
