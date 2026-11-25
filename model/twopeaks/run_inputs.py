"""
run_inputs.py - Experiment 4: which input conditions change the best mix? Future known, many random input sets (Latin hypercube), best mix by Benders for each.
Run: python -m twopeaks.run_inputs [samples]
"""
import json, os, sys, time
from multiprocessing import Pool
import numpy as np
from scipy.stats import qmc
from . import homes, opt, design
from .run_unseen import Serial

IN = [('DemandCharge', 100, 600), ('CapCost', 0, 3000), ('Ratchet', 0, 1), ('PeakMult', 1.0, 1.6), ('SolarRebate', 0.0, .4), ('CapexAC', 0, 4000), ('CapexWH', 0, 2500), ('CapexBat', 5000, 20000), ('ac_mult', .5, 3.0), ('wh_mult', .3, 1.5),
      ('CutShare', .3, .8), ('EventBlocks', 2, 8), ('EventsPerDay', 1, 2), ('Rebound', 0.0, .8), ('CallCost', 0.0, 10.0), ('MoveCost', 0.0, 2.0), ('MovableWH', .4, 1.0), ('PV_kWp', 0.0, 80.0), ('AllHours', 0, 1), ('Normal', 6.0, 10.0)]


def one(a):
    i, u = a; v = {n: lo + x * (hi - lo) for (n, lo, hi), x in zip(IN, u)}; v['EventBlocks'] = int(round(v['EventBlocks'] / 2) * 2); v['EventsPerDay'] = int(round(v['EventsPerDay'])); v['Ratchet'] = .75 * (v['Ratchet'] > .5)
    p = dict(opt.MH, **{k: v[k] for k in ('DemandCharge', 'CapCost', 'Ratchet', 'PeakMult', 'Normal', 'CutShare', 'EventBlocks', 'EventsPerDay', 'Rebound', 'CallCost', 'MoveCost', 'MovableWH', 'PV_kWp')}, SolarRebate=(v['SolarRebate'],) * 2, DemandHours=(0, 24) if v['AllHours'] > .5 else (6, 22), CostAC=opt.AN(v['CapexAC'], 7), CostWH=opt.AN(v['CapexWH'], 5), CostBat=opt.AN(v['CapexBat'], 10))
    spec = dict(year=2018 + i % 2, method='AB'[(i // 2) % 2], seed=i % 5, ac_mult=round(v['ac_mult'], 3), wh_mult=round(v['wh_mult'], 3)); S = Serial(); c = design.get_com(spec); res = {}
    for mn, allow in (('none', ()), ('ac', ('ac',)), ('wh', ('wh',)), ('acwh', ('ac', 'wh')), ('all', ('ac', 'wh', 'bat'))):
        B = design.benders([spec], p, S, allow=allow); res[mn] = B['cost']
        if mn == 'all': res.update(n_ac=B['n_ac'], n_wh=B['n_wh'], E=B['E'], share_ac=B['n_ac'] / max(c['n_ac'], 1), share_wh=B['n_wh'] / max(c['n_wh'], 1), iters=B['iters'])
    return dict(i=i, **v, year=spec['year'], method=spec['method'], **res)


def main(n=144):
    U = qmc.LatinHypercube(len(IN), seed=7).random(n); R = []; t0 = time.time()
    with Pool(6) as pool:
        for r in pool.imap_unordered(one, list(enumerate(U))):
            R.append(r); json.dump(R, open(os.path.join(homes.RES, 'inputs.json'), 'w'), default=float)
            if len(R) % 12 == 0: print('%d of %d, %.0f s' % (len(R), n, time.time() - t0), flush=True)


if __name__ == '__main__':
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 144)
