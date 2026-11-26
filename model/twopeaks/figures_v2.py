"""figures_v2.py - version 1 against version 2 on the same 24 splits. Run: python -m twopeaks.figures_v2"""
import json, os, sys
import numpy as np, pandas as pd
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from . import homes
from .figures import OUT, INK, INK2, GRID, GREY, BLUE, ORANGE, AQUA, save


NAME = sys.argv[1] if len(sys.argv) > 1 else 'unseen_v2'                        # e.g. unseen_v2_floor


def main():
    U = pd.DataFrame(json.load(open(os.path.join(homes.RES, NAME + '.json')))); rng = np.random.default_rng(1)
    fig, axs = plt.subplots(1, 2, figsize=(11, 4.2), gridspec_kw=dict(width_ratios=[1.35, 1]))
    ax = axs[0]; rows = [('v1_promise', 'v2_promise', 'Promised\nwhen planning'), ('plan_v1_net_second', 'plan_v2_net_second', 'Same homes,\nnext year'), ('test_v1_net_second', 'test_v2_net_second', 'Unseen homes,\nnext year'), (None, 'test_v2_net20', 'Unseen homes,\nwinter 2020*')]
    for i, (a, b, lab) in enumerate(rows):
        for j, (c, col, nm) in enumerate(((a, GREY, 'Version 1'), (b, BLUE, 'Version 2'))):
            if c is None: continue
            v = U[c] / 1000; x = i + (j - .5) * .34; ax.plot(x + rng.uniform(-.08, .08, len(v)), v, 'o', ms=3.5, color=col, alpha=.55, mec='none'); ax.plot([x - .13, x + .13], [v.median()] * 2, color=INK if j else INK2, lw=2.2, label=nm if i == 1 else None)
            ax.text(x, v.quantile(.98) + 6, '%.0f' % v.median(), ha='center', fontsize=9, color=INK)
    ax.axhline(0, color=INK2, lw=.8); ax.set_xticks(range(len(rows))); ax.set_xticklabels([r[2] for r in rows], fontsize=9); ax.set_ylabel("Saving after all costs ('000 Rs a year)"); ax.grid(axis='x', visible=False); ax.legend(frameon=False, loc='upper right'); ax.set_title('Money, real control from the second year', loc='left', fontsize=11)
    ax.text(0, -.2, '* 1 Jan - 22 Mar 2020 only, version 2', transform=ax.transAxes, fontsize=8, color=INK2)
    ax = axs[1]
    for i, (a, l, c) in enumerate((('ac', 'AC only', ORANGE), ('wh', 'Water heater only', BLUE), ('both', 'Both', AQUA))):
        v = U[f'test_{a}_cut19']; ax.plot([i, i], [v.quantile(.05), v.quantile(.95)], color=c, lw=2); ax.plot(i, v.median(), 'o', ms=10, color=c, mec='white', mew=2); ax.text(i + .12, v.median() + .8, '%.1f' % v.median(), fontsize=9)
    v = U['test_oldboth_cut19']; ax.plot(3, v.median(), 'o', ms=9, color=GREY, mec='white', mew=2); ax.plot([3, 3], [v.quantile(.05), v.quantile(.95)], color=GREY, lw=2); ax.text(3.12, v.median() + .8, '%.1f' % v.median(), fontsize=9)
    ax.set_xticks(range(4)); ax.set_xticklabels(['AC only', 'Water\nheater only', 'Both', 'Both,\nversion 1'], fontsize=9); ax.set_ylabel('Cut in yearly billed peak (kW)'); ax.axhline(0, color=INK2, lw=.8); ax.grid(axis='x', visible=False)
    ax.set_title('Peak, unseen homes 2019, everybody enrolled', loc='left', fontsize=11); fig.tight_layout(); save(fig, 'fig5_version2.png' if NAME == 'unseen_v2' else 'fig5_%s.png' % NAME)


if __name__ == '__main__': main()
