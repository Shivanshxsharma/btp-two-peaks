"""legacy_model.py - exact Python copy of the ORIGINAL MATLAB model (Demand_response_model.m + Dispatch_engine.m), kept only for before/after comparison."""
import copy
import numpy as np

LOAD = np.array([31.83,31.40,31.17,31.00,31.17,32.10,32.97,34.10,37.53,38.33,
    40.03,41.17,39.67,41.70,42.10,41.67,40.70,40.07,38.63,36.40,
    34.10,32.80,32.50,32.00])
PRICE = np.array([1.57,1.40,2.20,3.76,4.50,4.70,5.04,5.35,6.70,6.16,
    6.38,6.82,7.30,7.80,8.50,7.10,6.80,6.30,5.80,4.20,
    3.80,3.01,2.53,1.42])
WIND = np.array([7.56,7.50,8.25,8.48,8.48,9.42,9.82,10.35,10.88,11.01,
    10.94,10.68,10.42,10.15,9.67,8.98,8.37,7.61,6.70,5.72,
    7.21,7.75,7.88,7.69])
SOLAR = np.array([0,0,0,0,0,0,0,7.99,10.56,13.61,
    14.97,15,14.78,14.59,13.56,11.83,10.17,7.66,0,0,0,0,0,0], float)


def params():
    return dict(
        battery=dict(CapacityKWh=20, PowerMaxKW=5, SOCmin=0.2, SOCmax=0.9, SOCinitial=0.5,
                     EtaCharge=0.95, EtaDischarge=0.95),
        diesel=dict(MaxKW=9, CostPerKWh=6),
        dr=dict(Model='threshold', PeakPrice=6.5, MaxFraction=0.15, IncentivePerKWh=2,
                Elasticity=0.2, ReferencePrice=4.0, ReboundFraction=0.3, MaxEventHours=4,
                ParticipationRate=1.0),
        sim=dict(UseDR=True))


def data():
    return dict(Load=LOAD.copy(), Price=PRICE.copy(), Solar=SOLAR.copy(), Wind=WIND.copy())


def dr_model(Load, Price, Ren, p):
    H = len(Load); DR = np.zeros(H); c = 0; d = p['dr']
    for t in range(H):
        cap = d['MaxFraction'] * d['ParticipationRate'] * Load[t]
        sf = max(Load[t] - Ren[t], 0)
        if not p['sim']['UseDR']:
            w = 0
        elif c >= d['MaxEventHours']:
            w = 0
        elif d['Model'] == 'threshold':
            w = min(cap, sf) if (Price[t] >= d['PeakPrice'] and Ren[t] < Load[t]) else 0
        else:
            pe = max(Price[t] - d['ReferencePrice'], 0) / d['ReferencePrice']
            w = min(d['Elasticity'] * pe * Load[t], cap); w = min(w, sf)
        DR[t] = w
        c = c + 1 if w > 0 else 0
    reb = np.zeros(H)
    reb[1:] = d['ReboundFraction'] * DR[:-1]
    return DR, Load - DR + reb


def dispatch(L, Ren, Price, p):
    B = p['battery']; D = p['diesel']; H = len(L)
    bat = np.zeros(H); grid = np.zeros(H); dsl = np.zeros(H); curt = np.zeros(H)
    soc = np.zeros(H + 1); soc[0] = B['SOCinitial']
    for t in range(H):
        net = Ren[t] - L[t]
        if net >= 0:
            ch = min(net, B['PowerMaxKW'], (B['SOCmax'] - soc[t]) * B['CapacityKWh'] / B['EtaCharge'])
            bat[t] = -ch; soc[t+1] = soc[t] + B['EtaCharge'] * ch / B['CapacityKWh']; curt[t] = net - ch
        else:
            de = -net
            dis = min(de, B['PowerMaxKW'], (soc[t] - B['SOCmin']) * B['CapacityKWh'] * B['EtaDischarge'])
            bat[t] = dis; soc[t+1] = soc[t] - dis / (B['EtaDischarge'] * B['CapacityKWh']); de -= dis
            if Price[t] >= D['CostPerKWh']:
                dsl[t] = min(de, D['MaxKW']); de -= dsl[t]
            grid[t] = max(de, 0)
    return dict(Battery=bat, SOC=soc, Grid=grid, Diesel=dsl, Curt=curt)


def run(dat, p):
    Ren = dat['Solar'] + dat['Wind']
    DR, LA = dr_model(dat['Load'], dat['Price'], Ren, p)
    r = dispatch(LA, Ren, dat['Price'], p)
    r['DR'] = DR; r['LoadAfterDR'] = LA
    r['GridCost'] = float(np.sum(r['Grid'] * dat['Price']))
    r['DieselCost'] = float(np.sum(r['Diesel']) * p['diesel']['CostPerKWh'])
    r['DRCost'] = float(np.sum(DR) * p['dr']['IncentivePerKWh'])
    r['TotalCost'] = r['GridCost'] + r['DieselCost'] + r['DRCost']
    return r


def P(**kw):
    """params() with dotted overrides, e.g. P(**{'dr.MaxFraction': 0.2})."""
    p = params()
    for k, v in kw.items():
        a, b = k.split('.'); p[a][b] = v
    return p
