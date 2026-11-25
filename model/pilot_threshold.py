"""Quick pilot: is there a tipping point where more participation makes the yearly peak WORSE? Uses the default rule-based model.
Also: best event length with rebound that depends on length (measured in pilot_rebound) vs the fixed 40% assumption. Run: python pilot_threshold.py"""
import json, os, numpy as np, config, simulate
from config import set_param as s
P = config.default_params(); out = {}
for flex in (.3, .6, .9):
    for reb in (.2, .35, .6, .9):
        pk = []
        for part in (0, .2, .4, .6, .8, 1.0):
            p = s(s(s(s(P, 'dr.AcFlexShare', flex), 'behaviour.ReboundFrac', reb), 'dr.Participation', part), 'dr.ShiftShare', 0.0); pk.append(round(simulate.run_year(p)['peak'], 2))
        out[f'flex{flex}_reb{reb}'] = pk; print('flex', flex, 'rebound', reb, 'yearly peak at participation 0..1:', pk, 'TIPPING' if min(pk) < pk[-1] - .05 else '')
for hb in (1, 2, 3):
    row = []
    for reb in (.35, .6, .9):
        p = s(s(s(s(P, 'dr.AcFlexShare', .9), 'behaviour.ReboundFrac', reb), 'dr.Participation', 1.0), 'behaviour.ReboundHours', hb); p = s(p, 'dr.ShiftShare', 0.0); row.append(round(simulate.run_year(p)['peak'], 2))
    print('rebound spread over', hb, 'h ->', row)
for H in (1, 2, 3, 4, 5, 6):                    # measured: <=1h 45%, 1-2h 38%, 2-6h 24%
    m = {1: .45, 2: .38, 3: .24, 4: .24, 5: .24, 6: .24}[H]; r = []
    for reb in (.40, m):
        q = s(s(P, 'dr.MaxEventHours', H), 'behaviour.ReboundFrac', reb); v = simulate.dr_value(q); r.append((round(v['DRValue']), round(v['PeakCut'], 2)))
    print('max event hours', H, 'fixed 40%:', r[0], ' measured', m, r[1])
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'results', 'pilot_threshold.json'), 'w'), indent=1)
