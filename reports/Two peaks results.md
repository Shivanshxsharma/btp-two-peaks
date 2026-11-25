# Two peaks: model and first results

26 November 2026. Model: `D:\btp-dr-research\model\twopeaks` (see its README). Numbers: `D:\btp-dr-research\results\twopeaks`. Figures: `D:\btp-dr-research\figures\twopeaks`.

## What was built

A yearly optimisation for a 150-home Pune community with solar, AC control, water-heater timers and a battery. Each month is one MILP with 15-minute steps; the yearly mix is found with Benders decomposition. 29 of 29 checks pass, including against brute force. A second part runs the community without knowing the future, using only past days.

## Main results

### 1. Two peaks are real, and lowering them together cuts far more (future known, everybody enrolled)

Cut in the yearly peak, all hours counted, average of 6 cases (3 communities, 2 ways of estimating appliance use):

| | No-DR peak (kW) | AC only | Water heater only | Both | Both beat the sum |
|---|---|---|---|---|---|
| 2018 | 78.2 | 0.1 | 4.3 | **12.3** | 6 of 6 |
| 2019 | 69.5 | 4.4 | 0.0 | **6.6** | 4 of 6 |

On homes the plan had never seen (2019, 24 repeats, demand billed 06:00-22:00, middle result): future known 0.3 / 5.6 / **16.2** kW; real control 0.0 / 2.4 / **6.6** kW. Both beat the sum in 92% of repeats with the future known, 33% with real control.

### 2. Which mix pays (future known, device costs included)

| Tariff | Year | Best mix | Saving a year |
|---|---|---|---|
| Maharashtra FY 2025-26 | 2018 | 67 heater homes, no AC, no battery | Rs 43,600 (32,300 to 51,400) |
| Maharashtra FY 2025-26 | 2019 | 36 heater homes, almost no AC, no battery | Rs 14,700 (7,100 to 23,500) |
| Maharashtra, all hours billed | 2018 | 59 heater homes + 10 AC homes | Rs 31,500 (heaters alone 29,600, AC alone 0) |
| Maharashtra, all hours billed | 2019 | 35 heater homes + 6 AC homes | Rs 10,500 (heaters alone 9,700, AC alone 0) |

AC control is worth nothing alone, but joins the mix once heaters are controlled and night demand counts.

### 3. Promise against delivery (Gap 1 again)

Mix planned on half the homes in 2018 (Maharashtra tariff, 24 repeats, middle saving after device costs):

| | Saving a year |
|---|---|
| Promised when planning | Rs 70,900 |
| Same homes, next year, future known | Rs 20,200 |
| Unseen homes, next year, future known | Rs 11,200 |
| Unseen homes, next year, real control | **-Rs 10,100** (positive in 33% of repeats) |
| Mix chosen with the real controller instead | -Rs 4,100 (positive in 46%) |
| Best possible on those unseen homes | Rs 32,600 |

### 4. A billing rule can make the real peak worse

If only 06:00-22:00 demand is billed, moving heating to just before 6 am is free. With everybody enrolled in 2018 the billed peak falls from 78 to 61 kW, but the real peak **rises from 78 to 88 kW** (5 of 6 cases). This links to Gap 12.

### 5. Which inputs change the best mix (96 random input sets)

- AC and heater control help each other in 45% of input sets and get in each other's way in only 2%.
- AC enrolment falls with the controller price (rank correlation -0.52), and rises with battery price (+0.33).
- Heater enrolment rises with the number of heaters (+0.50) and falls with the timer price (-0.44).
- Battery size depends on battery price (-0.66), the evening price (+0.41) and the demand charge (+0.37).
- The size of the saving depends mostly on the demand charge (+0.54).

## What this means for the paper

The claim "planning both peaks together saves money" is **not** supported. The supported claim is: two seasonal peaks exist, planning them together cuts the physical peak much more than either appliance alone, and whether it pays depends on billing rules, device prices and how well the plan survives new homes and an unknown future.

## Not settled

- The Maharashtra FY 2025-26 billing-demand clause (06:00-22:00, 75% rule) was found only in the FY 2023-25 schedule.
- Device prices, payments and AC event settings are assumptions.
- AC and water-heater use is estimated, from 44 homes only. A half sample is copied about 7 times, which makes it spikier than a real community.
- The real controller is simple. A better one would close part of the gap.
- Two years are too few to say how often each season sets the peak.
- Scopus is unchecked.
