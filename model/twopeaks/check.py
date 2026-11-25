"""check.py - is the Two-peaks model doing what it claims? Run from ../ :  python -m twopeaks.check"""
import itertools, time
import numpy as np
from . import homes, opt, design


def main(tariff=None):
    ok = []
    def t(name, cond, info=''):
        ok.append(bool(cond)); print(('PASS ' if cond else 'FAIL ') + name, info, flush=True)
    p = dict(opt.MH if tariff else opt.P0); p1 = dict(p, Ratchet=0.0); com = homes.community(2019); d = (30, 60, 40.0, 400.0, 400.0)
    for m in (1, 4):
        M = opt.Month(com, m, p1); f, gap, x = M.solve(d, integer=True); o, T = M.o, M.T
        s, w = x[o['s']:o['s'] + M.ns], x[o['x']:o['x'] + M.nx]; imp, ex, ch, dis, e = (x[o[k]:o[k] + T] for k in ('imp', 'exp', 'ch', 'dis', 'e'))
        eff = M.Mac @ s + M.Mwh @ w
        t(f'month {m}: power balance every 15 min', np.abs(imp - ex - (M.net + eff + ch - dis)).max() < 1e-5)
        t(f'month {m}: battery energy inside limits and consistent', e.min() > .1 * 40 - 1e-4 and e.max() < .95 * 40 + 1e-4 and np.abs(e - np.roll(e, 1) - .95 * .25 * ch + .25 / .95 * dis).max() < 1e-4)
        t(f'month {m}: charge+discharge within 10 kW', (ch + dis).max() < 10 + 1e-4)
        t(f'month {m}: import never above billed peak', imp[M.bh].max() <= x[o['P']] + 1e-5)
        t(f'month {m}: whole-number AC starts', np.abs(s - s.round()).max() < 1e-4 if M.ns else True)
        if M.ns:
            day = (M.st + 48) // 96; t(f'month {m}: each AC home at most once a day', np.bincount(day, weights=s).max() <= 30 + 1e-4)
            cut = -(M.Mac.minimum(0) @ s); t(f'month {m}: AC cut never above half of AC use', (cut - .5 * M.A * 30 / M.Nac * 1.0001 - 1e-6).max() <= .5 * M.A.max() * 1e-3 + 1e-3, 'max overshoot %.4f kW' % (cut - .5 * M.A * 30 / M.Nac).max())
            col = np.asarray(M.Mac.sum(0)).ravel(); neg = np.asarray(M.Mac.minimum(0).sum(0)).ravel(); mid = M.st < T - 24; t(f'month {m}: 35% of every cut comes back', np.abs(col[mid] / neg[mid] - .65).max() < 1e-6)
        mv = np.zeros(T); np.add.at(mv, M.tt, w); t(f'month {m}: heating moved <= enrolled movable heating', (mv - .8 * M.G * 60 / M.Nwh).max() < 1e-5)
        t(f'month {m}: heating moved at most 2 h earlier or 15 min later', M.kk.min() >= -1 and M.kk.max() <= 8); t(f'month {m}: moved heating costs 3%/h extra', abs((M.Mwh @ w).sum() - (w * .03 * np.maximum(M.kk, 0) * .25).sum()) < 1e-5)
        f0 = M.solve(d)[0]; t(f'month {m}: whole-number schedule within 0.2% of the relaxed one', f0 - 1 <= f <= f0 * 1.002, '%.0f vs %.0f' % (f, f0))
        a, b = M.solve((0, 0, 0, 400, 400))[0], M.solve((30, 0, 0, 400, 400))[0]; t(f'month {m}: more options never cost more', b <= a + 1 and f0 <= b + 1)
        g = M.solve((10, 20, 20, 400, 400))[1]; h = 1.0; fd = [(M.solve((10 + h, 20, 20, 400, 400))[0] - M.solve((10 - h, 20, 20, 400, 400))[0]) / 2, (M.solve((10, 20 + h, 20, 400, 400))[0] - M.solve((10, 20 - h, 20, 400, 400))[0]) / 2, (M.solve((10, 20, 20 + h, 400, 400))[0] - M.solve((10, 20, 20 - h, 400, 400))[0]) / 2]
        t(f'month {m}: slopes match small changes', np.abs(np.array(fd) - g[:3]).max() < .25 * np.abs(g[:3]).max() + 2, f'{np.round(fd, 1)} vs {g[:3].round(1)}')
        naive = np.maximum(M.net, 0)[M.bh].max(); t(f'month {m}: no DR gives the raw peak', abs(M.solve((0, 0, 0, 400, 400))[2][o['P']] - naive) < 1e-3, '%.2f' % naive)
    # Benders against brute force on a coarse grid
    q = dict(p, DemandCharge=400.0, CostAC=100.0, CostBat=1500.0); ys = [400.0] if not q['Ratchet'] else [50.0 + 3 * k for k in range(10)]
    with design.pool() as pool:
        spec = dict(year=2019, method='A', seed=0); t0 = time.time(); B = design.benders([spec], q, pool, verbose=False); tb = time.time() - t0
        grid = []
        for a, b, e, y in itertools.product((0, 20, 40), (0, 30, 60, 90), (0, 35), ys):
            grid.append((sum(r[0] for r in design.solve_year(spec, q, (a, b, e, y, 400.0), pool)) + q['CostAC'] * a + q['CostWH'] * b + q['CostBat'] * e, a, b, e))
        g = min(grid); t('Benders never worse than brute force on a grid', B['cost'] <= g[0] * 1.0002, 'Benders %.0f %s | grid %.0f (%d AC, %d heaters, %d kWh) | %.0fs, %d iterations' % (B['cost'], (B['n_ac'], B['n_wh'], round(B['E'], 1)), *g, tb, B['iters']))
        t('Benders gap closed', B['cost'] - B['bound'] < 5e-4 * B['cost'], 'gap %.4f%%' % (100 * (B['cost'] - B['bound']) / B['cost']))
    print('%d of %d checks pass' % (sum(ok), len(ok)))


if __name__ == '__main__':
    import sys
    main('MH' if len(sys.argv) > 1 else None)
