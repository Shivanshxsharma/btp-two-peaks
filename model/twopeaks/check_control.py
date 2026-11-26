"""check_control.py - is the version 2 controller honest? Run from ../ :  python -m twopeaks.check_control"""
import numpy as np
from . import homes, opt, control


def main():
    ok = []
    def t(name, cond, info=''):
        ok.append(bool(cond)); print(('PASS ' if cond else 'FAIL ') + name, info, flush=True)
    p = dict(opt.MH); a, b = homes.community(2018), homes.community(2019); none = dict(n_ac=0, n_wh=0, E=0.0); net0 = b['L'] - p['PV_kWp'] * b['pv']; bm = opt.billed(p)
    b8 = control.run(a, p, none, 'none'); r = control.run(b, p, none, 'none', prev=a, prior=b8['P'])
    t('no DR gives the raw monthly billed peaks', np.allclose(r['P'], [np.maximum(net0[b['month'] == m][:, bm], 0).max() for m in range(1, 13)], atol=.01))
    t('no DR gives the raw energy bill', abs(r['energy'] - sum(float((np.maximum(net0[d], 0) * opt.price(p, b['month'][d])).sum() * .25) for d in range(365))) < 1)
    z = control.run(b, p, none, 'rt', prev=a, prior=b8['P']); t('nobody enrolled = no change', abs(z['bill'] - r['bill']) < 1e-6)
    base = (np.maximum(net0, 0) - np.maximum(-net0, 0)).sum() * .25
    q = dict(p, Normal=1.0, SolarRebate=(0.0, 0.0), PeakMult=1.0, FeedIn=1.0)          # price 1 for buying and selling: energy - export = net kWh
    e = lambda des, **k: (lambda x: (x['energy'] - x['export_rs'], x))(control.run(b, q, des, prev=a, prior=b8['P'], **k))
    v, x = e(dict(n_ac=40, n_wh=0, E=0.0)); t('AC: 65% of what is cut is really saved', abs((base - v) - .65 * x['ac_kwh']) < .02 * x['ac_kwh'] + .5, '%.1f kWh saved of %.1f cut' % (base - v, x['ac_kwh']))
    v, x = e(dict(n_ac=0, n_wh=80, E=0.0)); t('heaters: nothing disappears, only up to 6% extra loss', -1e-3 <= v - base <= .061 * x['wh_kwh'] + .5, '%.1f kWh extra for %.0f moved, %.1f queued' % (v - base, x['wh_kwh'], x['queue_kwh']))
    v, x = e(dict(n_ac=0, n_wh=80, E=0.0), queue=False); t('queue off means no queued energy', x['queue_kwh'] == 0)
    s = control.run(b, p, dict(n_ac=40, n_wh=80, E=0.0), prev=a, prior=b8['P']); t('DR never raises the yearly billed peak here', s['billed_peak'] <= r['billed_peak'] + .5, '%.1f -> %.1f' % (r['billed_peak'], s['billed_peak']))
    t('DR does not create a bigger hidden peak', s['year_peak'] <= r['year_peak'] + 1.0, '%.1f -> %.1f' % (r['year_peak'], s['year_peak']))
    t('each AC home is asked at most once a day', s['ac_calls'] <= 40 * max(s['ac_days'], 1))
    # the early-morning limit (added after version 2)
    s2 = control.run(b, p, dict(n_ac=40, n_wh=80, E=0.0), prev=a, prior=b8['P'], limit='floor', trace=True); m = (s2['timer'] > 1e-6) & ~bm[None] & ~np.isnan(s2['cap'])
    t('limit: early heating never lifts an unbilled block above the limit', m.sum() > 0 and np.all(s2['imp'][m] <= s2['cap'][m] + 1e-6), '%d blocks with early heating checked' % m.sum())
    t('limit: the real peak is no higher than without DR (+1 kW)', s2['year_peak'] <= r['year_peak'] + 1.0, '%.1f -> %.1f (no limit %.1f)' % (r['year_peak'], s2['year_peak'], s['year_peak']))
    v, x = e(dict(n_ac=0, n_wh=80, E=0.0), limit='floor'); t('limit: heaters still lose nothing, only up to 6% extra loss', -1e-3 <= v - base <= .061 * x['wh_kwh'] + .5, '%.1f kWh extra for %.0f moved' % (v - base, x['wh_kwh']))
    P = [50, 40, 100, 30]; t('75% rule looks back over 11 months', np.allclose(control.bill(P, p, [60]), [50, 45, 100, 75])); t('a peak 12 months ago is forgotten', np.allclose(control.bill([10], p, [100] + [20] * 11), [15]))
    # no peeking: changing the future must not change the past
    c = {k: (w.copy() if isinstance(w, np.ndarray) else w) for k, w in b.items()}; c['L'][200:] *= 1.7; c['G'][200:] *= 1.7; c['A'][200:] *= 1.7
    for lim in (None, 'floor'):
        u, w = (control.run(k, p, dict(n_ac=40, n_wh=80, E=0.0), prev=a, prior=b8['P'], days=range(199), limit=lim) for k in (b, c))
        t('the controller does not look into the future' + (' (with the limit)' if lim else ''), u['P'] == w['P'] and abs(u['bill'] - w['bill']) < 1e-9)
    print('%d of %d checks pass' % (sum(ok), len(ok)))


if __name__ == '__main__':
    main()
