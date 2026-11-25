"""figures.py - makes every figure in ../figures from ../results/sensitivity.json. Run: python figures.py"""
import json
import os
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from multiprocessing import Pool

import config
import simulate
import data
import sensitivity as S

HERE = os.path.dirname(os.path.abspath(__file__))
FIG = os.path.join(HERE, '..', 'figures')
R = json.load(open(os.path.join(HERE, '..', 'results', 'sensitivity.json')))

SURF, INK, INK2, MUTED, GRID = '#fcfcfb', '#0b0b0b', '#52514e', '#8a8984', '#e6e5e1'
C = ['#2a78d6', '#eb6834', '#1baf7a', '#eda100', '#e87ba4', '#008300', '#6250d6', '#e34948']
GROUP_C = {'Programme': C[0], 'Tariff': C[1], 'Behaviour': C[2], 'System': C[3]}
GROUP_M = {'Programme': 'o', 'Tariff': 's', 'Behaviour': '^', 'System': 'D'}
POS, NEG = '#2a78d6', '#e34948'
GROUP = {i['name']: i['group'] for i in R['inputs']}

plt.rcParams.update({'figure.facecolor': SURF, 'axes.facecolor': SURF, 'savefig.facecolor': SURF,
                     'axes.edgecolor': GRID, 'axes.labelcolor': INK2, 'xtick.color': INK2, 'ytick.color': INK2,
                     'text.color': INK, 'axes.grid': True, 'grid.color': GRID, 'grid.linewidth': 0.8,
                     'axes.spines.top': False, 'axes.spines.right': False, 'font.size': 10,
                     'axes.titlesize': 11, 'axes.titleweight': 'bold', 'axes.titlelocation': 'left',
                     'legend.frameon': False, 'lines.linewidth': 2, 'axes.axisbelow': True})


def save(fig, name):
    fig.savefig(os.path.join(FIG, name), dpi=160, bbox_inches='tight')
    plt.close(fig)
    print('saved', name)


def k(x):
    return 'Rs %.0fk' % (x / 1000)


# 1 ---------------------------------------------------------------- a summer week
def fig_week():
    p = config.default_params()
    on = simulate.run_year(p); off = simulate.run_year(config.set_param(p, 'dr.UseDR', False))
    x = on['x']
    ev = on['dr']['event'].reshape(-1, 24).sum(axis=1)
    d0 = int(np.argmax(np.convolve(ev, np.ones(7), 'valid')))      # the 7-day window with the most event hours
    import datetime as _dt
    month = (_dt.date(2019, 1, 1) + _dt.timedelta(days=d0 + 3)).strftime('%B')
    s = slice(24 * d0, 24 * d0 + 7 * 24); h = np.arange(7 * 24)
    fig, ax = plt.subplots(4, 1, figsize=(10, 9), sharex=True, gridspec_kw=dict(height_ratios=[3, 1.4, 1.4, 1.4]))
    a = ax[0]
    a.plot(h, off['dr']['load'][s], color=MUTED, lw=1.6, label='Load without DR')
    a.plot(h, on['dr']['load'][s], color=C[0], label='Load with DR')
    a.fill_between(h, 0, x['pv'][s], color=C[3], alpha=0.25, lw=0, label='Solar output')
    a.plot(h, on['disp']['grid'][s], color=C[1], lw=1.4, label='Grid import (with DR)')
    evh = np.nonzero(on['dr']['event'][s])[0]
    a.scatter(evh, on['dr']['load'][s][evh], s=22, color=C[7], zorder=5, label='DR event hour')
    a.set_ylabel('kW'); a.set_title('One %s week, 150-home Pune community (real 2019 meter data): what DR does to the load' % month)
    a.legend(ncol=3, loc='upper left', fontsize=9)
    ax[1].step(h, x['price'][s], where='post', color=C[1]); ax[1].set_ylabel('Rs/kWh'); ax[1].set_title('Grid price (Rule 8A time-of-day tariff)')
    ax[2].plot(h, x['temp'][s], color=C[7], lw=1.6); ax[2].set_ylabel('degC'); ax[2].set_title('Air temperature (real 2019 Pune data)')
    ax[3].plot(h, on['disp']['soc'][s] * 100, color=C[2]); ax[3].set_ylabel('%'); ax[3].set_title('Battery state of charge')
    ax[3].set_xticks(np.arange(0, 7 * 24 + 1, 24)); ax[3].set_xticklabels(['Day %d' % i for i in range(1, 9)])
    fig.tight_layout(); save(fig, 'fig01_week.png')


