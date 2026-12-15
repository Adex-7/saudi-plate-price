import pandas as pd
import pytest

from plate_price.features import FEATURE_COLUMNS, LETTER_COLUMNS, MODEL_COLUMNS, make_model_input
from plate_price.plate import InvalidPlate, parse_plate
from plate_price.predict import MODEL_PATH, estimate, parse_plate_text, predict


@pytest.mark.parametrize("text", [
    "ب د ر 2282", "بدر 2282", "بدر2282", "2282 ب د ر", "ب د ر-2282", "ب د ر | 2282",
    "  ب د ر   2282  ", "BDR 2282", "bdr 2282", "ب د ر ٢٢٨٢",
])
def test_parse_plate_text_formats(text):
    p = parse_plate_text(text)
    assert (p.letters, p.digits) == ("بدر", "2282")


def test_parse_plate_text_normalizes_letters():
    assert parse_plate_text("أ هـ ي 7").letters == "اهى"


@pytest.mark.parametrize("text", [
    "", "بدر", "2282", "ب د ر 22 82", "12 بدر 34", "ب د 2282", "ب د ر ق 2282",
    "ب د ر 0282", "ب د ر 12345", "ب د ي س 1",
])
def test_parse_plate_text_rejects(text):
    with pytest.raises(InvalidPlate):
        parse_plate_text(text)


def test_model_input_columns():
    frame = make_model_input([parse_plate("بدر", "2282"), parse_plate("حسن", "7")])
    assert list(frame.columns) == MODEL_COLUMNS == FEATURE_COLUMNS + LETTER_COLUMNS
    assert frame[LETTER_COLUMNS].values.tolist() == [["ب", "د", "ر"], ["ح", "س", "ن"]]
    assert frame["is_on_bid"].tolist() == [0, 0]


needs_model = pytest.mark.skipif(not MODEL_PATH.exists(), reason="run `python -m plate_price.train` first")


@needs_model
def test_predict_returns_a_price():
    price = predict("ب د ر 2282")
    assert isinstance(price, float)
    assert 100 <= price <= 10_000_000


@needs_model
def test_input_forms_give_the_same_price():
    expected = predict("ب د ر 2282")
    assert predict("2282 بدر") == pytest.approx(expected)
    assert predict("BDR 2282") == pytest.approx(expected)
    assert predict("بدر", 2282) == pytest.approx(expected)
    assert predict(parse_plate("بدر", "2282")) == pytest.approx(expected)


@needs_model
def test_estimate_range_contains_price():
    e = estimate("ب د ر 2282")
    assert e["low_wide"] < e["low"] < e["price"] < e["high"] < e["high_wide"]
    assert (e["letters"], e["digits"]) == ("بدر", "2282")


@needs_model
def test_premium_plates_cost_more():
    # one digit and four identical digits are worth far more than an ordinary 4-digit plate
    ordinary = predict("ب د ر 2851")
    assert predict("ب د ر 7") > 3 * ordinary
    assert predict("ب د ر 8888") > 2 * ordinary


@needs_model
def test_invalid_plate_raises():
    with pytest.raises(InvalidPlate):
        predict("hello")
