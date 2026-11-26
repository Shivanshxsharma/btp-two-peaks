"""diag_peak.py - where does the real (all-hours) peak come from when DR raises it? Run: python -m twopeaks.diag_peak 12 [more reps] [floor]"""
import json, os, sys
import numpy as np
from . import homes, opt, design, control
from .run_unseen import split, NONE


def show(rep, method='A', limit=None):
    p = dict(opt.MH); sp = split(rep); U = {r['rep']: r for r in json.load(open(os.path.join(homes.RES, 'unseen_v2.json')))}; buf = U[rep]['v2_buffer']
    com = lambda y: design.get_com(dict(year=y, method=method, homes=sp['test'][y], seed=rep))
    c8, c9 = com(2018), com(2019); size = lambda c: dict(n_ac=c['n_ac'], n_wh=c['n_wh'], E=0.0); bm = opt.billed(p)
    b8 = control.run(c8, p, NONE, 'none'); b9 = control.run(c9, p, NONE, 'none', prev=c8, prior=b8['P'], trace=True)
    r8 = control.run(c8, p, size(c8), buffer=buf, rho=.9, limit=limit); r = control.run(c9, p, size(c9), buffer=buf, rho=.9, prev=c8, prior=r8['P'], trace=True, limit=limit)
    clock = lambda t: '%02d:%02d' % (t // 4, t % 4 * 15)
    print('rep %d: billed %.1f -> %.1f, real %.1f -> %.1f' % (rep, b9['billed_peak'], r['billed_peak'], b9['year_peak'], r['year_peak']))
    I = r['imp']; top = np.dstack(np.unravel_index(np.argsort(I.ravel())[::-1][:6], I.shape))[0]
    for d, t in top:
        print('  day %3d %s %s | no DR %.1f  with DR %.1f | timer %+.1f  AC %+.1f  queue %+.1f  carried from day before %+.1f' % (
            d, clock(t), 'billed' if bm[t] else 'NOT billed', b9['imp'][d, t], I[d, t], r['timer'][d, t], r['ac'][d, t], r['queue'][d, t], r['carry_in'][d, t]))
    # all unbilled blocks where DR raised the load above the old real peak
    up = (I > b9['year_peak']) & ~bm[None]
    print('  blocks above the old real peak in unbilled hours: %d; by hour:' % up.sum(), np.bincount(np.where(up)[1] // 4, minlength=24).tolist())


if __name__ == '__main__':
    lim = 'floor' if 'floor' in sys.argv else None
    for a in [x for x in sys.argv[1:] if x != 'floor'] or ['12']:
        show(int(a), limit=lim)