# 2 ---------------------------------------------------------------- tariffs
def fig_tariffs():
    hour = np.arange(24)
    fig, a = plt.subplots(figsize=(8, 3.4))
    for i, (t, lab) in enumerate([('flat', 'Flat (no time-of-day)'), ('delhi_legacy', 'Older ToD design (Delhi-style)'), ('rule8a', 'Rule 8A (2023) ToD')]):
        p = config.set_param(config.default_params(), 'grid.Tariff', t)
        pr = data.tariff(p, hour)
        a.step(np.r_[hour, 24], np.r_[pr, pr[-1]], where='post', color=C[i], label=lab)
    a.set_xticks(range(0, 25, 3)); a.set_xlabel('Hour of day'); a.set_ylabel('Rs/kWh')
    a.set_title('The three tariffs tested'); a.legend(loc='upper left')
    fig.tight_layout(); save(fig, 'fig02_tariffs.png')


# 3 ---------------------------------------------------------------- Sobol
def fig_sobol():
    names = [i['name'] for i in R['inputs']]
    fig, axes = plt.subplots(1, 2, figsize=(13, 6.2), sharey=False)
    for a, out, title in ((axes[0], 'DRValue', '(a) Yearly DR value (money)'), (axes[1], 'PeakCut', '(b) Cut in the yearly peak of grid + diesel supply (kW)')):
        s = R['sobol'][out]
        o = np.argsort(s['ST']); ST = np.array(s['ST'])[o]; S1 = np.array(s['S1'])[o]
        lo = np.array(s['ST_ci'][0])[o]; hi = np.array(s['ST_ci'][1])[o]
        nm = [names[i] for i in o]; y = np.arange(len(nm))
        a.barh(y, ST, color=[GROUP_C[GROUP[n]] for n in nm], height=0.62, edgecolor=SURF, linewidth=2)
        a.errorbar(ST, y, xerr=[np.clip(ST - lo, 0, None), np.clip(hi - ST, 0, None)], fmt='none', ecolor=INK2, elinewidth=1, capsize=2)
        a.scatter(np.clip(S1, 0, None), y, color=INK, s=18, zorder=5, label='S1 (input acting alone)')
        a.set_yticks(y); a.set_yticklabels(nm); a.set_xlabel('Share of the variation (Sobol index)')
        a.set_title(title)
        a.text(0.97, 0.40, 'Sum of S1 = %.2f\n%.0f%% comes from inputs\nacting TOGETHER' % (s['sumS1'], 100 * (1 - s['sumS1'])),
               transform=a.transAxes, ha='right', fontsize=9, color=INK2)
    for g, c in GROUP_C.items():
        axes[0].barh([np.nan], [np.nan], color=c, label=g + ' input')
    axes[0].legend(loc='lower right', fontsize=9)
    fig.suptitle('Which inputs matter? Bar = total index ST (with 95% interval), dot = first-order S1', x=0.01, ha='left', fontweight='bold')
    fig.tight_layout(); save(fig, 'fig03_sobol.png')


# 4 ---------------------------------------------------------------- Morris
def fig_morris():
    m = R['morris']
    fig, a = plt.subplots(figsize=(7.5, 5))
    for n, v in m.items():
        g = GROUP[n]
        a.scatter(v['mu_star'] / 1000, v['sigma'] / 1000, color=GROUP_C[g], marker=GROUP_M[g], s=60, edgecolor=SURF, linewidth=1.5)
    top = sorted(m, key=lambda n: -m[n]['mu_star'])[:8]
    for n in top:
        off = (6, -12) if n == 'Solar rebate' else (5, 4)
        a.annotate(n, (m[n]['mu_star'] / 1000, m[n]['sigma'] / 1000), xytext=off, textcoords='offset points', fontsize=8.5, color=INK2)
    for g in GROUP_C:
        a.scatter([], [], color=GROUP_C[g], marker=GROUP_M[g], s=50, label=g)
    a.set_xlabel('mu*: average effect on DR value (Rs thousand)'); a.set_ylabel('sigma: how much the effect varies (Rs thousand)')
    a.set_title('Morris screening: far right = important, high up = depends on other inputs'); a.legend(loc='upper left')
    fig.tight_layout(); save(fig, 'fig04_morris.png')


