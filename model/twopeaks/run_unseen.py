"""
run_unseen.py (version 2) - plan on half the homes using 2018 only; test on the OTHER half in 2019 and in the third winter (1 Jan - 22 Mar 2020, before the lockdown).

Version 2 plan: the mix is chosen with the REAL controller (no future) over three kinds of year made from 2018 (as measured; mild winter + hot summer; mild both),
so a year that happens to be cold does not decide alone. Version 1 plan (best mix with a perfect view of 2018, old controller) is run on the same split, at the same new prices.
Every result is billed with the real 11-month rule. Run: python -m twopeaks.run_unseen [repeats] [floor]   (floor = with the early-morning limit, written to unseen_v2_floor.json)
"""
import json, os, sys, time
from multiprocessing import Pool
import numpy as np
from . import homes, opt, design, control, control_v1

KINDS = [(1.0, 1.0), (.7, 1.15), (.85, .85)]                                      # (heater use, AC use) relative to the measured year
NONE = dict(n_ac=0, n_wh=0, E=0.0)
WINTER20 = range(82)


class Serial:
    def map(self, f, xs, chunksize=1):
        return [f(x) for x in xs]


def split(rep):
    """the same half-and-half splits as version 1 (home ids present in 2018 and 2019, stratified by home type)"""
    a, b, c = homes.load_cube(2018), homes.load_cube(2019), homes.load_cube(2020); ids = sorted(set(a['homes']) & set(b['homes'])); typ = dict(zip(a['homes'], a['typ'])); rng = np.random.default_rng(1000 + rep); plan = []
    for t in (0, 1, 2):
        h = [i for i in ids if typ[i] == t]; plan += list(rng.permutation(h)[:len(h) // 2 + (rng.random() < .5) * (len(h) % 2)])
    test = [i for i in ids if i not in plan]; row = lambda cube, S: tuple(int(np.where(cube['homes'] == i)[0][0]) for i in S if i in cube['homes'])
    return {who: {2018: row(a, S), 2019: row(b, S), 2020: row(c, S)} for who, S in (('plan', plan), ('test', test))}


def net(r, base):
    """saving of the period after paying people and equipment"""
    return base['bill'] - r['bill'] - r['dr_paid'] - r['equipment']


def steady(r, p):
    """the same year once DR has been running for long: every month is compared with the 11 other months of this year"""
    P = list(r['P']); d = float(sum(max(P[i], p['Ratchet'] * max(P[:i] + P[i + 1:])) for i in range(12)) * p['DemandCharge']); o = dict(r); o['bill'] = r['bill'] - r['demand'] + d; o['demand'] = d; return o


def rebill(o, p, prior, des):
    """bill a version 1 controller result with the 11-month rule"""
    o = dict(o); o['demand'] = float(control.bill(np.array(o['P']), p, prior).sum() * p['DemandCharge']); o['bill'] = o['energy'] - o['export_rs'] + o['demand']
    o['equipment'] = float(p['CostAC'] * des['n_ac'] + p['CostWH'] * des['n_wh'] + p['CostBat'] * des['E']); return o


def one(a):
    rep, method, over = a[:3]; lim = a[3] if len(a) > 3 else None; run = lambda *x, **k: control.run(*x, limit=lim, **k); S = Serial(); p = dict(opt.MH, **over); sp = split(rep); out = dict(rep=rep, method=method, n_plan=len(sp['plan'][2018]), n_test=len(sp['test'][2018]))
    spec = lambda who, y, **k: dict(year=y, method=method, homes=sp[who][y], seed=rep, **k)
    com = lambda who, y, **k: design.get_com(spec(who, y, **k))
    size = lambda c, sa, sw, E=0.0: dict(n_ac=int(round(sa * c['n_ac'])), n_wh=int(round(sw * c['n_wh'])), E=E)
    # ---- version 2 plan
    plans = [com('plan', 2018, g_scale=g, a_scale=x) for g, x in KINDS]; bases = [steady(run(c, p, NONE, 'none'), p) for c in plans]
    score = lambda sa, sw, buf: float(np.mean([net(steady(run(c, p, size(c, sa, sw), buffer=buf, rho=.9), p), b) for c, b in zip(plans, bases)]))
    buf = max((0, 4, 8), key=lambda b: score(0.0, .7, b)); grid = [(0.0, 0.0, 0.0)] + [(score(sa, sw, buf), sa, sw) for sa in (0.0, .3, .6) for sw in (0.0, .2, .4, .6, .8, 1.0) if sa + sw > 0]
    g = max(grid); out.update(v2_promise=g[0], v2_share_ac=g[1], v2_share_wh=g[2], v2_buffer=buf)
    # ---- version 1 plan: perfect view of 2018
    B = design.benders([spec('plan', 2018)], p, S, allow=('ac', 'wh')); c18 = plans[0]; v1 = (B['n_ac'] / max(c18['n_ac'], 1), B['n_wh'] / max(c18['n_wh'], 1)); fy = design.yearly(spec('plan', 2018), p, dict(B), S); out.update(v1_promise=net(fy, steady(run(plans[0], p, NONE, 'none'), p)), v1_share_ac=v1[0], v1_share_wh=v1[1]); target = fy['P']
    # ---- tests: 'first' = DR starts on 1 Jan 2019 (the 75% rule still remembers the uncontrolled 2018); 'second' = DR has run since 1 Jan 2018
    for who in ('plan', 'test'):
        c8, c9, c0 = com(who, 2018), com(who, 2019), com(who, 2020); b8 = run(c8, p, NONE, 'none'); b9 = run(c9, p, NONE, 'none', prev=c8, prior=b8['P']); b0 = run(c0, p, NONE, 'none', prev=c9, prior=b8['P'] + b9['P'], days=WINTER20); t = who + '_'
        out.update({t + 'base19': b9['billed_peak'], t + 'base19_all': b9['year_peak'], t + 'base20': b0['billed_peak']})
        for nm, sh in (('v2', (g[1], g[2])), ('v1mix_newcontrol', v1), ('ac', (1, 0)), ('wh', (0, 1)), ('both', (1, 1))):
            d = size(c9, *sh); f = run(c9, p, d, buffer=buf, rho=.9, prev=c8, prior=b8['P']); r8 = run(c8, p, size(c8, *sh), buffer=buf, rho=.9); r = run(c9, p, d, buffer=buf, rho=.9, prev=c8, prior=r8['P']); q = run(c0, p, size(c0, *sh), buffer=buf, rho=.9, prev=c9, prior=r8['P'] + r['P'], days=WINTER20)
            out.update({t + nm + '_net_first': net(f, b9), t + nm + '_net_second': net(r, b9), t + nm + '_dem_second': b9['demand'] - r['demand'], t + nm + '_paid_second': r['dr_paid'], t + nm + '_equip': r['equipment'], t + nm + '_cut19': b9['billed_peak'] - r['billed_peak'], t + nm + '_phys19': b9['year_peak'] - r['year_peak'], t + nm + '_net20': net(q, b0), t + nm + '_dem20': b0['demand'] - q['demand'], t + nm + '_cut20': b0['billed_peak'] - q['billed_peak'], t + nm + '_days19': r['wh_days'] + r['ac_days'], t + nm + '_acdays19': r['ac_days']})
        for nm, sh in (('v1', v1), ('oldboth', (1, 1))):                                        # version 1 controller, with its own plan / with everybody
            d8, d9 = size(c8, *sh), size(c9, *sh); o8 = control_v1.run(c8, p, d8, 'plan', target, 8, n_scen=16); o9 = control_v1.run(c9, p, d9, 'plan', target, 8, n_scen=16); f, r = rebill(o9, p, b8['P'], d9), rebill(o9, p, o8['P'], d9)
            out.update({t + nm + '_net_first': net(f, b9), t + nm + '_net_second': net(r, b9), t + nm + '_paid_second': r['dr_paid'], t + nm + '_cut19': b9['billed_peak'] - r['billed_peak'], t + nm + '_phys19': b9['year_peak'] - r['year_peak']})
        if who == 'test':
            best = [0.0]
            for sa in (0.0, .3):
                for sw in (.2, .5, .8, 1.0):
                    r8 = run(c8, p, size(c8, sa, sw), buffer=buf, rho=.9); best.append(net(run(c9, p, size(c9, sa, sw), buffer=buf, rho=.9, prev=c8, prior=r8['P']), b9))
            out['test_best_hindsight'] = max(best)
    return out


def main(n=24, limit=None):
    t0 = time.time(); R = []; path = os.path.join(homes.RES, 'unseen_v2.json' if limit is None else 'unseen_v2_%s.json' % limit)
    for y in (2018, 2019, 2020): homes.load_cube(y)
    with Pool(6) as pool:
        for r in pool.imap_unordered(one, [(k, 'A', {}, limit) for k in range(n)]):
            R.append(r); json.dump(R, open(path, 'w'), default=float); print('%d of %d, %.0f s' % (len(R), n, time.time() - t0), {k: round(float(r[k]), 1) for k in ('v2_promise', 'v2_share_ac', 'v2_share_wh', 'v2_buffer', 'test_v2_net_first', 'test_v2_net_second', 'v1_promise', 'test_v1_net_second', 'test_v2_net20', 'test_both_cut19')}, flush=True)


if __name__ == '__main__':
    a = sys.argv[1:]; lim = 'floor' if 'floor' in a else None; a = [x for x in a if x != 'floor']
    main(int(a[0]) if a else 24, lim)
