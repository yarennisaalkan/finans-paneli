"""Kural tabanlı kategori motoru.

Merchant/açıklama metnindeki anahtar kelimeleri kategori slug'ına eşler.
ML yok — 15 günlük scope'ta kural tablosu yeterli ve şeffaf (PLAN.md kararı).
Türkçe karakterler ascii'ye indirgenip küçük harfe çevrilerek eşleştirilir,
böylece "MİGROS", "migros", "Migros" hepsi yakalanır.

`allowed_slugs` verilirse yalnızca o slug'lar arasında eşleşme aranır — böylece
gelir/gider ayrımı korunur ("kira" gider, "kira geliri" gelir gibi çakışmalar).
"""

from collections.abc import Iterable
from typing import TYPE_CHECKING

from sqlalchemy import select

if TYPE_CHECKING:
    from sqlalchemy.orm import Session

_TR_MAP = str.maketrans("çğıöşüÇĞİÖŞÜ", "cgiosucgiosu")


def _normalize(text: str) -> str:
    return text.translate(_TR_MAP).lower()


# slug -> anahtar kelimeler (hepsi normalize edilmiş: ascii + küçük harf)
CATEGORY_RULES: dict[str, list[str]] = {
    # ── Gider kuralları ──
    "market": [
        "migros", "carrefour", "bim", "a101", "a 101", "sok", "sok market",
        "macrocenter", "metro market", "file market", "hakmar", "onur market",
        "tarim kredi", "market", "bakkal", "kipa",
    ],
    "fatura": [
        "turkcell", "vodafone", "turk telekom", "ttnet", "superonline",
        "bedas", "ayedas", "iski", "igdas", "aydem", "enerjisa", "elektrik",
        "dogalgaz", "su faturasi", "fatura", "internet faturasi",
    ],
    "ulasim": [
        "istanbulkart", "iett", "metro istanbul", "marmaray", "bitaksi",
        "uber", "taksi", "hgs", "ogs", "otogar", "tcdd", "ido", "bilet",
    ],
    "yakit": [
        "opet", "shell", "bp", "petrol ofisi", "total", "aytemiz", "lukoil",
        "benzin", "mazot", "akaryakit", "petrol",
    ],
    "yemek": [
        "yemeksepeti", "getir yemek", "trendyol yemek", "mcdonald",
        "burger king", "dominos", "starbucks", "kahve", "restoran",
        "lokanta", "cafe", "kfc", "popeyes", "pizza",
    ],
    "eglence": [
        "cinemaximum", "sinema", "biletix", "konser", "tiyatro", "steam",
        "playstation", "xbox", "oyun", "bowling",
    ],
    "saglik": [
        "eczane", "hastane", "acibadem", "medicana", "memorial", "medical",
        "diş", "dis", "doktor", "laboratuvar", "optik", "gozluk",
    ],
    "egitim": [
        "udemy", "coursera", "kitap", "dershane", "kurs", "kirtasiye",
        "universite", "okul", "d&r", "dr magaza",
    ],
    "abonelik": [
        "netflix", "spotify", "youtube premium", "amazon prime", "disney",
        "blutv", "exxen", "gain", "icloud", "google one", "adobe",
        "microsoft 365", "apple.com/bill",
    ],
    "kira": ["kira", "ev kira", "aidat"],
    "ev": [
        "ikea", "koctas", "bauhaus", "tekzen", "mobilya", "temizlik",
        "english home", "madame coco",
    ],
    "giyim": [
        "lc waikiki", "lcw", "defacto", "koton", "zara", "mavi", "boyner",
        "h&m", "pull&bear", "bershka", "decathlon", "flo", "ayakkabi",
    ],
    "yatirim": [
        "altin", "gram altin", "borsa", "hisse", "yatirim fonu", "bes",
        "bitcoin", "kripto", "binance", "btcturk", "paribu",
    ],
    # ── Gelir kuralları ──
    "maas": ["maas", "salary", "ucret", "bordro"],
    "kira-geliri": ["kira geliri", "kira gelir"],
    "faiz": ["faiz", "mevduat faizi", "vadeli faiz"],
    "freelance": ["freelance", "upwork", "fiverr", "bionluk"],
}


def categorize(
    text: str | None, allowed_slugs: Iterable[str] | None = None
) -> str | None:
    """Metne uyan ilk kategori slug'ını döndürür, yoksa None.

    allowed_slugs verilirse yalnızca o slug'lar aranır (gelir/gider ayrımı için).
    """
    if not text:
        return None
    allowed = set(allowed_slugs) if allowed_slugs is not None else None
    normalized = _normalize(text)
    for slug, keywords in CATEGORY_RULES.items():
        if allowed is not None and slug not in allowed:
            continue
        for keyword in keywords:
            if keyword in normalized:
                return slug
    return None


def auto_category_id(
    db: "Session", tx_type: str, merchant: str | None, note: str | None
) -> int | None:
    """merchant/note metninden, yalnızca işlem türüyle uyuşan kategoriler arasında tahmin yapar."""
    from app.models.category import Category  # döngüsel import'tan kaçınmak için

    allowed = set(
        db.execute(
            select(Category.slug).where(
                Category.user_id.is_(None), Category.kind == tx_type
            )
        ).scalars().all()
    )
    slug = categorize(merchant, allowed) or categorize(note, allowed)
    if slug is None:
        return None
    category = db.execute(
        select(Category).where(Category.slug == slug, Category.user_id.is_(None))
    ).scalar_one_or_none()
    return category.id if category is not None else None