# 5 ---------------------------------------------------------------- active subspace
def fig_active():
    A = R['active']; L = R['legacy_active']
    ev = np.array(A['eigvals']); ci = np.array(A['eig_ci'])
    fig = plt.figure(figsize=(12, 8.5))
    g = fig.add_gridspec(2, 3, height_ratios=[1, 1.15])
    a = fig.add_subplot(g[0, 0])
    idx = np.arange(1, 9)
    a.bar(idx, ev[:8] / ev.sum(), color=C[0], width=0.6, edgecolor=SURF, linewidth=2)
    a.errorbar(idx, ev[:8] / ev.sum(), yerr=[(ev[:8] - ci[0][:8]) / ev.sum(), (ci[1][:8] - ev[:8]) / ev.sum()], fmt='none', ecolor=INK2, capsize=2, elinewidth=1)
    a.set_xticks(idx); a.set_xlabel('Direction number'); a.set_ylabel('Share of total sensitivity')
    a.set_title('(a) Strength of each input direction')
    b = fig.add_subplot(g[0, 1:])
    z = np.array(A['z']); y = np.array(A['y']) / 1000
    b.scatter(z, y, s=8, color=C[0], alpha=0.45, lw=0)
    zz = np.linspace(z.min(), z.max(), 100); b.plot(zz, np.polyval(A['coef'], zz) / 1000, color=C[1], label='cubic fit, R$^2$ = %.2f' % A['ridge_r2'])
    b.axhline(0, color=INK2, lw=1)
    b.set_xlabel('Position along direction 1  (z = w1 . inputs)'); b.set_ylabel('Yearly DR value (Rs thousand)')
    b.set_title('(b) 800 random microgrids collapse onto one curve along direction 1'); b.legend(loc='upper left')
    c = fig.add_subplot(g[1, :2])
    w = np.array(A['w1']); wl, wh = np.array(A['w1_ci'])
    o = np.argsort(w); nm = [A['names'][i] for i in o]
    c.barh(range(len(w)), w[o], color=[POS if v > 0 else NEG for v in w[o]], height=0.62, edgecolor=SURF, linewidth=2)
    c.errorbar(w[o], range(len(w)), xerr=[w[o] - wl[o], wh[o] - w[o]], fmt='none', ecolor=INK2, capsize=2, elinewidth=1)
    c.set_yticks(range(len(w))); c.set_yticklabels(nm); c.axvline(0, color=INK2, lw=1)
    c.set_title('(c) NEW model, real Pune load: direction 1 (blue = push up, red = push down to raise DR value)')
    d = fig.add_subplot(g[1, 2])
    wl1 = -np.array(L['w1'])   # flip so the sign means "raises DR value" (MaxFraction raises value)
    if wl1[L['names'].index('MaxFraction')] < 0:
        wl1 = -wl1
    o2 = np.argsort(wl1)
    d.barh(range(len(wl1)), wl1[o2], color=[POS if v > 0 else NEG for v in wl1[o2]], height=0.62, edgecolor=SURF, linewidth=2)
    d.set_yticks(range(len(wl1))); d.set_yticklabels([L['names'][i] for i in o2]); d.axvline(0, color=INK2, lw=1)
    d.set_title('(d) OLD model: direction 1\n(battery, solar, wind = exactly 0)')
    fig.tight_layout(); save(fig, 'fig05_active_subspace.png')


# 6 ---------------------------------------------------------------- battery x DR
def fig_battery():
    bi = R['battery_interaction']
    fig, a = plt.subplots(figsize=(7.5, 4.2))
    for i, (flex, vals) in enumerate(bi['by_flex'].items()):
        a.plot(bi['sizes'], np.array(vals) / 1000, marker='o', ms=7, color=C[i], label='AC flexible share %.0f%%' % (float(flex) * 100))
    a.set_xlabel('Battery size (kWh)'); a.set_ylabel('Yearly DR value (Rs thousand)')
    a.set_title('Battery and DR compete: a bigger battery leaves less for DR to save'); a.legend()
    a.set_ylim(bottom=0)
    fig.tight_layout(); save(fig, 'fig06_battery_vs_dr.png')


# 7 ---------------------------------------------------------------- scenarios
def fig_scenarios():
    sc = R['scenarios']; names = list(sc)[::-1]
    v = np.array([sc[n]['DRValue'] for n in names]) / 1000
    fig, a = plt.subplots(figsize=(8, 4.8))
    a.barh(range(len(v)), v, color=[C[0] if n != 'Default (Rule 8A tariff)' else C[1] for n in names], height=0.62, edgecolor=SURF, linewidth=2)
    for i, val in enumerate(v):
        a.text(val + 0.4, i, 'Rs %.1fk' % val, va='center', fontsize=8.5, color=INK2)
    a.set_yticks(range(len(v))); a.set_yticklabels(names); a.set_xlabel('Yearly DR value (Rs thousand)')
    a.set_title('What-if cases (everything else at default)')
    fig.tight_layout(); save(fig, 'fig07_scenarios.png')


# 8 ---------------------------------------------------------------- profitability map
MAP_X, MAP_Y = 'Incentive', 'Rebound'


