"""Pilot: WHY is the DR promise wrong, and can it be corrected?
Truth = a real community of 22 unseen homes (equipment scaled per home; 150-home units).
naive     : n planning homes multiplied up to the community
corrected : 22 virtual homes, each copying a random planning home but with days reshuffled (same month window, same weekday/weekend) so homes do not peak in lockstep
Parts of the error: 'fixed' = a plan fixed in advance (pure sampling error); 'chosen' = cheapest plan on the sample (adds the choosing effect).
Run: python pilot_promise.py 200"""
import os, sys
import numpy as np, pandas as pd
from multiprocessing import Pool
import config, simulate, data
import pilot_transfer as pt
PLANS, NS, CS = pt.PLANS, pt.NS, (0.0, 1.0, 2.0, 3.0)
D0 = PLANS.index((50, 4, 0.08))

def homes_filled():
    if 'F' in pt._c: return pt._c['F']
    V, mon, hr = pt._c['V'], pt._c['mon'], pt._c['hr']; F = V.copy()
    for j in range(V.shape[1]):
        s = pd.Series(V[:, j]); F[:, j] = s.fillna(s.groupby([mon, hr]).transform('mean')).fillna(s.groupby(hr).transform('mean')).fillna(s.mean()).values
    pt._c['F'] = F
    wk = (pd.date_range('2019-01-01', periods=365).dayofweek >= 5)
    pt._c['cand'] = [np.array([e for e in range(max(0, d - 10), min(365, d + 11)) if wk[e] == wk[d]]) for d in range(365)]
    return F

def set_y(y):
    sl = np.clip((pt._c['pinv'] @ y)[48:], 0, None); cool = np.minimum(sl[pt._c['hr']] * np.maximum(pt._c['T'] - pt._c['Tc'], 0), 0.9 * y)
    p = pt._c['prof']; p['total'], p['cool'] = y, cool; p['fit']['slope_kw_per_home_per_degC'] = sl.tolist()

def table(y):
    set_y(y); P = config.default_params(); off = simulate.run_year(config.set_param(P, 'dr.UseDR', False)); o = []
    for tr, mh, sh in PLANS:
        on = simulate.run_year(config.set_param(config.set_param(config.set_param(P, 'dr.TriggerKW', tr), 'dr.MaxEventHours', mh), 'dr.ShiftShare', sh))
        o.append((off['cost']['total'] - on['cost']['total'], off['peak'] - on['peak'], on['dr']['shifted'].clip(min=0).sum()))
    return np.array(o), off['peak'], off['cost']['total']

def virtual(cols, rng, m=22):
    F = pt._c['F'].reshape(365, 24, -1); y = np.zeros((365, 24))
    for _ in range(m):
        j = rng.choice(cols); dd = np.array([rng.choice(c) for c in pt._c['cand']]); y += F[dd, :, j]
    return (y / m).ravel()

def rep(seed):
    pt.load(); F = homes_filled(); rng = np.random.default_rng(1000 + seed); perm = rng.permutation(F.shape[1]); pool, test = perm[:21], perm[21:]
    T, tp, tc = table(F[:, test].mean(1)); rows = []
    for n in NS:
        for mode in ('naive', 'corrected'):
            S, sp, sc = table(F[:, pool[:n]].mean(1) if mode == 'naive' else virtual(pool[:n], rng))
            for c in CS:
                s, t = S[:, 0] - c * S[:, 2], T[:, 0] - c * T[:, 2]; k = s.argmax()
                rows.append(dict(seed=seed, n=n, mode=mode, c=c, promised=s[k], got=t[k], best=t.max(), fixed_promised=s[D0], fixed_got=t[D0], none_ok=float(t.max() <= 1),
                                 pk_promised=S[k, 1], pk_got=T[k, 1], basepk_s=sp, basepk_t=tp, cost_s=sc, cost_t=tc, kwh_s=float(F[:, pool[:n]].mean()), kwh_t=float(F[:, test].mean())))
    return rows

if __name__ == '__main__':
    R = int(sys.argv[1]) if len(sys.argv) > 1 else 200
    with Pool(max(1, os.cpu_count() - 2)) as po: L = [r for x in po.imap_unordered(rep, range(R)) for r in x]
    df = pd.DataFrame(L); df.to_json(os.path.join(data.HERE, '..', 'results', 'pilot_promise.json'), orient='records')
