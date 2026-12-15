"""Bilingual (AR/EN) web demo for the plate price estimator, with light and dark mode.

Run from the project root:

    streamlit run app/streamlit_app.py
"""

from __future__ import annotations

import base64
import html
import sys
from pathlib import Path

import streamlit as st

# make `plate_price` importable without installing the package (e.g. on Streamlit Community Cloud)
SRC = Path(__file__).resolve().parents[1] / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from plate_price.features import make_features  # noqa: E402
from plate_price.plate import LATIN_TO_ARABIC, PLATE_LETTERS, InvalidPlate, normalize_digits, parse_plate  # noqa: E402
from plate_price.predict import estimate, load_model  # noqa: E402

# ---- brand ----------------------------------------------------------------------------------------
APP_NAME = {"ar": "ثمن", "en": "Thaman"}
LOGO = Path(__file__).resolve().parent / "assets" / "logo.png"
# inline the logo so it shows inside the HTML header (a local path would not load in the browser)
LOGO_SRC = "data:image/png;base64," + base64.b64encode(LOGO.read_bytes()).decode()
REPO_URL = "https://github.com/Adex-7/saudi-plate-price"

ARABIC_TO_LATIN = {ar: en for en, ar in LATIN_TO_ARABIC.items()}
ARABIC_DIGITS = str.maketrans("0123456789", "٠١٢٣٤٥٦٧٨٩")

# ---- Black & Gold theme ---------------------------------------------------------------------------
THEMES = {
    "light": {
        "bg": "#f7f5f0", "surface": "#ffffff", "surface-2": "#f1ede3", "border": "#e4ddcd",
        "text": "#1a1814", "muted": "#6e675a", "accent": "#8f6b10", "on-accent": "#ffffff",
        "accent-soft": "#f3ead2", "accent-text": "#7d5d0c", "warn-bg": "#f9ecd0", "warn-text": "#6a4700",
        "error-bg": "#fbe3df", "error-text": "#8a1f12",
        "shadow": "0 1px 2px rgba(26,24,20,.06), 0 4px 16px rgba(26,24,20,.05)",
    },
    "dark": {
        "bg": "#0c0c0b", "surface": "#161513", "surface-2": "#1e1d1a", "border": "#2e2c27",
        "text": "#f1ede4", "muted": "#a8a091", "accent": "#d6a92e", "on-accent": "#171204",
        "accent-soft": "#3a3017", "accent-text": "#e7bd4f", "warn-bg": "#3a2c12", "warn-text": "#f1d58e",
        "error-bg": "#3d1a14", "error-text": "#f4b3a6",
        "shadow": "0 1px 2px rgba(0,0,0,.4), 0 6px 20px rgba(0,0,0,.35)",
    },
}

