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
        # hero: cream & gold in light mode
        "hero-bg": ("radial-gradient(90% 130% at 100% 0%, rgba(214,169,46,.22), transparent 60%), "
                    "radial-gradient(60% 90% at 0% 100%, rgba(214,169,46,.10), transparent 60%), "
                    "linear-gradient(135deg, #fffdf8 0%, #f4ecd7 100%)"),
        "hero-border": "rgba(143,107,16,.26)", "hero-text": "#1a1814", "hero-sub": "#4a4337",
        "hero-eyebrow": "#8f6b10", "hero-deco": "rgba(143,107,16,.13)",
        "hero-name": "linear-gradient(180deg, #c3921f 0%, #8f6b10 60%, #6b500a 100%)",
        "hero-step-bg": "rgba(255,255,255,.75)", "hero-step-border": "rgba(143,107,16,.24)", "hero-step-text": "#4a4337",
        "hero-num-bg": "#8f6b10", "hero-num-text": "#ffffff",
        "hero-shadow": "0 1px 2px rgba(26,24,20,.05), 0 14px 34px -16px rgba(120,90,20,.35)",
        "hero-logo-ring": "0 0 0 1px rgba(143,107,16,.35), 0 10px 22px -6px rgba(26,24,20,.35)",
    },
    "dark": {
        "bg": "#0c0c0b", "surface": "#161513", "surface-2": "#1e1d1a", "border": "#2e2c27",
        "text": "#f1ede4", "muted": "#a8a091", "accent": "#d6a92e", "on-accent": "#171204",
        "accent-soft": "#3a3017", "accent-text": "#e7bd4f", "warn-bg": "#3a2c12", "warn-text": "#f1d58e",
        "error-bg": "#3d1a14", "error-text": "#f4b3a6",
        "shadow": "0 1px 2px rgba(0,0,0,.4), 0 6px 20px rgba(0,0,0,.35)",
        # hero: black & gold in dark mode, like the logo
        "hero-bg": ("radial-gradient(90% 130% at 100% 0%, rgba(214,169,46,.24), transparent 60%), "
                    "radial-gradient(60% 90% at 0% 100%, rgba(214,169,46,.10), transparent 60%), "
                    "linear-gradient(135deg, #1b1914 0%, #0b0b0a 100%)"),
        "hero-border": "rgba(214,169,46,.38)", "hero-text": "#f1ede4", "hero-sub": "#ece5d6",
        "hero-eyebrow": "#d6a92e", "hero-deco": "rgba(214,169,46,.16)",
        "hero-name": "linear-gradient(180deg, #f7df96 0%, #d6a92e 55%, #a67c16 100%)",
        "hero-step-bg": "rgba(255,255,255,.05)", "hero-step-border": "rgba(214,169,46,.28)", "hero-step-text": "#ddd5c4",
        "hero-num-bg": "#d6a92e", "hero-num-text": "#171204",
        "hero-shadow": "0 1px 2px rgba(0,0,0,.2), 0 18px 40px -14px rgba(0,0,0,.5)",
        "hero-logo-ring": "0 0 0 1px rgba(214,169,46,.45), 0 12px 28px rgba(0,0,0,.55)",
    },
}

# theme toggle: "auto" (the default) follows the visitor's system setting
THEME_ICONS = {"auto": ":material/brightness_auto:", "light": ":material/light_mode:", "dark": ":material/dark_mode:"}

