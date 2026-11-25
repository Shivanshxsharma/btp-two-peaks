"""
dr_model.py - decides how customers change their load. Two kinds of demand response:

(a) PRICE-BASED (every day): part of the non-cooling load is SHIFTED out of expensive
    tariff hours into the cheapest hours of the same day. Energy is conserved - nothing
    is deleted. How much moves depends smoothly on the price gap (like an elasticity).

(b) INCENTIVE-BASED EVENTS (stress days): when forecast net load (load - solar - wind)
    is above TriggerKW, the operator calls an event and part of the air-conditioning
    load is curtailed. Customers are paid IncentivePerKWh for what they actually cut.
    Four behavioural effects are modelled:
      - override  : inside a long event more people switch their AC back on
      - rebound   : part of the curtailed cooling comes back AFTER the event, spread
                    over ReboundHours hours (rooms have to be cooled down again)
      - fatigue   : response shrinks on consecutive event days, recovers on rest days
      - discomfort: energy that never comes back = cooling the customer went without

The operator is assumed to have a perfect day-ahead forecast of load and solar
(a standard simplification; the report lists it as a limitation).
"""
import numpy as np


def shift_load(base, price, params):
    """Price-based shifting. base, price: (days, 24). Returns (new_base, kWh moved per day)."""
    dr = params['dr']
    pmin = price.min(axis=1, keepdims=True)
    gap = (price - pmin) / params['grid']['NormalRate']                 # relative price gap
    response = np.clip(gap / dr['ShiftSaturation'], 0.0, 1.0)          # 0..1, smooth in the tariff settings
    out = dr['ShiftShare'] * dr['Participation'] * base * response     # kWh leaving each hour
    moved = out.sum(axis=1, keepdims=True)
    cheapest = np.isclose(price, pmin)
    new = base - out + cheapest * moved / cheapest.sum(axis=1, keepdims=True)  # spread over the cheapest hours
    return new, moved.ravel()


def select_event_hours(netload, stress, max_hours):
    """Pick at most max_hours of the most stressed hours of one day."""
    cand = np.nonzero(stress > 0)[0]
    event = np.zeros(24, bool)
    if len(cand):
        event[cand[np.argsort(-netload[cand])][:int(max_hours)]] = True
    return event


def apply_dr(x, params):
    """Run demand response over the whole year.
    x: dict from data.build_inputs. Returns dict with the modified load and DR bookkeeping."""
    H = len(x['base'])
    D = H // 24
    out = dict(load=x['base'] + x['cool'], shifted=np.zeros(H), curtailed=np.zeros(H),
               rebound=np.zeros(H), event=np.zeros(H, bool), fatigue=np.ones(D))
    if not params['dr']['UseDR']:
        out['foregone'] = np.zeros(H)
        return out

    dr, bh = params['dr'], params['behaviour']
    base = x['base'].reshape(D, 24); cool = x['cool'].reshape(D, 24)
    price = x['price'].reshape(D, 24); ren = (x['pv'] + x['wind']).reshape(D, 24)

    # (a) price-based shifting, all days at once
    nb, _ = shift_load(base, price, params)
    net = nb + cool - ren                                               # forecast net load after shifting
    stress = np.clip((net - dr['TriggerKW']) / dr['RampKW'], 0.0, 1.0)  # smooth trigger, not a hard if/else
    if dr['EventOnlyInPeak']:
        stress = np.where(price >= price.max(axis=1, keepdims=True) - 1e-9, stress, 0.0)

    # (b) events, day by day (fatigue links consecutive days)
    R = int(bh['ReboundHours'])
    cut = np.zeros((D, 24)); event = np.zeros((D, 24), bool)
    rebound = np.zeros(H + R + 24)
    fatigue = 1.0
    keep = 1.0 - bh['OverrideRate']
    for d in range(D):
        out['fatigue'][d] = fatigue
        if not stress[d].any():
            fatigue += bh['RecoveryRate'] * (1.0 - fatigue)
            continue
        ev = select_event_hours(net[d], stress[d], dr['MaxEventHours'])
        event[d] = ev
        commanded = dr['AcFlexShare'] * dr['Participation'] * fatigue * stress[d] * cool[d]
        j, debt = 0, 0.0
        for t in range(24):
            if ev[t]:
                c = commanded[t] * keep ** j          # override: fewer responders each extra hour
                cut[d, t] = c
                debt += bh['ReboundFrac'] * c
                j += 1
                if t == 23 or not ev[t + 1]:          # block ends -> release rebound afterwards
                    g = 24 * d + t + 1
                    rebound[g:g + R] += debt / R
                    debt, j = 0.0, 0
        fatigue *= (1.0 - bh['FatigueRate'])

    out['shifted'] = (base - nb).ravel()                                # + moved out, - moved in
    out['curtailed'] = cut.ravel()
    out['event'] = event.ravel()
    out['rebound'] = rebound[:H]
    out['load'] = nb.ravel() + x['cool'] - out['curtailed'] + out['rebound']
    out['foregone'] = out['curtailed'] - out['rebound']
    return out
