"""figures.py - charts for the paper, from results/twopeaks/*.json. Run: python -m twopeaks.figures"""
import json, os
import numpy as np, pandas as pd
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from . import homes

OUT = os.path.join(homes.ROOT, 'figures', 'twopeaks'); os.makedirs(OUT, exist_ok=True)
INK, INK2, GRID, GREY, BLUE, ORANGE, AQUA = '#0b0b0b', '#52514e', '#e4e3df', '#b9b7b0', '#2a78d6', '#eb6834', '#1baf7a'      # validated palette, fixed order: heater blue, AC orange, both aqua
COL = {'none': GREY, 'AC': ORANGE, 'heater': BLUE, 'AC+heater': AQUA}; LAB = {'none': 'No DR', 'AC': 'AC only', 'heater': 'Water heater only', 'AC+heater': 'Both'}
plt.rcParams.update({'font.family': 'Segoe UI', 'font.size': 10, 'axes.edgecolor': GRID, 'axes.labelcolor': INK2, 'xtick.color': INK2, 'ytick.color': INK2, 'text.color': INK, 'axes.spines.top': False, 'axes.spines.right': False, 'figure.facecolor': 'white', 'axes.grid': True, 'grid.color': GRID, 'axes.axisbelow': True})
load = lambda n: pd.DataFrame(json.load(open(os.path.join(homes.RES, n)))) if os.path.exists(os.path.join(homes.RES, n)) else None


def save(fig, name):
    fig.savefig(os.path.join(OUT, name), dpi=200, bbox_inches='tight'); plt.close(fig); print('saved', name)


def fig_profile():
    fig, ax = plt.subplots(figsize=(7.2, 3.4)); h = np.arange(24)
    for lab, mons, c in (('Summer (April-May)', [4, 5], ORANGE), ('Winter (December-January)', [12, 1], BLUE)):
        y = np.mean([homes.community(yr, seed=s)['L'][np.isin(homes.months(yr), mons)].reshape(-1, 24, 4).mean(2).mean(0) for yr in (2018, 2019) for s in range(3)], 0)
        ax.plot(h, y, color=c, lw=2, label=lab); k = int(y.argmax()); ax.plot(k, y[k], 'o', ms=8, color=c, mec='white', mew=2); ax.annotate('%.0f kW at %d:00' % (y[k], k), (k, y[k]), xytext=(0, 9), textcoords='offset points', ha='right' if k > 20 else 'left', color=INK)
    ax.axvspan(6, 22, color='#f3f2ee', zorder=0); ax.text(14, 3, 'hours whose demand is billed (Maharashtra schedule FY 2023-25)', ha='center', color=INK2, fontsize=8.5)
    ax.set(xlim=(0, 23), ylim=(0, 64), xlabel='Hour of day', ylabel='Average load of 150 homes (kW)'); ax.set_xticks(range(0, 24, 3)); ax.grid(axis='x', visible=False); ax.legend(frameon=False, loc='upper center', ncol=2, bbox_to_anchor=(.5, 1.13)); save(fig, 'fig1_two_peaks.png')


def fig_everyone(R):
    E = R[R.kind == 'everyone']; tar = list(E.tariff.unique()); fig, axs = plt.subplots(1, 2, figsize=(9, 3.6), sharey=True)
    for ax, yr in zip(axs, (2018, 2019)):
        x = E[(E.year == yr) & (E.tariff == 'Maharashtra, all hours billed')]
        for i, mn in enumerate(('none', 'AC', 'heater', 'AC+heater')):
            for j, col in enumerate(('summer', 'winter')):
                v = x[x['mode'] == mn][col]; m = v.mean(); ax.bar(j * 5 + i, m, width=.86, color=COL[mn], label=LAB[mn] if j == 0 else None); ax.plot([j * 5 + i] * 2, [v.min(), v.max()], color=INK, lw=1); ax.text(j * 5 + i, v.max() + 1, '%.0f' % m, ha='center', fontsize=9)
        ax.set_xticks([1.5, 6.5]); ax.set_xticklabels(['Summer peak', 'Winter peak']); ax.grid(axis='x', visible=False); ax.set_title(str(yr), loc='left', fontsize=11)
    axs[0].set_ylabel('Highest 15-minute load (kW)'); axs[0].legend(frameon=False, ncol=4, loc='upper left', bbox_to_anchor=(0, 1.24)); save(fig, 'fig2_each_peak.png')


