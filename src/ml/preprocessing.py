"""Uzbek text preprocessing and business aspect extraction utilities."""

from __future__ import annotations

import re
from typing import List

# Minimal Uzbek stopwords; intentionally excludes sentiment-bearing negations/conjunctions
# such as "emas", "yo'q", "lekin", "biroq", "ammo", "juda", "hech".
UZBEK_STOPWORDS = frozenset(
    {
        "va",
        "ham",
        "bu",
        "shu",
        "o'sha",
        "bilan",
        "uchun",
        "kabi",
        "edi",
        "ekan",
        "esa",
        "deb",
        "bir",
        "har",
        "kim",
        "nima",
        "qayerda",
        "men",
        "sen",
        "biz",
        "siz",
        "ular",
        "uning",
        "bizning",
        "mening",
        "sizning",
        "bo'yicha",
        "orqali",
        "boshqa",
        "yana",
        "hali",
        "doim",
    }
)

APOSTROPHE_RE = re.compile(r"[‘’ʼ`´]")
URL_RE = re.compile(r"https?://\S+|www\.\S+")
NON_WORD_RE = re.compile(r"[^a-z0-9'\s]")
MULTI_SPACE_RE = re.compile(r"\s+")

ASPECT_KEYWORDS: dict[str, tuple[str, ...]] = {
    "Taom va ichimlik": (
        "ovqat",
        "taom",
        "osh",
        "shashlik",
        "lavash",
        "kabob",
        "manti",
        "somsa",
        "mazali",
        "bemaza",
        "pish",
        "salat",
        "kofe",
        "choy",
        "non",
        "desert",
        "shirin",
        "porsiya",
        "sous",
        "go'sht",
        "tovuq",
        "sho'r",
    ),
    "Xizmat va muomala": (
        "ofitsiant",
        "xizmat",
        "sotuvchi",
        "xodim",
        "administrator",
        "muomala",
        "muloyim",
        "qo'pol",
        "qopol",
        "tabassum",
        "maslahat",
        "e'tibor",
        "hurmat",
        "qorovul",
    ),
    "Narx va kassa": (
        "narx",
        "qimmat",
        "arzon",
        "hamyonbop",
        "chegirma",
        "aksiya",
        "hisob",
        "kassa",
        "chek",
        "bo'lib to'lash",
        "aldab",
        "aldash",
    ),
    "Tezlik va yetkazib berish": (
        "tez",
        "sekin",
        "kech",
        "navbat",
        "daqiqa",
        "soat",
        "yetkazib",
        "kutdik",
        "kutib",
        "kutish",
        "chaqqon",
        "tayyor",
    ),
    "Tozalik va muhit": (
        "toza",
        "kir",
        "ozoda",
        "shinam",
        "interyer",
        "hid",
        "gigiyena",
        "tartib",
        "konditsioner",
        "musiqa",
        "avtoturargoh",
        "pollar",
    ),
    "Mahsulot sifati": (
        "mahsulot",
        "yangi",
        "muddat",
        "sifat",
        "chiriy",
        "mato",
        "texnika",
        "kafolat",
        "assortiment",
        "o'lcham",
        "qadoqlash",
        "kolleksiya",
    ),
}


def normalize_uzbek_text(text: str) -> str:
    """Normalize Uzbek Latin text, preserving apostrophes in o'/g' and negations."""
    if not isinstance(text, str):
        return ""
    cleaned = text.lower().strip()
    cleaned = URL_RE.sub(" ", cleaned)
    cleaned = APOSTROPHE_RE.sub("'", cleaned)
    cleaned = NON_WORD_RE.sub(" ", cleaned)
    # Remove standalone apostrophes not attached to letters
    cleaned = re.sub(r"(?<!\w)'|'(?!\w)", " ", cleaned)
    cleaned = MULTI_SPACE_RE.sub(" ", cleaned).strip()

    tokens = [tok for tok in cleaned.split() if tok not in UZBEK_STOPWORDS]
    return " ".join(tokens)


def extract_business_aspects(text: str) -> List[str]:
    """Identify business aspects (e.g., food, service, price, speed) mentioned in a review."""
    normalized = APOSTROPHE_RE.sub("'", (text or "").lower())
    matched: List[str] = []
    for aspect, keywords in ASPECT_KEYWORDS.items():
        if any(kw in normalized for kw in keywords):
            matched.append(aspect)
    return matched or ["Umumiy taassurot"]
