"""Which inputs change the best mix? Reads results/twopeaks/inputs.json. Run: python -m twopeaks.summary_inputs"""
import json, os
import numpy as np, pandas as pd
from scipy.stats import spearmanr
from . import homes
from .run_inputs import IN


def main():
    I = pd.DataFrame(json.load(open(os.path.join(homes.RES, 'inputs.json')))); names = [n for n, _, _ in IN]; n = len(I)
    I['allh'] = I.AllHours > .5
    for c in ('ac', 'wh', 'acwh', 'all'): I['s_' + c] = I.none - I[c]
    print(n, 'input sets'); print('AC enrolled in best mix: %.0f%% ; heaters: %.0f%% ; battery: %.0f%%' % (100 * (I.n_ac > 0).mean(), 100 * (I.n_wh > 0).mean(), 100 * (I.E > .5).mean()))
    print('median shares when used: AC %.2f heater %.2f battery %.0f kWh' % (I.share_ac[I.n_ac > 0].median(), I.share_wh[I.n_wh > 0].median(), I.E[I.E > .5].median()))
    print('saving of best mix: median Rs %.0f (%.2f%% of cost), 90th pct %.2f%%' % (I.s_all.median(), 100 * (I.s_all / I.none).median(), 100 * (I.s_all / I.none).quantile(.9)))
    print('AC alone worth something: %.0f%% ; heaters alone: %.0f%% ; AC+heater better than the sum of the two alone: %.0f%%' % (100 * (I.s_ac > 100).mean(), 100 * (I.s_wh > 100).mean(), 100 * (I.s_acwh > I.s_ac + I.s_wh + 50).mean()))
    print('AC chosen only when heaters are also available (AC alone worth < Rs 100 but in the mix): %.0f%%' % (100 * ((I.s_ac < 100) & (I.n_ac > 0)).mean()))
    d = I.s_acwh - I.s_ac - I.s_wh; print('interaction (both minus sum): median Rs %.0f, 5-95%% [%.0f, %.0f]; positive %.0f%%, negative %.0f%%' % (d.median(), d.quantile(.05), d.quantile(.95), 100 * (d > 50).mean(), 100 * (d < -50).mean()))
    for k in ('share_ac', 'share_wh', 'E', 's_all'):
        r = sorted(((spearmanr(I[x], I[k])[0], spearmanr(I[x], I[k])[1], x) for x in names), key=lambda t: -abs(t[0]))[:6]; print('%-9s' % k, ', '.join('%s %+.2f%s' % (x, a, '*' if p < .01 else '') for a, p, x in r))
    for col in ('allh', 'method', 'year'): print(I.groupby(col)[['share_ac', 'share_wh', 'E', 's_all']].median().round(2))


if __name__ == '__main__': main()