TEXT = {
    "en": {
        "tagline": "Saudi plate price estimator",
        "intro": "Pick the letters, type the numbers, then tap Estimate.",
        "go": "Estimate price",
        "letters": "Letters",
        # letter 1 is the right-most letter on the plate (Arabic reading order); the Latin row is mirrored
        "letter_n": ["Right letter", "Middle letter", "Left letter"],
        "digits": "Numbers",
        "digits_help": "1 to 4 digits, e.g. 2282",
        "sees": "What the model sees",
        "enter_digits": "Enter the plate numbers to see an estimate.",
        "estimate": "Estimated price",
        "range": "Price range",
        "range_note": "The darker the bar, the more likely the price. Share of similar plates (test set) in each range:",
        "likely": "Most likely",
        "possible": "Possible",
        "range_fmt": "{low} – {high} {sar}",
        "sar": "SAR",
        "rare": ("<b>Rare plate type.</b> There are only a few plates like this in the data and their prices vary "
                 "a lot, so the real price can be much higher (or lower) than this estimate."),
        "disclaimer": ("Estimates come from a model trained on publicly available listings from Saudi online "
                       "marketplaces. They are not an official valuation and not financial advice."),
        "about": "About the model",
        "about_body": ("A gradient-boosting model trained on {n:,} plate listings. It uses only the plate itself: "
                       "number of digits, repeated digits and letters, patterns such as years, tribe numbers, names "
                       "and words, and the letters themselves.<br><br>On plates it had not seen, the typical error "
                       "was about {err:.0f}% (R² {r2:.2f} on log price). Listing prices are asking prices, so even "
                       "plates that look alike are often listed at very different prices.<br><br>"
                       '<a href="{repo}" target="_blank" rel="noopener">Code and model card on GitHub</a>'),
        "errors": {
            "digits_format": "Numbers must be 1 to 4 digits.",
            "leading_zero": "Plate numbers cannot start with 0.",
            "letters": "Choose 3 plate letters.",
        },
        "chips": {
            "digits": "{n} digits", "digit": "1 digit", "all_same_digits": "Identical digits",
            "repeated_digits": "Repeated digits", "all_same_letters": "Identical letters",
            "repeated_letter": "Repeated letter", "sequential": "Sequential", "year": "Year", "tribe": "Tribe number",
            "name": "Name", "word": "Word", "digit_lock": "Digit lock", "letter_lock": "Letter lock",
        },
    },
    "ar": {
        "tagline": "تقدير سعر اللوحة السعودية",
        "intro": "اختر الحروف واكتب الأرقام، ثم اضغط «قدّر السعر».",
        "go": "قدّر السعر",
        "letters": "الحروف",
        "letter_n": ["الحرف الأول", "الحرف الثاني", "الحرف الثالث"],
        "digits": "الأرقام",
        "digits_help": "من رقم إلى 4 أرقام، مثل 2282",
        "sees": "ما يلاحظه النموذج",
        "enter_digits": "أدخل أرقام اللوحة لعرض التقدير.",
        "estimate": "السعر التقديري",
        "range": "نطاق السعر",
        "range_note": "كلما كان الشريط أغمق كان السعر أرجح. نسبة اللوحات المشابهة (في بيانات الاختبار) ضمن كل نطاق:",
        "likely": "الأرجح",
        "possible": "ممكن",
        "range_fmt": "من {low} إلى {high} {sar}",
        "sar": "ريال",
        "rare": ("<b>لوحة نادرة.</b> عدد اللوحات المشابهة في البيانات قليل وأسعارها متفاوتة جدًا، "
                 "وقد يكون السعر الحقيقي أعلى بكثير (أو أقل) من هذا التقدير."),
        "disclaimer": ("التقدير ناتج عن نموذج تم تدريبه على إعلانات متاحة للعموم من منصات سعودية على الإنترنت، "
                       "وهو ليس تقييمًا رسميًا ولا نصيحة مالية."),
        "about": "عن النموذج",
        "about_body": ("نموذج Gradient Boosting تم تدريبه على {n:,} إعلان لوحة. يعتمد على اللوحة نفسها فقط: "
                       "عدد الأرقام، والأرقام والحروف المكررة، وأنماط مثل السنوات وأرقام القبائل والأسماء "
                       "والكلمات، والحروف نفسها.<br><br>على لوحات لم يرها النموذج كان الخطأ المعتاد حوالي "
                       "{err:.0f}٪ (R² = {r2:.2f} على لوغاريتم السعر). الأسعار في الإعلانات هي أسعار يطلبها البائع، "
                       "لذلك قد تُعرض لوحات متشابهة بأسعار مختلفة جدًا.<br><br>"
                       '<a href="{repo}" target="_blank" rel="noopener">الكود وبطاقة النموذج على GitHub</a>'),
        "errors": {
            "digits_format": "الأرقام يجب أن تكون من رقم إلى 4 أرقام.",
            "leading_zero": "رقم اللوحة لا يبدأ بصفر.",
            "letters": "اختر 3 حروف للوحة.",
        },
        "chips": {
            "digits": "{n} أرقام", "digit": "رقم واحد", "all_same_digits": "أرقام متطابقة",
            "repeated_digits": "أرقام مكررة", "all_same_letters": "حروف متطابقة", "repeated_letter": "حرف مكرر",
            "sequential": "أرقام متسلسلة", "year": "سنة", "tribe": "رقم قبيلة", "name": "اسم", "word": "كلمة",
            "digit_lock": "قفل أرقام", "letter_lock": "قفل حروف",
        },
    },
}

