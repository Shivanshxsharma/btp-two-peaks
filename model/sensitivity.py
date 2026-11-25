"""
sensitivity.py - which input conditions move the value of demand response, and in which
COMBINED direction?  Run:  python sensitivity.py   (uses all CPU cores, ~2-4 minutes)

Methods (all standard, see Saltelli et al. 2008 "Global Sensitivity Analysis: The Primer";
Constantine 2015 "Active Subspaces"):
  1. OAT   - one-at-a-time sweeps around the default (what the old project did)
  2. Morris - cheap screening: mean |elementary effect| (mu*) and its spread (sigma)
  3. Sobol  - variance shares: S1 (input alone) and ST (input incl. all interactions),
              with bootstrap 95% intervals; plus second-order S_ij for chosen pairs
  4. Active subspace - average gradient outer product C = E[grad f grad f^T];
              its top eigenvector w1 is the single most important input DIRECTION
  5. Profitability map - where in the input space does DR lose money (PRIM box)
Results go to ../results/*.json.
"""
import json
import os
import sys
import numpy as np
from multiprocessing import Pool

import config
import simulate
import legacy_model

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(HERE, '..', 'results')

# name, dotted parameter, low, high, group, integer?, reason for the range
INPUTS = [
    ('Trigger level',      'dr.TriggerKW',            40.0, 65.0, 'Programme', False, 'net-load level that starts an event'),
    ('AC flexible share',  'dr.AcFlexShare',          0.10, 0.50, 'Programme', False, 'share of AC load that can be curtailed'),
    ('Participation',      'dr.Participation',        0.20, 1.00, 'Programme', False, 'share of customers enrolled'),
    ('Incentive',          'dr.IncentivePerKWh',      0.0, 15.0, 'Programme', False, 'Rs/kWh paid for curtailment (IGC trial used Rs 6)'),
    ('Max event hours',    'dr.MaxEventHours',        1,   6,    'Programme', True,  'event hours allowed per day'),
    ('Shiftable share',    'dr.ShiftShare',           0.0, 0.15, 'Programme', False, 'share of non-cooling load that can move'),
    ('Peak multiplier',    'grid.PeakMultiplier',     1.0, 1.4,  'Tariff',    False, 'Rule 8A: >= 1.20 for C&I'),
    ('Solar rebate',       'grid.SolarRebate',        0.0, 0.30, 'Tariff',    False, 'Rule 8A: >= 0.20'),
    ('Rebound',            'behaviour.ReboundFrac',   0.0, 1.0,  'Behaviour', False, 'field range: none (India AC trial) to full'),
    ('Override rate',      'behaviour.OverrideRate',  0.0, 0.5,  'Behaviour', False, 'IGC trial: 73% -> 45% within an event'),
    ('Fatigue rate',       'behaviour.FatigueRate',   0.0, 0.2,  'Behaviour', False, 'field evidence: close to 0'),
    ('Discomfort cost',    'behaviour.DiscomfortCost', 0.0, 20.0, 'Behaviour', False, 'Rs/kWh of cooling given up (affects social value only)'),
    ('Solar size',         'gen.PV_kWp',              10.0, 60.0, 'System',   False, 'rooftop PV kWp'),
    ('Battery size',       'battery.CapacityKWh',     0.0, 100.0, 'System',   False, 'kWh (power = 0.25 C)'),
    ('Heat offset',        'site.TempOffset',         0.0, 4.0,  'System',    False, 'degC added to the measured-year weather'),
    ('Demand charge',      'grid.DemandCharge',       100.0, 400.0, 'System', False, 'Rs per kW of monthly peak'),
    ('Wind size',          'gen.Wind_kW',             0.0, 20.0, 'System',    False, 'kW turbine (urban wind is weak)'),
]
K = len(INPUTS)
NAMES = [i[0] for i in INPUTS]
LO = np.array([i[2] for i in INPUTS], float)
HI = np.array([i[3] for i in INPUTS], float)
INT = np.array([i[5] for i in INPUTS])
OUTS = ['DRValue', 'SocialValue', 'PeakCut']
BASE = config.default_params()


