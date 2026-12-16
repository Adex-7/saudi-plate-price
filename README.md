<div align="center">

<img src="app/assets/logo.png" width="110" alt="Thaman logo">

# Thaman · ثمن

**Estimate the asking price of a Saudi licence plate from its letters and numbers.**

[![Open in Streamlit](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://thaman.streamlit.app)

![Python](https://img.shields.io/badge/Python-3.11-3776AB?logo=python&logoColor=white)
![scikit-learn](https://img.shields.io/badge/scikit--learn-1.9-F7931E?logo=scikitlearn&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-1.68-FF4B4B?logo=streamlit&logoColor=white)
![License: MIT](https://img.shields.io/badge/License-MIT-2ea44f)

</div>

<table>
  <tr>
    <td width="72%">
      <picture>
        <source media="(prefers-color-scheme: dark)" srcset="reports/figures/app_dark.png">
        <img src="reports/figures/app_light.png" alt="Thaman web app on desktop: plate input on the left, estimated price and range on the right">
      </picture>
    </td>
    <td width="28%">
      <img src="reports/figures/app_phone.png" alt="Thaman web app on a phone, in Arabic">
    </td>
  </tr>
</table>

<!-- demo GIF goes here, e.g. ![Thaman demo](reports/figures/demo.gif) -->

## At a glance

| 🏷️ Plates | 🧠 Model | 🎯 Accuracy | 🌐 App |
|:---:|:---:|:---:|:---:|
| **6,245** listings after cleaning | Gradient boosting on **features from the plate text alone** | **R² 0.59** on unseen plates | **Arabic / English**, light & dark, works on phones |

## Try these plates

Estimates from the final model (asking prices, rounded the way the app shows them):

| Plate | What makes it special | Estimate | Most likely range |
|---|---|---:|---:|
| `ب ق ط 4819` | nothing special | 2,800 SAR | 1,300 – 5,900 |
| `ن ص ر 2282` | a word, repeated digits, first digit = last | 10,000 SAR | 4,800 – 21,500 |
| `ن ص ر 7777` | four identical digits | 41,500 SAR | 19,500 – 88,500 |
| `ح س ن 505` | a name and a tribe number | 44,500 SAR | 21,000 – 95,000 |
| `ا ا ا 1` | a single digit and three identical letters | 146,000 SAR | 69,000 – 311,000 |

Rare plates like the last one have few examples in the data, so their estimates are the least certain.

## Why

Plates such as `ا ا ا 1` or `ن ص ر 7777` can sell for tens or hundreds of thousands of riyals, while most
plates are listed for a few thousand. Plate prices depend on patterns that people value: few digits, repeated
digits, matching letters, years, names. There is no public guide to what a plate is worth.

This project collects plate listings, studies what drives their prices, and trains a regression model that
estimates the price of a plate from the plate text alone. The model runs in a bilingual web app.

## Data

- **Source:** publicly available listings from Saudi online marketplaces, collected in December 2026.
- **Collection:** the listings were scraped with a Python scraper built on [Playwright](https://playwright.dev/python/),
  written with the help of Claude Code. The scraper is not published.
- **Size:** 6,245 unique plates after cleaning.
- **Not published.** The raw listings contain personal information (seller names and contacts), and the terms of
  the sources do not allow publishing their data. Only the trained model, the code and aggregate charts are public.
  See [data/README.md](data/README.md) for the schema.

## Approach

| Step | Notebook | What happens |
|---|---|---|
| 1. Cleaning | [`01-cleaning`](notebooks/01-cleaning.ipynb) | Drop personal columns; normalise Arabic letters and Arabic-Indic digits; remove non-plate listings and duplicates; fix or drop wrong prices; review outliers per source and plate length |
| 2. EDA | [`02-EDA`](notebooks/02-EDA.ipynb) | Price distribution and how price changes with digits, repeated digits and repeated letters |
| 3. Features | [`03-FE`](notebooks/03-FE.ipynb) | Features built from the plate text only, because that is all the app receives |
| 4. Modeling | [`04-Model`](notebooks/04-Model.ipynb) | Compare models with 5-fold CV on `log10(price)`, tune the best one, analyse the errors |

### What drives the price

Prices span more than three orders of magnitude, so the model works on a log scale.

| | |
|---|---|
| ![Price distribution](reports/figures/01_price_distribution.png) | ![Price by number of digits](reports/figures/02_price_by_digits.png) |
| Most plates are listed between 5,000 and 50,000 SAR, with a long tail of premium plates up to millions. | **Fewer digits, higher price.** The median 1-digit plate is listed at more than 10× the median 4-digit plate. |
| ![Repeated digits](reports/figures/03_repeated_digits.png) | ![Repeated letters](reports/figures/04_repeated_letters.png) |
| **Repeated digits add value** at every plate length; four identical digits are the most expensive 4-digit plates. | **Three identical letters add value** at every length from 2 digits up. One repeated letter alone adds little. |

### Features

All features come from the plate itself ([`src/plate_price/features.py`](src/plate_price/features.py)):

- number of digits, repeated digits, repeated letters
- patterns: sequential digits, years, tribe numbers, names and words, "locks" (first digit or letter = last)
- the letter in each of the 3 positions (one-hot encoded)

### Models

A median-price baseline, Linear Regression, Ridge, Lasso, Random Forest and HistGradientBoosting were compared
with 5-fold cross-validation, on different feature sets (engineered features, one-hot letters, both). The best
pair, **HistGradientBoosting on engineered + one-hot letter features**, was tuned with a grid search and checked
once on a 20% hold-out test set.

## Results

Test set: 1,249 plates (20%) not used for training or tuning.

| Metric | Final model | Median-price baseline |
|---|---|---|
| R² (log price) | **0.59** | 0.00 |
| RMSE (log10) | 0.309 | |
| Median absolute error | 5,682 SAR | |

Adding Source B made the model much better on Source B plates (R² 0.40 → 0.57) while staying about as accurate
on Source A plates (0.54 → 0.52). It also stopped underpricing rare plates: a plate with four identical digits went
from about 18,000 SAR to about 43,000 SAR (similar plates in the data have a median price of 34,000 SAR).

The app shows each estimate with two ranges, measured on the test set:

| Range | About | Test plates inside |
|---|---|---|
| Most likely | ×0.47 to ×2.1 of the estimate | 75% |
| Possible | ×0.22 to ×4.5 of the estimate | 96% |

Full details are in the [model card](models/model_card.md).

## Limitations

- **Asking prices are noisy.** They are what sellers hope for, not sale prices. Plates with identical features
  are often listed about 2× apart, which limits any model built on this data.
- **Rare, premium plates are uncertain.** Single digits and famous combinations have few examples, and the model
  pulls estimates toward the middle: the most expensive plates are underestimated.
- **Meaning is only partly captured.** Names, words, tribe numbers and years come from short hand-made lists.
- **One period, private plates.** The data is a snapshot of listings in December 2026, mostly private plates.

## Run it locally

```bash
python -m venv .venv
.venv\Scripts\activate          # Windows (macOS/Linux: source .venv/bin/activate)
pip install -r requirements.txt

streamlit run app/streamlit_app.py   # the web app
pytest                               # the tests
```

Use the model from Python:

```python
# after `pip install -e .`
from plate_price.predict import predict, estimate

predict("ن ص ر 2282")      # price in SAR
estimate("ن ص ر", 2282)    # price plus the low/high range
```

Retraining (`python -m plate_price.train`) needs the cleaned dataset, which is not published.

## Project structure

```
app/             # bilingual (AR/EN) Streamlit web app
src/plate_price/ # plate parsing, features, training, prediction
models/          # trained model + model card
notebooks/       # 01 cleaning -> 02 EDA -> 03 features -> 04 modeling
reports/figures/ # charts used in this README
tests/           # unit tests (plate parsing, features, prediction, app)
data/            # local only, not published (see data/README.md)
```

## Disclaimer

Estimates come from a statistical model trained on listing prices. They are not an official valuation and not
financial advice. Do not use them to price a real sale.

## AI disclosure

Claude Code (Anthropic), an AI coding assistant, helped with:
- the Playwright scraper used to collect the data
- the web app and its deployment
- the repository setup

The data analysis and the modeling (the notebooks and the model) are my own work.

## License

Code is released under the MIT License. See [LICENSE](LICENSE).