BASE_CSS = """
@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Sans+Arabic:wght@400;500;600;700&display=swap');
html, body, .stApp, .stApp p, .stApp label, .stApp input, .stApp button, .stApp li, .stApp h1, .stApp h2, .stApp h3 {
  font-family: 'IBM Plex Sans Arabic', system-ui, sans-serif; }

/* page */
.stApp { background: var(--bg); color: var(--text); }
header[data-testid="stHeader"] { background: transparent; }
[data-testid="stToolbar"] button, [data-testid="stToolbar"] a, [data-testid="stToolbar"] span { color: var(--muted) !important; }
.block-container { max-width: 1000px; padding-top: 3.5rem; padding-bottom: 3rem; }
.stApp p, .stApp label, [data-testid="stWidgetLabel"] p { color: var(--text); }
[data-testid="stTooltipIcon"] svg, [data-testid="stTooltipHoverTarget"] svg { stroke: var(--muted); color: var(--muted); }

/* header */
.brand { display: flex; align-items: center; gap: 14px; }
.logo { width: 56px; height: 56px; border-radius: 14px; flex: none; display: block;
        box-shadow: 0 0 0 1px var(--border); }
.brand-name { font-size: 1.55rem; font-weight: 700; line-height: 1.2; color: var(--text); }
.brand-tag { color: var(--muted); font-size: .95rem; }
.intro { color: var(--muted); margin: 6px 0 4px; }

/* segmented toggles: keep the pill shape in both directions */
[data-testid="stButtonGroup"] { direction: ltr; justify-content: flex-end; }
[data-testid="stButtonGroup"] button { background: var(--surface-2) !important; color: var(--muted) !important;
  border-color: var(--border) !important; }
[data-testid="stButtonGroup"] button p, [data-testid="stButtonGroup"] button span { color: inherit !important; }
[data-testid="stButtonGroup"] button[aria-checked="true"] { background: var(--accent) !important;
  color: var(--on-accent) !important; border-color: var(--accent) !important; }

/* keep the letter boxes and the two toggles in one row on phones too (Streamlit stacks columns < 640px) */
.st-key-letters [data-testid="stHorizontalBlock"], .st-key-controls [data-testid="stHorizontalBlock"] {
  flex-wrap: nowrap !important; gap: .5rem !important; }
.st-key-letters [data-testid="stColumn"], .st-key-controls [data-testid="stColumn"] {
  min-width: 0 !important; width: auto !important; flex: 1 1 0 !important; }
.st-key-controls [data-testid="stColumn"]:last-child { flex: 0 0 auto !important; }

/* cards: the keyed containers */
.st-key-inputs, .st-key-result { background: var(--surface); border: 1px solid var(--border); border-radius: 16px;
  padding: 18px 18px 16px; box-shadow: var(--shadow); }
.section-label { font-size: .82rem; font-weight: 600; color: var(--muted); margin: 2px 0 2px; letter-spacing: .02em; }

/* inputs (Streamlit 1.68 builds these with React Aria) */
.stSelectbox .react-aria-ComboBox > div, .stTextInput .react-aria-TextField > div {
  background: var(--surface-2) !important; border-color: var(--border) !important; }
.stSelectbox .react-aria-ComboBox > div:focus-within, .stTextInput .react-aria-TextField > div:focus-within {
  border-color: var(--accent) !important; }
.stApp input { color: var(--text) !important; -webkit-text-fill-color: var(--text); caret-color: var(--accent); }
.stApp input::placeholder { color: var(--muted) !important; -webkit-text-fill-color: var(--muted); opacity: .7; }
.stSelectbox .react-aria-ComboBox button, .stSelectbox .react-aria-ComboBox button svg { color: var(--muted) !important; }
.stTextInput .react-aria-TextField > div > div { color: var(--muted) !important; }  /* the 4/4 counter */
/* dropdown menu (rendered outside the app container) */
.react-aria-Popover, [role="listbox"] { background: var(--surface) !important; border-color: var(--border) !important;
  color: var(--text) !important; }
[role="listbox"] [role="option"] { color: var(--text) !important; background: transparent !important; }
[role="listbox"] [role="option"][data-focused], [role="listbox"] [role="option"][data-hovered],
[role="listbox"] [role="option"][aria-selected="true"] { background: var(--surface-2) !important; }

/* the keypad script takes no space (its empty element would otherwise add a gap) */
[data-testid="stElementContainer"]:has(> [data-testid="stHtml"] > script) { display: none; }

/* primary button */
[data-testid="stBaseButton-primary"] { background: var(--accent) !important; border-color: var(--accent) !important;
  color: var(--on-accent) !important; font-weight: 600; min-height: 44px; border-radius: 10px; margin-top: 4px; }
[data-testid="stBaseButton-primary"] p { color: inherit !important; font-weight: 600; }
[data-testid="stBaseButton-primary"]:hover { filter: brightness(1.08); }

/* chips */
.chips-wrap { margin-top: 10px; padding-bottom: 8px; }
.chips { display: flex; flex-wrap: wrap; gap: 6px; margin-top: 6px; }
.chip { background: var(--accent-soft); color: var(--accent-text); border-radius: 999px; padding: 3px 11px;
        font-size: .8rem; font-weight: 600; }

/* plate (always white, like a real plate) */
.plate { display: flex; align-items: stretch; margin: 4px auto 16px; width: min(100%, 360px); background: #fff;
         color: #111; border: 3px solid #111; border-radius: 10px; overflow: hidden; direction: ltr;
         box-shadow: 0 2px 10px rgba(0,0,0,.18); }
.plate-half { flex: 1; text-align: center; }
.plate-divider { width: 3px; background: #111; }
.plate-row { font-size: clamp(1.4rem, 6vw, 2rem); font-weight: 700; letter-spacing: .08em; line-height: 1.3; }
.plate-row + .plate-row { border-top: 2px solid #111; }
.plate-letters { display: flex; flex-direction: row-reverse; justify-content: center; gap: .55rem; }
.plate-empty { color: #b9b4a8; }

/* result */
.price-label { color: var(--muted); font-size: .85rem; }
.price { font-size: clamp(2.1rem, 8vw, 2.9rem); font-weight: 700; line-height: 1.15; color: var(--accent-text);
         margin: 2px 0 10px; }
.range-label { color: var(--muted); font-size: .85rem; margin-bottom: 6px; }
/* heat bar: spans +/- 2 spreads; color strength follows a bell curve, darkest at the estimate */
.heat { position: relative; height: 14px; border-radius: 999px; margin: 10px 0 4px; direction: ltr;
  background: linear-gradient(90deg,
    color-mix(in srgb, var(--accent) 12%, var(--accent-soft)) 0%,
    color-mix(in srgb, var(--accent) 32%, var(--accent-soft)) 12.5%,
    color-mix(in srgb, var(--accent) 60%, var(--accent-soft)) 25%,
    color-mix(in srgb, var(--accent) 88%, var(--accent-soft)) 37.5%,
    var(--accent) 50%,
    color-mix(in srgb, var(--accent) 88%, var(--accent-soft)) 62.5%,
    color-mix(in srgb, var(--accent) 60%, var(--accent-soft)) 75%,
    color-mix(in srgb, var(--accent) 32%, var(--accent-soft)) 87.5%,
    color-mix(in srgb, var(--accent) 12%, var(--accent-soft)) 100%); }
.heat .tick { position: absolute; top: -5px; bottom: -5px; width: 2px; border-radius: 2px; background: var(--text);
  opacity: .55; transform: translateX(-50%); }
.heat .dot { position: absolute; top: 50%; left: 50%; width: 20px; height: 20px; transform: translate(-50%, -50%);
              border-radius: 50%; background: var(--accent); border: 3px solid var(--surface); }
.range-note { color: var(--muted); font-size: .8rem; margin: 10px 0 6px; }
.legend { display: grid; grid-template-columns: auto auto 1fr auto; gap: 6px 10px; align-items: center; }
.legend .sw { width: 22px; height: 10px; border-radius: 999px; }
.legend .sw-likely { background: color-mix(in srgb, var(--accent) 75%, var(--accent-soft)); }
.legend .sw-possible { background: color-mix(in srgb, var(--accent) 22%, var(--accent-soft)); }
.legend .name { color: var(--muted); font-size: .85rem; }
.legend .val { font-weight: 600; font-size: .95rem; }
.legend .pct { color: var(--muted); font-size: .85rem; text-align: end; }

/* messages */
.msg { border-radius: 10px; padding: 10px 12px; font-size: .9rem; margin-top: 12px; }
.msg-info { background: var(--surface-2); color: var(--muted); }
.msg-warn { background: var(--warn-bg); color: var(--warn-text); }
.msg-error { background: var(--error-bg); color: var(--error-text); }

/* footer */
.disclaimer { color: var(--muted); font-size: .8rem; margin-top: 14px; }
details.about { margin-top: 10px; background: var(--surface); border: 1px solid var(--border); border-radius: 12px;
                padding: 10px 14px; color: var(--text); }
details.about summary { cursor: pointer; font-weight: 600; }
details.about div { color: var(--muted); font-size: .9rem; margin-top: 8px; line-height: 1.7; }
details.about a { color: var(--accent-text); }
"""