def to_params(u):
    v = LO + np.asarray(u) * (HI - LO)
    p = BASE
    for (name, key, lo, hi, g, isint, _), val in zip(INPUTS, v):
        p = config.set_param(p, key, int(round(val)) if isint else float(val))
    return p


def f(u):
    r = simulate.dr_value(to_params(u))
    return [r['DRValue'], r['SocialValue'], r['PeakCut']]


def evaluate(U, pool):
    return np.array(pool.map(f, [list(u) for u in U], chunksize=16))


def u_default():
    v = []
    for (name, key, lo, hi, *_r) in INPUTS:
        a, b = key.split('.')
        v.append((BASE[a][b] - lo) / (hi - lo))
    return np.array(v)


# ------------------------------------------------------------------ methods
def oat(pool, n=9):
    u0 = u_default(); out = {}
    for i in range(K):
        grid = np.linspace(0, 1, n)
        U = np.tile(u0, (n, 1)); U[:, i] = grid
        Y = evaluate(U, pool)
        out[NAMES[i]] = dict(x=list(LO[i] + grid * (HI[i] - LO[i])), y=Y[:, 0].tolist())
    return out


def morris(pool, r=60, levels=8, seed=1):
    rng = np.random.default_rng(seed)
    delta = levels / (2 * (levels - 1))
    EE = [[] for _ in range(K)]; U = []; meta = []
    for _ in range(r):
        x = rng.integers(0, levels // 2, K) / (levels - 1)
        order = rng.permutation(K); traj = [x.copy()]
        for i in order:
            x = x.copy(); x[i] = x[i] + delta if x[i] + delta <= 1 else x[i] - delta
            traj.append(x)
        U.extend(traj); meta.append(order)
    Y = evaluate(np.array(U), pool)[:, 0]
    for t, order in enumerate(meta):
        y = Y[t * (K + 1):(t + 1) * (K + 1)]; X = np.array(U[t * (K + 1):(t + 1) * (K + 1)])
        for s, i in enumerate(order):
            EE[i].append((y[s + 1] - y[s]) / (X[s + 1, i] - X[s, i]))
    EE = [np.array(e) for e in EE]
    return {NAMES[i]: dict(mu_star=float(np.abs(EE[i]).mean()), sigma=float(EE[i].std())) for i in range(K)}


def sobol(pool, N=1024, seed=2, pairs=()):
    rng = np.random.default_rng(seed)
    A = rng.random((N, K)); B = rng.random((N, K))
    blocks = [A, B]
    for i in range(K):
        ABi = A.copy(); ABi[:, i] = B[:, i]; blocks.append(ABi)
    for (i, j) in pairs:
        ABij = A.copy(); ABij[:, [i, j]] = B[:, [i, j]]; blocks.append(ABij)
    Y = evaluate(np.vstack(blocks), pool)
    fA, fB = Y[:N], Y[N:2 * N]
    fAB = [Y[(2 + i) * N:(3 + i) * N] for i in range(K)]
    fABij = [Y[(2 + K + m) * N:(3 + K + m) * N] for m in range(len(pairs))]

    def indices(idx, o):
        a, b = fA[idx, o], fB[idx, o]
        V = np.var(np.r_[a, b])
        S1 = np.array([np.mean(b * (fAB[i][idx, o] - a)) / V for i in range(K)])        # Saltelli 2010
        ST = np.array([0.5 * np.mean((a - fAB[i][idx, o]) ** 2) / V for i in range(K)])  # Jansen 1999
        S2 = [np.mean(b * (fABij[m][idx, o] - a)) / V - S1[i] - S1[j] for m, (i, j) in enumerate(pairs)]
        return S1, ST, np.array(S2), V

    out = {}
    for o, name in enumerate(OUTS):
        S1, ST, S2, V = indices(np.arange(N), o)
        boot = [indices(rng.integers(0, N, N), o) for _ in range(300)]
        q = lambda arr: np.percentile(np.array(arr), [2.5, 97.5], axis=0)
        out[name] = dict(
            S1=S1.tolist(), ST=ST.tolist(), S1_ci=q([b[0] for b in boot]).tolist(), ST_ci=q([b[1] for b in boot]).tolist(),
            S2={'%s x %s' % (NAMES[i], NAMES[j]): float(s) for (i, j), s in zip(pairs, S2)},
            S2_ci={'%s x %s' % (NAMES[i], NAMES[j]): q([b[2] for b in boot])[:, m].tolist() for m, (i, j) in enumerate(pairs)},
            sumS1=float(S1.sum()), mean=float(fA[:, o].mean()), sd=float(fA[:, o].std()),
            p_negative=float((fA[:, o] < 0).mean()), q=np.percentile(fA[:, o], [5, 25, 50, 75, 95]).tolist())
    return out, A, fA


def active_subspace(pool, M=300, h=0.01, seed=3):
    """Gradients by central differences in normalised [0,1] units; integer and
    social-only inputs are held at their default (they are not smooth / do not affect DRValue)."""
    rng = np.random.default_rng(seed)
    act = [i for i in range(K) if not INT[i] and INPUTS[i][1] != 'behaviour.DiscomfortCost']
    u0 = u_default(); U = []
    pts = rng.uniform(h, 1 - h, (M, K)); pts[:, [i for i in range(K) if i not in act]] = u0[[i for i in range(K) if i not in act]]
    for x in pts:
        for i in act:
            e = np.zeros(K); e[i] = h; U.append(x + e); U.append(x - e)
    Y = evaluate(np.array(U), pool)[:, 0].reshape(M, len(act), 2)
    G = (Y[:, :, 0] - Y[:, :, 1]) / (2 * h)              # M x k_active
    G = G / 1000.0                                         # Rs thousand per unit of normalised input

    def eig(Gs):
        C = Gs.T @ Gs / len(Gs); w, W = np.linalg.eigh(C); o = np.argsort(w)[::-1]
        W = W[:, o]; W = W * np.sign(W[np.argmax(np.abs(W), axis=0), range(W.shape[1])])
        return w[o], W

    w, W = eig(G)
    # make w1 point in the direction where DR value INCREASES
    if np.mean(G @ W[:, 0]) < 0:
        W[:, 0] = -W[:, 0]
    bw = []; bv = []
    for _ in range(300):
        Gs = G[rng.integers(0, M, M)]; wb, Wb = eig(Gs)
        v1 = Wb[:, 0] * np.sign(Wb[:, 0] @ W[:, 0])
        bw.append(wb); bv.append(v1)
    bw = np.array(bw); bv = np.array(bv)
    # 1-D ridge check on fresh points: how much of DR value does z = w1 . u explain?
    T = rng.random((800, K)); T[:, [i for i in range(K) if i not in act]] = u0[[i for i in range(K) if i not in act]]
    yT = evaluate(T, pool)[:, 0]
    z = (T[:, act] - 0.5) @ W[:, 0]
    coef = np.polyfit(z, yT, 3); r2 = 1 - np.var(yT - np.polyval(coef, z)) / np.var(yT)
    z2 = (T[:, act] - 0.5) @ W[:, 1]
    return dict(names=[NAMES[i] for i in act], eigvals=w.tolist(), eig_ci=np.percentile(bw, [2.5, 97.5], axis=0).tolist(),
                w1=W[:, 0].tolist(), w1_ci=np.percentile(bv, [2.5, 97.5], axis=0).tolist(), w2=W[:, 1].tolist(),
                ridge_r2=float(r2), z=z.tolist(), z2=z2.tolist(), y=yT.tolist(), coef=coef.tolist())


def legacy_active_subspace(M=300, h=1e-3, seed=4):
    """Same calculation on the OLD model (smooth inputs only) for the before/after comparison."""
    rng = np.random.default_rng(seed)
    X = [('MaxFraction', 'dr.MaxFraction', 0.0, 0.30), ('Participation', 'dr.ParticipationRate', 0.2, 1.0),
         ('Rebound', 'dr.ReboundFraction', 0.0, 0.8), ('Incentive', 'dr.IncentivePerKWh', 0.0, 5.0),
         ('DieselCost', 'diesel.CostPerKWh', 4.0, 10.0), ('BatteryCap', 'battery.CapacityKWh', 10, 40),
         ('SolarScale', 'solar', 0.2, 1.0), ('WindScale', 'wind', 0.5, 1.5), ('TempRise', 'temp', 0.0, 12.0)]
    lo = np.array([x[2] for x in X]); hi = np.array([x[3] for x in X])

    def g(u):
        v = lo + u * (hi - lo); p = legacy_model.params(); d = legacy_model.data()
        for (n, key, *_), val in zip(X, v):
            if key == 'solar': d['Solar'] = d['Solar'] * val
            elif key == 'wind': d['Wind'] = d['Wind'] * val
            elif key == 'temp': d['Load'] = d['Load'] * (1 + 0.02 * val)
            else:
                a, b = key.split('.'); p[a][b] = val
        c1 = legacy_model.run(d, p)['TotalCost']; p['sim']['UseDR'] = False
        return legacy_model.run(d, p)['TotalCost'] - c1
    k = len(X); C = np.zeros((k, k))
    for _ in range(M):
        u = rng.uniform(h, 1 - h, k); gr = np.zeros(k)
        for i in range(k):
            e = np.zeros(k); e[i] = h; gr[i] = (g(u + e) - g(u - e)) / (2 * h)
        C += np.outer(gr, gr) / M
    w, W = np.linalg.eigh(C); o = np.argsort(w)[::-1]; w = w[o]; W = W[:, o]
    w1 = W[:, 0] * np.sign(W[np.argmax(abs(W[:, 0])), 0])
    return dict(names=[x[0] for x in X], eig_share=(w / w.sum()).tolist(), w1=w1.tolist())


def prim(U, y, alpha=0.05, min_support=0.05):
    """Patient Rule Induction: peel the box that best concentrates 'DR loses money' cases."""
    bad = (y < 0).astype(float)
    box = np.array([[0.0, 1.0]] * K); inside = np.ones(len(y), bool); path = []
    while inside.mean() > min_support:
        best = None
        for i in range(K):
            xi = U[inside, i]
            for side, cut in ((0, np.quantile(xi, alpha)), (1, np.quantile(xi, 1 - alpha))):
                keep = inside & ((U[:, i] >= cut) if side == 0 else (U[:, i] <= cut))
                if keep.sum() < min_support * len(y) or keep.sum() == inside.sum():
                    continue
                dens = bad[keep].mean()
                if best is None or dens > best[0]:
                    best = (dens, i, side, cut, keep)
        if best is None or best[0] <= bad[inside].mean():
            break
        dens, i, side, cut, keep = best
        box[i, side] = cut; inside = keep
        path.append(dict(coverage=float(bad[inside].sum() / max(bad.sum(), 1)), density=float(dens), support=float(inside.mean())))
        if dens > 0.9:
            break
    rules = []
    for i in range(K):
        if (box[i, 1] - box[i, 0]) <= 0.85:          # report only inputs the box restricts by >15% of their range
            rules.append(dict(input=NAMES[i], low=float(LO[i] + box[i, 0] * (HI[i] - LO[i])), high=float(LO[i] + box[i, 1] * (HI[i] - LO[i]))))
    return dict(rules=rules, path=path, base_rate=float(bad.mean()))


def scenarios():
    """Named what-if cases, explained in the report."""
    out = {}
    P = BASE
    s = config.set_param
    cases = {
        'Default (Rule 8A tariff)': P,
        'Older ToD design (Delhi-style)': s(P, 'grid.Tariff', 'delhi_legacy'),
        'Flat tariff (no ToD)': s(P, 'grid.Tariff', 'flat'),
        'No battery': s(P, 'battery.CapacityKWh', 0.0),
        'Big battery (100 kWh)': s(P, 'battery.CapacityKWh', 100.0),
        'Heatwave +4 degC': s(P, 'site.TempOffset', 4.0),
        'Full rebound (100%)': s(P, 'behaviour.ReboundFrac', 1.0),
        'No rebound (India AC trial)': s(P, 'behaviour.ReboundFrac', 0.0),
        'High incentive (Rs 15)': s(P, 'dr.IncentivePerKWh', 15.0),
        'Events only in peak hours': s(P, 'dr.EventOnlyInPeak', True),
        'Modelled load (Delhi, previous version)': s(s(s(s(s(P, 'site.LoadSource', 'delhi_modelled'), 'dr.TriggerKW', 38.0),
                                                      'battery.ShaveKW', 40.0), 'battery.GridChargeMaxImportKW', 30.0), 'grid.GridMaxKW', 45.0),
    }
    for name, p in cases.items():
        r = simulate.dr_value(p)
        on = r['on']
        out[name] = dict(DRValue=r['DRValue'], SocialValue=r['SocialValue'], PeakCut=r['PeakCut'], CostNoDR=r['CostNoDR'],
                         event_hours=int(on['dr']['event'].sum()), curtailed=float(on['dr']['curtailed'].sum()),
                         shifted=float(on['dr']['shifted'].clip(min=0).sum()), rebound=float(on['dr']['rebound'].sum()),
                         cost_on=on['cost'], cost_off=r['off']['cost'])
    return out


def battery_interaction():
    """DR value vs battery size at three AC-flex levels (shows substitution or complement)."""
    sizes = [0, 10, 25, 50, 75, 100]; out = {}
    for flex in (0.1, 0.3, 0.5):
        vals = []
        for b in sizes:
            p = config.set_param(config.set_param(BASE, 'battery.CapacityKWh', float(b)), 'dr.AcFlexShare', flex)
            vals.append(simulate.dr_value(p)['DRValue'])
        out[str(flex)] = vals
    return dict(sizes=sizes, by_flex=out)


def main(quick=False):
    os.makedirs(RES, exist_ok=True)
    N = 256 if quick else 1024
    name = {n: i for i, n in enumerate(NAMES)}
    pairs = [(name['Battery size'], name['AC flexible share']), (name['Battery size'], name['Shiftable share']),
             (name['Solar size'], name['Shiftable share']), (name['Rebound'], name['AC flexible share']),
             (name['Participation'], name['AC flexible share']), (name['Solar rebate'], name['Shiftable share'])]
    with Pool() as pool:
        print('OAT ...'); res_oat = oat(pool)
        print('Morris ...'); res_morris = morris(pool)
        print('Sobol N=%d ...' % N); res_sobol, A, fA = sobol(pool, N=N, pairs=pairs)
        print('Active subspace ...'); res_as = active_subspace(pool, M=120 if quick else 300)
    print('PRIM ...'); res_prim = prim(A, fA[:, 0])
    print('Scenarios ...'); res_sc = scenarios()
    print('Battery x DR ...'); res_bi = battery_interaction()
    print('Legacy model active subspace ...'); res_leg = legacy_active_subspace()
    meta = [dict(name=i[0], key=i[1], low=i[2], high=i[3], group=i[4], integer=i[5], why=i[6]) for i in INPUTS]
    json.dump(dict(inputs=meta, oat=res_oat, morris=res_morris, sobol=res_sobol, active=res_as, prim=res_prim,
                   scenarios=res_sc, battery_interaction=res_bi, legacy_active=res_leg, N=N),
              open(os.path.join(RES, 'sensitivity.json'), 'w'), indent=1)
    s = res_sobol['DRValue']
    print('\nDR value: mean %.0f  sd %.0f  P(<0)=%.2f  sumS1=%.2f' % (s['mean'], s['sd'], s['p_negative'], s['sumS1']))
    for i in np.argsort(s['ST'])[::-1]:
        print('  %-18s S1 %6.3f  ST %6.3f' % (NAMES[i], s['S1'][i], s['ST'][i]))
    print('S2:', {k: round(v, 3) for k, v in s['S2'].items()})
    print('AS eig share:', np.round(np.array(res_as['eigvals']) / sum(res_as['eigvals']), 3), 'ridge R2 %.3f' % res_as['ridge_r2'])
    print('w1:', {n: round(c, 2) for n, c in zip(res_as['names'], res_as['w1'])})
    print('PRIM:', res_prim['rules'])


if __name__ == '__main__':
    main(quick='--quick' in sys.argv)
