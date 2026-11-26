# Two peaks, version 2

26 November 2026, branch `v2`. Version 1 is unchanged (tag `v1.0`, file `Two peaks results.md`). Numbers: `results/twopeaks/unseen_v2.json` and `unseen_v2_summary.txt`. Chart: `figures/twopeaks/fig5_version2.png`.

## What changed

| | Version 1 | Version 2 |
|---|---|---|
| Choosing the mix | Best mix with a perfect view of 2018 | Mix tried with the real controller over three kinds of year made from 2018 (as measured; milder winter with hotter summer; milder both) |
| Target | Monthly peaks from that plan | The community's own last 20 days |
| 75% rule | Ignored by the controller | Nobody is disturbed below 75% of the last 11 months' highest |
| Water heaters | Earlier only, planned at midnight | Also a queue: wait at most 15 minutes when the load is too high |
| ACs | Turns planned at noon | Asked only when the target is really being passed |
| Hidden peak | Not limited | Heating is not piled up above the old highest load |
| Prices | AC controller Rs 3,000, heater timer Rs 1,500 | Rs 1,200 and Rs 1,000 (Indian shops, 2026) |
| Bill | 75% of this year's highest | 75% of the last 11 months, across years |
| Test | 2019 | 2019, second year of DR; also the first year, and 1 Jan - 22 Mar 2020 |

Checks: 29 of 29 for the optimisation (both tariffs) and 16 of 16 for the controller, including "does not look into the future" and the early-morning limit.

## Results: same 24 splits as version 1, Maharashtra tariff, real control

Saving a year after paying people and equipment, middle of 24 repeats:

The last two columns are the full study run again with the early-morning limit of the section below (mix chosen again under the limit): `python -m twopeaks.run_unseen 24 floor`, results in `unseen_v2_floor.json` and `unseen_v2_floor_summary.txt`, chart `figures/twopeaks/fig5_unseen_v2_floor.png`. Brackets: 95% range of the middle.

| | Version 1 | Version 2 | Version 2 with the limit | Above zero, with the limit |
|---|---|---|---|---|
| Promised when planning | Rs 87,400 | Rs 39,300 | Rs 38,700 | |
| Same homes, next year | Rs 7,200 | Rs 25,500 (13,400 to 39,500) | **Rs 25,300** (13,400 to 39,300) | 92% |
| Unseen homes, next year | -Rs 2,000 | Rs 17,700 (4,600 to 28,500) | **Rs 16,500** (2,800 to 30,200) | 75% |
| Unseen homes, first year of DR | -Rs 4,600 | Rs 11,400 | Rs 11,500 | 71% |
| Unseen homes, winter 2020 only | | Rs 4,800 | Rs 4,800 | 75% |
| Best possible on unseen homes (hindsight) | | Rs 26,400 | Rs 26,700 | |

With the limit: people are paid Rs 2,100 a year, version 1's mix run by the new controller makes Rs 14,400 on unseen homes, and the mix enrols 60% of heater homes. The real peak of the chosen mix never rises on unseen homes (it rose in 1 of 24 without the limit).

- Version 2 did better than version 1 in **24 of 24** splits on the same homes and **22 of 24** on unseen homes.
- Promise against delivery on the same homes improved from **12 times** too high to **1.5 times**.
- On unseen homes version 2 earns about two-thirds of the best possible saving. It pays people about Rs 2,000 a year, against Rs 3,800 for version 1.
- Most of the gain comes from the new controller. Version 1's own mix run by the new controller already makes Rs 16,000 on unseen homes. Choosing the mix over three kinds of year adds a little.
- The mix chosen is mostly water heaters (70% of heater homes). It enrols AC homes in only a few splits.

## Two peaks, everybody enrolled, unseen homes, real control, 2019

| | AC only | Water heater only | Both |
|---|---|---|---|
| Cut in yearly billed peak | 0.3 kW | 5.6 kW | **11.9 kW** (version 1 controller, same bill: 7.1) |

With the limit the three cuts are the same (0.3, 5.6, 11.9 kW), and both beat the sum in 71% of splits. The original version 1 study, with its simpler bill, gave 6.6 kW for both. Both together beat the sum of the two alone in 67% of splits (original version 1 study: 33%). In winter 2020 both together cut 13.7 kW. The hidden peak is mostly held: the real (all-hours) peak falls by 3.2 kW in the middle test, but it still rose in 6 of 24 tests (by 1.4 kW or less in five, by 11.8 kW in one). Much of the billed cut is load moved into unbilled hours.

## Early-morning limit (added after version 2)

Why the real peak rose: the water-heater timers piled heating into the last 15 minutes before 6 am (up to 63 kW in one block of split 12) on days with more hot water than forecast. AC rebound added at most about 1 kW (`python -m twopeaks.diag_peak 12`).

The fix, `control.run(..., limit='floor')`: heating moved into unbilled hours may not lift the load above this month's billed target, when the timers are planned and in real time (a plug that would pass the limit does not heat early; that heat goes back to its normal time). The queue may no longer push heating past 10 pm. 16 of 16 controller checks pass. Same 24 splits, unseen homes, mix not re-chosen (`python -m twopeaks.run_limit`, `results/twopeaks/limit.json`):

| Every home enrolled, middle of 24 | Billed peak cut | Real peak cut | Real peak rose in |
|---|---|---|---|
| 2019, no limit | 11.9 kW | 3.2 kW | 6 of 24 (largest 11.8 kW) |
| 2019, limit | 11.9 kW | 4.8 kW | 2 of 24 (largest 0.4 kW) |
| Winter 2020, no limit | 13.7 kW | 11.1 kW | 1 of 24 (18.4 kW) |
| Winter 2020, limit | 13.7 kW | 13.7 kW | 0 of 24 |

- Cost: with the version 2 mix the saving changes by -Rs 1,700 to +Rs 1,400 from split to split (middle -Rs 40); the middle saving over the 24 splits is Rs 16,500 instead of Rs 17,700. Everybody enrolled: middle -Rs 170.
- A weaker limit ('old': not above the old highest load) is not enough: in split 12 the real peak still rose from 78.2 to 86.6 kW.
- With the limit, the highest real load after DR is the natural summer-night AC peak around 11 pm in 20 of 24 splits. The bill does not count those hours, so DR is never asked to lower them.

## Honest limits

- I designed the version 2 controller while looking at results for all homes in 2019 and winter 2020. Only the safety buffer was tuned on planning homes alone. A truly fresh test needs another place, such as the CEEW homes.
- The 24 splits reuse the same 43 homes, so the ranges are narrower than for truly new societies.
- AC and water-heater use is estimated from whole-home meters. AC control rarely pays on its own.
- The 2025-26 Maharashtra billing-hours clause is still unconfirmed. Responding within the same 15 minutes (2/3 of a block) is assumed.
- Scopus is unchecked.

## What this means for the paper

The paper can now claim: planning the two peaks together roughly doubles the peak cut, and a controller that respects the billing rules turns the money from a loss into a saving on homes it has never seen. A promise made from one year or a few homes must still be cut by about a third.
