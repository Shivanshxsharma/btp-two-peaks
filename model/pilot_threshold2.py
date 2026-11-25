"""Quick pilot: the tipping point on the REAL Pune load (hourly), events on the top days. Compare a simple formula with the simulation, and test staggered release.
Formula idea: peak after DR = max( L_event - x*A , L_after + x*A*r*H_event/R ). The two sides cross at x* ; above x* more homes make the peak worse."""
import numpy as np, config, simulate, data
from config import set_param as s
P = config.default_params(); P = s(s(P, 'dr.ShiftShare', 0.0), 'behaviour.FatigueRate', 0.0); P = s(P, 'behaviour.OverrideRate', 0.0); P = s(P, 'battery.CapacityKWh', 0.0)
def peak(x, reb, rh, eh=4): # x = share of community AC load that is cut (participation*flex)
    p = s(s(s(s(s(P, 'dr.AcFlexShare', 1.0), 'dr.Participation', x), 'behaviour.ReboundFrac', reb), 'behaviour.ReboundHours', rh), 'dr.MaxEventHours', eh); return simulate.run_year(p)['peak']
X = np.linspace(0, 1, 21)
for reb, rh in ((.35, 1), (.35, 2), (.35, 3), (.35, 4), (.6, 3), (.2, 3), (.28, 3), (.42, 3)):
    v = np.array([peak(x, reb, rh) for x in X]); i = v.argmin(); worse = X[v > v[0]]
    print('rebound %.2f over %d h: best share %.2f -> peak %.1f (none %.1f, all %.1f)%s' % (reb, rh, X[i], v[i], v[0], v[-1], '; worse than no DR from share %.2f' % worse.min() if len(worse) else ''))
