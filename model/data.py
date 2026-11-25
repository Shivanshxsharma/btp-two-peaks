"""
data.py - builds the hourly inputs (8760 hours) for the model.

Two load sources (params['site']['LoadSource']):

 'pune2019'  (default, REAL)  A 150-home residential community in Pune built from
             measured whole-house meters: Prayas eMARC, Pune city, 2019, 43 homes
             (doi:10.7910/DVN/YJ5SP1, CC0). The average home's load is split into a
             cooling part and an everyday part by a degree-hour regression against
             real Pune temperature (see prep_community.py). Weather: PVGIS v5.3 ERA5,
             Pune (18.52 N, 73.86 E), 2019 - same place and year as the load.

 'delhi_modelled'  The earlier version: Delhi 2023 weather (PVGIS ERA5) with a load
             MODELLED from temperature. Kept for comparison.

PVGIS gives UTC times at hh:30, which is hh:00 Indian Standard Time (UTC+5:30), so
weather series are shifted by 6 hours.
"""
import json
import os
import datetime as dt
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, '..', 'data')
SOURCES = {
    'pune2019': dict(weather='pvgis_pune_2019.json', year=2019),
    'delhi_modelled': dict(weather='pvgis_delhi_2023.json', year=2023),
}

# Daily shape of the non-cooling load for the modelled Delhi case (old model's profile, mean 1)
_OLD_LOAD = np.array([31.83, 31.40, 31.17, 31.00, 31.17, 32.10, 32.97, 34.10, 37.53, 38.33,
                      40.03, 41.17, 39.67, 41.70, 42.10, 41.67, 40.70, 40.07, 38.63, 36.40,
                      34.10, 32.80, 32.50, 32.00])
BASE_SHAPE = _OLD_LOAD / _OLD_LOAD.mean()
OCCUPANCY = 0.6 + 0.4 * (BASE_SHAPE - BASE_SHAPE.min()) / (BASE_SHAPE.max() - BASE_SHAPE.min())

_cache = {}


def load_weather(source='pune2019'):
    """dict of 8760-long arrays in IST: pv_per_kwp (kW/kWp), temp (degC), wind10 (m/s)."""
    key = 'w_' + source
    if key not in _cache:
        with open(os.path.join(DATA, SOURCES[source]['weather']), encoding='utf-8') as f:
            rows = json.load(f)['outputs']['hourly']
        pv = np.array([r['P'] for r in rows], float)[:8760] / 1000.0
        t = np.array([r['T2m'] for r in rows], float)[:8760]
        ws = np.array([r['WS10m'] for r in rows], float)[:8760]
        _cache[key] = dict(pv_per_kwp=np.roll(pv, 6), temp=np.roll(t, 6), wind10=np.roll(ws, 6))
    return _cache[key]


def load_home_profile():
    """Measured average-home load for Pune 2019 and its cooling fit (built by prep_community.py)."""
    if 'home' not in _cache:
        import csv
        with open(os.path.join(DATA, 'pune2019_home_profile.csv'), encoding='utf-8') as f:
            rows = list(csv.DictReader(f))
        prof = dict(total=np.array([float(r['kw_per_home']) for r in rows]),
                    cool=np.array([float(r['cooling_kw_per_home']) for r in rows]),
                    temp=np.array([float(r['temp']) for r in rows]))
        prof['fit'] = json.load(open(os.path.join(DATA, 'pune2019_cooling_fit.json'), encoding='utf-8'))
        _cache['home'] = prof
    return _cache['home']


def calendar(n_hours=8760, year=2019):
    start = dt.datetime(year, 1, 1)
    hour = np.arange(n_hours) % 24
    day = np.arange(n_hours) // 24
    weekday = np.array([(start + dt.timedelta(days=int(d))).weekday() for d in range(n_hours // 24)])
    month = np.array([(start + dt.timedelta(days=int(d))).month for d in range(n_hours // 24)])
    return hour, day, weekday[day], month[day]


def wind_power(wind10, rated_kw, hub_factor):
    """Simple turbine power curve: cut-in 3 m/s, rated at 12 m/s, cut-out 25 m/s."""
    v = wind10 * hub_factor
    p = np.where(v < 3, 0.0, rated_kw * (v**3 - 27.0) / (12.0**3 - 27.0))
    p = np.where(v >= 12, rated_kw, p)
    p = np.where(v >= 25, 0.0, p)
    return p


def tariff(params, hour):
    """Hourly grid price (Rs/kWh) from the chosen tariff rule."""
    g = params['grid']
    n = g['NormalRate']
    price = np.full(hour.shape, n, float)
    if g['Tariff'] == 'rule8a':
        s0, s1 = g['SolarHours']; p0, p1 = g['PeakHours']
        price[(hour >= s0) & (hour < s1)] = n * (1 - g['SolarRebate'])
        price[(hour >= p0) & (hour < p1)] = n * g['PeakMultiplier']
    elif g['Tariff'] == 'delhi_legacy':
        # DERC-style legacy ToD: peak 14-17 & 22-01 at +20%, off-peak 04-10 at -20% (verify against current DERC order)
        peak = ((hour >= 14) & (hour < 17)) | (hour >= 22) | (hour < 1)
        off = (hour >= 4) & (hour < 10)
        price[peak] = n * g['PeakMultiplier']
        price[off] = n * (1 - g['SolarRebate'])
    elif g['Tariff'] != 'flat':
        raise ValueError('unknown tariff ' + str(g['Tariff']))
    return price


def _load_pune(params, hour):
    s = params['site']
    prof = load_home_profile()
    fit = prof['fit']
    slope = np.array(fit['slope_kw_per_home_per_degC'])[hour]
    T = prof['temp']
    # extra cooling if the weather were TempOffset degC hotter (exact measured load when offset = 0)
    extra = slope * (np.maximum(T + s['TempOffset'] - fit['Tc'], 0) - np.maximum(T - fit['Tc'], 0))
    cool = s['Homes'] * np.maximum(prof['cool'] + extra, 0.0)
    everyday = s['Homes'] * (prof['total'] - prof['cool'])
    return everyday, cool, T + s['TempOffset']


def _load_delhi_modelled(params, hour, weekday, temp):
    s = params['site']
    day_factor = np.where(weekday == 6, s['SundayFactor'], np.where(weekday == 5, s['SaturdayFactor'], 1.0))
    base = s['BaseKW'] * BASE_SHAPE[hour] * day_factor
    cool = s['CoolCoefKW'] * np.maximum(temp - s['Tcomfort'], 0.0) ** s['CoolExp'] * OCCUPANCY[hour] * day_factor
    heat = s['HeatCoefKW'] * np.maximum(14.0 - temp, 0.0)
    return base + heat, cool


def build_inputs(params):
    """Everything the simulator needs, as 8760-long arrays."""
    src = params['site']['LoadSource']
    w = load_weather(src)
    gen = params['gen']
    hour, day, weekday, month = calendar(year=SOURCES[src]['year'])
    if src == 'pune2019':
        base, cool, temp = _load_pune(params, hour)
    else:
        temp = w['temp'] + params['site']['TempOffset']
        base, cool = _load_delhi_modelled(params, hour, weekday, temp)
    return dict(
        hour=hour, day=day, month=month, temp=temp,
        base=base,                 # everyday (non-cooling) load
        cool=cool,                 # cooling load (the curtailable part lives here)
        pv=gen['PV_kWp'] * w['pv_per_kwp'],
        wind=wind_power(w['wind10'], gen['Wind_kW'], gen['HubFactor']),
        price=tariff(params, hour),
    )
