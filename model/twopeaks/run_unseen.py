"""
run_unseen.py - Experiment 3: choose the mix on some homes in 2018, use it on homes it has never seen, in 2019, without knowing the future.
For each repeat: split homes (same share of basic / heater / AC homes), plan on one half, test on the other half.
Run: python -m twopeaks.run_unseen [repeats]
"""
import json, os, sys, time
from multiprocessing import Pool
import numpy as np
from . import homes, opt, design, control


class Serial:
    def map(self, f, xs, chunksize=1):
        return [f(x) for x in xs]


def split(rep):
    """home ids present in both years, half and half inside each home type"""
    a, b = homes.load_cube(2018), homes.load_cube(2019); ids = sorted(set(a['homes']) & set(b['homes'])); typ = dict(zip(a['homes'], a['typ'])); rng = np.random.default_rng(1000 + rep); plan = []
    for t in (0, 1, 2):
        h = [i for i in ids if typ[i] == t]; plan += list(rng.permutation(h)[:len(h) // 2 + (rng.random() < .5) * (len(h) % 2)])
    test = [i for i in ids if i not in plan]; row = lambda c, S: tuple(int(np.where(c['homes'] == i)[0][0]) for i in S)
    return dict(plan={2018: row(a, plan), 2019: row(b, plan)}, test={2018: row(a, test), 2019: row(b, test)})


def net(p, r, base):
    """yearly saving after paying people and equipment"""
    return base['bill'] - r['bill'] - r['dr_paid'] - r['equipment']


def one(a):
    rep, method, over = a; S = Serial(); p = dict(opt.MH, **over); sp = split(rep); out = dict(rep=rep, method=method, n_plan=len(sp['plan'][2018]), n_test=len(sp['test'][2018]))
    spec = lambda who, y: dict(year=y, method=method, homes=sp[who][y], seed=rep)
    B = design.benders([spec('plan', 2018)], p, S, allow=('ac', 'wh')); c18 = design.get_com(spec('plan', 2018)); sh = (B['n_ac'] / max(c18['n_ac'], 1), B['n_wh'] / max(c18['n_wh'], 1), B['E']); out.update(share_ac=sh[0], share_wh=sh[1], E=sh[2])
    base = lambda who, y: control.run(design.get_com(spec(who, y)), p, dict(n_ac=0, n_wh=0, E=0.0), 'none')
    r = design.yearly(spec('plan', 2018), p, dict(B), S); b18 = base('plan', 2018); out['promise'] = net(p, r, b18); out['promise_peakcut'] = b18['year_peak'] - r['year_peak']; target = r['P']
    plan_com, full = design.get_com(spec('plan', 2018)), (0.0, .25, .5, .75, 1.0); grid = []                    # planner 2: try mixes with the REAL controller on the planning homes
    for sa in (0.0, .4):
        for sw in full:
            d = dict(n_ac=int(round(sa * plan_com['n_ac'])), n_wh=int(round(sw * plan_com['n_wh'])), E=0.0)
            for buf in ((4, 10) if (sa or sw) else (0,)):
                grid.append((net(p, control.run(plan_com, p, d, 'plan', target, buf, n_scen=16), b18), sa, sw, buf))
    g = max(grid); out.update(real_promise=g[0], real_share_ac=g[1], real_share_wh=g[2], real_buffer=g[3])
    buf = max((x for x in grid if x[1] + x[2] > 0), key=lambda x: x[0])[3]; out['buffer'] = buf
    for who, y in (('plan', 2019), ('test', 2018), ('test', 2019)):
        c = design.get_com(spec(who, y)); bb = base(who, y); tag = f'{who}{y}_'; out[tag + 'base_peak'] = bb['billed_peak']; n = lambda a, w, E=0.0: dict(n_ac=int(round(a * c['n_ac'])), n_wh=int(round(w * c['n_wh'])), E=E)
        f = design.yearly(spec(who, y), p, n(*sh), S); q = control.run(c, p, n(*sh), 'plan', target, buf, n_scen=16); r2 = control.run(c, p, n(g[1], g[2]), 'plan', target, g[3], n_scen=16) if g[1] + g[2] > 0 else None
        out.update({tag + 'milpmix_foresight': net(p, f, bb), tag + 'milpmix_real': net(p, q, bb), tag + 'realmix_real': net(p, r2, bb) if r2 else 0.0})
        for nm, (a_, w_) in (('ac', (1, 0)), ('wh', (0, 1)), ('both', (1, 1))):                                   # technical potential: everybody enrolled, devices not counted
            x = control.run(c, p, n(a_, w_), 'plan', target, 8, n_scen=16); fx = [M.solve((n(a_, w_)['n_ac'], n(a_, w_)['n_wh'], 0.0, 400.0, 400.0))[2][M.o['P']] for M in (design.get_month(spec(who, y), m, dict(p, Ratchet=0.0)) for m in range(1, 13))]
            out.update({tag + nm + '_real_cut': bb['billed_peak'] - x['billed_peak'], tag + nm + '_real_demand': bb['demand'] - x['demand'], tag + nm + '_fore_cut': bb['billed_peak'] - max(fx), tag + nm + '_fore_demand': bb['demand'] - float(np.maximum(fx, p['Ratchet'] * max(fx)).sum() * p['DemandCharge'])})
    O = design.benders([spec('test', 2019)], p, S, allow=('ac', 'wh')); o = design.yearly(spec('test', 2019), p, dict(O), S); c = design.get_com(spec('test', 2019)); out.update(own_best=net(p, o, base('test', 2019)), own_share_ac=O['n_ac'] / max(c['n_ac'], 1), own_share_wh=O['n_wh'] / max(c['n_wh'], 1), own_E=O['E'])
    return out


def main(n=24):
    t0 = time.time(); R = []
    with Pool(6) as pool:
        for r in pool.imap_unordered(one, [(k, 'A', {}) for k in range(n)]):
            R.append(r); json.dump(R, open(os.path.join(homes.RES, 'unseen.json'), 'w'), default=float); print('%d of %d, %.0f s' % (len(R), n, time.time() - t0), {k: round(float(v), 2) for k, v in r.items() if k in ('promise', 'real_promise', 'test2019_milpmix_real', 'test2019_realmix_real', 'own_best', 'share_wh', 'real_share_wh', 'test2019_both_real_cut', 'test2019_both_fore_cut')}, flush=True)


if __name__ == '__main__':
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 24)
