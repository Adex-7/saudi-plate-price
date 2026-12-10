import pytest

from plate_price.features import FEATURE_COLUMNS, make_features, make_features_frame
from plate_price.plate import parse_plate


def features(letters, digits, on_bid=False):
    return make_features(parse_plate(letters, digits), on_bid)


def test_columns_and_order():
    assert list(features("حسن", "1")) == FEATURE_COLUMNS


def test_digit_counts():
    f = features("ابد", "1111")
    assert f["n_digits"] == 4
    assert f["repeated_digits"] == 3


def test_repeated_letters():
    assert features("ححح", "1")["repeated_letters"] == 2
    assert features("حسن", "1")["repeated_letters"] == 0


@pytest.mark.parametrize("digits, expected", [
    ("2003", 1), ("1950", 1), ("2030", 1), ("1430", 1),
    ("1949", 0), ("2031", 0), ("1379", 0), ("203", 0),
])
def test_is_year(digits, expected):
    assert features("ابد", digits)["is_year"] == expected


def test_is_tribe():
    assert features("ابد", "505")["is_tribe"] == 1
    assert features("ابد", "508")["is_tribe"] == 0


@pytest.mark.parametrize("digits, expected", [
    ("7", 0),      # 1 digit is never a lock
    ("77", 1), ("121", 1), ("1221", 1),
    ("12", 0), ("1234", 0),
])
def test_digit_lock(digits, expected):
    assert features("ابد", digits)["digit_lock"] == expected


@pytest.mark.parametrize("digits, expected", [
    ("123", 1), ("6789", 1), ("321", 1), ("9876", 1),
    ("12", 0),     # needs 3+ digits
    ("135", 0), ("1243", 0),
])
def test_is_sequential(digits, expected):
    assert features("ابد", digits)["is_sequential"] == expected


def test_letter_lock():
    assert features("حسح", "1")["letter_lock"] == 1
    assert features("ححح", "1")["letter_lock"] == 1
    assert features("حسن", "1")["letter_lock"] == 0


def test_name_and_word():
    assert features("حسن", "1")["is_name"] == 1
    assert features("سنع", "1")["is_word"] == 1
    assert features("ابد", "1")["is_name"] == 0
    assert features("ابد", "1")["is_word"] == 0


def test_on_bid():
    assert features("حسن", "1")["is_on_bid"] == 0
    assert features("حسن", "1", on_bid=True)["is_on_bid"] == 1


def test_frame_matches_single_plate():
    frame = make_features_frame(["حسن", "ابد"], [505, 2003], on_bid=[True, False])
    assert list(frame.columns) == FEATURE_COLUMNS
    assert frame.iloc[0].to_dict() == features("حسن", "505", on_bid=True)
    assert frame.iloc[1].to_dict() == features("ابد", "2003")
