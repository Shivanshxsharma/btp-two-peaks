"""
opt.py - the Two-peaks optimisation (MILP), built so it fits an ordinary laptop (HiGHS solver inside SciPy, no GPU).

One month = one problem with 15-minute steps. A year = 12 month problems tied together only by the design (how many AC homes and
heater homes to enrol, battery size) and the yearly highest demand Y. The design is found by Benders decomposition:
small master MILP  <->  12 (or 24, for two years) month LPs solved in parallel, which return "cuts".

Decisions per step: battery charge / discharge, grid import / export, s[t] = how many AC homes START a short event (integer in the
final schedule), x[t,k] = how much water heating is moved k blocks EARLIER. Rules: an AC home is asked at most once per day;
an event lasts D blocks and cuts a share f of its AC; part of it comes back with the measured shape; hot water is only ever made earlier.
"""
import numpy as np
import scipy.sparse as sp
from scipy.optimize import linprog, milp, LinearConstraint, Bounds

Q, DT = 96, .25


def AN(capex, yrs, r=.10):
    """yearly cost of something bought once (10% interest)"""
    return capex * r / (1 - (1 + r) ** -yrs)


P0 = dict(
    # tariff (Rs): generic Rule 8A style, same assumptions as ../config.py (the real Maharashtra case is MH below)
    Normal=8.5, PeakMult=1.2, SolarRebate=(.2, .2), SolarHours=(9, 17), PeakHours=(18, 24), FeedIn=3.0,
    DemandCharge=250.0, Ratchet=0.0, DemandHours=(0, 24),   # Rs/kW/month; Ratchet .75 = bill at least 75% of the highest of the year; DemandHours = hours whose demand is billed
    CapCost=0.0,                              # Rs per kW per year of the highest demand at ANY hour (connection, transformer)
    PV_kWp=40.0,
    # AC events
    EventBlocks=4, CutShare=.5, Rebound=.35, RebShape=(.11, .12, .065, .055),   # share back in hours 1..4 (pilot_rebound2 shape, scaled to Rebound)
    Incentive=6.0, CallCost=2.0, EventsPerDay=1,   # Rs/kWh cut (IGC trial), Rs per home per event (ASSUMPTION)
    # water heaters: blocks earlier; share of enrolled heating that can move; loss per hour; Rs/kWh moved (ASSUMPTIONS)
    Ahead=(2, 4, 6, 8), MovableWH=.8, HeatLoss=.03, MoveCost=.5,
    # battery
    CRate=.25, EtaC=.95, EtaD=.95, SoCmin=.1, SoCmax=.95,
    # yearly cost of each thing we can buy (ASSUMPTIONS): controller per AC home, timer per heater home, battery per kWh
    CostAC=AN(1200, 5), CostWH=AN(1000, 5), CostBat=AN(15000, 10), MaxBat=200.0,   # v2: Wi-Fi IR AC controller about Rs 1,000-1,300; 16A smart plug about Rs 900-1,000 (Indian shops, 2026)
    Delay=1, Guard=False)                      # heaters may also wait up to Delay blocks; Guard = no import above the no-DR highest load, at any hour
# Maharashtra (MSEDCL) HT VI Group Housing Society, FY 2025-26: demand Rs 440/kVA/month; energy 7.34 + wheeling 0.74 = Rs 8.08 (MERC Case 75 of 2025, p57); no evening surcharge for group housing,
# solar-hours (9-17) rebate 15% Apr-Sep, 25% Oct-Mar; billing demand = higher of the month's maximum between 06:00 and 22:00 and 75% of the highest of the last 11 months (tariff schedule FY 2023-25, p40;
# the 2025 schedule was not found, so this clause must be re-checked). Power factor taken as 1.
MH = dict(P0, Normal=8.08, PeakMult=1.0, SolarRebate=(.15, .25), DemandCharge=440.0, Ratchet=.75, DemandHours=(6, 22))
TARIFFS = {'Maharashtra': MH, 'Maharashtra, all hours billed': dict(MH, DemandHours=(0, 24)), 'Generic Rule 8A': P0}


def billed(p):
    h = np.arange(Q) / 4
    return (h >= p['DemandHours'][0]) & (h < p['DemandHours'][1])


def price(p, month=6):
    h = np.arange(Q) / 4
    x = np.full(Q, p['Normal'])
    x[(h >= p['SolarHours'][0]) & (h < p['SolarHours'][1])] = p['Normal'] * (1 - p['SolarRebate'][0 if 4 <= month <= 9 else 1])
    x[(h >= p['PeakHours'][0]) & (h < p['PeakHours'][1])] = p['Normal'] * p['PeakMult']
    return x


