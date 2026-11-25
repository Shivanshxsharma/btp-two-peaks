"""Quick pilots: (A) does the battery finding depend on the controller? (D) do results depend on WHICH homes were metered?
Run: python pilot_gaps.py"""
import json, os
import numpy as np, pandas as pd
import scipy.sparse as sp
from scipy.optimize import linprog
import config, simulate, data, dr_model
from config import set_param as s

P = config.default_params()


def lp_cost(load, x, p):
    """Cheapest battery + grid + diesel schedule for a fixed load, full year, perfect forecast.
    Variables per hour: ch, dis, imp, exp, diesel, uns, curt, e(end) + 12 monthly peaks. Yearly cyclic battery."""
    H = len(load); B, G, Z = p['battery'], p['grid'], p['diesel']
    cap = B['CapacityKWh']; pm = B['CRate'] * cap
    n = 8 * H + 12; off = {k: i * H for i, k in enumerate(['ch', 'dis', 'imp', 'exp', 'dsl', 'uns', 'cur', 'e'])}
    c = np.zeros(n)
    c[off['imp']:off['imp'] + H] = x['price']; c[off['exp']:off['exp'] + H] = -G['FeedInRate']
    c[off['dsl']:off['dsl'] + H] = Z['CostPerKWh']; c[off['uns']:off['uns'] + H] = Z['VoLL']; c[8 * H:] = G['DemandCharge']
    I = sp.identity(H, format='csr'); O = sp.csr_matrix((H, H)); M0 = sp.csr_matrix((H, 12))
    bal = sp.hstack([-I, I, I, -I, I, I, -I, O, M0])
    prev = sp.csr_matrix((np.ones(H), (np.arange(H), (np.arange(H) - 1) % H)), shape=(H, H))
    soc = sp.hstack([-B['EtaCharge'] * I, I / B['EtaDischarge'], O, O, O, O, O, I - prev, M0])
    Aeq = sp.vstack([bal, soc]).tocsr(); beq = np.r_[load - x['pv'] - x['wind'], np.zeros(H)]
    mon = sp.csr_matrix((-np.ones(H), (np.arange(H), x['month'] - 1)), shape=(H, 12))
    Aub = sp.hstack([O, O, I, O, O, O, O, O, mon]).tocsr()
    bd = [(0, pm)] * H + [(0, pm)] * H + [(0, G['GridMaxKW'])] * H + [(0, None)] * H + [(0, Z['MaxKW'])] * H + [(0, None)] * (2 * H) \
        + [(B['SOCmin'] * cap, B['SOCmax'] * cap)] * H + [(0, None)] * 12
    r = linprog(c, A_ub=Aub, b_ub=np.zeros(H), A_eq=Aeq, b_eq=beq, bounds=bd, method='highs')
    assert r.status == 0, r.message
    return r.fun


def pilot_controller():
    out = []
    for cap in (0.0, 50.0, 100.0):
        p = s(P, 'battery.CapacityKWh', cap); x = data.build_inputs(p)
        rule = simulate.dr_value(p)['DRValue']
        d = dr_model.apply_dr(x, p); q = s(p, 'dr.UseDR', False); d0 = dr_model.apply_dr(x, q)
        c0, c1 = lp_cost(d0['load'], x, p), lp_cost(d['load'], x, p) + d['curtailed'].sum() * p['dr']['IncentivePerKWh']
        rc0 = simulate.run_year(q)['cost']['total']
        out.append(dict(cap=cap, rule_dr=rule, lp_dr=c0 - c1, rule_cost=rc0, lp_cost=c0)); print(out[-1], flush=True)
    return out


def pilot_homes(reps=200, seed=5):
    """Bootstrap which homes are in the sample; the community stays 150 homes. Mix of home types left free."""
    h = pd.read_csv(os.path.join(data.DATA, 'emarc', 'mainline_hourly.csv'), parse_dates=['date'])
    h = h[(h.Region == 'Pune city') & (h.date.dt.year == 2019) & (h.Deploymenttype == 'Mainline')].copy()
    h['t'] = (h.date.dt.dayofyear - 1) * 24 + h.hour
    W = h.pivot_table(index='t', columns='deploymentid', values='kw').reindex(range(8760))
    prof = data.load_home_profile(); full = prof['total'].copy(); fit = prof['fit']; T = prof['temp']
    hr = np.arange(8760) % 24; wk = (pd.date_range('2019-01-01', periods=8760, freq='h').dayofweek >= 5).astype(int)
    X = np.zeros((8760, 72)); X[np.arange(8760), hr + 24 * wk] = 1; X[np.arange(8760), 48 + hr] = np.maximum(T - fit['Tc'], 0)
    pinv = np.linalg.pinv(X); rng = np.random.default_rng(seed); res = {}
    V = W.values.copy(); bad = (~np.isnan(V)).sum(1) < 10; V[bad] = np.nan   # same low-reporting filter as prep_community.py
    keep = {k: (prof['total'].copy(), prof['cool'].copy(), list(fit['slope_kw_per_home_per_degC'])) for k in [0]}[0]
    chk = simulate.dr_value(P); print('main model', chk['DRValue'], chk['PeakCut'])
    y0 = np.where(np.isnan(np.nanmean(V, axis=1)), full, np.nanmean(V, axis=1)); print('rebuild error vs main profile (kW/home)', np.abs(y0 - full).max())
    for n in (5, 10, 20, 43):
        rows = []
        for _ in range(reps):
            col = rng.integers(0, V.shape[1], n)
            y = np.nanmean(np.where(np.isnan(V[:, col]), np.nan, V[:, col]), axis=1)
            few = (~np.isnan(V[:, col])).sum(1) < 0.25 * n
            y = np.where(np.isnan(y) | few, full, y)
            sl = np.clip((pinv @ y)[48:], 0, None); cool = np.minimum(sl[hr] * np.maximum(T - fit['Tc'], 0), 0.9 * y)
            prof['total'], prof['cool'] = y, cool; prof['fit']['slope_kw_per_home_per_degC'] = sl.tolist()
            r = simulate.dr_value(P); rows.append((r['DRValue'], r['PeakCut'], cool.sum() / y.sum()))
        a = np.array(rows); raises = float((a[:, 1] < 0).mean())
        res[n] = {'p_raises_peak': raises, 'p_negative_value': float((a[:, 0] < 0).mean())} | {k: np.percentile(a[:, i], [5, 50, 95]).round(3).tolist() for i, k in enumerate(['DRValue', 'PeakCut', 'coolshare'])}
        print(n, res[n], flush=True)
    prof['total'], prof['cool'] = keep[0], keep[1]; prof['fit']['slope_kw_per_home_per_degC'] = keep[2]
    return res


if __name__ == '__main__':
    import warnings; warnings.simplefilter('ignore')
    json.dump(dict(controller=pilot_controller(), homes=pilot_homes()), open(os.path.join(data.HERE, '..', 'results', 'pilot_gaps.json'), 'w'), indent=1)
