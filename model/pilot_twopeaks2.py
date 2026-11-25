"""Checks on pilot_twopeaks: (1) does the heater/AC detector fire in the right homes? (2) bootstrap over homes: how often do AC and heater DR help each other (more than the sum)?"""
import json, os, numpy as np, pandas as pd
from multiprocessing import Pool
import pilot_twopeaks as T


def parts(yr):
    info = pd.read_csv(os.path.join(T.D, 'household_info.tab'), sep='\t')
    df = pd.read_csv(os.path.join(T.D, 'load_blocks.csv'), encoding='utf-8-sig'); df.columns = ['d', 'b', 'date', 'kw']
    df = df.merge(info, left_on='d', right_on='deploymentid'); df['date'] = pd.to_datetime(df.date, format='%m/%d/%Y')
    df = df[(df.Deploymenttype == 'Mainline') & (df.Region == 'Pune city') & (df.date.dt.year == yr)]
    W = df.pivot_table(index=['date', 'b'], columns='d', values='kw'); W = W[W.notna().sum(axis=1) >= 15]
    typ = df.drop_duplicates('d').set_index('d').Householdtype
    b = W.index.get_level_values(1); mon = W.index.get_level_values(0).month
    med = W.groupby(b).transform('median'); X = W - med; morn = (b >= 20) & (b < 44)
    G = X.where(X > 1.0, 0.0).where(pd.Series(morn, index=W.index), 0.0)
    cw = mon.isin([12, 1]); cold = W[cw].groupby(W[cw].index.get_level_values(1)).median().reindex(range(96))
    Y = W - cold.loc[b].set_axis(W.index); A = Y.where(Y > 0.5, 0.0).where(pd.Series(mon.isin([3, 4, 5, 6]), index=W.index), 0.0)
    return W, A, G, typ


def job(a):
    yr, seed = a; W, A, G, typ = PARTS[yr]; rng = np.random.default_rng(seed); cols = list(W.columns)
    pick = cols if seed == 0 else list(rng.choice(cols, len(cols)))
    ac = [c for c in pick if typ[c] == 'With Air Conditioners']
    n = W[pick].notna().sum(axis=1).clip(lower=1); L = W[pick].sum(axis=1) / n * 150; Ac = A[ac].sum(axis=1) / n * 150 if ac else L * 0; Ge = G[pick].sum(axis=1) / n * 150
    days = [(l.values, Ac.loc[l.index].values, Ge.loc[l.index].values, l.index[0][0].month) for _, l in L.groupby(level=0) if len(l) == 96]
    top = max(d[0].max() for d in days); days = [d for d in days if d[0].max() > .62 * top]; r = {}
    for nm, u, g in (('none', 0, 0), ('ac', 1, 0), ('wh', 0, 1), ('both', 1, 1)):
        p = [T.day_peak(d[0], d[1] * u, d[2] * g) if (u * d[1].sum() + g * d[2].sum()) > 0 else d[0].max() for d in days]; r[nm] = max(p); r[nm + '_m'] = days[int(np.argmax(p))][3]
    return dict(yr=yr, seed=seed, **r)


PARTS = {}
def init():
    for y in (2018, 2019): PARTS[y] = parts(y)


if __name__ == '__main__':
    init()
    for y in PARTS:
        W, A, G, typ = PARTS[y]
        print(y, 'heater-like energy share by home type', {t: round(float(G[[c for c in W if typ[c] == t]].sum().sum() / W[[c for c in W if typ[c] == t]].sum().sum()), 3) for t in typ.unique()},
              '| AC-like share', {t: round(float(A[[c for c in W if typ[c] == t]].sum().sum() / W[[c for c in W if typ[c] == t]].sum().sum()), 3) for t in typ.unique()})
    with Pool(8, initializer=init) as pool: R = pd.DataFrame(pool.map(job, [(y, s) for y in (2018, 2019) for s in range(61)], chunksize=2))
    R.to_csv(os.path.join(T.HERE, '..', 'results', 'pilot_twopeaks2.csv'), index=False)
    for y, x in R.groupby('yr'):
        x0 = x[x.seed == 0].iloc[0]; print(y, 'all homes', {k: round(float(x0[k]), 1) for k in ('none', 'ac', 'wh', 'both')}); x = x[x.seed > 0]
        ca, cw, cb = x.none - x.ac, x.none - x.wh, x.none - x.both
        print('  yearly peak before: winter(Nov-Feb) %.0f%%, summer(Mar-Jun) %.0f%%, other %.0f%%' % tuple(100 * np.array([x.none_m.isin([11, 12, 1, 2]).mean(), x.none_m.isin([3, 4, 5, 6]).mean(), x.none_m.isin([7, 8, 9, 10]).mean()])))
        print('  cut kW median [5-95]: AC %.1f [%.1f %.1f]  heater %.1f [%.1f %.1f]  both %.1f [%.1f %.1f]' % sum([(np.median(v), *np.percentile(v, [5, 95])) for v in (ca, cw, cb)], ()), ' both > sum of the two in %.0f%% ; AC-only cut <1 kW in %.0f%%; heater-only cut <1 kW in %.0f%%' % (100 * (cb > ca + cw + .1).mean(), 100 * (ca < 1).mean(), 100 * (cw < 1).mean()))
