"""Pilot: choose a DR plan on a FEW homes, then use that same plan on homes it has NEVER seen.
Each repeat: 43 Pune homes -> 21 planning homes + 22 unseen test homes. n planning homes are scaled to a 150-home community,
the cheapest plan (of a fixed menu) is chosen, then run on the test homes (also scaled to 150).
Missing hours are filled from the same group's own month/hour average, so nothing leaks from test homes. Tc is fixed at the all-home fit.
Run: python pilot_transfer.py"""
import os, sys, json, itertools
import numpy as np, pandas as pd
from multiprocessing import Pool
import config, simulate, data

PLANS = list(itertools.product([35, 40, 45, 50, 55, 60, 70, 999], [2, 4, 6], [0.0, 0.04, 0.08]))  # trigger kW, max event hours, shift share (999 = no events)
NS = (3, 5, 10, 15, 21)
_c = {}

def load():
    if _c: return
    h = pd.read_csv(os.path.join(data.DATA, 'emarc', 'mainline_hourly.csv'), parse_dates=['date'])
    h = h[(h.Region == 'Pune city') & (h.date.dt.year == 2019) & (h.Deploymenttype == 'Mainline')].copy()
    h['t'] = (h.date.dt.dayofyear - 1) * 24 + h.hour
    V = h.pivot_table(index='t', columns='deploymentid', values='kw').reindex(range(8760)).values.copy()
    V[(~np.isnan(V)).sum(1) < 10] = np.nan
    prof = data.load_home_profile(); T = prof['temp']; Tc = prof['fit']['Tc']
    ts = pd.date_range('2019-01-01', periods=8760, freq='h'); hr = ts.hour.values; wk = (ts.dayofweek >= 5).astype(int)
    X = np.zeros((8760, 72)); X[np.arange(8760), hr + 24 * wk] = 1; X[np.arange(8760), 48 + hr] = np.maximum(T - Tc, 0)
    _c.update(V=V, prof=prof, T=T, Tc=Tc, hr=hr, mon=ts.month.values, pinv=np.linalg.pinv(X))

def set_homes(cols):
    S = _c['V'][:, cols]; cnt = (~np.isnan(S)).sum(1)
    with np.errstate(all='ignore'): y = np.nansum(S, 1) / np.where(cnt == 0, np.nan, cnt)
    y[cnt < max(1, 0.25 * len(cols))] = np.nan
    s = pd.Series(y); f = s.groupby([_c['mon'], _c['hr']]).transform('mean'); g = s.groupby(_c['hr']).transform('mean')
    y = s.fillna(f).fillna(g).values
    sl = np.clip((_c['pinv'] @ y)[48:], 0, None)
    cool = np.minimum(sl[_c['hr']] * np.maximum(_c['T'] - _c['Tc'], 0), 0.9 * y)
    p = _c['prof']; p['total'], p['cool'] = y, cool; p['fit']['slope_kw_per_home_per_degC'] = sl.tolist()

def table(cols):
    """value and peak cut of every plan for this group of homes"""
    set_homes(cols); P = config.default_params()
    off = simulate.run_year(config.set_param(P, 'dr.UseDR', False)); out = []
    for tr, mh, sh in PLANS:
        q = config.set_param(config.set_param(config.set_param(P, 'dr.TriggerKW', tr), 'dr.MaxEventHours', mh), 'dr.ShiftShare', sh)
        on = simulate.run_year(q); out.append((off['cost']['total'] - on['cost']['total'], off['peak'] - on['peak']))
    return np.array(out)

def rep(seed):
    load(); rng = np.random.default_rng(seed); perm = rng.permutation(_c['V'].shape[1]); pool, test = perm[:21], perm[21:]
    T = table(test); best = T[:, 0].argmax(); rows = []
    for n in NS:
        S = table(pool[:n]); k = S[:, 0].argmax()
        E=[i for i,p in enumerate(PLANS) if p[2]==0.08]; b0=PLANS.index((999,2,0.08)); e=E[S[E,0].argmax()]
        rows.append(dict(seed=seed, n=n, ev_plan=PLANS[e], ev_got=T[e,0]-T[b0,0], ev_best=T[E,0].max()-T[b0,0], ev_promised=S[e,0]-S[b0,0], plan=PLANS[k], promised=S[k, 0], got=T[k, 0], best=T[best, 0], peak_promised=S[k, 1], peak_got=T[k, 1], peak_best=T[:, 1].max()))
    d = PLANS.index((50, 4, 0.08)); rows.append(dict(seed=seed, n='default', plan=PLANS[d], promised=np.nan, got=T[d, 0], best=T[best, 0], peak_promised=np.nan, peak_got=T[d, 1], peak_best=T[:, 1].max()))
    return rows

if __name__ == '__main__':
    R = int(sys.argv[1]) if len(sys.argv) > 1 else 100
    with Pool(max(1, os.cpu_count() - 2)) as po: L = [r for x in po.imap_unordered(rep, range(R)) for r in x]
    df = pd.DataFrame(L); df.to_json(os.path.join(data.HERE, '..', 'results', 'pilot_transfer.json'), orient='records')
    for n, g in df.groupby('n', sort=False):
        q = lambda s: np.nanpercentile(s, [5, 50, 95]).round(1)
        print('n', n, '| money captured % of best', q(100 * g.got / g.best), '| promised/got', q(g.promised / g.got), '| peak promised', q(g.peak_promised), 'got', q(g.peak_got), '| promised-got kW', q(g.peak_promised - g.peak_got), '| peak raised on test %.0f%%' % (100 * (g.peak_got < 0).mean()), '| promised cut>=3 but got<1: %.0f%%' % (100 * ((g.peak_promised >= 3) & (g.peak_got < 1)).mean()))
    for n, g in df[df.n != 'default'].groupby('n', sort=False): print('EVENTS ONLY n', n, 'got Rs', np.percentile(g.ev_got,[5,50,95]).round(0), 'best', np.percentile(g.ev_best,[5,50,95]).round(0), 'promised', np.percentile(g.ev_promised,[5,50,95]).round(0), 'lost money %.0f%%' % (100*(g.ev_got<0).mean()), 'events chosen %.0f%%' % (100*np.mean([p[0]!=999 for p in g.ev_plan])))
    print(df.groupby('n', sort=False).plan.agg(lambda s: s.astype(str).value_counts().head(4).to_dict()).to_dict())
