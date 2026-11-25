# BTP: demand response in a residential microgrid

NSUT B.Tech project. Real smart-meter homes from Pune, a microgrid model, and two research gaps:

- **Gap 11, Two peaks:** ACs make a summer-night peak and water heaters make a winter-morning peak. Plan both together over a year.
- **Gap 12, How much demand response is too much?**

| Folder | What is inside |
|---|---|
| `model/twopeaks` | The Two peaks optimisation (Gap 11). Start with its README |
| `model` | The earlier microgrid model and quick tests (`pilot_*.py`) |
| `results`, `figures` | Saved numbers and charts |
| `reports` | Written summaries. `Two peaks results.md` has the version 1 results |
| `research_notes` | Literature search records |
| `data` | Weather and prepared home data |

## Versions

- `v1.0` (tag, branch `main`): the first complete Two peaks model and its three studies. Kept as it is.
- `v2` (branch): improved controller and planning, real device prices, a third winter (2020). Results in `reports/Two peaks results v2.md`.

## Data not stored here

The two raw eMARC files (594 MB) are too large for GitHub. Download `load_blocks.csv` from [Prayas eMARC, doi:10.7910/DVN/YJ5SP1](https://doi.org/10.7910/DVN/YJ5SP1) (CC0) into `data/emarc`, then run `python prep_emarc.py` inside `model`. The Two peaks model does not need them: it uses the prepared `data/emarc/cube_pune_*.npz` files included here.

Weather and solar: PVGIS (European Commission).
