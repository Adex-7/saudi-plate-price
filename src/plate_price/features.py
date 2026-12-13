"""Turn a plate into model features (shared by training and the app).

The rules match notebooks/03-FE.ipynb.
"""

import pandas as pd

from plate_price.plate import Plate, parse_plate

# tribe symbol numbers (source: qabilaa.com, see notebooks/03-FE.ipynb)
TRIBE_NUMBERS = frozenset({
    501, 502, 503, 504, 505, 506, 507, 509, 511, 512, 515, 518, 555,
    702, 707, 709, 711, 111, 305, 911, 101, 404, 906, 205,
})

NAMES = frozenset({
    "حسن", "سعد", "بدر", "حمد", "عمر", "نور", "ندى", "منى", "رنا", "هند",
    "وعد", "عهد", "مها", "سها", "لمى", "نهى", "هدى", "سما", "رعد", "صقر",
    "نمر", "قمر", "سحر", "عبد",
})

WORDS = frozenset({
    "سنع", "ملك", "عسل", "بحر", "نصر", "سلم", "حلم", "امل", "كرم", "علم",
    "دار", "بلد", "ورد", "نهر", "سور", "اسد", "حصن", "هلا", "حلا", "دلع",
    "ابو",
})

# column order of data/processed/plates_features.csv
FEATURE_COLUMNS = [
    "n_digits", "repeated_digits", "repeated_letters", "is_year", "is_tribe",
    "digit_lock", "is_sequential", "letter_lock", "is_name", "is_word", "is_on_bid",
]

# one column per letter position, in reading order (same as notebooks/04-Model.ipynb)
LETTER_COLUMNS = ["letter_1", "letter_2", "letter_3"]
MODEL_COLUMNS = FEATURE_COLUMNS + LETTER_COLUMNS


def make_features(plate: Plate, on_bid: bool = False) -> dict:
    """Features for one plate, as {column: int}."""
    digits, letters, number = plate.digits, plate.letters, plate.number
    long_enough = plate.n_digits >= 3

    return {
        "n_digits": plate.n_digits,
        "repeated_digits": len(digits) - len(set(digits)),
        "repeated_letters": len(letters) - len(set(letters)),
        "is_year": int(1950 <= number <= 2030 or 1380 <= number <= 1450),
        "is_tribe": int(number in TRIBE_NUMBERS),
        "digit_lock": int(plate.n_digits >= 2 and digits[0] == digits[-1]),
        "is_sequential": int(long_enough and (digits in "0123456789" or digits in "9876543210")),
        "letter_lock": int(letters[0] == letters[-1]),
        "is_name": int(letters in NAMES),
        "is_word": int(letters in WORDS),
        "is_on_bid": int(on_bid),
    }


def add_letter_columns(frame: pd.DataFrame, letters) -> pd.DataFrame:
    """Copy of frame with one column per letter position (one-hot encoded inside the model)."""
    frame = frame.copy()
    letters = pd.Series(list(letters), index=frame.index)
    for i, col in enumerate(LETTER_COLUMNS):
        frame[col] = letters.str[i]
    return frame


def make_model_input(plates, on_bid: bool = False) -> pd.DataFrame:
    """Model input for parsed plates: the engineered features plus the letter columns."""
    plates = list(plates)
    rows = pd.DataFrame([make_features(p, on_bid) for p in plates], columns=FEATURE_COLUMNS)
    return add_letter_columns(rows, [p.letters for p in plates])


def make_features_frame(letters, numbers, on_bid=None) -> pd.DataFrame:
    """Features for many plates (e.g. a training DataFrame's columns)."""
    letters, numbers = list(letters), list(numbers)
    on_bid = [False] * len(letters) if on_bid is None else list(on_bid)
    rows = [
        make_features(parse_plate(l, n), b)
        for l, n, b in zip(letters, numbers, on_bid)
    ]
    return pd.DataFrame(rows, columns=FEATURE_COLUMNS)
