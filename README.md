# Saudi Plate Price Estimator

Estimate the market price of a Saudi licence plate (letters + numbers) using a regression model.

> 🚧 Work in progress. Full write-up, results and live demo link coming soon.

## Project structure

```
data/            # local only (not published), see data/README.md
notebooks/       # 01 cleaning -> 02 EDA -> 03 features -> 04 modeling
src/plate_price/ # reusable code: plate parsing, features, training, prediction
models/          # final trained model + model card
app/             # bilingual (AR/EN) web demo
tests/           # unit tests
reports/figures/ # charts used in the write-up
```

## Data

The dataset was collected from publicly available listings on Saudi online marketplaces.
The raw data is not published. See [data/README.md](data/README.md) for the schema.

## Setup

```bash
python -m venv .venv
.venv\Scripts\activate        # Windows
pip install -r requirements.txt
```

## License

Code is released under the MIT License. See [LICENSE](LICENSE).