class Month:
    """Matrices for one month of one community. The design d = (n_ac, n_wh, E, Yb = yearly highest billed kW, Yc = yearly highest kW at any hour) sits in columns fixed by equality rows, so their duals are the Benders slopes."""

    def __init__(self, com, m, p, days=None):
        self.p, self.m = p, m
        days = np.where(com['month'] == m)[0] if days is None else np.asarray(days)
        nd = len(days); T = nd * Q
        self.days, self.T = days, T
        L, A, G, pv = (com[k][days].ravel() for k in ('L', 'A', 'G', 'pv'))
        self.L, self.A, self.G = L, A, G
        self.net = L - p['PV_kWp'] * pv
        self.price = np.tile(price(p, m), nd)
        self.Nac, self.Nwh = com['n_ac'], com['n_wh']
        a = A / max(com['n_ac'], 1)
        D, f = p['EventBlocks'], p['CutShare']
        w = np.repeat(p['RebShape'], 4); w = w / w.sum(); R = len(w)
        # --- AC event columns (start t): cut, then return
        st = np.array([t for t in range(T - D) if a[t:t + D].sum() > 1e-6 and com['n_ac'] > 0], int)
        I, J, V = [], [], []
        cutE = np.zeros(len(st))
        for j, t in enumerate(st):
            c = f * a[t:t + D]
            cutE[j] = c.sum() * DT
            I += range(t, t + D); J += [j] * D; V += list(-c)
            k = np.arange(t + D, min(T, t + D + R))
            I += list(k); J += [j] * len(k); V += list(p['Rebound'] * c.sum() * w[:len(k)])
        ns = len(st)
        self.Mac = sp.csr_matrix((V, (I, J)), shape=(T, ns))
        self.st, self.cutE, self.ns = st, cutE, ns
        # --- heater columns (t, k blocks earlier)
        steps = list(p['Ahead']) + [-k for k in range(1, p['Delay'] + 1)]
        th = [(t, k) for t in np.where(G > 1e-6)[0] for k in steps if 0 <= t - k < T] if com['n_wh'] > 0 else []
        nx = len(th)
        tt = np.array([t for t, _ in th], int); kk = np.array([k for _, k in th], int)
        self.tt, self.kk, self.nx = tt, kk, nx
        jj = np.arange(nx)
        self.Mwh = sp.csr_matrix((np.r_[-np.ones(nx), 1 + p['HeatLoss'] * np.maximum(kk, 0) * DT], (np.r_[tt, tt - kk].astype(int), np.r_[jj, jj].astype(int))), shape=(T, nx))
        # --- columns: imp exp ch dis e | s | x | P B ub uc | n_ac n_wh E Yb Yc
        n = 5 * T + ns + nx + 4 + 5
        o = dict(imp=0, exp=T, ch=2 * T, dis=3 * T, e=4 * T, s=5 * T, x=5 * T + ns, P=5 * T + ns + nx)
        o['B'] = o['P'] + 1; o['u'] = o['P'] + 2; o['uc'] = o['P'] + 3; o['d'] = o['P'] + 4
        self.o, self.n = o, n
        dn = o['d']
        E_ = sp.identity(T, format='csr')
        Z = lambda r, c: sp.csr_matrix((r, c))
        prev = sp.csr_matrix((np.ones(T), (np.arange(T), (np.arange(T) - 1) % T)), shape=(T, T))
        bal = sp.hstack([E_, -E_, -E_, E_, Z(T, T), -self.Mac, -self.Mwh, Z(T, 9)])
        soc = sp.hstack([Z(T, 2 * T), -p['EtaC'] * DT * E_, DT / p['EtaD'] * E_, E_ - prev, Z(T, ns + nx + 9)])
        fix = sp.csr_matrix((np.ones(5), (np.arange(5), dn + np.arange(5))), shape=(5, n))
        self.Aeq = sp.vstack([bal, soc, fix]).tocsr()
        self.beq0 = np.r_[self.net, np.zeros(T)]
        one = lambda r, col, v: sp.csr_matrix((np.full(r, v) if np.isscalar(v) else v, (np.arange(r), np.full(r, col))), shape=(r, n))
        pad = lambda M, off: sp.hstack([Z(M.shape[0], off), M, Z(M.shape[0], n - off - M.shape[1])])
        bh = np.where(np.tile(billed(p), nd))[0]; nb = len(bh)
        U = [pad(E_[bh], o['imp']) + one(nb, o['P'], -1.0),                               # import in billed hours <= P
             pad(E_, o['imp']) + one(T, dn + 4, -1.0) + one(T, o['uc'], -1.0)]             # import at any hour <= Yc (soft)
        if ns:                                                                           # each enrolled home at most once per (noon-to-noon) day
            noon = (st + 48) // Q
            ud = np.unique(noon)
            U.append(pad(sp.csr_matrix((np.ones(ns), (np.searchsorted(ud, noon), np.arange(ns))), shape=(len(ud), ns)), o['s']) + one(len(ud), dn, -float(p['EventsPerDay'])))
        if nx:                                                                           # only enrolled, movable heating can move
            ut = np.unique(tt)
            U.append(pad(sp.csr_matrix((np.ones(nx), (np.searchsorted(ut, tt), np.arange(nx))), shape=(len(ut), nx)), o['x']) + one(len(ut), dn + 1, -p['MovableWH'] * G[ut] / com['n_wh']))
        U.append(pad(E_, o['ch']) + pad(E_, o['dis']) + one(T, dn + 2, -p['CRate']))     # battery power and energy
        U.append(pad(E_, o['e']) + one(T, dn + 2, -p['SoCmax']))
        U.append(-pad(E_, o['e']) + one(T, dn + 2, p['SoCmin']))
        U.append(sp.csr_matrix(([1.0, -1.0], ([0, 0], [o['P'], o['B']])), shape=(1, n)))                       # billed >= highest of the month
        U.append(sp.csr_matrix(([float(p['Ratchet']), -1.0], ([0, 0], [dn + 3, o['B']])), shape=(1, n)))       # billed >= share of the year's highest
        U.append(sp.csr_matrix(([1.0, -1.0, -1.0], ([0] * 3, [o['P'], dn + 3, o['u']])), shape=(1, n)))        # month's highest <= Y (soft)
        self.Aub = sp.vstack(U).tocsr()
        self.bh = bh
        self.bub = np.zeros(self.Aub.shape[0])
        c = np.zeros(n)
        c[:T] = self.price * DT
        c[o['exp']:o['exp'] + T] = -p['FeedIn'] * DT
        c[o['ch']:o['ch'] + 2 * T] = 1e-4
        c[o['s']:o['s'] + ns] = p['Incentive'] * cutE + p['CallCost']
        c[o['x']:o['x'] + nx] = p['MoveCost'] * DT
        c[o['B']] = p['DemandCharge']
        c[o['u']] = 12 * 4 * p['DemandCharge']
        c[o['uc']] = 1e5
        self.c = c
        ub = np.full(n, np.inf)
        ub[o['s']:o['s'] + ns] = com['n_ac']
        self.ub = ub

    def solve(self, d, integer=False, gap=1e-3, tl=60):
        """d = (n_ac, n_wh, E, Y). LP: cost, slopes dcost/dd, solution. MILP: cost, gap, solution."""
        beq = np.r_[self.beq0, d]
        if not integer:
            kw = dict(A_ub=self.Aub, b_ub=self.bub, A_eq=self.Aeq, b_eq=beq, bounds=np.c_[np.zeros(self.n), self.ub])
            r = linprog(self.c, method='highs-ipm', **kw)
            if r.status != 0:
                r = linprog(self.c, method='highs-ds', **kw)
            assert r.status == 0, r.message
            return r.fun, r.eqlin.marginals[-5:].copy(), r.x
        integ = np.zeros(self.n)
        integ[self.o['s']:self.o['s'] + self.ns] = 1
        r = milp(self.c, constraints=[LinearConstraint(self.Aub, -np.inf, self.bub), LinearConstraint(self.Aeq, beq, beq)], bounds=Bounds(np.zeros(self.n), self.ub), integrality=integ, options=dict(mip_rel_gap=gap, time_limit=tl))
        assert r.x is not None, r.message
        return r.fun, (r.mip_gap or 0.0), r.x

    def report(self, x):
        o, T, p = self.o, self.T, self.p
        s = x[o['s']:o['s'] + self.ns]
        w = x[o['x']:o['x'] + self.nx]
        imp = x[:T]
        ex = x[o['exp']:o['exp'] + T]
        sd = np.bincount((self.st + 48) // Q, weights=s, minlength=len(self.days) + 2) if self.ns else np.zeros(1)
        wd = np.bincount(self.tt // Q, weights=w, minlength=len(self.days)) * DT if self.nx else np.zeros(1)
        return dict(month=self.m, P=float(x[o['P']]), Pall=float(imp.max()), B=float(x[o['B']]), energy=float((imp * self.price).sum() * DT), export_kwh=float(ex.sum() * DT), export_rs=float(ex.sum() * DT * p['FeedIn']),
                    demand=float(x[o['B']] * p['DemandCharge']), ac_kwh=float(s @ self.cutE), ac_calls=float(s.sum()), ac_days=int((sd > .5).sum()), wh_kwh=float(w.sum() * DT), wh_days=int((wd > .25).sum()),
                    bat_kwh=float(x[o['dis']:o['dis'] + T].sum() * DT), dr_paid=float(s.sum() * p['CallCost'] + s @ self.cutE * p['Incentive'] + w.sum() * DT * p['MoveCost']))
