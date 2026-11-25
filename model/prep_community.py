"""
prep_community.py - builds the REAL community load used by the model.

Steps
 1. Take every whole-house ('Mainline') eMARC meter in Pune city for 2019 (43 homes:
    13 basic, 16 with water heaters, 14 with air-conditioners).
 2. For every hour of 2019, average the homes that reported. If fewer than 10 homes
    reported (103 of 8760 hours) or the hour is missing (24 hours), fill it with the
    average of the same hour on the same kind of day (weekday/weekend) within +-7 days.
 3. Split the average home's load into a COOLING part and an EVERYDAY part with a
    degree-hour regression against real Pune temperature (PVGIS ERA5 2019):
        load(t) = a[hour, weekday/weekend] + b[hour] * max(T(t) - Tc, 0)
    Tc is chosen by grid search (best fit). cooling(t) = b[hour] * max(T - Tc, 0),
    everyday(t) = load(t) - cooling(t). So at the real temperature the two parts add
    up exactly to the measured load.
Output: ../data/pune2019_home_profile.csv and ../data/pune2019_cooling_fit.json
Run once after prep_emarc.py:  python prep_community.py
"""
import json
import os
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, '..', 'data')
MIN_HOMES = 10


def ist_temperature(path):
    rows = json.load(open(path, encoding='utf-8'))['outputs']['hourly']
    return np.roll(np.array([r['T2m'] for r in rows], float)[:8760], 6)   # UTC hh:30 -> IST hh+6:00


def main():
    h = pd.read_csv(os.path.join(DATA, 'emarc', 'mainline_hourly.csv'), parse_dates=['date'])
    p = h[(h.Region == 'Pune city') & (h.date.dt.year == 2019) & (h.Deploymenttype == 'Mainline')]
    homes = p.groupby('Householdtype').deploymentid.nunique().to_dict()
    g = p.groupby(['date', 'hour']).agg(kw=('kw', 'mean'), n=('kw', 'size')).reset_index()
    idx = pd.date_range('2019-01-01', periods=8760, freq='h')
    g['ts'] = g.date + pd.to_timedelta(g.hour, unit='h')
    s = g.set_index('ts').reindex(idx)
    bad = s.n.isna() | (s.n < MIN_HOMES)
    y = s.kw.values.copy()
    weekend = idx.dayofweek >= 5
    for t in np.nonzero(bad.values)[0]:
        cand = [t + 24 * k for k in range(-7, 8) if k != 0 and 0 <= t + 24 * k < 8760]
        cand = [c for c in cand if not bad.values[c] and weekend[c] == weekend[t]]
        y[t] = np.mean(y[cand])
    T = ist_temperature(os.path.join(DATA, 'pvgis_pune_2019.json'))
    hr = idx.hour.values; wk = weekend.astype(int)
    ok = ~bad.values
    best = None
    for Tc in np.arange(18.0, 30.01, 0.5):
        X = np.zeros((8760, 72)); X[np.arange(8760), hr + 24 * wk] = 1
        X[np.arange(8760), 48 + hr] = np.maximum(T - Tc, 0)
        b, *_ = np.linalg.lstsq(X[ok], y[ok], rcond=None)
        r2 = 1 - np.var(y[ok] - X[ok] @ b) / np.var(y[ok])
        if best is None or r2 > best[0]:
            best = (r2, Tc, b)
    r2, Tc, b = best
    slope = np.clip(b[48:], 0, None)                       # cooling cannot be negative
    cool = slope[hr] * np.maximum(T - Tc, 0)
    cool = np.minimum(cool, 0.9 * y)                       # never more than 90% of the measured load
    out = pd.DataFrame(dict(ts=idx, kw_per_home=y, cooling_kw_per_home=cool, everyday_kw_per_home=y - cool,
                            homes_reporting=s.n.fillna(0).astype(int).values, filled=bad.values, temp=T))
    out.to_csv(os.path.join(DATA, 'pune2019_home_profile.csv'), index=False)
    fit = dict(Tc=float(Tc), r2=float(r2), slope_kw_per_home_per_degC=slope.tolist(), homes=homes,
               filled_hours=int(bad.sum()), cooling_share=float(cool.sum() / y.sum()),
               mean_kw_per_home=float(y.mean()), peak_kw_per_home=float(y.max()),
               source='Prayas eMARC doi:10.7910/DVN/YJ5SP1 (CC0); weather PVGIS v5.3 ERA5 Pune 2019')
    json.dump(fit, open(os.path.join(DATA, 'pune2019_cooling_fit.json'), 'w'), indent=1)
    print(json.dumps({k: v for k, v in fit.items() if k != 'slope_kw_per_home_per_degC'}, indent=1))


if __name__ == '__main__':
    main()
