"""
control.py - the same community run WITHOUT knowing the future.

At midnight the heater timers for the morning are planned against the latest similar days (a stochastic LP), then the REAL day happens.
At noon the AC turns for the coming night are planned the same way (which homes, at what time). Both use past days only, plus tomorrow's temperature.
Battery: real-time rule (cut the peak above the target; otherwise charge in cheap hours and discharge in dear hours).
Modes: 'none', 'habit' (fixed timers every day, no forecast), 'plan' (heater timers re-planned every midnight, AC turns every noon).
"""
import numpy as np
from scipy.optimize import linprog
from . import opt, design

Q, DT, H = 96, .25, 120


def _heat(G, p, T):
    """load effect of moving ALL heating of clock hour h (4..11) k blocks earlier"""
    cols = []
    for h in range(4, 12):
        g = np.zeros(T); s = slice(h * 4, h * 4 + 4); g[s] = G[s]
        for k in p['Ahead']:
            v = -g.copy(); v[:T - k] += g[k:] * (1 + p['HeatLoss'] * k * DT); cols.append(v)
    return np.array(cols).T


def scenarios(com, d, n):
    """the n latest same-type days as equally likely versions of tomorrow (AC scaled by tomorrow's warmth)"""
    if 'wk' not in com:
        com['wk'] = np.is_busday(np.datetime64(f"{com['year']}-01-01") + np.arange(365))
    past = [k for k in range(d - 1, max(-1, d - 45), -1) if com['wk'][k] == com['wk'][d]][:n] or [d]      # day 1 has no history
    warm = lambda k: max(com['temp'][k].mean() - 22.0, .5)
    pv = com['pv'][max(d - 1, 0):d + 1].mean(0)                                                             # sun: average of yesterday and today (a fair weather forecast)
    return [(com['L'][k] + (np.clip(warm(d) / warm(k), .6, 1.6) - 1) * com['A'][k], com['G'][k], pv) for k in past]


def plan_night(com, d, p, nac, Nac, floor, eff, buffer, n):
    """at noon: how many AC homes to ask at each block from now to tomorrow noon, planned against the latest similar nights (stochastic LP, rounded down)"""
    past = [k for k in range(d - 1, max(-1, d - 45), -1) if com['wk'][k] == com['wk'][d] and k + 1 < 365][:n] if 'wk' in com else list(range(max(0, d - n), d))
    if not past: return np.zeros(2 * Q)
    warm = lambda k: max(com['temp'][k].mean() - 22.0, .5); two = lambda x, k: np.r_[x[k], x[k + 1]]; net = com['L'] - p['PV_kWp'] * com['pv']; D, f = p['EventBlocks'], p['CutShare']; w = np.repeat(p['RebShape'], 4); w = p['Rebound'] * w / w.sum(); R = len(w)
    sc = []
    for k in past:
        r = np.clip(warm(d) / warm(k), .6, 1.6); A = two(com['A'], k) * r; sc.append((two(net, k) + (r - 1) * two(com['A'], k), A / Nac))
    bm = np.tile(opt.billed(p), 2); ev = np.arange(68, 112)[bm[68:112]]
    if max(b[ev].max() for b, _ in sc) + buffer <= floor: return np.zeros(2 * Q)
    cand = np.arange(72, 112, 2); cand = cand[[np.mean([a[t:t + D].sum() for _, a in sc]) > .05 for t in cand]]; nc, ns = len(cand), len(sc)      # starts every 30 min, 6 pm - 4 am
    if nc == 0: return np.zeros(2 * Q)
    rows, ub = [], []; win = np.arange(68, 132); win = win[bm[win]]
    for j, (b, a) in enumerate(sc):
        M = np.zeros((2 * Q, nc))
        for i, t in enumerate(cand):
            c = f * a[t:t + D]; M[t:t + D, i] -= c; e = min(2 * Q, t + D + R); M[t + D:e, i] += c.sum() * w[:e - t - D]
        x = np.zeros((len(win), ns)); x[:, j] = -1; rows.append(np.c_[M[win], x]); ub.append(-(b + buffer)[win])
    r = np.zeros(nc + ns); r[:nc] = 1; rows.append(r[None]); ub.append([nac]); cut = np.array([np.mean([f * a[t:t + D].sum() * DT for _, a in sc]) for t in cand]); pr2 = np.tile(opt.price(p, com['month'][d]), 2)
    c = np.r_[p['CallCost'] + cut * (p['Incentive'] - pr2[cand] + p['Rebound'] * p['Normal']), np.full(ns, p['DemandCharge'] / ns)]
    q = linprog(c, A_ub=np.vstack(rows), b_ub=np.concatenate(ub), bounds=[(0, nac)] * nc + [(floor, None)] * ns, method='highs'); out = np.zeros(2 * Q)
    if q.status == 0: out[cand] = np.floor(q.x[:nc] + .25)
    return out


