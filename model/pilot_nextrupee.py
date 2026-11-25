"""Quick pilot: where should the next Rs 10,000 per year go? Compare, at many random outside conditions, the yearly saving per rupee of:
more battery, more solar, recruiting more AC homes, automation (fewer overrides), more shiftable appliances. Yearly costs are ASSUMPTIONS (below).
Run: python pilot_nextrupee.py"""
import json, os, numpy as np
from multiprocessing import Pool
import config, simulate
from config import set_param as s
from scipy.stats import qmc
BASE = config.default_params(); AN = lambda capex, yrs, r=.10: capex * r / (1 - (1 + r) ** -yrs)
AC_HOMES = 45                                                       # 30% of 150 homes assumed with controllable AC
# option: (change, yearly cost in Rs)
OPT = {'battery +10 kWh': (lambda p: s(p, 'battery.CapacityKWh', p['battery']['CapacityKWh'] + 10), 10 * AN(15000, 10)),
       'solar +5 kWp': (lambda p: s(p, 'gen.PV_kWp', p['gen']['PV_kWp'] + 5), 5 * AN(45000, 20)),
       'recruit +10% AC homes': (lambda p: s(p, 'dr.Participation', min(1, p['dr']['Participation'] + .10)), .10 * AC_HOMES * (AN(3000, 7) + 100)),
       'automation (override halved)': (lambda p: s(p, 'behaviour.OverrideRate', p['behaviour']['OverrideRate'] / 2), 0),
       'shiftable +2%': (lambda p: s(p, 'dr.ShiftShare', p['dr']['ShiftShare'] + .02), .25 * 150 * AN(1500, 5))}
p_auto = AN(1500, 7)
OPT['automation (override halved)'] = (OPT['automation (override halved)'][0], AC_HOMES * p_auto)
SP = [('grid.PeakMultiplier', 1.0, 1.6), ('grid.SolarRebate', 0.0, .4), ('grid.DemandCharge', 100., 500.), ('grid.GridMaxKW', 60., 90.), ('site.TempOffset', 0., 4.), ('behaviour.ReboundFrac', .2, .6), ('behaviour.OverrideRate', .1, .4),
      ('dr.Participation', .2, .8), ('dr.AcFlexShare', .15, .5), ('dr.ShiftShare', 0., .08), ('battery.CapacityKWh', 0., 100.), ('gen.PV_kWp', 10., 60.), ('dr.TriggerKW', 45., 60.)]


def cost(p): return simulate.run_year(p)['cost']['total']


def one(u):
    p = BASE
    for (k, a, b), v in zip(SP, u): p = s(p, k, float(a + v * (b - a)))
    c = cost(p); return [((c - cost(f(p))), yc) for f, yc in OPT.values()]


if __name__ == '__main__':
    U = qmc.Sobol(len(SP), seed=3).random(512)
    with Pool() as pool: R = np.array(pool.map(one, list(U), chunksize=8))
    ratio = R[:, :, 0] / R[:, :, 1]; names = list(OPT); best = ratio.argmax(1); ok = ratio.max(1) > 1
    out = {}
    for i, n in enumerate(names):
        out[n] = dict(yearly_cost=float(R[0, i, 1]), benefit_median=float(np.median(R[:, i, 0])), ratio_5_50_95=np.percentile(ratio[:, i], [5, 50, 95]).round(2).tolist(), best_share=float((best == i).mean()), pays_share=float((ratio[:, i] > 1).mean()))
        print(n, out[n])
    print('some option pays for itself in %.0f%% of cases' % (100 * ok.mean()))
    from numpy.linalg import lstsq
    for i, n in enumerate(names):
        if 0.03 < (best == i).mean() < .97:
            z = (U - U.mean(0)) / U.std(0); b = [(SP[j][0], round(float(np.corrcoef(U[:, j], best == i)[0, 1]), 2)) for j in range(len(SP))]
            print('  best when:', n, sorted(b, key=lambda t: -abs(t[1]))[:4])
    json.dump(dict(opt=out, any=float(ok.mean())), open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'results', 'pilot_nextrupee.json'), 'w'), indent=1)