TEXT = {
    "en": {
        "tagline": "Saudi plate price estimator",
        "steps": ["Pick the letters", "Type the numbers", "Get the estimate"],
        "card_in": "Your plate",
        "card_out": "Result",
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
        "range_note": ("The thick bar is the most likely range; the thin line is possible but less likely. "
                       "Share of similar plates (test set) in each range:"),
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
                       "and words, and the letters themselves.<br><br>On plates it had not seen, the median error "
                       "was about {err:,.0f} SAR (R² {r2:.2f} on log price). Listing prices are asking prices, so even "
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
        "steps": ["اختر الحروف", "اكتب الأرقام", "احصل على التقدير"],
        "card_in": "لوحتك",
        "card_out": "النتيجة",
        "go": "قدّر السعر",
        "letters": "الحروف",
        "letter_n": ["الحرف الأول", "الحرف الثاني", "الحرف الثالث"],
        "digits": "الأرقام",
        "digits_help": "من رقم إلى 4 أرقام، مثل 2282",
        "sees": "ما يلاحظه النموذج",
        "enter_digits": "أدخل أرقام اللوحة لعرض التقدير.",
        "estimate": "السعر التقديري",
        "range": "نطاق السعر",
        "range_note": ("الشريط العريض هو النطاق الأرجح، والخط الرفيع ممكن لكنه أقل احتمالًا. "
                       "نسبة اللوحات المشابهة (في بيانات الاختبار) ضمن كل نطاق:"),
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
                       "والكلمات، والحروف نفسها.<br><br>على لوحات لم يرها النموذج كان الخطأ الوسيط حوالي "
                       "{err:,.0f} ريال (R² = {r2:.2f} على لوغاريتم السعر). الأسعار في الإعلانات هي أسعار يطلبها البائع، "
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
.block-container { max-width: 1040px; padding-top: 3rem; padding-bottom: 3rem; }
.stApp p, .stApp label { color: var(--text); }
[data-testid="stWidgetLabel"] p { color: var(--muted); font-size: .88rem; font-weight: 500; }
/* the "?" help icon: Streamlit's own faint grey is hard to see, so use the gold accent */
.stApp [data-testid="stTooltipIcon"] svg { stroke: var(--accent-text) !important; color: var(--accent-text) !important;
  opacity: 1 !important; width: 18px; height: 18px; }
/* hide Streamlit's menu (the three dots) and the Deploy button: the app has its own theme toggle */
[data-testid="stMainMenu"], [data-testid="stAppDeployButton"] { display: none !important; }

/* hero: cream & gold in light mode, black & gold in dark mode */
.hero { position: relative; overflow: hidden; display: flex; align-items: center; gap: 26px; margin: 8px 0 22px;
  padding: 30px 34px; border-radius: 24px; color: var(--hero-text); border: 1px solid var(--hero-border);
  background: var(--hero-bg); box-shadow: var(--hero-shadow); }
/* a faint plate outline in the corner, echoing the logo */
.hero::after { content: ""; position: absolute; inset-inline-end: -60px; bottom: -70px; width: 300px; height: 190px;
  border: 2px solid var(--hero-deco); border-radius: 30px; transform: rotate(-10deg); pointer-events: none;
  background: linear-gradient(var(--hero-deco), var(--hero-deco)) center / 100% 2px no-repeat; }
.hero-logo { position: relative; z-index: 1; width: 108px; height: 108px; border-radius: 22px; flex: none; display: block;
  box-shadow: var(--hero-logo-ring); }
.hero-text { position: relative; z-index: 1; min-width: 0; }
.hero-eyebrow { color: var(--hero-eyebrow); font-size: .9rem; font-weight: 600; }
.hero-eyebrow.latin { font-size: .76rem; letter-spacing: .3em; text-transform: uppercase; }
.hero-name { font-size: clamp(2.5rem, 7vw, 3.5rem); font-weight: 700; line-height: 1.2; margin: 0 0 2px;
  background: var(--hero-name);
  -webkit-background-clip: text; background-clip: text; color: transparent; -webkit-text-fill-color: transparent; }
.hero-tag { font-size: clamp(1.02rem, 2.6vw, 1.22rem); font-weight: 500; color: var(--hero-sub); }
.hero-steps { display: flex; flex-wrap: wrap; gap: 8px; margin-top: 16px; }
.hero-step { display: inline-flex; align-items: center; gap: 8px; padding: 5px 13px; padding-inline-start: 5px;
  border-radius: 999px; background: var(--hero-step-bg); border: 1px solid var(--hero-step-border);
  color: var(--hero-step-text); font-size: .86rem; font-weight: 500; }
.hero-step b { display: grid; place-items: center; width: 22px; height: 22px; border-radius: 50%;
  background: var(--hero-num-bg); color: var(--hero-num-text); font-size: .76rem; font-weight: 700; }
@media (max-width: 640px) {
  .hero { padding: 22px 20px; gap: 16px; border-radius: 20px; }
  .hero-logo { width: 74px; height: 74px; border-radius: 16px; }
  .hero-step { font-size: .8rem; }
}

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
.st-key-inputs, .st-key-result { border: 1px solid var(--border); border-radius: 20px; padding: 22px 22px 18px;
  box-shadow: var(--shadow);
  background: linear-gradient(90deg, transparent, var(--accent), transparent) top / 100% 3px no-repeat, var(--surface); }
.card-head { display: flex; align-items: center; gap: 10px; margin: 0 0 12px; }
.card-head .num { display: grid; place-items: center; width: 30px; height: 30px; border-radius: 50%; flex: none;
  background: var(--accent-soft); color: var(--accent-text); font-weight: 700; font-size: .92rem; }
.card-head .title { font-size: 1.25rem; font-weight: 700; color: var(--text); line-height: 1.3; }
.section-label { font-size: .74rem; font-weight: 600; color: var(--muted); margin: 2px 0 2px; letter-spacing: .1em;
  text-transform: uppercase; }
.st-key-digits input { font-size: 1.2rem !important; font-weight: 600; letter-spacing: .12em; }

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
[data-testid="stBaseButton-primary"] { border-color: var(--accent) !important; color: var(--on-accent) !important;
  background: linear-gradient(180deg, color-mix(in srgb, var(--accent) 82%, #fff 18%), var(--accent)) !important;
  box-shadow: 0 8px 18px -10px var(--accent); font-weight: 600; min-height: 48px; border-radius: 12px; margin-top: 6px; }
[data-testid="stBaseButton-primary"] p { color: inherit !important; font-weight: 700; font-size: 1.02rem; }
[data-testid="stBaseButton-primary"]:hover { filter: brightness(1.08); }

/* chips */
.chips-wrap { margin-top: 14px; padding-top: 14px; padding-bottom: 6px; border-top: 1px solid var(--border); }
.chips { display: flex; flex-wrap: wrap; gap: 6px; margin-top: 6px; }
.chip { background: var(--accent-soft); color: var(--accent-text); border-radius: 999px; padding: 3px 11px;
        font-size: .8rem; font-weight: 600; }

/* plate (always white, like a real plate) */
.plate { display: flex; align-items: stretch; margin: 6px auto 18px; width: min(100%, 380px); background: #fff;
         color: #111; border: 3px solid #111; border-radius: 10px; overflow: hidden; direction: ltr;
         box-shadow: 0 2px 10px rgba(0,0,0,.18); }
.plate-half { flex: 1; text-align: center; }
.plate-divider { width: 3px; background: #111; }
.plate-row { font-size: clamp(1.4rem, 6vw, 2rem); font-weight: 700; letter-spacing: .08em; line-height: 1.3; }
.plate-row + .plate-row { border-top: 2px solid #111; }
.plate-letters { display: flex; flex-direction: row-reverse; justify-content: center; gap: .55rem; }
.plate-empty { color: #b9b4a8; }

/* result */
.price-box { text-align: center; padding: 16px 14px 14px; margin: 0 0 18px; border-radius: 16px;
  background: linear-gradient(180deg, var(--accent-soft), transparent);
  border: 1px solid color-mix(in srgb, var(--accent) 22%, transparent); }
.price-label { color: var(--muted); font-size: .9rem; font-weight: 500; }
.price { font-size: clamp(2.5rem, 9vw, 3.4rem); font-weight: 700; line-height: 1.15; color: var(--accent-text);
         margin: 4px 0 0; }
.price .cur { font-size: .42em; font-weight: 600; color: var(--muted); margin-inline-start: 6px; }
.range-label { color: var(--text); font-size: .98rem; font-weight: 600; margin-bottom: 6px; }
/* range bar: spans +/- 2 spreads. The tails (possible) are a thin pale line that fades out at the ends;
   the middle half (most likely, +/- 1 spread) is a thick solid gold bar, darkest at the estimate */
.heat { position: relative; height: 24px; margin: 12px 0 2px; direction: ltr; }
.heat::before { content: ""; position: absolute; left: 0; right: 0; top: 50%; height: 6px; transform: translateY(-50%);
  border-radius: 999px; background: linear-gradient(90deg,
    transparent 0%,
    color-mix(in srgb, var(--accent) 30%, var(--accent-soft)) 22%,
    color-mix(in srgb, var(--accent) 30%, var(--accent-soft)) 78%,
    transparent 100%); }
.heat .core { position: absolute; left: 25%; width: 50%; top: 0; bottom: 0; border-radius: 999px;
  background: linear-gradient(90deg, color-mix(in srgb, var(--accent) 72%, var(--surface)), var(--accent) 50%,
    color-mix(in srgb, var(--accent) 72%, var(--surface)));
  box-shadow: 0 4px 12px -4px color-mix(in srgb, var(--accent) 70%, transparent); }
.heat .dot { position: absolute; top: 50%; left: 50%; width: 16px; height: 16px; transform: translate(-50%, -50%);
  border-radius: 50%; background: var(--surface); box-shadow: 0 0 0 3px var(--accent-text); }
.heat-caps { display: grid; grid-template-columns: 1fr 2fr 1fr; direction: ltr; text-align: center; font-size: .76rem;
  color: var(--muted); margin-bottom: 4px; }
.heat-caps .mid { color: var(--accent-text); font-weight: 700; }
.range-note { color: var(--muted); font-size: .8rem; margin: 10px 0 6px; }
.legend { display: grid; grid-template-columns: auto auto 1fr auto; gap: 6px 10px; align-items: center; }
.legend .sw { width: 22px; height: 10px; border-radius: 999px; }
.legend .sw-likely { background: var(--accent); height: 12px; }
.legend .sw-possible { background: color-mix(in srgb, var(--accent) 30%, var(--accent-soft)); height: 5px; }
.legend .name { color: var(--muted); font-size: .85rem; }
.legend .val { font-weight: 600; font-size: .95rem; }
.legend .pct { color: var(--muted); font-size: .85rem; text-align: end; }

/* messages */
.msg { border-radius: 10px; padding: 10px 12px; font-size: .9rem; margin-top: 12px; }
.msg-info { background: transparent; border: 1.5px dashed var(--border); color: var(--muted); text-align: center;
  padding: 22px 16px; font-size: .95rem; }
.msg-warn { background: var(--warn-bg); color: var(--warn-text); }
.msg-error { background: var(--error-bg); color: var(--error-text); }

/* footer */
.disclaimer { color: var(--muted); font-size: .82rem; margin-top: 24px; line-height: 1.7; }
details.about { margin-top: 12px; background: var(--surface); border: 1px solid var(--border); border-radius: 14px;
                padding: 12px 16px; color: var(--text); }
.foot { display: flex; align-items: center; justify-content: center; gap: 8px; margin-top: 26px; color: var(--muted);
  font-size: .82rem; }
.foot img { width: 22px; height: 22px; border-radius: 6px; }
details.about summary { cursor: pointer; font-weight: 600; }
details.about div { color: var(--muted); font-size: .9rem; margin-top: 8px; line-height: 1.7; }
details.about a { color: var(--accent-text); }
"""

# 1) Browsers (Chrome on phones especially) machine-translate the page because Streamlit always marks it as
#    English; that garbles the app's own Arabic/English text. Mark the page as "do not translate" and set its
#    language to the one picked in the toggle.
# 2) Phones open the number pad only when the input has inputmode="numeric"; Streamlit has no option for it, so
#    the script adds the attributes and re-adds them whenever Streamlit redraws the box.
PAGE_JS = """
<script>
(() => {
  const root = document.documentElement;
  root.setAttribute('lang', '__LANG__');
  root.setAttribute('translate', 'no');
  root.classList.add('notranslate');
  if (!document.querySelector('meta[name="google"][content="notranslate"]')) {
    const meta = document.createElement('meta');
    meta.name = 'google';
    meta.content = 'notranslate';
    document.head.appendChild(meta);
  }
})();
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
.section-label { letter-spacing: 0; font-size: .84rem; }  /* letter spacing breaks up joined Arabic letters */
"""


def theme_vars(mode: str) -> str:
    return "".join(f"--{k}: {v};" for k, v in THEMES[mode].items()) + f"color-scheme: {mode};"


def theme_css(mode: str, code: str) -> str:
    """mode "auto" follows the visitor's system setting in the browser itself (no reload or rerun needed);
    dark is the fallback when the browser does not report a preference."""
    if mode == "auto":
        root = f":root {{ {theme_vars('dark')} }} @media (prefers-color-scheme: light) {{ :root {{ {theme_vars('light')} }} }}"
    else:
        root = f":root {{ {theme_vars(mode)} }}"
    rtl = RTL_CSS if code == "ar" else ""
    return f"<style>{root}{BASE_CSS}{rtl}</style>"


def round_price(price: float) -> int:
    """Round to a precision that matches how uncertain the estimate is."""
    step = 50 if price < 1_000 else 100 if price < 10_000 else 500 if price < 100_000 else 1_000
    return int(round(price / step) * step)


def money(value: float, t: dict) -> str:
    return f'{round_price(value):,}<span class="cur">{t["sar"]}</span>'


def local_digits(n: int, code: str) -> str:
    return str(n).translate(ARABIC_DIGITS) if code == "ar" else str(n)


def hero_html(code: str, t: dict) -> str:
    """Big black & gold header: logo, name, tagline and the three steps."""
    other = "en" if code == "ar" else "ar"
    eyebrow_class = "hero-eyebrow latin" if other == "en" else "hero-eyebrow"
    steps = "".join(f'<span class="hero-step"><b>{local_digits(i, code)}</b>{s}</span>'
                    for i, s in enumerate(t["steps"], start=1))
    return (f'<div class="hero"><img class="hero-logo" src="{LOGO_SRC}" alt="{APP_NAME[code]}">'
            f'<div class="hero-text"><div class="{eyebrow_class}">{APP_NAME[other]}</div>'
            f'<div class="hero-name">{APP_NAME[code]}</div><div class="hero-tag">{t["tagline"]}</div>'
            f'<div class="hero-steps">{steps}</div></div></div>')


def card_head(n: int, title: str, code: str) -> str:
    return f'<div class="card-head"><span class="num">{local_digits(n, code)}</span><span class="title">{title}</span></div>'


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
    out = (f'<div class="price-box"><div class="price-label">{t["estimate"]}</div>'
           f'<div class="price">{money(e["price"], t)}</div></div>'
           f'<div class="range-label">{t["range"]}</div>'
           '<div class="heat" role="img" aria-label="price range">'
           '<div class="core"></div><div class="dot"></div></div>'
           f'<div class="heat-caps"><span>{t["possible"]}</span><span class="mid">{t["likely"]}</span>'
           f'<span>{t["possible"]}</span></div>'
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

    # top bar: only the toggles, on the far end; the brand gets its own hero below
    _, head_controls = st.columns([0.6, 0.4], vertical_alignment="center")
    # two toggles side by side; in Arabic the RTL layout puts the language toggle on the outer edge
    with head_controls, st.container(key="controls"):
        lang_col, theme_col = st.columns([0.7, 0.3], gap="small")
    with lang_col:
        # required: one option always stays selected (tapping the selected one does not untick it)
        lang = st.segmented_control("Language / اللغة", ["العربية", "English"], default="العربية", required=True,
                                    key="lang", label_visibility="collapsed") or "العربية"
    with theme_col:
        mode = st.segmented_control("Theme", list(THEME_ICONS), default="auto", required=True, key="theme",
                                    format_func=THEME_ICONS.get, label_visibility="collapsed") or "auto"
    code = "ar" if lang == "العربية" else "en"
    t = TEXT[code]
    st.html(theme_css(mode, code))

    st.markdown(hero_html(code, t), unsafe_allow_html=True)

    inputs_col, result_col = st.columns([1, 1.15], gap="medium")
    with inputs_col, st.container(key="inputs"):
        st.markdown(card_head(1, t["card_in"], code) + f'<div class="section-label">{t["letters"]}</div>',
                    unsafe_allow_html=True)
        options = list(PLATE_LETTERS)
        if code == "ar":
            label = lambda ch: f"{ch}   ({ARABIC_TO_LATIN[ch]})"  # noqa: E731
        else:
            label = lambda ch: f"{ARABIC_TO_LATIN[ch]}   ({ch})"  # noqa: E731
        # the boxes sit like the letters on the plate: letter 1 on the right. In Arabic the RTL layout already
        # puts the first column on the right; in English the columns run left to right, so fill them mirrored
        order = [0, 1, 2] if code == "ar" else [2, 1, 0]
        defaults = ["ن", "ص", "ر"]  # نصر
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
        st.html(PAGE_JS.replace("__LANG__", code), unsafe_allow_javascript=True)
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
        st.markdown(card_head(2, t["card_out"], code) + plate_html(letters, normalize_digits(digits) if digits else ""),
                    unsafe_allow_html=True)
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
    about = t["about_body"].format(n=bundle["n_plates"], err=m["test_median_abs_error_sar"], r2=m["test_r2_log"],
                                   repo=REPO_URL)
    st.markdown(f'<div class="disclaimer">{t["disclaimer"]}</div>'
                f'<details class="about"><summary>{t["about"]}</summary><div>{about}</div></details>'
                f'<div class="foot"><img src="{LOGO_SRC}" alt=""><span>{APP_NAME["ar"]} · {APP_NAME["en"]}</span></div>',
                unsafe_allow_html=True)


main()