# Phones open the number pad only when the input has inputmode="numeric"; Streamlit has no option for it, so
# this fixed script adds the attributes and re-adds them whenever Streamlit redraws the box.
KEYPAD_JS = """
<script>
(() => {
  const apply = () => {
    const box = document.querySelector('.st-key-digits input');
    if (!box || box.getAttribute('inputmode') === 'numeric') return;
    box.setAttribute('inputmode', 'numeric');
    box.setAttribute('pattern', '[0-9]*');
    box.setAttribute('enterkeyhint', 'go');
    box.setAttribute('autocomplete', 'off');
  };
  apply();
  if (!window.__plateKeypadObserver) {
    window.__plateKeypadObserver = new MutationObserver(apply);
    window.__plateKeypadObserver.observe(document.body, { childList: true, subtree: true });
  }
})();
</script>
"""

RTL_CSS = """
.stApp, .stMarkdown, [data-testid="stWidgetLabel"], [data-testid="stCaptionContainer"] { direction: rtl; text-align: right; }
.plate, .plate * { text-align: center; }
.stApp input { direction: ltr; text-align: left; }  /* digits read left to right and stay clear of the 4/4 counter */
"""


def theme_css(mode: str, code: str) -> str:
    variables = "".join(f"--{k}: {v};" for k, v in THEMES[mode].items())
    rtl = RTL_CSS if code == "ar" else ""
    return f"<style>:root {{ {variables} color-scheme: {mode}; }}{BASE_CSS}{rtl}</style>"


