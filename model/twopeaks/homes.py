"""
homes.py - real Pune homes (Prayas eMARC, 15-minute meters) -> a 150-home community.

  load_cube(year)           every Pune-city home as (home, day, 96) kW, plus its AC and water-heater part (two estimates)
  community(year, ...)      adds homes up to 150; copies of a home use other weeks so their spikes do not line up
  weather(year)             PVGIS ERA5 Pune, hourly -> 15 min, Indian time
Estimates of appliance use ('A' thresholds, 'B' local baseline / temperature fit) are NOT measurements.
"""
import json, os, warnings
import numpy as np
warnings.filterwarnings('ignore', message='All-NaN')

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..', '..'); DATA = os.path.join(ROOT, 'data'); RES = os.path.join(ROOT, 'results', 'twopeaks')
Q = 96
_c = {}


def weather(year):
    k = ('w', year)
    if k not in _c:
        rows = json.load(open(os.path.join(DATA, f'pvgis_pune_{year}.json'), encoding='utf8'))['outputs']['hourly'][:8760]
        up = lambda key, s=1.0: np.interp(np.arange(8760 * 4) / 4 - .125, np.arange(8760) + .375, np.roll(np.array([r[key] for r in rows], float), 6) * s)   # hh:30 UTC = hh+6 IST
        _c[k] = dict(pv=np.clip(up('P', .001), 0, None).reshape(365, Q), temp=up('T2m').reshape(365, Q))
    return _c[k]


def _build(year):
    import pandas as pd
    D = os.path.join(DATA, 'emarc'); info = pd.read_csv(os.path.join(D, 'household_info.tab'), sep='\t')
    ids = info[(info.Deploymenttype == 'Mainline') & (info.Region == 'Pune city')].set_index('deploymentid').Householdtype
    parts = []
    for ch in pd.read_csv(os.path.join(D, 'load_blocks.csv'), encoding='utf-8-sig', names=['d', 'b', 'date', 'kw'], header=0, chunksize=2_000_000):      # chunks: keeps memory small
        ch = ch[ch.d.isin(ids.index) & ch.date.str.endswith(str(year))]
        if len(ch): parts.append(ch)
    df = pd.concat(parts); day = (pd.to_datetime(df.date, format='%m/%d/%Y') - pd.Timestamp(year, 1, 1)).dt.days.values
    homes = sorted(df.d.unique()); pos = {h: i for i, h in enumerate(homes)}
    L = np.full((len(homes), 365, Q), np.nan, np.float32); L[df.d.map(pos).values, day, df.b.values] = df.kw.values
    typ = np.array([{'Basic': 0, 'Water Heaters but no AC': 1, 'With Air Conditioners': 2}[ids[h]] for h in homes]); w = weather(year); mon = months(year)
    out = dict(L=L, typ=typ, homes=np.array(homes))
    med = np.nanmedian(L, axis=1, keepdims=True); tod = np.arange(Q); morn = (tod >= 16) & (tod < 48)                                                    # 4 am - noon
    # --- method A: thresholds
    G = np.where(morn & (L - med > 1.0), L - med, 0)
    cold = np.nanmedian(L[:, np.isin(mon, [12, 1])], axis=1, keepdims=True); hot = np.isin(mon, [3, 4, 5, 6])[None, :, None]
    A = np.where(hot & (L - cold > .5), L - cold, 0); out['GA'], out['AA'] = G, A
    # --- method B: heater = jump above the home's own 2-hour surroundings; AC = fit on temperature
    flat = L.reshape(len(homes), -1); pad = np.pad(flat, ((0, 0), (8, 8)), constant_values=np.nan); win = np.lib.stride_tricks.sliding_window_view(pad, 17, axis=1)
    loc = np.stack([np.nanpercentile(win[i], 30, axis=1) for i in range(len(homes))]).reshape(L.shape)
    out['GB'] = np.where(morn & (L - loc > .8), L - loc, 0)
    cdd = np.maximum(w['temp'] - 23.0, 0); B = np.zeros_like(L)
    for i in range(len(homes)):
        if typ[i] != 2: continue
        for b in range(Q):
            s = np.r_[[x % Q for x in range(b - 2, b + 3)]]; y = L[i][:, s].ravel(); x = cdd[:, s].ravel(); ok = ~np.isnan(y)
            if ok.sum() > 100: sl = np.cov(x[ok], y[ok])[0, 1] / max(x[ok].var(), 1e-6); B[i, :, b] = np.clip(sl, 0, None) * cdd[:, b]
        B[i] = np.minimum(B[i], .9 * np.nan_to_num(L[i]))
    out['AB'] = B
    for k in ('GA', 'GB'): out[k][typ == 0] = 0                        # homes without a heater / AC
    for k in ('AA', 'AB'): out[k][typ != 2] = 0
    for k in ('GA', 'GB', 'AA', 'AB'): out[k] = np.where(np.isnan(L), 0, out[k]).astype(np.float32)
    return out


