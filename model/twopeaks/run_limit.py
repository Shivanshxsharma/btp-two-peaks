"""
run_limit.py - the early-morning limit (added after version 2) on the same 24 splits as run_unseen.py.

Unseen (test) homes only, with the version 2 mix chosen in run_unseen.py (results/twopeaks/unseen_v2.json) and with every home enrolled.
Each is run without the limit (version 2 as published) and with limit='floor' (see control.run). The mix is NOT re-chosen with the limit.
2019 is the second year of DR (the 75% rule remembers the controlled 2018); winter 2020 is 1 Jan - 22 Mar.
Run: python -m twopeaks.run_limit   ->  results/twopeaks/limit.json, then python -m twopeaks.run_limit summary
"""
import json, os, sys, time
from multiprocessing import Pool
import numpy as np
from . import homes, opt, design, control
from .run_unseen import split, net, NONE, WINTER20

LIMITS = (None, 'floor')


def one(rep):
    p = dict(opt.MH); sp = split(rep); U = {r['rep']: r for r in json.load(open(os.path.join(homes.RES, 'unseen_v2.json')))}[rep]; buf = U['v2_buffer']
    com = lambda y: design.get_com(dict(year=y, method='A', homes=sp['test'][y], seed=rep))
    size = lambda c, sa, sw: dict(n_ac=int(round(sa * c['n_ac'])), n_wh=int(round(sw * c['n_wh'])), E=0.0)
    c8, c9, c0 = com(2018), com(2019), com(2020)
    b8 = control.run(c8, p, NONE, 'none'); b9 = control.run(c9, p, NONE, 'none', prev=c8, prior=b8['P']); b0 = control.run(c0, p, NONE, 'none', prev=c9, prior=b8['P'] + b9['P'], days=WINTER20)
    out = dict(rep=rep, base19=b9['billed_peak'], base19_all=b9['year_peak'], base20=b0['billed_peak'], base20_all=b0['year_peak'])
    for nm, sh in (('v2', (U['v2_share_ac'], U['v2_share_wh'])), ('both', (1, 1))):
        for lim in LIMITS:
            k = '%s_%s_' % (nm, lim or 'none')
            r8 = control.run(c8, p, size(c8, *sh), buffer=buf, rho=.9, limit=lim)
            r = control.run(c9, p, size(c9, *sh), buffer=buf, rho=.9, prev=c8, prior=r8['P'], limit=lim)
            q = control.run(c0, p, size(c0, *sh), buffer=buf, rho=.9, prev=c9, prior=r8['P'] + r['P'], days=WINTER20, limit=lim)
            out.update({k + 'net19': net(r, b9), k + 'cut19': b9['billed_peak'] - r['billed_peak'], k + 'real19': b9['year_peak'] - r['year_peak'],
                        k + 'net20': net(q, b0), k + 'cut20': b0['billed_peak'] - q['billed_peak'], k + 'real20': b0['year_peak'] - q['year_peak'], k + 'wh_kwh19': r['wh_kwh']})
    return out


def summary():
    R = json.load(open(os.path.join(homes.RES, 'limit.json'))); n = len(R); col = lambda c: np.array([r[c] for r in R])
    U = {r['rep']: r for r in json.load(open(os.path.join(homes.RES, 'unseen_v2.json')))}
    same = max(max(abs(r['v2_none_net19'] - U[r['rep']]['test_v2_net_second']), abs(r['both_none_real19'] - U[r['rep']]['test_both_phys19'])) for r in R)
    print('%d repeats. Without the limit the numbers repeat unseen_v2.json (largest difference %.3f)' % (n, same))
    for nm, who in (('v2', 'version 2 mix'), ('both', 'everybody enrolled')):
        print('---', who)
        for y in ('19', '20'):
            for lim in ('none', 'floor'):
                k = '%s_%s_' % (nm, lim); real = col(k + 'real' + y)
                print('  %s limit %-5s  saving %8.0f  billed cut %5.1f  real cut %5.1f  real peak rose in %2d of %d (by more than 1 kW in %d, largest %.1f)' % (
                    '2019' if y == '19' else 'winter 2020', lim, np.median(col(k + 'net' + y)), np.median(col(k + 'cut' + y)), np.median(real), (real < -.05).sum(), n, (real < -1).sum(), max(0, -real.min())))
            d = col('%s_floor_net%s' % (nm, y)) - col('%s_none_net%s' % (nm, y)); print('     cost of the limit: median %.0f, range %.0f to %.0f' % (np.median(d), d.min(), d.max()))


def main(n=24):
    t0 = time.time(); R = []; path = os.path.join(homes.RES, 'limit.json')
    for y in (2018, 2019, 2020): homes.load_cube(y)
    with Pool(6) as pool:
        for r in pool.imap_unordered(one, range(n)):
            R.append(r); json.dump(sorted(R, key=lambda x: x['rep']), open(path, 'w'), default=float)
            print('%d of %d, %.0f s' % (len(R), n, time.time() - t0), {k: round(float(r[k]), 1) for k in ('both_none_real19', 'both_floor_real19', 'v2_none_net19', 'v2_floor_net19')}, flush=True)
    summary()


if __name__ == '__main__':
    summary() if sys.argv[1:] == ['summary'] else main(int(sys.argv[1]) if len(sys.argv) > 1 else 24)