def round_price(price: float) -> int:
    """Round to a precision that matches how uncertain the estimate is."""
    step = 50 if price < 1_000 else 100 if price < 10_000 else 500 if price < 100_000 else 1_000
    return int(round(price / step) * step)


def money(value: float, t: dict) -> str:
    return f"{round_price(value):,} {t['sar']}"


def is_rare(plate) -> bool:
    """Plate types with few examples in the data: estimates are least reliable here."""
    f = make_features(plate)
    all_same_digits = f["n_digits"] >= 2 and f["repeated_digits"] == f["n_digits"] - 1
    return f["n_digits"] == 1 or all_same_digits or f["repeated_letters"] == 2


def feature_chips(plate, t: dict) -> list[str]:
    """Short labels for the plate patterns the model uses."""
    f, c = make_features(plate), t["chips"]
    chips = [c["digit"] if f["n_digits"] == 1 else c["digits"].format(n=f["n_digits"])]
    if f["n_digits"] >= 2 and f["repeated_digits"] == f["n_digits"] - 1:
        chips.append(c["all_same_digits"])
    elif f["repeated_digits"]:
        chips.append(c["repeated_digits"])
    if f["repeated_letters"] == 2:
        chips.append(c["all_same_letters"])
    elif f["repeated_letters"] == 1:
        chips.append(c["repeated_letter"])
    for key, label in [("is_sequential", "sequential"), ("is_year", "year"), ("is_tribe", "tribe"),
                       ("is_name", "name"), ("is_word", "word"), ("digit_lock", "digit_lock"),
                       ("letter_lock", "letter_lock")]:
        if f[key]:
            chips.append(c[label])
    return chips


