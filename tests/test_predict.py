import pandas as pd
import pytest

from plate_price.features import FEATURE_COLUMNS, LETTER_COLUMNS, MODEL_COLUMNS, make_model_input
from plate_price.plate import InvalidPlate, parse_plate
from plate_price.predict import MODEL_PATH, estimate, parse_plate_text, predict


@pytest.mark.parametrize("text", [
    "ن ص ر 2282", "نصر 2282", "نصر2282", "2282 ن ص ر", "ن ص ر-2282", "ن ص ر | 2282",
    "  ن ص ر   2282  ", "NXR 2282", "nxr 2282", "ن ص ر ٢٢٨٢",
])
def test_parse_plate_text_formats(text):
    p = parse_plate_text(text)
    assert (p.letters, p.digits) == ("نصر", "2282")


def test_parse_plate_text_normalizes_letters():
    assert parse_plate_text("أ هـ ي 7").letters == "اهى"


@pytest.mark.parametrize("text", [
    "", "نصر", "2282", "ن ص ر 22 82", "12 نصر 34", "ب د 2282", "ن ص ر ق 2282",
    "ن ص ر 0282", "ن ص ر 12345", "ب د ي س 1",
])
def test_parse_plate_text_rejects(text):
    with pytest.raises(InvalidPlate):
        parse_plate_text(text)


def test_model_input_columns():
    frame = make_model_input([parse_plate("نصر", "2282"), parse_plate("حسن", "7")])
    assert list(frame.columns) == MODEL_COLUMNS == FEATURE_COLUMNS + LETTER_COLUMNS
    assert frame[LETTER_COLUMNS].values.tolist() == [["ن", "ص", "ر"], ["ح", "س", "ن"]]
    assert frame["is_on_bid"].tolist() == [0, 0]


needs_model = pytest.mark.skipif(not MODEL_PATH.exists(), reason="run `python -m plate_price.train` first")


@needs_model
def test_predict_returns_a_price():
    price = predict("ن ص ر 2282")
    assert isinstance(price, float)
    assert 100 <= price <= 10_000_000


@needs_model
def test_input_forms_give_the_same_price():
    expected = predict("ن ص ر 2282")
    assert predict("2282 نصر") == pytest.approx(expected)
    assert predict("NXR 2282") == pytest.approx(expected)
    assert predict("نصر", 2282) == pytest.approx(expected)
    assert predict(parse_plate("نصر", "2282")) == pytest.approx(expected)


@needs_model
def test_estimate_range_contains_price():
    e = estimate("ن ص ر 2282")
    assert e["low_wide"] < e["low"] < e["price"] < e["high"] < e["high_wide"]
    assert (e["letters"], e["digits"]) == ("نصر", "2282")


@needs_model
def test_premium_plates_cost_more():
    # one digit and four identical digits are worth far more than an ordinary 4-digit plate
    ordinary = predict("ن ص ر 2851")
    assert predict("ن ص ر 7") > 3 * ordinary
    assert predict("ن ص ر 8888") > 2 * ordinary


@needs_model
def test_invalid_plate_raises():
    with pytest.raises(InvalidPlate):
        predict("hello")
