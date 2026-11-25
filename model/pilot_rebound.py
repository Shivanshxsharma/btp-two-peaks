"""Quick pilot: power cuts as natural experiments. How much of the electricity lost in a cut comes back afterwards?
Uses eMARC 15-min whole-home meters. A 'cut' = a run of near-zero or missing blocks while the home was using power just before.
Compare with the same home, same clock time, nearby days (+-14 d) without a cut. Placebo = same test at random no-cut times.
Run: python pilot_rebound.py"""
import json, os
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, '..', 'data', 'emarc')
Z = 0.002; PRE = 4; POST = 16; NB = 14


def load():
    info = pd.read_csv(os.path.join(D, 'household_info.tab'), sep='\t')
    df = pd.read_csv(os.path.join(D, 'load_blocks.csv'), encoding='utf-8-sig'); df.columns = ['d', 'b', 'date', 'kw']
    df = df.merge(info, left_on='d', right_on='deploymentid'); df = df[df.Deploymenttype == 'Mainline']
    df['t'] = (pd.to_datetime(df.date, format='%m/%d/%Y') - pd.Timestamp('2018-01-01')).dt.days * 96 + df.b
    return df


def runs(off):
    d = np.diff(np.r_[0, off.astype(int), 0]); return np.where(d == 1)[0], np.where(d == -1)[0]


def home_events(y):
    off = np.isnan(y) | (y < Z); s, e = runs(off); ev = []
    for a, b in zip(s, e):
        n = b - a
        if n < 2 or n > 24 or a < PRE + 96 or b + POST + 96 > len(y): continue
        if off[a - PRE:a].any() or off[b:b + POST].any(): continue          # power on just before and for 4 h after
        ev.append((a, b))
    return off, ev


def measure(y, off, a, b):
    """counterfactual: same clock time on nearby days with power on throughout the window"""
    w0, w1 = a - PRE, b + POST; C = []
    for k in range(-NB, NB + 1):
        if k == 0: continue
        i, j = w0 + 96 * k, w1 + 96 * k
        if i < 0 or j > len(y) or off[i:j].any(): continue
        C.append(y[i:j])
    if len(C) < 5: return None
    C = np.mean(C, axis=0); obs = y[w0:w1].copy(); n = b - a
    adj = obs[:PRE].mean() / max(C[:PRE].mean(), 1e-6); adj = np.clip(adj, 0.33, 3)
    return dict(n=n, lost=C[PRE:PRE + n].sum() * .25, lost_adj=adj * C[PRE:PRE + n].sum() * .25, post=((obs - C)[PRE + n:] * .25), pre=(obs - C)[:PRE].mean(), cpost=C[PRE + n:] * .25)


def main():
    df = load(); rng = np.random.default_rng(1); out = []
    for d, g in df.groupby('d'):
        y = np.full(96 * 915, np.nan); y[g.t.values] = g.kw.values; off, ev = home_events(y)
        on = np.where(~off)[0]
        for tag, E in (('cut', ev), ('placebo', [(int(rng.choice(on)), None) for _ in range(min(3 * len(ev), 900))])):
            for a, b in E:
                if b is None:                                   # placebo: pretend a 1-h cut at a time when power stayed on
                    b = a + 4
                    if a < PRE + 96 or b + POST + 96 > len(y) or off[a - PRE:b + POST].any(): continue
                m = measure(y, off, a, b)
                if m: out.append(dict(home=d, region=g.Region.iloc[0], typ=g.Householdtype.iloc[0], tag=tag, n=m['n'], month=(pd.Timestamp('2018-01-01') + pd.Timedelta(minutes=15 * int(a))).month, hour=(a % 96) // 4,
                                      lost=m['lost'], lost_adj=m['lost_adj'], pre=m['pre'], p1=m['post'][:4].sum(), p2=m['post'][:8].sum(), p4=m['post'].sum(), p_15=m['post'][0] * 4))
    r = pd.DataFrame(out); r.to_csv(os.path.join(HERE, '..', 'results', 'pilot_rebound.csv'), index=False)
    print(r.groupby(['tag', 'region']).agg(events=('home', 'size'), homes=('home', 'nunique'), lost=('lost', 'sum'), p1=('p1', 'sum'), p2=('p2', 'sum'), p4=('p4', 'sum'), pre=('pre', 'mean')).round(2))
    def boot(x, k):
        H = x.home.unique(); gb = {h: (z.lost.sum(), z[k].sum()) for h, z in x.groupby('home')}; R = []
        for _ in range(1000):
            s = rng.choice(H, len(H)); L = sum(gb[h][0] for h in s); R.append(sum(gb[h][1] for h in s) / L if L > 0 else np.nan)
        return np.nanpercentile(R, [5, 95]).round(2).tolist()
    for name, q in (('all', r.tag == 'cut'), ('placebo', r.tag == 'placebo'), ('Pune city', (r.tag == 'cut') & (r.region == 'Pune city')), ('UP', (r.tag == 'cut') & r.region.isin(['Gonda', 'Kanpur rural'])), ('AC homes', (r.tag == 'cut') & (r.typ == 'With Air Conditioners')),
                    ('30-60 min', (r.tag == 'cut') & (r.n <= 4)), ('1-2 h', (r.tag == 'cut') & (r.n > 4) & (r.n <= 8)), ('2-6 h', (r.tag == 'cut') & (r.n > 8)),
                    ('summer Apr-Jun', (r.tag == 'cut') & r.month.isin([4, 5, 6])), ('winter Nov-Feb', (r.tag == 'cut') & r.month.isin([11, 12, 1, 2]))):
        x = r[q]
        if len(x): print('%-16s events %5d homes %3d  recovered share of lost energy in 1h %.2f %s  2h %.2f %s  4h %.2f %s' % (name, len(x), x.home.nunique(), x.p1.sum() / x.lost.sum(), boot(x, 'p1'), x.p2.sum() / x.lost.sum(), boot(x, 'p2'), x.p4.sum() / x.lost.sum(), boot(x, 'p4')))


if __name__ == '__main__': main()
