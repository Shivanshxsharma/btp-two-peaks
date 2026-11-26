"""
control.py (version 2) - the community run WITHOUT knowing the future. Version 1 is kept in control_v1.py for comparison.

What is new compared with version 1
  1. Ratchet-aware: below 75% of the highest billed kW of the last 11 months there is nothing to gain, so nobody is disturbed.
  2. The target comes from the community's own last 20 days (rho x their typical daily peak), not from another community's plan.
  3. Water heaters in a queue: when the load is above the target, a heater that wants to start may wait up to ONE 15-minute block.
  4. ACs are asked in real time, only when the target is really being passed (works for part RT of the first block), not planned hours before.
  5. Peak guard: heating is not piled up before the billed hours above the community's old highest load.
  6. Real bills: the 75% rule looks back over the last 11 months, across years.
"""
import numpy as np
from scipy.optimize import linprog
from . import opt

Q, DT, H = 96, .25, 120
RT = 2 / 3                                                    # a minute-by-minute controller acts during about 10 of the 15 minutes (ASSUMPTION)


def _heat(G, p, T):
    """load effect of moving ALL heating of clock hour h (4..11) k blocks earlier"""
    cols = []
    for h in range(4, 12):
        g = np.zeros(T); s = slice(h * 4, h * 4 + 4); g[s] = G[s]
        for k in p['Ahead']:
            v = -g.copy(); v[:T - k] += g[k:] * (1 + p['HeatLoss'] * k * DT); cols.append(v)
    return np.array(cols).T


def join(prev, com, n=45):
    """put the last n days of the year before in front, so January has a history"""
    keys = ('L', 'A', 'G', 'pv', 'temp', 'month')
    if prev is None:
        X = {k: com[k] for k in keys}; off = 0
    else:
        X = {k: np.concatenate([prev[k][-n:], com[k]]) for k in keys}; off = n
    X['wk'] = np.is_busday(np.datetime64(f"{com['year']}-01-01") - off + np.arange(len(X['month'])))
    return X, off


def bill(P, p, prior=()):
    """billed demand month by month: the month's highest, or Ratchet x the highest of the 11 months before"""
    hist = list(prior); B = []
    for v in P:
        B.append(max(v, p['Ratchet'] * max(hist[-11:], default=0.0))); hist.append(v)
    return np.array(B)


