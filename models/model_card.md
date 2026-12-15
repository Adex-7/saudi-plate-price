# Model card: Saudi plate price estimator

## What it does
The model estimates the asking price (SAR) of a Saudi private car plate from its 3 letters and 1-4 digits.
The estimate comes with a range.

The app and `plate_price.predict` call it like this:
- `predict("ب د ر 2282")` returns the price.
- `estimate(...)` returns the price plus a low/high range.

**Intended use:** a rough, educational estimate for people curious about a plate's value.

**Not intended for:** pricing a real sale, valuation, or any financial decision.

## Model
| | |
|---|---|
| File | `models/plate_price_model.joblib` (a dict: `model`, `metrics`, `range_log`, ...) |
| Algorithm | scikit-learn `HistGradientBoostingRegressor` inside a `Pipeline` |
| Settings | `learning_rate=0.03`, `max_iter=600`, `max_leaf_nodes=15`, `min_samples_leaf=5`, `random_state=7` (grid search, 5-fold CV) |
| Target | `log10(price)`; predictions are converted back with `10 ** prediction` |
| Inputs | 11 engineered features + the letter in each of the 3 positions (one-hot encoded) |
| Training | `python -m plate_price.train`; the saved model is refit on all 6,245 plates |
| Version | scikit-learn 1.9.1 (pinned: a saved model only loads safely with the version it was trained with) |

**Engineered features** (`src/plate_price/features.py`):
- `n_digits`
- `repeated_digits`, `repeated_letters`
- `is_year`, `is_tribe` (tribe-symbol numbers)
- `digit_lock`, `letter_lock` (first = last)
- `is_sequential`
- `is_name`, `is_word`
- `is_on_bid` (always 0 when estimating, so estimates are fixed asking prices)

## Data
- **Source:** publicly available listings from Saudi online marketplaces, collected in December 2026.
- **Size:** 6,245 unique plates from two sources:
  - Source A: 1,643 plates, asking prices and bids
  - Source B: 4,602 plates, fixed asking prices only
  - A plate listed in both sources is kept once, with its Source B fixed price.
- **Cleaning** (`notebooks/01-cleaning.ipynb`):
  - non-plate listings removed
  - duplicates removed
  - wrong prices fixed or dropped
  - outliers reviewed per source and plate length
- **Not published:** the dataset contains personal information from the listings (seller names, contacts), and use of one source is permitted only without publishing its data. Only aggregate charts and this model are public.
- **Listing dates:** most listings are from 2024-2026. Some go back to 2020, so their prices may be out of date.

## Performance
Test set: a 20% hold-out (1,249 plates) that was not used for training or tuning.

| Metric | Value |
|---|---|
| CV RMSE, log10 (train split, 5-fold) | 0.328 |
| Test RMSE, log10 | 0.309 |
| Test R² (log price) | 0.59 |
| Test median absolute error | 5,682 SAR |
| Test median error in % | 40% |
| Median-price baseline, R² | 0.00 |

**Comparison with the first model** (R² on log price, on the same fixed 20% test sets of each source. The final-model rows come from the last cell of `notebooks/04-Model.ipynb`; the first-model row comes from its earlier version, merged in PR #18):

| Model | Training data | Source A test | Source B test |
|---|---|---|---|
| First model: Random Forest, engineered features | Source A only | 0.54 | 0.40 |
| Final model, trained on Source A only | Source A only | 0.52 | 0.36 |
| **Final model** | Source A + B | 0.52 | **0.57** |

- On Source A plates, the final model is about as accurate as the first model (0.52 vs 0.54).
- On Source B plates it is much better (0.57 vs 0.40).
- Rare plates are no longer badly underpriced: a plate with four identical digits was estimated at about 18,000 SAR by the first model and about 43,000 SAR by the final model. Plates like this in the data have a median price of 34,000 SAR.

**The ranges shown with an estimate** (the app draws them as one bar, darkest at the estimate):

| Range | Width (log scale) | About | Test plates inside |
|---|---|---|---|
| Most likely | ±1 CV RMSE | ×0.47 to ×2.1 of the estimate | 75% |
| Possible | ±2 CV RMSE | ×0.22 to ×4.5 of the estimate | 96% |

`python -m plate_price.train` measures both shares and saves them with the model.

## Limitations
- **Noisy prices.** Asking prices are what sellers hope for, not sale prices. Plates with identical features often differ in price by about 2×, which limits any model built on this data.
- **Rare, premium plates are uncertain.** Single digits, four identical digits and famous combinations have few examples. The model squeezes prices toward the middle: the most expensive plates are underestimated and the cheapest are overestimated.
- **Two sources, two price levels.** Source B's fixed prices are higher on average than Source A's. The model learns a blend.
- **Meaning is only partly captured.** Names, words, tribe numbers and years come from short hand-made lists. Other meanings a buyer may value are not in the features.
- **Market and period.** The data covers listings from two marketplaces, collected in December 2026 (some were posted years earlier). Prices change over time.
- **Plate types.** The model was trained mostly on private plates. Transport plates are few, and the estimate is not meant for them.

## Ethical considerations
- No personal information is used as a feature, and none is published. The features come from the plate text alone.
- The estimate is shown as a range with a disclaimer: not financial advice and not an official valuation.
