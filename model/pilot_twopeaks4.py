"""Stricter two-peak check: water may only be heated EARLIER, by at most 2 h (never after the bath). Also: least DR needed to hold the yearly peak, and a worked example day.
Run: python pilot_twopeaks4.py"""
import json, os, numpy as np, scipy.sparse as sp
from scipy.optimize import linprog
import pilot_twopeaks as T
n = 96; I = sp.identity(n, format='csr'); O = sp.csr_matrix((n, n)); Lw = sp.csr_matrix(np.tril(np.ones((n, n)))); Z1 = sp.csr_matrix((n, 1))
K = sp.diags([np.full(n - k, T.REB / T.RB) for k in range(1, T.RB + 1)], [-k for k in range(1, T.RB + 1)], shape=(n, n))
Lw8 = sp.csr_matrix(np.tril(np.ones((n, n)), 8))                                # cumulative 'out' up to t+8 blocks (2 h ahead)


def solve(L, A, G, P=None):
    """P None: minimise the day's peak. P given: smallest DR energy that keeps the day at or under P."""
    Aub = sp.vstack([sp.hstack([K - I, -I, I, -np.ones((n, 1))]), sp.hstack([O, Lw, -Lw, Z1]), sp.hstack([O, -Lw8, Lw, Z1])]).tocsr()   # load<=P ; in before out ; not more than 2 h before
    b = np.r_[-L, np.zeros(2 * n)]; Aeq = sp.csr_matrix(np.r_[np.zeros(n), np.ones(n), -np.ones(n), 0][None])
    c = np.zeros(3 * n + 1) if P is None else np.r_[np.ones(2 * n), np.zeros(n + 1)]
    if P is None: c[-1] = 1
    bd = [(0, T.SHARE * a) for a in A] + [(0, T.SHARE * g) for g in G] + [(0, None)] * n + [(0, None) if P is None else (P + 1e-6, P + 1e-6)]
    r = linprog(c, A_ub=Aub, b_ub=b, A_eq=Aeq, b_eq=[0], bounds=bd, method='highs'); assert r.status == 0, r.message
    return r


if __name__ == '__main__':
    out = {}
    for yr in (2018, 2019):
        x = T.load(yr); D = [(g.index[0][0], g.L.values, g.A.values, g.G.values) for _, g in x.groupby(level=0) if len(g) == 96]; Z = np.zeros(96); mon = np.array([d[0].month for d in D]); res = {}
        for nm, u, w in (('none', 0, 0), ('ac', 1, 0), ('wh', 0, 1), ('both', 1, 1)):
            p = np.array([solve(d[1], d[2] * u, d[3] * w).fun if nm != 'none' else d[1].max() for d in D]); mp = np.array([p[mon == k].max() for k in range(1, 13)]); Y = p.max()
            res[nm] = dict(year=float(Y), plain=float(mp.sum()), ratchet=float(np.maximum(mp, .75 * Y).sum()), day=str(D[int(p.argmax())][0].date()))
            if nm != 'none':
                S = [(d, solve(d[1], d[2] * u, d[3] * w, Y)) for d in D if d[1].max() > Y + .01]
                res[nm].update(days=len(S), ac_kwh=float(sum(r.x[:96].sum() for _, r in S) * .25), wh_kwh=float(sum(r.x[96:192].sum() for _, r in S) * .25), months=sorted({d[0].month for d, _ in S}), ac_days=sum(r.x[:96].sum() > .1 for _, r in S), wh_days=sum(r.x[96:192].sum() > .1 for _, r in S))
            print(yr, nm, {k: (round(v, 1) if isinstance(v, float) else v) for k, v in res[nm].items()}, flush=True)
        for nm in ('ac', 'wh', 'both'): print('   cut kW %.1f | demand bill saving at Rs 250: plain %.0f, with 75%% yearly rule %.0f' % (res['none']['year'] - res[nm]['year'], 250 * (res['none']['plain'] - res[nm]['plain']), 250 * (res['none']['ratchet'] - res[nm]['ratchet'])))
        out[yr] = res
        if yr == 2019:
            Y = res['both']['year']; hi = sorted([d for d in D], key=lambda d: -d[1].max())
            for d in (hi[0], next(h for h in hi if h[0].month in (10, 11, 12, 1, 2))):
                r = solve(d[1], d[2], d[3], Y); ac, o, i = r.x[:96], r.x[96:192], r.x[192:288]; after = d[1] - ac + K @ ac - o + i; t = d[1].argmax()
                print('   EXAMPLE', d[0].date(), 'peak %.1f at %02d:%02d -> %.1f | AC cut %.1f kWh, of which back later %.1f | water heating moved %.1f kWh' % (d[1].max(), t // 4, 15 * (t % 4), after.max(), ac.sum() * .25, (K @ ac).sum() * .25, o.sum() * .25))
                for nm, v in (('before', d[1]), ('AC part', d[2]), ('WH part', d[3]), ('after', after)): print('     ', nm, np.round(v.reshape(24, 4).mean(1), 0).astype(int).tolist())
                for q in range(96):
                    if ac[q] > .3 or o[q] > .3 or i[q] > .3: print('        %02d:%02d before %.0f ac cut %.1f heat out %.1f heat in %.1f after %.0f' % (q // 4, 15 * (q % 4), d[1][q], ac[q], o[q], i[q], after[q]))
    json.dump(out, open(os.path.join(T.HERE, "..", "results", "pilot_twopeaks4.json"), "w"), indent=1, default=int)
