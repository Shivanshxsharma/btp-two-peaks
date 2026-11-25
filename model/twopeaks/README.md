# Two peaks model (Gap 11)

Which mix of AC control, water-heater timers and battery is best for a 150-home Pune community over a whole year, when ACs cause the summer-night peak and water heaters cause the winter-morning peak?

Real data: Prayas eMARC 15-minute meters, 44 Pune city homes, 2018 and 2019. Weather and solar: PVGIS ERA5 Pune 2018 and 2019. Run everything from `D:\btp-dr-research\model`.

| File | What it does |
|---|---|
| `homes.py` | Reads the meters, estimates AC and water-heater use (two methods, A and B), builds a 150-home community |
| `opt.py` | The optimisation. One month is one MILP with 15-minute steps. Also holds the tariffs |
| `design.py` | Finds the best yearly mix by Benders decomposition on all CPU cores |
| `control.py` | Runs the community without knowing the future (heater timers planned at midnight, AC turns at noon, from past days only) |
| `check.py` | 29 checks, including against brute force |
| `run_design.py` | Study 1: best mix, two years, three communities, two estimation methods, three tariffs |
| `run_unseen.py` | Study 2: choose the mix on half the homes in 2018, use it on the other half in 2019 |
| `run_inputs.py` | Study 3: 96 random input sets, which inputs change the best mix |
| `figures.py` | Charts into `..\..\figures\twopeaks` |

```
python -m twopeaks.check        # about 3 minutes (add MH for the Maharashtra tariff, about 9 minutes)
python -m twopeaks.run_design   # about 16 minutes
python -m twopeaks.run_unseen   # about 30 minutes
python -m twopeaks.run_inputs   # about 45 minutes
python -m twopeaks.figures
```

Needs only Python, NumPy, SciPy (HiGHS solver inside), pandas and matplotlib. No GPU. About 1.5 GB of memory with 6 processes.

## Tariffs

- **Maharashtra:** HT VI group housing, FY 2025-26: demand Rs 440/kVA/month, energy Rs 8.08 (7.34 + 0.74), solar-hours rebate 15% Apr-Sep and 25% Oct-Mar, no evening surcharge (MERC Case 75 of 2025). Billing demand: the month's highest between 06:00 and 22:00, or 75% of the highest of the last 11 months (tariff schedule FY 2023-25, p40). **The 2025 schedule was not found, so the 06:00-22:00 clause must be re-checked.** Power factor taken as 1.
- **Maharashtra, all hours billed:** the same, but demand counts all day.
- **Generic Rule 8A:** the older assumptions of the main model.

## Assumptions to replace with evidence

AC controller Rs 3,000 (7 years), heater timer Rs 1,500 (5 years), battery Rs 15,000/kWh (10 years), 10% interest; AC event 1 hour, half of the AC use, once a day per home, Rs 6/kWh and Rs 2 per request; 35% of the cut comes back within 4 hours; heating moved 30 to 120 minutes earlier, 3% loss per hour, Rs 0.5/kWh; 80% of enrolled heating can move.

## Limits

AC and water-heater use is estimated from whole-home meters, not measured. Only 44 homes are available. The battery rule in `control.py` is simple. Diesel and wind are left out.
