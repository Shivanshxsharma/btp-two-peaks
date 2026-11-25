"""
design.py - find the best yearly mix (AC homes, heater homes, battery) with Benders decomposition, using all CPU cores.

A community is described by a small dict 'spec' so worker processes can rebuild it: year, method ('A'/'B'), homes (row numbers or None), seed, ac_mult, wh_mult, rebound etc. live in p.
Billing cases: plain monthly demand charge; 'Ratchet' (bill at least 75% of the year's highest); 'CapCost' (Rs per kW of the year's highest, for the connection / transformer).
"""
import os
from multiprocessing import Pool
import numpy as np
from scipy.optimize import milp, LinearConstraint, Bounds
from . import homes, opt

os.environ.setdefault('OMP_NUM_THREADS', '1')
_com, _mon = {}, {}


def key(x):
    return tuple(sorted((k, tuple(v) if isinstance(v, (list, np.ndarray)) else v) for k, v in x.items()))


def get_com(spec):
    k = key(spec)
    if k not in _com:
        if len(_com) > 6: _com.clear()
        base = {a: spec[a] for a in ('year', 'method', 'homes', 'seed') if a in spec}
        c = dict(homes.community(**base))
        for part, n, mult in (('A', 'n_ac', spec.get('ac_mult', 1)), ('G', 'n_wh', spec.get('wh_mult', 1))):     # more / fewer such homes
            if mult != 1:
                c['L'] = c['L'] + (mult - 1) * c[part]; c[part] = mult * c[part]; c[n] = int(round(mult * c[n]))
        for part, sc in (('A', spec.get('a_scale', 1)), ('G', spec.get('g_scale', 1))):                              # the same homes using more / less (kinds of year)
            if sc != 1:
                c['L'] = c['L'] + (sc - 1) * c[part]; c[part] = sc * c[part]
        _com[k] = c
    return _com[k]


def get_month(spec, m, p):
    k = (key(spec), m, key(p))
    if k not in _mon:
        if len(_mon) > 60: _mon.clear()
        _mon[k] = opt.Month(get_com(spec), m, p)
    return _mon[k]


def work(a):
    spec, m, p, d, integer = a
    M = get_month(spec, m, p)
    f, g, x = M.solve(d, integer=integer)
    return (f, g, M.report(x)) if integer else (f, g, None)


def solve_year(spec, p, d, pool, integer=False, months=range(1, 13)):
    return pool.map(work, [(spec, m, p, tuple(d), integer) for m in months], chunksize=1)


