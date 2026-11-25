"""
tests.py - physical sanity checks. Run:  python tests.py
Every check must print PASS; if any fails, the results cannot be trusted.
"""
import numpy as np
import config
import simulate
from config import set_param


def check(name, ok):
    print(('PASS  ' if ok else 'FAIL  ') + name)
    return ok


def main():
    ok = True
    p = config.default_params()
    r = simulate.run_year(p)
    x, d, s = r['x'], r['dr'], r['disp']
    B = p['battery']; cap = B['CapacityKWh']

    # 1 energy balance every hour: load = renewables + battery + grid + diesel + unserved - export
    supply = x['pv'] + x['wind'] + s['battery'] + s['grid'] + s['diesel'] + s['unserved'] - s['export']
    ok &= check('hourly energy balance (max error %.2e kW)' % abs(supply - d['load']).max(),
                abs(supply - d['load']).max() < 1e-6)
    # 2 battery state of charge stays inside limits
    ok &= check('SOC within [SOCmin, SOCmax]', s['soc'].min() >= B['SOCmin'] - 1e-9 and s['soc'].max() <= B['SOCmax'] + 1e-9)
    # 3 battery power within rating
    ok &= check('battery power within rating', abs(s['battery']).max() <= B['CRate'] * cap + 1e-9)
    # 4 shifting conserves energy every day
    daily = d['shifted'].reshape(-1, 24).sum(axis=1)
    ok &= check('load shifting conserves energy each day', abs(daily).max() < 1e-6)
    # 5 rebound never exceeds curtailment, and equals ReboundFrac x curtailment
    ok &= check('rebound = ReboundFrac x curtailed', abs(d['rebound'].sum() - p['behaviour']['ReboundFrac'] * d['curtailed'].sum()) < 1e-6)
    # 6 total DR-case energy = no-DR energy - foregone cooling
    L0 = x['base'] + x['cool']
    ok &= check('energy removed by DR = foregone cooling only',
                abs((L0.sum() - d['load'].sum()) - d['foregone'].sum()) < 1e-6)
    # 7 with 100% rebound and no shifting, nothing is deleted
    q = set_param(set_param(p, 'behaviour.ReboundFrac', 1.0), 'dr.ShiftShare', 0.0)
    rq = simulate.run_year(q)
    ok &= check('100% rebound -> zero foregone energy', abs(rq['foregone_kwh']) < 1e-6)
    # 8 curtailment only in event hours and never above available AC load
    ok &= check('curtailment only in event hours', np.all(d['curtailed'][~d['event']] == 0))
    ok &= check('curtailment <= AC load', np.all(d['curtailed'] <= x['cool'] + 1e-9))
    # 9 event-hour cap respected
    ok &= check('max event hours per day respected', d['event'].reshape(-1, 24).sum(axis=1).max() <= p['dr']['MaxEventHours'])
    # 10 no DR -> zero DR value
    v = simulate.dr_value(set_param(p, 'dr.Participation', 0.0))
    ok &= check('zero participation -> DR value is exactly 0', abs(v['DRValue']) < 1e-6)
    # 11 zero-capacity battery works
    rb = simulate.run_year(set_param(p, 'battery.CapacityKWh', 0.0))
    ok &= check('battery 0 kWh runs and never charges', abs(rb['disp']['battery']).max() == 0)
    # 12 real load: at the measured temperature the model load equals the metered load exactly
    if p['site']['LoadSource'] == 'pune2019':
        import data
        prof = data.load_home_profile()
        err = abs((x['base'] + x['cool']) - p['site']['Homes'] * prof['total']).max()
        ok &= check('real load reproduced exactly (max error %.1e kW)' % err, err < 1e-9)
        hot = simulate.run_year(set_param(p, 'site.TempOffset', 2.0))['x']
        ok &= check('hotter weather only adds cooling load', np.all(hot['cool'] >= x['cool'] - 1e-12) and np.allclose(hot['base'], x['base']))
    print('\nALL PASS' if ok else '\nSOME CHECKS FAILED')
    return ok


if __name__ == '__main__':
    main()
