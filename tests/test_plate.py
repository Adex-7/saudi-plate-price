import pytest

from plate_price.plate import InvalidPlate, parse_plate


def test_valid_plate():
    plate = parse_plate("حسن", "123")
    assert plate.letters == "حسن"
    assert plate.digits == "123"
    assert plate.number == 123
    assert plate.n_digits == 3


def test_spaces_are_removed():
    plate = parse_plate("ح س ن", "1 2 3")
    assert plate.letters == "حسن"
    assert plate.digits == "123"


def test_letter_forms_are_normalized():
    assert parse_plate("أبي", "1").letters == "ابى"
    assert parse_plate("إآة", "1").letters == "ااه"
    assert parse_plate("هـبد", "1").letters == "هبد"


def test_arabic_indic_digits():
    assert parse_plate("حسن", "١٢٣").digits == "123"
    assert parse_plate("حسن", 505).digits == "505"


def test_latin_letters():
    assert parse_plate("JSN", "1").letters == "حسن"
    assert parse_plate("abd", "1").letters == "ابد"


@pytest.mark.parametrize("letters", ["حس", "حسنب", "", "جسن", "QQQ"])
def test_invalid_letters(letters):
    with pytest.raises(InvalidPlate):
        parse_plate(letters, "1")


@pytest.mark.parametrize("digits", ["", "12345", "0", "012", "12a", "-12"])
def test_invalid_digits(digits):
    with pytest.raises(InvalidPlate):
        parse_plate("حسن", digits)
