"""run_design.py - Experiment 1: best yearly mix and what each appliance is worth (future known). Run: python -m twopeaks.run_design"""
import json, os, time
import numpy as np
from . import homes, opt, design

MODES = {'none': (), 'AC': ('ac',), 'heater': ('wh',), 'AC+heater': ('ac', 'wh'), 'battery': ('bat',), 'all three': ('ac', 'wh', 'bat')}


def main():
    out = []; t0 = time.time(); f = os.path.join(homes.RES, 'design.json')
    with design.pool() as pool:
        for year in (2018, 2019):
            for seed in range(3):
                for method in 'AB':
                    spec = dict(year=year, method=method, seed=seed)
                    for bn, p in opt.TARIFFS.items():
                        for cap in (0.0, 1500.0):
                            if cap and bn != 'Maharashtra': continue
                            q = dict(p, CapCost=cap)
                            for mn, allow in MODES.items():
                                if mn in ('battery', 'all three') and (bn != 'Maharashtra' or cap): continue
                                B = design.benders([spec], q, pool, allow=allow); r = design.yearly(spec, q, B, pool)
                                out.append(dict(kind='best mix', year=year, seed=seed, method=method, tariff=bn, cap=cap, mode=mn, **{k: B[k] for k in ('n_ac', 'n_wh', 'E', 'cost', 'bound', 'iters')}, **r))
                    # technical potential: everybody enrolled
                    com = design.get_com(spec)
                    for bn, p in opt.TARIFFS.items():
                        for mn, d in (('none', (0, 0)), ('AC', (com['n_ac'], 0)), ('heater', (0, com['n_wh'])), ('AC+heater', (com['n_ac'], com['n_wh']))):
                            r = design.yearly(spec, p, dict(n_ac=d[0], n_wh=d[1], E=0.0), pool); out.append(dict(kind='everyone', year=year, seed=seed, method=method, tariff=bn, cap=0.0, mode=mn, n_ac=d[0], n_wh=d[1], E=0.0, **r))
                    json.dump(out, open(f, 'w')); print('%d seed %d method %s done, %.0f s, %d rows' % (year, seed, method, time.time() - t0, len(out)), flush=True)


if __name__ == '__main__':
    main()
