"""Parse and validate Saudi plate text (letters + digits)."""

from dataclasses import dataclass

# the 17 letters used on Saudi plates (same set as the cleaning notebook)
PLATE_LETTERS = "ابحدرسصطعقكلمنهوى"

# Latin letters printed on the plate next to the Arabic ones
LATIN_TO_ARABIC = {
    "A": "ا", "B": "ب", "J": "ح", "D": "د", "R": "ر", "S": "س",
    "X": "ص", "T": "ط", "E": "ع", "G": "ق", "K": "ك", "L": "ل",
    "Z": "م", "N": "ن", "H": "ه", "U": "و", "V": "ى",
}

# same normalization as the cleaning notebook
LETTER_FIXES = {"أ": "ا", "إ": "ا", "آ": "ا", "ي": "ى", "ھ": "ه", "ة": "ه"}

# Arabic-Indic and Persian digits -> 0-9
DIGIT_TABLE = str.maketrans("٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹", "01234567890123456789")

N_LETTERS = 3
MAX_DIGITS = 4


class InvalidPlate(ValueError):
    """Raised when the text is not a valid Saudi plate."""


@dataclass(frozen=True)
class Plate:
    letters: str  # 3 Arabic plate letters, in reading order
    digits: str  # 1-4 digits, no leading zero

    @property
    def number(self) -> int:
        return int(self.digits)

    @property
    def n_digits(self) -> int:
        return len(self.digits)


def normalize_letters(text: str) -> str:
    """Remove spaces and tatweel, unify letter forms, convert Latin plate letters."""
    text = str(text).replace(" ", "").replace("ـ", "").upper()
    return "".join(LETTER_FIXES.get(ch, LATIN_TO_ARABIC.get(ch, ch)) for ch in text)


def normalize_digits(text) -> str:
    """Remove spaces and convert Arabic-Indic digits to 0-9."""
    return str(text).replace(" ", "").translate(DIGIT_TABLE)


def parse_plate(letters: str, digits) -> Plate:
    """Normalize and validate plate letters and digits; raise InvalidPlate if wrong."""
    letters = normalize_letters(letters)
    digits = normalize_digits(digits)

    if len(letters) != N_LETTERS:
        raise InvalidPlate(f"a plate has {N_LETTERS} letters, got {len(letters)}")
    bad = sorted(set(letters) - set(PLATE_LETTERS))
    if bad:
        raise InvalidPlate(f"not plate letters: {' '.join(bad)}")

    if not digits.isdigit() or not 1 <= len(digits) <= MAX_DIGITS:
        raise InvalidPlate(f"a plate has 1-{MAX_DIGITS} digits, got {digits!r}")
    if digits[0] == "0":
        raise InvalidPlate("the plate number cannot start with 0")

    return Plate(letters, digits)