def plate_html(letters: list[str], digits: str) -> str:
    """Plate preview: numbers on the left, letters on the right; Arabic on top, Latin below.
    Each Latin letter sits under its Arabic letter (letters read right to left)."""
    shown = digits if digits.isdigit() else ""
    ar_digits = shown.translate(ARABIC_DIGITS) or '<span class="plate-empty">٠٠٠٠</span>'
    en_digits = shown or '<span class="plate-empty">0000</span>'
    ar_letters = "".join(f"<span>{ch}</span>" for ch in letters)
    en_letters = "".join(f"<span>{ARABIC_TO_LATIN.get(ch, '')}</span>" for ch in letters)
    return (
        '<div class="plate" role="img" aria-label="plate preview">'
        f'<div class="plate-half"><div class="plate-row">{ar_digits}</div><div class="plate-row">{en_digits}</div></div>'
        '<div class="plate-divider"></div>'
        f'<div class="plate-half"><div class="plate-row plate-letters">{ar_letters}</div>'
        f'<div class="plate-row plate-letters">{en_letters}</div></div>'
        "</div>"
    )


def message(kind: str, body: str) -> str:
    role = "alert" if kind == "error" else "status"
    return f'<div class="msg msg-{kind}" role="{role}">{body}</div>'


def friendly_error(digits: str, t: dict) -> str | None:
    """A message in the chosen language, or None when the digits are fine."""
    d = normalize_digits(digits)
    if not (d.isdigit() and 1 <= len(d) <= 4):
        return t["errors"]["digits_format"]
    if d[0] == "0":
        return t["errors"]["leading_zero"]
    return None


def result_html(plate, t: dict) -> str:
    e = estimate(plate)
    m = load_model()["metrics"]

    def span(low: float, high: float) -> str:
        return t["range_fmt"].format(low=f"{round_price(low):,}", high=f"{round_price(high):,}", sar=t["sar"])

    def pct(share: float) -> str:
        return f"{share * 100:.0f}{'٪' if t is TEXT['ar'] else '%'}"

    # the bar spans +/- 2 spreads, so the "most likely" range (+/- 1) sits between 25% and 75%
    out = (f'<div class="price-label">{t["estimate"]}</div><div class="price">{money(e["price"], t)}</div>'
           f'<div class="range-label">{t["range"]}</div>'
           '<div class="heat" role="img" aria-label="price range">'
           '<div class="tick" style="left:25%"></div><div class="tick" style="left:75%"></div>'
           '<div class="dot"></div></div>'
           f'<div class="range-note">{t["range_note"]}</div>'
           '<div class="legend">'
           f'<span class="sw sw-likely"></span><span class="name">{t["likely"]}</span>'
           f'<span class="val">{span(e["low"], e["high"])}</span><span class="pct">{pct(m["range_coverage_1x"])}</span>'
           f'<span class="sw sw-possible"></span><span class="name">{t["possible"]}</span>'
           f'<span class="val">{span(e["low_wide"], e["high_wide"])}</span>'
           f'<span class="pct">{pct(m["range_coverage_2x"])}</span>'
           '</div>')
    if is_rare(plate):
        out += message("warn", t["rare"])
    return out


