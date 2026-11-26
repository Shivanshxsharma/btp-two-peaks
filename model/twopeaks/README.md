# Two peaks model (Gap 11)

Which mix of AC control, water-heater timers and battery is best for a 150-home Pune community over a whole year, when ACs cause the summer-night peak and water heaters cause the winter-morning peak?

Real data: Prayas eMARC 15-minute meters, 44 Pune city homes, 2018 and 2019. Weather and solar: PVGIS ERA5 Pune 2018 and 2019. Run everything from `D:\btp-dr-research\model`.

| File | What it does |
|---|---|
| `homes.py` | Reads the meters, estimates AC and water-heater use (two methods, A and B), builds a 150-home community |
| `opt.py` | The optimisation. One month is one MILP with 15-minute steps. Also holds the tariffs |
| `design.py` | Finds the best yearly mix by Benders decomposition on all CPU cores |
| `control.py` | Version 2 controller, without knowing the future: 75% rule aware, own 20-day target, heater timers plus a 15-minute queue, ACs only when needed, hidden-peak guard. Option `limit='floor'`: heating moved before 6 am may not lift the load above this month's billed target |
| `control_v1.py` | The version 1 controller, kept for comparison |
| `check_control.py` | 16 checks of the controller, including that it never looks into the future and that the limit holds |
| `run_limit.py` | The early-morning limit on the same 24 unseen-home tests, with and without it |
| `diag_peak.py` | Shows when and why DR raised the real (all-hours) peak in one test |
| `check.py` | 29 checks, including against brute force |
| `run_design.py` | Study 1: best mix, two years, three communities, two estimation methods, three tariffs |
| `run_unseen.py` | Version 2 study: plan on half the homes in 2018 over three kinds of year, test the other half in 2019 (first and second year of DR) and winter 2020; runs version 1 on the same splits |
| `run_unseen_v1.py` | The version 1 study |
| `summary_unseen.py`, `figures_v2.py` | Version 2 summary and chart |
| `run_inputs.py` | Study 3: 96 random input sets, which inputs change the best mix |
| `figures.py` | Charts into `..\..\figures\twopeaks` |

```
python -m twopeaks.check        # about 3 minutes (add MH for the Maharashtra tariff, about 9 minutes)
python -m twopeaks.run_design   # about 16 minutes
python -m twopeaks.run_unseen   # about 30 minutes
python -m twopeaks.run_limit    # about 5 minutes, needs run_unseen first
python -m twopeaks.run_inputs   # about 45 minutes
python -m twopeaks.figures
```

Needs only Python, NumPy, SciPy (HiGHS solver inside), pandas and matplotlib. No GPU. About 1.5 GB of memory with 6 processes.

## Tariffs

- **Maharashtra:** HT VI group housing, FY 2025-26: demand Rs 440/kVA/month, energy Rs 8.08 (7.34 + 0.74), solar-hours rebate 15% Apr-Sep and 25% Oct-Mar, no evening surcharge (MERC Case 75 of 2025). Billing demand: the month's highest between 06:00 and 22:00, or 75% of the highest of the last 11 months (tariff schedule FY 2023-25, p40). **The 2025 schedule was not found, so the 06:00-22:00 clause must be re-checked.** Power factor taken as 1.
- **Maharashtra, all hours billed:** the same, but demand counts all day.
- **Generic Rule 8A:** the older assumptions of the main model.

## Assumptions to replace with evidence

Version 2: AC controller Rs 1,200, heater smart plug Rs 1,000 (5 years each; Indian shop prices, 2026). Version 1 used Rs 3,000 and Rs 1,500, battery Rs 15,000/kWh (10 years), 10% interest; AC event 1 hour, half of the AC use, once a day per home, Rs 6/kWh and Rs 2 per request; 35% of the cut comes back within 4 hours; heating moved 30 to 120 minutes earlier, 3% loss per hour, Rs 0.5/kWh; 80% of enrolled heating can move.

## Limits

AC and water-heater use is estimated from whole-home meters, not measured. Only 44 homes are available. The battery rule in `control.py` is simple. Diesel and wind are left out.
