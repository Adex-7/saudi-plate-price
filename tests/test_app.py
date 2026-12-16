from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from plate_price.predict import MODEL_PATH

APP = str(Path(__file__).resolve().parents[1] / "app" / "streamlit_app.py")
pytestmark = pytest.mark.skipif(not MODEL_PATH.exists(), reason="run `python -m plate_price.train` first")


def run_app(digits=None, lang=None, theme=None, letters=None):
    at = AppTest.from_file(APP, default_timeout=30)
    if lang:
        at.session_state["lang"] = lang
    if theme:
        at.session_state["theme"] = theme
    at.run()
    for i, ch in enumerate(letters or []):
        at.selectbox(key=f"letter_{i}").set_value(ch)
    if digits is not None:
        at.text_input(key="digits").set_value(digits)
    return at.run()


def page(at):
    return " ".join(m.value for m in at.markdown)


def test_starts_in_arabic_light_and_asks_for_digits():
    at = run_app()
    assert not at.exception
    assert "تقدير سعر اللوحة السعودية" in page(at)
    assert "msg-info" in page(at) and "msg-error" not in page(at)


def test_theme_follows_the_system_by_default():
    at = run_app()
    assert at.session_state["theme"] == "auto"


@pytest.mark.parametrize("lang, currency", [("العربية", "ريال"), ("English", "SAR")])
@pytest.mark.parametrize("theme", ["auto", "light", "dark"])
def test_estimate_in_both_languages_and_themes(lang, currency, theme):
    at = run_app("2282", lang=lang, theme=theme)
    assert not at.exception
    text = page(at)
    assert currency in text and 'class="price"' in text and "msg-error" not in text


def test_arabic_indic_digits_work():
    at = run_app("٢٢٨٢", lang="English")
    assert not at.exception
    assert "SAR" in page(at) and "msg-error" not in page(at)


@pytest.mark.parametrize("digits, message", [
    ("0123", "cannot start with 0"),
    ("12a", "1 to 4 digits"),
])
def test_friendly_errors(digits, message):
    at = run_app(digits, lang="English")
    assert not at.exception
    assert "msg-error" in page(at) and message in page(at)


def test_rare_plate_warning():
    assert "msg-warn" in page(run_app("8888", lang="English"))
    assert "msg-warn" not in page(run_app("2851", lang="English"))


def test_feature_chips():
    text = page(run_app("8888", lang="English"))
    assert "Identical digits" in text and "4 digits" in text


def test_letters_change_the_plate():
    at = run_app("505", lang="English", letters=["ح", "س", "ن"])
    assert not at.exception
    text = page(at)
    assert "Name" in text and "Tribe number" in text


@pytest.mark.parametrize("lang, label", [("العربية", "قدّر السعر"), ("English", "Estimate price")])
def test_estimate_button(lang, label):
    at = run_app("2282", lang=lang)
    button = at.button(key="go")
    assert button.label == label
    at = button.click().run()
    assert not at.exception and 'class="price"' in page(at)


def test_heat_bar_and_range_legend():
    text = page(run_app("2282", lang="English"))
    assert 'class="heat"' in text and "Most likely" in text and "Possible" in text
    assert "75%" in text and "96%" in text


@pytest.mark.parametrize("lang, name", [("العربية", "ثمن"), ("English", "Thaman")])
def test_brand_name_and_logo(lang, name):
    text = page(run_app(lang=lang))
    assert f'alt="{name}"' in text and "data:image/png;base64," in text
