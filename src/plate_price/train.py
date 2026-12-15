"""Train the final model and save it to models/plate_price_model.joblib.

Run from the project root (after `pip install -e .`):

    python -m plate_price.train

Reproduces the final model of notebooks/04-Model.ipynb:
- data: data/processed/plates_features.csv, both sources ("Source A + B"); a plate listed in both
  sources is kept once, with its source B fixed price
- features: the engineered features + one-hot letter per position
- model: HistGradientBoostingRegressor with the settings chosen by the notebook's grid search
- target: log10(price)

Steps: 5-fold CV and a test score on the notebook's 80/20 split (random_state=7), then the model is
refit on all plates and saved together with its metrics.
"""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import sklearn
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.metrics import median_absolute_error, r2_score, root_mean_squared_error
from sklearn.model_selection import KFold, cross_val_score, train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder

from plate_price.features import FEATURE_COLUMNS, LETTER_COLUMNS, MODEL_COLUMNS, add_letter_columns

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_PATH = PROJECT_ROOT / "data" / "processed" / "plates_features.csv"
MODEL_PATH = PROJECT_ROOT / "models" / "plate_price_model.joblib"

RANDOM_STATE = 7
# best settings from the grid search in notebooks/04-Model.ipynb
MODEL_PARAMS = {"learning_rate": 0.03, "max_iter": 600, "max_leaf_nodes": 15, "min_samples_leaf": 5}


def load_dataset(path: Path = DATA_PATH) -> pd.DataFrame:
    """Both sources; a plate listed in both is kept once, with its source B (fixed) price."""
    plates = pd.read_csv(path)
    return (plates.sort_values("source", kind="stable")
            .drop_duplicates(["letters_norm", "numbers"], keep="last")
            .reset_index(drop=True))


def model_input(data: pd.DataFrame) -> pd.DataFrame:
    return add_letter_columns(data[FEATURE_COLUMNS], data["letters_norm"])[MODEL_COLUMNS]


def build_pipeline() -> Pipeline:
    features = ColumnTransformer([
        ("num", "passthrough", FEATURE_COLUMNS),
        ("let", OneHotEncoder(handle_unknown="ignore", sparse_output=False), LETTER_COLUMNS),
    ])
    model = HistGradientBoostingRegressor(random_state=RANDOM_STATE, **MODEL_PARAMS)
    return Pipeline([("features", features), ("model", model)])


def evaluate(X: pd.DataFrame, y: pd.Series) -> dict:
    """CV on the train split and one score on the test split (same split as the notebook)."""
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=RANDOM_STATE)
    cv = KFold(n_splits=5, shuffle=True, random_state=RANDOM_STATE)
    cv_rmse = -cross_val_score(build_pipeline(), X_train, y_train, cv=cv,
                               scoring="neg_root_mean_squared_error", n_jobs=-1).mean()
    pred = build_pipeline().fit(X_train, y_train).predict(X_test)
    abs_resid = np.abs(y_test - pred)
    return {
        "cv_rmse_log": float(cv_rmse),
        "test_rmse_log": float(root_mean_squared_error(y_test, pred)),
        "test_r2_log": float(r2_score(y_test, pred)),
        "test_median_abs_error_sar": float(median_absolute_error(10 ** y_test, 10 ** pred)),
        "test_median_pct_error": float(np.median(100 * np.abs(10 ** (pred - y_test) - 1))),
        # share of test plates inside the ranges the app shows (+/- 1 and 2 CV RMSE on the log scale)
        "range_coverage_1x": float(np.mean(abs_resid <= cv_rmse)),
        "range_coverage_2x": float(np.mean(abs_resid <= 2 * cv_rmse)),
        "train_rows": len(y_train),
        "test_rows": len(y_test),
    }


def train(data_path: Path = DATA_PATH, model_path: Path = MODEL_PATH) -> dict:
    data = load_dataset(data_path)
    X, y = model_input(data), data["log_price"]

    metrics = evaluate(X, y)
    final = build_pipeline().fit(X, y)          # the saved model learns from every plate

    bundle = {
        "model": final,
        "target": "log10(price)",
        "model_columns": MODEL_COLUMNS,
        "params": MODEL_PARAMS,
        "metrics": metrics,
        # +/- one CV RMSE on the log scale gives the price range shown with an estimate
        "range_log": metrics["cv_rmse_log"],
        "n_plates": len(y),
        "sources": data["source"].value_counts().to_dict(),
        "sklearn_version": sklearn.__version__,
        "trained_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }
    model_path.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(bundle, model_path, compress=3)
    return bundle


def main() -> None:
    parser = argparse.ArgumentParser(description="Train the plate price model and save it.")
    parser.add_argument("--data", type=Path, default=DATA_PATH)
    parser.add_argument("--output", type=Path, default=MODEL_PATH)
    args = parser.parse_args()

    bundle = train(args.data, args.output)
    m = bundle["metrics"]
    print(f"trained on {bundle['n_plates']} plates {bundle['sources']}")
    print(f"CV RMSE (log10) {m['cv_rmse_log']:.4f} | test R2 {m['test_r2_log']:.3f} | "
          f"test RMSE {m['test_rmse_log']:.4f} | test median error {m['test_median_abs_error_sar']:,.0f} SAR "
          f"({m['test_median_pct_error']:.0f}%)")
    print(f"saved {args.output}")


if __name__ == "__main__":
    main()
