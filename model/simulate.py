"""
simulate.py - runs one full year (8760 hours) and adds up the money.

    inputs (data.py) -> demand response (dr_model.py) -> dispatch (dispatch.py) -> costs (here)

Main outputs
  TotalCost   : what the microgrid operator pays in the year (energy + demand charge +
                diesel + unserved penalty + DR incentives paid)
  DRValue     : TotalCost without DR - TotalCost with DR      (operator's saving)
  SocialValue : DRValue + incentives received - customers' discomfort
                (incentives are a transfer, discomfort is a real loss)
  PeakCut     : reduction in the year's highest outside supply, grid + diesel (kW)
"""
import numpy as np
import config
import data
import dr_model
import dispatch


def run_year(params):
    x = data.build_inputs(params)
    d = dr_model.apply_dr(x, params)
    r = dispatch.dispatch(d['load'], x['pv'], x['wind'], x['price'], params)
    G, Dz, dr, bh = params['grid'], params['diesel'], params['dr'], params['behaviour']

    monthly_peak = np.array([r['grid'][x['month'] == m].max() for m in range(1, 13)])
    cost = dict(
        energy=float(np.sum(r['grid'] * x['price']) - np.sum(r['export']) * G['FeedInRate']),
        demand=float(monthly_peak.sum() * G['DemandCharge']),
        diesel=float(r['diesel'].sum() * Dz['CostPerKWh']),
        unserved=float(r['unserved'].sum() * Dz['VoLL']),
        incentive=float(d['curtailed'].sum() * dr['IncentivePerKWh']) if dr['UseDR'] else 0.0,
    )
    cost['total'] = sum(cost.values())
    foregone = float(d['curtailed'].sum() - d['rebound'].sum()) if dr['UseDR'] else 0.0
    return dict(x=x, dr=d, disp=r, cost=cost, monthly_peak=monthly_peak,
                peak=float((r['grid'] + r['diesel'] + r['unserved']).max()), foregone_kwh=foregone,
                discomfort=foregone * bh['DiscomfortCost'])


def dr_value(params):
    """Run with and without DR on identical conditions; return the comparison."""
    on = run_year(params)
    off = run_year(config.set_param(params, 'dr.UseDR', False))
    v = off['cost']['total'] - on['cost']['total']
    return dict(
        DRValue=v,
        SocialValue=v + on['cost']['incentive'] - on['discomfort'],
        PeakCut=off['peak'] - on['peak'],
        CostNoDR=off['cost']['total'], CostDR=on['cost']['total'],
        on=on, off=off,
    )


if __name__ == '__main__':
    res = dr_value(config.default_params())
    on, off = res['on'], res['off']
    print('Annual cost without DR : Rs %10.0f' % res['CostNoDR'])
    print('Annual cost with DR    : Rs %10.0f' % res['CostDR'])
    print('DR value (operator)    : Rs %10.0f  (%.2f%%)' % (res['DRValue'], 100 * res['DRValue'] / res['CostNoDR']))
    print('Social value           : Rs %10.0f' % res['SocialValue'])
    print('Peak import  %.1f -> %.1f kW' % (off['peak'], on['peak']))
    for k in on['cost']:
        print('   %-9s noDR %10.0f   DR %10.0f' % (k, off['cost'][k], on['cost'][k]))
    d = on['dr']
    print('Event hours %d on %d days; curtailed %.0f kWh, rebound %.0f kWh, shifted %.0f kWh' % (
        d['event'].sum(), len(set(on['x']['day'][d['event']])), d['curtailed'].sum(), d['rebound'].sum(),
        d['shifted'].clip(min=0).sum()))
