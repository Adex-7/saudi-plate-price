"""Load the trained model and estimate the price of a plate.

    >>> from plate_price.predict import predict, estimate
    >>> predict("ن ص ر 2282")              # price in SAR
    >>> estimate("ن ص ر", 2282)            # price, low, high and the parsed plate

Estimates are for a fixed asking price (the model input `is_on_bid` is 0).
"""

from __future__ import annotations

import re
from functools import lru_cache
from pathlib import Path
from typing import Optional, Union

import joblib

from plate_price.features import make_model_input
from plate_price.plate import DIGIT_TABLE, InvalidPlate, Plate, parse_plate

MODEL_PATH = Path(__file__).resolve().parents[2] / "models" / "plate_price_model.joblib"

# one block of letters and one block of digits, in either order: "ن ص ر 2282", "2282 نصر", "NXR-2282"
_PLATE_TEXT = re.compile(r"^\s*(?:(?P<l1>\D+?)\s*(?P<d1>\d+)|(?P<d2>\d+)\s*(?P<l2>\D+?))\s*$")
_SEPARATORS = re.compile(r"[\s\-_|/\\.,:،()\[\]]+")


def parse_plate_text(text: str) -> Plate:
    """Parse a whole plate written as one string, e.g. "ن ص ر 2282" or "2282 NXR"."""
    m = _PLATE_TEXT.match(str(text).translate(DIGIT_TABLE))  # Arabic-Indic digits -> 0-9
    if not m:
        raise InvalidPlate("write the plate as letters and digits, e.g. ن ص ر 2282")
    letters = m.group("l1") or m.group("l2")
    digits = m.group("d1") or m.group("d2")
    return parse_plate(_SEPARATORS.sub("", letters), digits)


@lru_cache(maxsize=None)
def load_model(path: Path = MODEL_PATH) -> dict:
    """The saved bundle: {"model", "range_log", "metrics", ...}. Loaded once per process."""
    if not Path(path).exists():
        raise FileNotFoundError(f"{path} not found - run `python -m plate_price.train` first")
    return joblib.load(path)


def _to_plate(plate: Union[str, Plate], number: Optional[Union[int, str]]) -> Plate:
    if isinstance(plate, Plate):
        return plate
    if number is None:
        return parse_plate_text(plate)
    return parse_plate(plate, number)


def estimate(plate: Union[str, Plate], number: Optional[Union[int, str]] = None) -> dict:
    """Price estimate with a likely range (+/- one CV RMSE, log scale) and a wide range (+/- two).

    `plate` is the whole plate ("ن ص ر 2282"), or its letters when `number` is given.
    Raises InvalidPlate for text that is not a valid Saudi plate.
    """
    p = _to_plate(plate, number)
    bundle = load_model()
    log_price = float(bundle["model"].predict(make_model_input([p]))[0])
    spread = bundle["range_log"]
    return {
        "price": 10 ** log_price,
        "low": 10 ** (log_price - spread),
        "high": 10 ** (log_price + spread),
        "low_wide": 10 ** (log_price - 2 * spread),
        "high_wide": 10 ** (log_price + 2 * spread),
        "letters": p.letters,
        "digits": p.digits,
    }


def predict(plate: Union[str, Plate], number: Optional[Union[int, str]] = None) -> float:
    """Estimated price in SAR, e.g. predict("ن ص ر 2282") or predict("نصر", 2282)."""
    return estimate(plate, number)["price"]