def main() -> None:
    st.set_page_config(page_title="Thaman | ثمن", page_icon=str(LOGO), layout="centered")

    head_brand, head_controls = st.columns([0.6, 0.4], vertical_alignment="center")
    # two toggles side by side; in Arabic the RTL layout puts the language toggle on the outer edge
    with head_controls, st.container(key="controls"):
        lang_col, theme_col = st.columns([0.7, 0.3], gap="small")
    with lang_col:
        lang = st.segmented_control("Language / اللغة", ["العربية", "English"], default="العربية",
                                    key="lang", label_visibility="collapsed") or "العربية"
    with theme_col:
        mode = st.segmented_control("Theme", ["light", "dark"], default="light", key="theme",
                                    format_func=lambda m: ":material/light_mode:" if m == "light"
                                    else ":material/dark_mode:", label_visibility="collapsed") or "light"
    code = "ar" if lang == "العربية" else "en"
    t = TEXT[code]
    st.html(theme_css(mode, code))

    with head_brand:
        st.markdown(f'<div class="brand"><img class="logo" src="{LOGO_SRC}" alt="{APP_NAME[code]}"><div>'
                    f'<div class="brand-name">{APP_NAME[code]}</div><div class="brand-tag">{t["tagline"]}</div>'
                    f'</div></div><div class="intro">{t["intro"]}</div>', unsafe_allow_html=True)

    inputs_col, result_col = st.columns([1, 1.15], gap="medium")
    with inputs_col, st.container(key="inputs"):
        st.markdown(f'<div class="section-label">{t["letters"]}</div>', unsafe_allow_html=True)
        options = list(PLATE_LETTERS)
        if code == "ar":
            label = lambda ch: f"{ch}   ({ARABIC_TO_LATIN[ch]})"  # noqa: E731
        else:
            label = lambda ch: f"{ARABIC_TO_LATIN[ch]}   ({ch})"  # noqa: E731
        # the boxes sit like the letters on the plate: letter 1 on the right. In Arabic the RTL layout already
        # puts the first column on the right; in English the columns run left to right, so fill them mirrored
        order = [0, 1, 2] if code == "ar" else [2, 1, 0]
        defaults = ["ب", "د", "ر"]
        letters = [""] * 3
        letter_row = st.container(key="letters")
        for col, i in zip(letter_row.columns(3), order):
            with col:
                letters[i] = st.selectbox(t["letter_n"][i], options, index=options.index(defaults[i]),
                                          format_func=label, key=f"letter_{i}")
        digits = st.text_input(t["digits"], max_chars=4, placeholder="2282", help=t["digits_help"],
                               key="digits").strip()
        # the text box only sends its value on Enter or when it loses focus; tapping this button does
        # both on phones too, so nobody has to know about the Enter key
        st.button(t["go"], type="primary", width="stretch", key="go")
        st.html(KEYPAD_JS, unsafe_allow_javascript=True)
        chips_slot = st.empty()

    plate, error = None, None
    if digits:
        error = friendly_error(digits, t)
        if not error:
            try:
                plate = parse_plate("".join(letters), digits)
            except InvalidPlate:
                error = t["errors"]["letters"]

    with result_col, st.container(key="result"):
        st.markdown(plate_html(letters, normalize_digits(digits) if digits else ""), unsafe_allow_html=True)
        if not digits:
            st.markdown(message("info", t["enter_digits"]), unsafe_allow_html=True)
        elif error:
            st.markdown(message("error", html.escape(error)), unsafe_allow_html=True)
        else:
            st.markdown(result_html(plate, t), unsafe_allow_html=True)

    if plate is not None:
        chips = "".join(f'<span class="chip">{c}</span>' for c in feature_chips(plate, t))
        chips_slot.markdown(f'<div class="chips-wrap"><div class="section-label">{t["sees"]}</div>'
                            f'<div class="chips">{chips}</div></div>', unsafe_allow_html=True)

    bundle = load_model()
    m = bundle["metrics"]
    about = t["about_body"].format(n=bundle["n_plates"], err=m["test_median_pct_error"], r2=m["test_r2_log"],
                                   repo=REPO_URL)
    st.markdown(f'<div class="disclaimer">{t["disclaimer"]}</div>'
                f'<details class="about"><summary>{t["about"]}</summary><div>{about}</div></details>',
                unsafe_allow_html=True)


main()
