"""Is the two-peak result an artefact of multiplying 44 homes up to 150? Build 150 'virtual homes' (real homes, days moved by whole weeks within +-3 weeks, so different homes' spikes stop lining up by copying)
and repeat the strict test (water heated earlier only, <=2 h). 15-min data. 20 random builds per year. Run: python pilot_twopeaks5.py"""
import json, os, numpy as np, pandas as pd
from multiprocessing import Pool
import pilot_twopeaks as T, pilot_twopeaks2 as T2, pilot_twopeaks4 as T4


def cube(yr):
    W, A, G, typ = T2.parts(yr); days = pd.date_range(f'{yr}-01-01', f'{yr}-12-31'); idx = pd.MultiIndex.from_product([days, range(96)]); f = lambda X: X.reindex(idx).values.reshape(len(days), 96, -1)
    return f(W), f(A.where(W.notna())), f(G.where(W.notna())), np.array([typ[c] == 'With Air Conditioners' for c in W]), days


def job(a):
    yr, seed, shuffle = a; W, A, G, ac, days = CU[yr]; nd, _, H = W.shape; rng = np.random.default_rng(seed)
    pick = np.r_[np.tile(np.arange(H), 150 // H), rng.choice(H, 150 - H * (150 // H), replace=False)]
    ok = ~np.isnan(W).any(1)                                                             # complete home-days
    L = np.zeros((nd, 96)); Ac = L.copy(); Ge = L.copy(); cnt = np.zeros(nd)
    for h in pick:
        for d in range(nd):
            if shuffle:
                c = d + 7 * rng.permutation(np.arange(-3, 4)); c = [k for k in c if 0 <= k < nd and ok[k, h]]
                if not c: continue
                k = c[0]
            else:
                if not ok[d, h]: continue
                k = d
            L[d] += W[k, :, h]; Ge[d] += np.nan_to_num(G[k, :, h]); cnt[d] += 1
            if ac[h]: Ac[d] += np.nan_to_num(A[k, :, h])
    s = (150 / np.maximum(cnt, 1))[:, None]; L, Ac, Ge = L * s, Ac * s, Ge * s; good = cnt > 60; D = [i for i in range(nd) if good[i]]; mon = np.array([days[i].month for i in D]); r = dict(yr=yr, seed=seed, shuffle=shuffle)
    for nm, u, w in (('none', 0, 0), ('ac', 1, 0), ('wh', 0, 1), ('both', 1, 1)):
        p = np.array([L[i].max() if nm == 'none' else T4.solve(L[i], Ac[i] * u, Ge[i] * w).fun for i in D]); mp = np.array([p[mon == k].max() if (mon == k).any() else 0 for k in range(1, 13)])
        r[nm] = p.max(); r[nm + '_day'] = str(days[D[int(p.argmax())]].date()); r[nm + '_plain'] = mp.sum(); r[nm + '_rat'] = np.maximum(mp, .75 * p.max()).sum(); r[nm + '_sum'] = p[np.isin(mon, [3, 4, 5, 6])].max(); r[nm + '_win'] = p[np.isin(mon, [11, 12, 1, 2])].max()
        if nm == 'none': i = D[int(p.argmax())]; r['hour'] = int(L[i].argmax() // 4); wi = [k for k in D if days[k].month in (11, 12, 1, 2)]; j = max(wi, key=lambda k: L[k].max()); r['win_hour'] = int(L[j].argmax() // 4); su = [k for k in D if days[k].month in (3, 4, 5, 6)]; j2 = max(su, key=lambda k: L[k].max()); r['sum_hour'] = int(L[j2].argmax() // 4)
    return r


CU = {}
def init():
    for y in (2018, 2019): CU[y] = cube(y)


if __name__ == '__main__':
    with Pool(3, initializer=init) as pool: R = pd.DataFrame(pool.map(job, [(y, s, True) for y in (2018, 2019) for s in range(20)], chunksize=1))
    R.to_csv(os.path.join(T.HERE, '..', 'results', 'pilot_twopeaks5.csv'), index=False)
    for y, x in R.groupby('yr'):
        ca, cw, cb = x.none - x.ac, x.none - x.wh, x.none - x.both; q = lambda v: '%.1f [%.1f %.1f]' % (np.median(v), *np.percentile(v, [5, 95]))
        print(y, 'yearly peak', q(x.none), 'summer', q(x.none_sum), 'winter', q(x.none_win), 'hours of summer/winter peak', x.sum_hour.value_counts().to_dict(), x.win_hour.value_counts().to_dict())
        print('   month of yearly peak', x.none_day.str[5:7].value_counts().to_dict()); print('   cut: AC', q(ca), ' heater', q(cw), ' both', q(cb), ' both>sum in %.0f%%' % (100 * (cb > ca + cw + .1).mean()), ' AC<1kW in %.0f%%' % (100 * (ca < 1).mean()), ' heater<1kW in %.0f%%' % (100 * (cw < 1).mean()))
        for nm in ('ac', 'wh', 'both'): print('   Rs/yr at 250:', nm, 'plain', q(250 * (x.none_plain - x[nm + '_plain'])), ' yearly rule', q(250 * (x.none_rat - x[nm + '_rat'])))