def months(year):
    return (np.datetime64(f'{year}-01-01') + np.arange(365)).astype('datetime64[M]').astype(int) % 12 + 1


def load_cube(year):
    k = ('c', year)
    if k not in _c:
        f = os.path.join(DATA, 'emarc', f'cube_pune_{year}.npz')
        if not os.path.exists(f): np.savez_compressed(f, **_build(year))
        z = np.load(f, allow_pickle=True); _c[k] = {n: z[n] for n in z.files}
    return _c[k]


def community(year, method='A', homes=None, N=150, seed=0):
    """homes: row numbers to use (default all). Copies of a home use one of its 4 most similar-temperature days within +-3 weeks (same weekday/weekend type),
    so heat waves still hit everyone together but copied 15-minute spikes do not line up. Returns load, AC part, heater part (365,96) in kW and the number of AC and heater homes."""
    c = load_cube(year); H = np.arange(len(c['typ'])) if homes is None else np.asarray(homes); rng = np.random.default_rng(seed)
    pick = np.r_[np.tile(H, N // len(H)), rng.permutation(H)[:N % len(H)]]; first = np.arange(N) < len(H)
    ok = ~np.isnan(c['L']).any(2); T = weather(year)['temp'].mean(1); wk = np.is_busday(np.datetime64(f'{year}-01-01') + np.arange(365))
    near = [sorted([k for k in range(max(0, d - 21), min(365, d + 22)) if k != d and wk[k] == wk[d]], key=lambda k: abs(T[k] - T[d])) for d in range(365)]
    L, A, G = np.zeros((365, Q)), np.zeros((365, Q)), np.zeros((365, Q)); cnt = np.zeros(365); nac = nwh = 0
    for j, h in enumerate(pick):
        src = np.full(365, -1); r = rng.random(365)
        for d in range(365):
            if first[j] and ok[h, d]: src[d] = d; continue
            cand = [k for k in near[d] if ok[h, k]][:4]
            if cand: src[d] = cand[int(r[d] * len(cand))]
        u = src >= 0; L[u] += c['L'][h, src[u]]; A[u] += c['A' + method][h, src[u]]; G[u] += c['G' + method][h, src[u]]; cnt += u; nac += c['typ'][h] == 2; nwh += c['typ'][h] >= 1
    s = (N / np.maximum(cnt, 1))[:, None]
    return dict(L=L * s, A=A * s, G=G * s, n_ac=int(nac), n_wh=int(nwh), year=year, month=months(year), covered=float(cnt.min() / N), **weather(year))


if __name__ == '__main__':
    for y in (2018, 2019):
        c = load_cube(y); ok = ~np.isnan(c['L']).any(2); print(y, 'homes', len(c['typ']), 'basic/heater/AC', np.bincount(c['typ'], minlength=3), 'complete home-days %.0f%%' % (100 * ok.mean()))
        for m in 'AB':
            for nm, mask in (('heater homes', c['typ'] >= 1), ('AC homes', c['typ'] == 2)):
                print('  method', m, nm, 'share of their energy: heater %.3f AC %.3f' % (c['G' + m][mask].sum() / np.nansum(c['L'][mask]), c['A' + m][mask].sum() / np.nansum(c['L'][mask])))
        for sd in range(3):
            x = community(y, seed=sd); p = x['L'].max(1); su, wi = np.isin(x['month'], [3, 4, 5, 6]), np.isin(x['month'], [11, 12, 1, 2]); h = x['L'].reshape(365, 24, 4).mean(2).max(1)
            print('  seed', sd, 'kWh/yr %.0f' % (x['L'].sum() / 4), '15-min peak summer %.1f winter %.1f | hourly summer %.1f winter %.1f' % (p[su].max(), p[wi].max(), h[su].max(), h[wi].max()), 'AC homes', x['n_ac'], 'heater homes', x['n_wh'], 'min coverage %.2f' % x['covered'])