def fig_unseen(U):
    fig, axs = plt.subplots(1, 2, figsize=(11, 3.8)); ax = axs[0]; k = [('promise', 'Promised when\nplanning'), ('plan2019_milpmix_foresight', 'Same homes, next\nyear, future known'), ('test2019_milpmix_foresight', 'Unseen homes,\nfuture known'), ('test2019_milpmix_real', 'Unseen homes,\nreal control')]
    for i, (c, l) in enumerate(k): v = U[c] / 1000; ax.plot(np.full(len(v), i) + np.random.default_rng(0).uniform(-.12, .12, len(v)), v, 'o', ms=4, color=BLUE, alpha=.45, mec='none'); ax.plot([i - .28, i + .28], [v.median()] * 2, color=INK, lw=2); ax.text(i + .31, v.median(), '%.0f' % v.median(), va='center', fontsize=9)
    ax.axhline(0, color=INK2, lw=.8); ax.set_xticks(range(len(k))); ax.set_xticklabels([l for _, l in k], fontsize=8.5); ax.set_ylabel("Saving after all costs ('000 Rs a year)"); ax.set_title('Money', loc='left', fontsize=11); ax.grid(axis='x', visible=False)
    ax = axs[1]
    for i, (a, l) in enumerate((('ac', 'AC only'), ('wh', 'Water heater only'), ('both', 'Both'))):
        for j, (s, t) in enumerate((('fore', 'future known'), ('real', 'real control'))):
            v = U[f'test2019_{a}_{s}_cut']; c = (ORANGE, BLUE, AQUA)[i]; ax.plot([j * 4 + i] * 2, [v.quantile(.05), v.quantile(.95)], color=c, lw=2); ax.plot(j * 4 + i, v.median(), 'o', ms=9, color=c, mec='white', mew=2, label=l if j == 0 else None); ax.text(j * 4 + i + .18, v.median() + .9, '%.1f' % v.median(), va='center', fontsize=9)
    ax.axhline(0, color=INK2, lw=.8); ax.set_xticks([1, 5]); ax.set_xticklabels(['Future known', 'Real control']); ax.set_ylabel('Cut in yearly billed peak (kW)'); ax.set_title('Peak, unseen homes 2019, everybody enrolled', loc='left', fontsize=11); ax.grid(axis='x', visible=False); ax.legend(frameon=False, fontsize=9); fig.tight_layout(); save(fig, 'fig3_unseen_homes.png')


def fig_inputs(I):
    from .run_inputs import IN
    from scipy.stats import spearmanr
    names = [n for n, _, _ in IN]; nice = {'DemandCharge': 'Demand charge', 'CapCost': 'Connection cost per kW', 'Ratchet': 'Yearly 75% rule', 'PeakMult': 'Evening price', 'SolarRebate': 'Solar-hours rebate', 'CapexAC': 'AC controller price', 'CapexWH': 'Heater timer price', 'CapexBat': 'Battery price', 'ac_mult': 'Number of ACs', 'wh_mult': 'Number of heaters', 'CutShare': 'AC use cut per event', 'EventBlocks': 'Event length', 'EventsPerDay': 'Events per day', 'Rebound': 'AC use that comes back', 'CallCost': 'Cost per AC request', 'MoveCost': 'Payment for moved heating', 'MovableWH': 'Heating that can move', 'PV_kWp': 'Solar size', 'AllHours': 'Night demand billed', 'Normal': 'Energy price'}
    fig, axs = plt.subplots(1, 3, figsize=(11, 4.6), sharey=True); rho = {k: [spearmanr(I[n], I[k])[0] for n in names] for k in ('share_ac', 'share_wh', 'E')}; order = np.argsort(np.max(np.abs(list(rho.values())), 0))
    for ax, (k, t, c) in zip(axs, (('share_ac', 'AC homes enrolled', ORANGE), ('share_wh', 'Heater homes enrolled', BLUE), ('E', 'Battery size', AQUA))):
        ax.barh(range(len(names)), np.array(rho[k])[order], color=c, height=.7); ax.axvline(0, color=INK2, lw=.8); ax.set_title(t, loc='left', fontsize=11); ax.set_xlim(-.8, .8); ax.grid(axis='y', visible=False)
    axs[0].set_yticks(range(len(names))); axs[0].set_yticklabels([nice[names[i]] for i in order]); axs[1].set_xlabel('Rank correlation with the best mix (right = more of it)'); fig.tight_layout(); save(fig, 'fig4_inputs.png')


if __name__ == '__main__':
    fig_profile(); R, U, I = load('design.json'), load('unseen.json'), load('inputs.json')
    if R is not None: fig_everyone(R)
    if U is not None: fig_unseen(U)
    if I is not None: fig_inputs(I)