def _map_point(args):
    ui, ut, rest = args
    u = np.array(rest); u[S.NAMES.index(MAP_X)] = ui; u[S.NAMES.index(MAP_Y)] = ut
    return S.f(u)[0]


def fig_profit_map(n=10, reps=80, seed=7):
    rng = np.random.default_rng(seed)
    gi = (np.arange(n) + 0.5) / n; gt = (np.arange(n) + 0.5) / n
    jobs = [(ui, ut, list(rng.random(S.K))) for ut in gt for ui in gi for _ in range(reps)]
    with Pool() as pool:
        y = np.array(pool.map(_map_point, jobs, chunksize=32))
    P = (y < 0).reshape(n, n, reps).mean(axis=2)
    lo_i, hi_i = S.LO[S.NAMES.index(MAP_X)], S.HI[S.NAMES.index(MAP_X)]
    lo_t, hi_t = S.LO[S.NAMES.index(MAP_Y)], S.HI[S.NAMES.index(MAP_Y)]
    fig, a = plt.subplots(figsize=(7, 5))
    from matplotlib.colors import LinearSegmentedColormap
    cmap = LinearSegmentedColormap.from_list('seq', ['#fcfcfb', '#cde2fb', '#86b6ef', '#3987e5', '#1c5cab', '#0d366b'])
    im = a.imshow(P * 100, origin='lower', aspect='auto', cmap=cmap, vmin=0, vmax=max(10, np.ceil(P.max() * 10) * 10),
                  extent=[lo_i, hi_i, lo_t, hi_t])
    a.grid(False)
    cb = fig.colorbar(im, ax=a); cb.set_label('% of random microgrids where DR LOSES money')
    a.set_xlabel('Incentive paid (Rs per kWh curtailed)'); a.set_ylabel('Rebound (share of cut energy that comes back)')
    a.set_title('Profitability map: high incentive + high rebound = DR can lose money')
    fig.tight_layout(); save(fig, 'fig08_profit_map.png')
    return P.tolist()


if __name__ == '__main__':
    os.makedirs(FIG, exist_ok=True)
    fig_week(); fig_tariffs(); fig_sobol(); fig_morris(); fig_active(); fig_battery(); fig_scenarios()
    P = fig_profit_map()
    json.dump(dict(profit_map=P), open(os.path.join(HERE, '..', 'results', 'profit_map.json'), 'w'))


# 9 ---------------------------------------------------------------- the real load
def fig_real_load():
    p = config.default_params(); x = data.build_inputs(p)
    fit = data.load_home_profile()['fit']
    hour, month = x['hour'], x['month']
    fig, ax = plt.subplots(1, 2, figsize=(12, 4.2))
    for i, (m, lab) in enumerate([(4, 'April (hot)'), (12, 'December (cool)')]):
        sel = month == m
        b = np.array([x['base'][sel & (hour == h)].mean() for h in range(24)])
        c = np.array([x['cool'][sel & (hour == h)].mean() for h in range(24)])
        ls = '-' if i == 0 else '--'
        ax[0].plot(range(24), b + c, color=C[0], ls=ls, label='%s: total' % lab)
        ax[0].plot(range(24), c, color=C[1], ls=ls, label='%s: cooling part' % lab)
    ax[0].set_xticks(range(0, 24, 3)); ax[0].set_xlabel('Hour of day'); ax[0].set_ylabel('kW (150 homes)')
    ax[0].set_title('(a) Average day: morning water-heating peak, night AC'); ax[0].legend(fontsize=8.5, ncol=2, loc='upper left')
    ax[0].set_ylim(0, None)
    eb = np.array([x['base'][month == m].sum() for m in range(1, 13)]) / 1000
    ec = np.array([x['cool'][month == m].sum() for m in range(1, 13)]) / 1000
    mm = np.arange(1, 13)
    ax[1].bar(mm, eb, color=C[0], width=0.62, edgecolor=SURF, linewidth=2, label='Everyday load')
    ax[1].bar(mm, ec, bottom=eb, color=C[1], width=0.62, edgecolor=SURF, linewidth=2, label='Cooling load')
    ax[1].set_xticks(mm); ax[1].set_xticklabels(['J', 'F', 'M', 'A', 'M', 'J', 'J', 'A', 'S', 'O', 'N', 'D'])
    ax[1].set_ylabel('MWh per month'); ax[1].legend(loc='upper right')
    ax[1].set_title('(b) Cooling share by month (fit: Tc = %.1f degC, R$^2$ = %.2f)' % (fit['Tc'], fit['r2']))
    fig.suptitle('Real load: 43 metered Pune homes (Prayas eMARC, 2019), scaled to 150 homes', x=0.01, ha='left', fontweight='bold')
    fig.tight_layout(); save(fig, 'fig09_real_load.png')