def benders(specs, p, pool, allow=('ac', 'wh', 'bat'), tol=3e-4, maxit=40, verbose=False):
    """specs: list of communities (e.g. two years); the design minimises their AVERAGE yearly cost."""
    nac = min(get_com(s)['n_ac'] for s in specs); nwh = min(get_com(s)['n_wh'] for s in specs)
    ub = [nac if 'ac' in allow else 0, nwh if 'wh' in allow else 0, p['MaxBat'] if 'bat' in allow else 0]
    top = [float(np.maximum(get_com(s)['L'] - p['PV_kWp'] * get_com(s)['pv'], 0).max()) for s in specs]        # highest load without DR
    S = len(specs); sub = [(s, m) for s in range(S) for m in range(1, 13)]; Y = 2 * S; nv = 3 + Y + len(sub)            # n_ac n_wh E | Yb, Yc per year | theta
    c = np.zeros(nv); c[:3] = p['CostAC'], p['CostWH'], p['CostBat']; c[3 + S:3 + Y] = p['CapCost'] / S; c[3 + Y:] = 1.0 / S
    lo = np.zeros(nv); lo[3 + Y:] = -1e6; hi = np.full(nv, np.inf); hi[:3] = ub; hi[3:3 + Y] = 400; lo[3:3 + Y] = 10.0;
    if p['Guard']:
        hi[3 + S:3 + Y] = top
    integ = np.zeros(nv); integ[:2] = 1
    rows, rhs = [], []; best = (np.inf, None); x = np.zeros(nv); x[:3] = np.array(ub) * np.array([.3, .3, .1]); x[:2] = np.floor(x[:2]); x[3:3 + Y] = 80.0 if p['CapCost'] else 400.0; x[3:3 + S] = 80.0; x[3:3 + Y] = np.minimum(x[3:3 + Y], hi[3:3 + Y]); lb = -np.inf
    for it in range(maxit):
        res = pool.map(work, [(specs[s], m, p, (x[0], x[1], x[2], x[3 + s], x[3 + S + s]), False) for s, m in sub], chunksize=1)
        tot = float(c[:3 + Y] @ x[:3 + Y] + sum(r[0] for r in res) / S)
        if tot < best[0]: best = (tot, x[:3 + Y].copy())
        for j, ((s, m), (f, g, _)) in enumerate(zip(sub, res)):                                              # theta >= f + g.(d - d0)
            row = np.zeros(nv); row[:3] = g[:3]; row[3 + s] = g[3]; row[3 + S + s] = g[4]; row[3 + Y + j] = -1; rows.append(row); rhs.append(float(g[:3] @ x[:3] + g[3] * x[3 + s] + g[4] * x[3 + S + s] - f))
        r = milp(c, constraints=LinearConstraint(np.array(rows), -np.inf, np.array(rhs)), bounds=Bounds(lo, hi), integrality=integ, options=dict(mip_rel_gap=1e-5))
        lb = max(lb, r.fun); x = r.x
        if verbose: print('   it %d  best %.0f  bound %.0f  next design' % (it, best[0], lb), x[:3].round(1), x[3:3 + Y].round(1), flush=True)
        if best[0] - lb < tol * abs(best[0]) * .1: break
    d = best[1]; return dict(cost=best[0], bound=float(lb), iters=it + 1, n_ac=int(round(d[0])), n_wh=int(round(d[1])), E=float(d[2]), Yb=[float(v) for v in d[3:3 + S]], Yc=[float(v) for v in d[3 + S:]])


def yearly(spec, p, des, pool, integer=True, Yb=None, Yc=None):
    """Final schedule (whole-number events) for one year and its bill."""
    Yb = des.get('Yb', [None])[0] if Yb is None else Yb; Yc = des.get('Yc', [400.0])[0] if (Yc is None and (p['CapCost'] or p['Guard'])) else (Yc or 400.0)
    q = dict(p, Ratchet=0.0) if Yb is None else p                          # no yearly target known: every month is lowered as far as it pays
    Yb = 400.0 if Yb is None else Yb
    R = solve_year(spec, q, (des['n_ac'], des['n_wh'], des['E'], Yb, Yc), pool, integer=integer); rep = [r[2] for r in R]
    out = {k: float(sum(r[k] for r in rep)) for k in ('energy', 'export_kwh', 'export_rs', 'ac_kwh', 'ac_calls', 'ac_days', 'wh_kwh', 'wh_days', 'bat_kwh', 'dr_paid')}
    return finish(out, np.array([r['P'] for r in rep]), np.array([r['Pall'] for r in rep]), p, des)


def finish(out, P, A, p, des):
    """adds peaks and money to a yearly result. P: billed highest per month, A: highest at any hour per month"""
    out.update(P=P.round(2).tolist(), Pall=A.round(2).tolist(), billed_peak=float(P.max()), year_peak=float(A.max()), summer=float(A[2:6].max()), winter=float(A[[10, 11, 0, 1]].max()), summer_billed=float(P[2:6].max()), winter_billed=float(P[[10, 11, 0, 1]].max()))
    out['demand'] = float(np.maximum(P, p['Ratchet'] * P.max()).sum() * p['DemandCharge']); out['capacity'] = p['CapCost'] * float(A.max()); out['equipment'] = float(p['CostAC'] * des['n_ac'] + p['CostWH'] * des['n_wh'] + p['CostBat'] * des['E'])
    out['bill'] = out['energy'] - out['export_rs'] + out['demand'] + out['capacity']; out['total'] = out['bill'] + out['dr_paid'] + out['equipment']
    return out


def pool(n=6):
    return Pool(n)