def run(com, p, des, mode='rt', rho=.95, buffer=0.0, n_scen=20, prev=None, prior=(), days=range(365), guard=None, queue=True, ac_min=1.0, trace=False, limit=None):
    """des: n_ac, n_wh, E. prior: billed highest of earlier months. trace=True also returns the 15-minute import of every day (out['imp']) and what moved it.
    limit (early-morning limit, added after version 2): None = version 2 as published; 'old' = heating moved into unbilled hours may not lift the load there
    above the old highest load; 'floor' = not above this month's billed target, both when the timers are planned and in real time.
    In real time a smart plug that would pass the limit does not heat early: that heat goes back to its normal time.
    Returns the result of the period (the months covered by days)."""
    X, off = join(prev, com)
    nac, nwh, E = min(des['n_ac'], com['n_ac']), min(des['n_wh'], com['n_wh']), des['E']; Nac, Nwh = max(com['n_ac'], 1), max(com['n_wh'], 1)
    net0 = X['L'] - p['PV_kWp'] * X['pv']; bm = opt.billed(p); K = len(p['Ahead']); cap_w = p['MovableWH'] * nwh / Nwh; pmax = p['CRate'] * E
    D, f = p['EventBlocks'], p['CutShare']; w = np.repeat(p['RebShape'], 4); w = p['Rebound'] * w / w.sum(); R = len(w)
    hh = np.repeat(np.arange(4, 12), K); ah = np.tile(p['Ahead'], 8); raw = np.where(bm[None], net0, -1e9).max(1)
    tl = np.array([x for x in range(8, 56) if bm[x]]); tg = np.array([x for x in range(8, 56) if not bm[x]]); ng = 1 if len(tg) else 0
    if guard is None:
        guard = float(net0[:off].max()) if off else float(np.percentile(net0[:365].max(1), 97))
    soc, carry, peak, month, used = .5 * E, np.zeros(H), 0.0, 0, 0.0
    hist = list(prior); Pm, Am, TR = {}, {}, {}; en = exk = exr = calls = ckwh = wkwh = qkwh = 0.0; acd = whd = 0
    active = mode != 'none' and (nac > 0 or nwh > 0 or E > 0)
    for d0 in days:
        d = d0 + off; m = int(X['month'][d])
        if m != month:
            if month:
                hist.append(Pm[month])
            month, peak = m, 0.0
            past = raw[max(0, d - 20):d] if d >= 5 else raw[d:d + 14]          # the first days of a planning year have no history
            tgt = rho * float(np.median(past)); ratch = p['Ratchet'] * max(hist[-11:], default=0.0); Pm[m], Am[m] = 0.0, 0.0
        floor = max(peak, ratch, tgt); phi = np.zeros(8 * K)
        # ---- heater timers, planned at midnight against the latest similar days
        if active and nwh:
            S = [k for k in range(d - 1, max(-1, d - 45), -1) if X['wk'][k] == X['wk'][d]][:n_scen] or [d]
            ns = len(S); warm = lambda k: max(X['temp'][k].mean() - 22.0, .5); rows, ub, top = [], [], 0.0; nv = 8 * K + ns * (1 + ng)
            for j, k in enumerate(S):
                base = net0[k] + (np.clip(warm(d) / warm(k), .6, 1.6) - 1) * X['A'][k] + carry[:Q] + buffer; top = max(top, base[tl].max())
                Mh = _heat(np.r_[X['G'][k], np.zeros(H - Q)], p, H)[:Q]
                e = np.zeros((len(tl), ns * (1 + ng))); e[:, j] = -1; rows.append(np.c_[Mh[tl], e]); ub.append(-base[tl])
                if ng:
                    e = np.zeros((len(tg), 2 * ns)); e[:, ns + j] = -1; rows.append(np.c_[Mh[tg], e]); ub.append(-base[tg])
            if top > floor:
                for h in range(8):
                    r = np.zeros(nv); r[h * K:(h + 1) * K] = 1; rows.append(r[None]); ub.append([cap_w])
                mG = np.mean(X['G'][S], 0); gh = np.array([mG[h * 4:h * 4 + 4].sum() * DT for h in hh])
                c = np.r_[p['MoveCost'] * gh + p['Normal'] * p['HeatLoss'] * ah * DT * gh, np.full(ns * (1 + ng), p['DemandCharge'] / ns)]
                r = linprog(c, A_ub=np.vstack(rows), b_ub=np.concatenate(ub), bounds=[(0, cap_w)] * (8 * K) + [(floor, None)] * ns + [(floor if limit == 'floor' else guard, None)] * (ns * ng), method='highs')
                if r.status == 0:
                    phi = r.x[:8 * K]
        # ---- the real day
        nd = min(d + 1, len(net0) - 1); a = np.r_[X['A'][d], X['A'][nd][:H - Q]] / Nac; G = X['G'][d]; eff = np.r_[carry, np.zeros(4)]
        moved_h = np.array([phi[i * K:(i + 1) * K].sum() for i in range(8)]); e_tim, e_ac, e_q, c_in, c_cap = np.zeros(H), np.zeros(H + 4), np.zeros(H + 4), carry[:Q].copy(), np.full(Q, np.nan)
        if phi.any():
            e_tim = _heat(np.r_[G, np.zeros(H - Q)], p, H) @ phi; eff[:H] += e_tim
            mv = float(sum(phi[j] * G[hh[j] * 4:hh[j] * 4 + 4].sum() * DT for j in range(8 * K))); wkwh += mv; whd += mv > .25
        J = [(hh[j], int(ah[j]), 1 + p['HeatLoss'] * ah[j] * DT, phi[j]) for j in range(8 * K) if phi[j] > 1e-9] if limit else []
        pr = opt.price(p, m); imp, ex, hold, asked = np.zeros(Q), np.zeros(Q), max(floor, 1.0), 0.0
        for t in range(Q):
            if t == 48:
                used = 0.0                                    # a new noon-to-noon day: homes may be asked again
            n, h, b = net0[d, t] + eff[t], t / 4, 0.0
            if J and not bm[t]:                               # early-morning limit: plugs that would pass it do not heat early
                cv = guard if limit == 'old' else hold; c_cap[t] = cv
                if n > cv:
                    parts = [(k, lf, s * G[t + k] * lf) for hr, k, lf, s in J if hr * 4 <= t + k < hr * 4 + 4]; tot = sum(v for _, _, v in parts)
                    if tot > 1e-9:
                        x = min(n - cv, tot); n -= x
                        for k, lf, v in parts:
                            u = v * x / tot; eff[t] -= u; eff[t + k] += u / lf; e_tim[t] -= u; e_tim[t + k] += u / lf; wkwh -= u / lf * DT
            if active and bm[t] and n > hold:
                if queue and nwh and G[t] > 0 and (limit is None or (t + 1 < Q and bm[t + 1])):   # the heater queue: wait at most one block
                    free = max(0.0, cap_w - (moved_h[t // 4 - 4] if 16 <= t < 48 else 0.0)) * G[t]; q = min(RT * free, n - hold)
                    if q > 1e-6:
                        eff[t] -= q; eff[t + 1] += q; n -= q; qkwh += q * DT; e_q[t] -= q; e_q[t + 1] += q
                if nac and used < nac and n > hold + ac_min and a[t] > .02:
                    go = min(nac - used, np.ceil((n - hold) / (RT * f * a[t]))); c = f * a[t:t + D] * go; c[0] *= RT
                    eff[t:t + D] -= c; e = min(H, t + D + R); eff[t + D:e] += c.sum() * w[:e - t - D]; e_ac[t:t + D] -= c; e_ac[t + D:e] += c.sum() * w[:e - t - D]
                    used += go; asked += go; ckwh += c.sum() * DT; n -= c[0]
            if E > 0:
                lo, hi = p['SoCmin'] * E, p['SoCmax'] * E
                can_d = min(pmax, max(0, (soc - lo) * p['EtaD'] / DT)); can_c = min(pmax, max(0, (hi - soc) / p['EtaC'] / DT))
                if bm[t] and n > hold: b = min(n - hold, can_d)
                elif n < 0: b = -min(-n, can_c)
                elif p['SolarHours'][0] <= h < p['SolarHours'][1]: b = -min(can_c, max(0, .9 * hold - n))
                elif p['PeakMult'] > 1 and p['PeakHours'][0] <= h < p['PeakHours'][1] and soc > .45 * E: b = min(can_d, max(n, 0), .12 * E)
                soc += (-b * p['EtaC'] if b < 0 else -b / p['EtaD']) * DT
            imp[t], ex[t] = max(n - b, 0), max(b - n, 0)
            if bm[t]:
                hold = max(hold, imp[t])
        if trace:
            for k, v in (('imp', imp), ('timer', e_tim[:Q]), ('ac', e_ac[:Q]), ('queue', e_q[:Q]), ('carry_in', c_in), ('cap', c_cap)):
                TR.setdefault(k, []).append(np.array(v[:Q]))
        carry = np.r_[eff[Q:H], np.zeros(Q)]; calls += asked; acd += asked > 0; peak = max(peak, imp[bm].max())
        Pm[m] = max(Pm[m], imp[bm].max()); Am[m] = max(Am[m], imp.max())
        en += float((imp * pr).sum() * DT); exk += ex.sum() * DT; exr += ex.sum() * DT * p['FeedIn']
    ms = list(Pm); P = np.array([Pm[k] for k in ms]); A = np.array([Am[k] for k in ms]); B = bill(P, p, prior); part = len(days) / 365
    out = dict(months=ms, P=P.round(2).tolist(), Pall=A.round(2).tolist(), billed_peak=float(P.max()), year_peak=float(A.max()), energy=en, export_kwh=float(exk), export_rs=float(exr),
               ac_kwh=float(ckwh), ac_calls=float(calls), ac_days=int(acd), wh_kwh=float(wkwh), wh_days=int(whd), queue_kwh=float(qkwh), demand=float(B.sum() * p['DemandCharge']),
               dr_paid=float(calls * p['CallCost'] + ckwh * p['Incentive'] + (wkwh + qkwh) * p['MoveCost']), equipment=float((p['CostAC'] * nac + p['CostWH'] * nwh + p['CostBat'] * E) * part))
    out['bill'] = en - exr + out['demand']; out['total'] = out['bill'] + out['dr_paid'] + out['equipment']
    if trace:
        out.update({k: np.array(v) for k, v in TR.items()})
    return out
