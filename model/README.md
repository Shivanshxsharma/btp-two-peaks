# Microgrid demand response model (v2)

A rule-based microgrid model with price-based shifting and incentive-based AC events. The default load is a 150-home Pune community built from real smart-meter data (Prayas eMARC, 43 homes, 2019, doi:10.7910/DVN/YJ5SP1, CC0). The weather is PVGIS ERA5 for Pune 2019. The earlier modelled Delhi load is still available with `site.LoadSource = 'delhi_modelled'`. Includes a global sensitivity analysis.

Before the first run, build the load once:

```
python prep_emarc.py      # 15-min blocks -> hourly per home
python prep_community.py  # 150-home load + cooling/everyday split
```

The full explanation is in `../reports/dr_study.html` (published as an artifact).

```
python tests.py        # 12 physics checks (all must PASS)
python simulate.py     # one year with defaults
python sensitivity.py  # OAT, Morris, Sobol, active subspace, PRIM -> ../results/sensitivity.json (~3 min, all cores)
python figures.py      # -> ../figures/*.png
```

| File | Role |
|---|---|
| config.py | Every parameter, with its source or an ASSUMPTION tag |
| data.py | Loads the real weather, builds load (temperature-driven) and the ToD tariff |
| dr_model.py | Shifting, events, override, rebound, fatigue |
| dispatch.py | Battery, grid and diesel rules, hour by hour |
| simulate.py | Yearly costs; `dr_value()` compares with and without DR |
| sensitivity.py | All sensitivity methods |
| figures.py | All charts |
| tests.py | Sanity checks |
| legacy_model.py | Exact copy of the original MATLAB model, kept for comparison |

Needs Python 3, numpy and matplotlib.
