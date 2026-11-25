"""
dispatch.py - hour-by-hour rule-based energy management (no optimiser, by design:
small microgrid controllers in practice run rules like these, and it is fast enough
for the thousands of runs a sensitivity analysis needs).

Rules, in order, every hour:
 1. Solar and wind serve the load first.
 2. Surplus renewable charges the battery; anything left is exported (FeedInRate).
 3. In the CHEAPEST tariff hours the battery also charges from the grid up to
    GridChargeTarget (without pushing import above ShaveKW).
 4. In PEAK tariff hours the battery discharges to cover the load.
 5. In any hour, the battery discharges to keep grid import below ShaveKW
    (this cuts the monthly demand charge).
 6. The grid supplies the rest up to GridMaxKW; diesel covers anything above
    that; whatever diesel cannot cover is unserved.
SOC is carried hour to hour across the whole year, so there is no "free energy"
from ending the day emptier than it started.
"""
import numpy as np


def dispatch(load, pv, wind, price, params):
    B, G, D = params['battery'], params['grid'], params['diesel']
    H = len(load)
    cap = B['CapacityKWh']
    pmax = B['CRate'] * cap
    lo, hi = B['SOCmin'] * cap, B['SOCmax'] * cap
    target = B['GridChargeTarget'] * cap
    ec, ed = B['EtaCharge'], B['EtaDischarge']

    # per-day cheapest / peak hours
    pr = price.reshape(-1, 24)
    cheap = np.isclose(pr, pr.min(axis=1, keepdims=True)).ravel()
    peak = (np.isclose(pr, pr.max(axis=1, keepdims=True)) & (pr.max(axis=1, keepdims=True) > pr.min(axis=1, keepdims=True))).ravel()

    L, R = load.tolist(), (pv + wind).tolist()
    e = B['SOCinitial'] * cap                       # stored energy (kWh)
    imp = np.zeros(H); exp_ = np.zeros(H); bat = np.zeros(H); dsl = np.zeros(H); uns = np.zeros(H); soc = np.zeros(H)
    shave, gmax, dmax = B['ShaveKW'], G['GridMaxKW'], D['MaxKW']
    ccap = B['GridChargeMaxImportKW']
    for t in range(H):
        soc[t] = e / cap if cap > 0 else 0.0
        net = L[t] - R[t]
        b = 0.0                                     # + discharge, - charge (kW at the bus)
        if cap > 0:
            if net < 0:                             # surplus -> charge
                b = -min(-net, pmax, (hi - e) / ec)
            else:
                want = 0.0
                if peak[t]:
                    want = net
                elif net > shave:
                    want = net - shave
                if want > 0:
                    b = min(want, pmax, (e - lo) * ed)
                elif cheap[t] and e < target:      # cheap hour -> charge from grid
                    room = max(ccap - net, 0.0)
                    b = -min(pmax, (target - e) / ec, room)
            e += (-b * ec) if b < 0 else (-b / ed)
        g = net - b                                 # grid import (+) / export (-)
        if g < 0:
            exp_[t] = -g
        else:
            if g > gmax:
                dsl[t] = min(g - gmax, dmax)
                uns[t] = g - gmax - dsl[t]
                g = gmax
            imp[t] = g
        bat[t] = b
    return dict(grid=imp, export=exp_, battery=bat, diesel=dsl, unserved=uns, soc=soc, final_soc=e / cap if cap else 0)