def run(com, p, des, mode='plan', target=None, buffer=0.0, n_scen=12, ac_buffer=None, days=range(365)):
    """des: n_ac, n_wh, E. target: 12 monthly kW targets (from a plan on OTHER data). Returns the yearly result."""
    nac, nwh, E = min(des['n_ac'], com['n_ac']), min(des['n_wh'], com['n_wh']), des['E']
    Nac, Nwh = max(com['n_ac'], 1), max(com['n_wh'], 1)
    bm = opt.billed(p); net0 = com['L'] - p['PV_kWp'] * com['pv']; K = len(p['Ahead'])
    soc, carry, peak, month = .5 * E, np.zeros(H), 0.0, 0; night = np.zeros(2 * Q); ac_buffer = buffer if ac_buffer is None else ac_buffer
    imp_all, exp_all = np.zeros((365, Q)), np.zeros((365, Q))
    calls = ckwh = wkwh = used = 0.0; en = 0.0; acd = whd = 0; P, PA = np.zeros(13), np.zeros(13)
    cap_w = p['MovableWH'] * nwh / Nwh; pmax = p['CRate'] * E; D, f = p['EventBlocks'], p['CutShare']
    w = np.repeat(p['RebShape'], 4); w = p['Rebound'] * w / w.sum(); R = len(w)
    hh = np.repeat(np.arange(4, 12), K); ah = np.tile(p['Ahead'], 8)
    for d in days:
        m = com['month'][d]
        if m != month:
            month, peak = m, 0.0
        floor = max(peak, 0.0 if target is None else target[m - 1]); phi = np.zeros(8 * K)
        # ---- heater timers for this morning
        if nwh and mode == 'habit':
            phi[:] = cap_w / (K + 1)                          # 'on time', 30, 60, 90, 120 min earlier in equal turns, every day
        elif nwh and mode == 'plan':
            S = scenarios(com, d, n_scen); rows, ub, top = [], [], 0.0; ns = len(S); nv = 8 * K + ns; t = np.array([x for x in range(8, 56) if bm[x]])      # 2 am - 2 pm is all that heating can touch; only billed hours matter
            for j, (Ls, Gs, pv) in enumerate(S):
                base = Ls - p['PV_kWp'] * pv + carry[:Q] + buffer; top = max(top, base[t].max())
                Mh = _heat(np.r_[Gs, np.zeros(H - Q)], p, H)[:Q]; e = np.zeros((len(t), ns)); e[:, j] = -1
                rows.append(np.c_[Mh[t], e]); ub.append(-base[t])
            if top > floor:
                for h in range(8):
                    r = np.zeros(nv); r[h * K:(h + 1) * K] = 1; rows.append(r[None]); ub.append([cap_w])
                mG = np.mean([g for _, g, _ in S], 0); gh = np.array([mG[h * 4:h * 4 + 4].sum() * DT for h in hh])
                c = np.r_[p['MoveCost'] * gh + p['Normal'] * p['HeatLoss'] * ah * DT * gh, np.full(ns, p['DemandCharge'] / ns)]
                r = linprog(c, A_ub=np.vstack(rows), b_ub=np.concatenate(ub), bounds=[(0, cap_w)] * (8 * K) + [(floor, None)] * ns, method='highs')
                if r.status == 0:
                    phi = r.x[:8 * K]
        # ---- the real day (6 h of the next day carried for what spills over)
        nd = min(d + 1, 364); a = np.r_[com['A'][d], com['A'][nd][:H - Q]] / Nac; eff = carry.copy()
        if phi.any():
            eff += _heat(np.r_[com['G'][d], np.zeros(H - Q)], p, H) @ phi
            mv = float(sum(phi[j] * com['G'][d][hh[j] * 4:hh[j] * 4 + 4].sum() * DT for j in range(8 * K))); wkwh += mv; whd += mv > .25
        imp, ex, hold, asked = np.zeros(Q), np.zeros(Q), max(floor, 1.0), 0.0
        pr_d = opt.price(p, m)
        for t in range(Q):
            if t == 48:
                used, night = 0.0, np.zeros(2 * Q)            # a new noon-to-noon day: homes may be asked again
                if nac and mode == 'plan' and d < 364:
                    night = plan_night(com, d, p, nac, Nac, max(floor, peak, imp[bm].max(), 0.0 if target is None else target[m - 1]), eff, ac_buffer, n_scen)
            go = 0.0
            if nac and used < nac and a[t:t + D].sum() > .02:
                if mode == 'plan':
                    go = min(nac - used, night[t if t >= 48 else t + Q])          # tonight's planned turns
                elif mode == 'habit' and m in (3, 4, 5, 6) and com['temp'][d].mean() > 26 and t in (86, 90, 94):
                    go = min(nac // 3, nac - used)            # a third of the AC homes at 21:30, 22:30, 23:30 on hot days
            if go > 0:
                c = f * a[t:t + D] * go; eff[t:t + D] -= c; e = min(H, t + D + R); eff[t + D:e] += c.sum() * w[:e - t - D]
                used += go; asked += go; ckwh += c.sum() * DT
            n, h, b = net0[d, t] + eff[t], t / 4, 0.0
            if E > 0:
                lo, hi = p['SoCmin'] * E, p['SoCmax'] * E
                can_d = min(pmax, max(0, (soc - lo) * p['EtaD'] / DT)); can_c = min(pmax, max(0, (hi - soc) / p['EtaC'] / DT))
                if bm[t] and n > hold: b = min(n - hold, can_d)
                elif n < 0: b = -min(-n, can_c)
                elif p['SolarHours'][0] <= h < p['SolarHours'][1]: b = -min(can_c, max(0, .9 * hold - n))
                elif p['PeakHours'][0] <= h < p['PeakHours'][1] and soc > .45 * E: b = min(can_d, n, .12 * E)
                soc += (-b * p['EtaC'] if b < 0 else -b / p['EtaD']) * DT
            imp[t], ex[t] = max(n - b, 0), max(b - n, 0); hold = max(hold, imp[t]) if bm[t] else hold
        carry = np.r_[eff[Q:], np.zeros(Q)]; calls += asked; acd += asked > 0
        imp_all[d], exp_all[d] = imp, ex; peak = max(peak, imp[bm].max()); P[m] = max(P[m], imp[bm].max()); PA[m] = max(PA[m], imp.max()); en += float((imp * pr_d).sum() * DT)
    out = dict(energy=en, export_kwh=float(exp_all.sum() * DT), export_rs=float(exp_all.sum() * DT * p['FeedIn']), ac_kwh=float(ckwh), ac_calls=float(calls), ac_days=int(acd), wh_kwh=float(wkwh), wh_days=int(whd))
    out['dr_paid'] = float(calls * p['CallCost'] + ckwh * p['Incentive'] + wkwh * p['MoveCost'])
    return design.finish(out, P[1:], PA[1:], p, dict(n_ac=nac, n_wh=nwh, E=E))
