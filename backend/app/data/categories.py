"""Predefined kategoriler.

Gider renkleri design-tokens.md paletiyle eşleşir. Gelir kategorileri
genişletildiği için (Maaş, Kira Geliri, Faiz, Diğer) yeşil/teal tonlarıyla
tamamlandı — anlam sabit: gelir = yeşil ailesi.
"""

# (slug, görünen ad, kind, renk)
PREDEFINED_CATEGORIES: list[tuple[str, str, str, str]] = [
    # ── Giderler ──
    ("market", "Market", "expense", "#F97316"),
    ("fatura", "Fatura", "expense", "#8B5CF6"),
    ("ulasim", "Ulaşım", "expense", "#3B82F6"),
    ("yakit", "Yakıt", "expense", "#6B7280"),
    ("yemek", "Yemek", "expense", "#EAB308"),
    ("eglence", "Eğlence", "expense", "#EC4899"),
    ("saglik", "Sağlık", "expense", "#14B8A6"),
    ("egitim", "Eğitim", "expense", "#6366F1"),
    ("abonelik", "Abonelik", "expense", "#F43F5E"),
    ("kira", "Kira", "expense", "#92400E"),
    ("ev", "Ev", "expense", "#84CC16"),
    ("giyim", "Giyim", "expense", "#A855F7"),
    ("yatirim", "Yatırım", "expense", "#F59E0B"),
    # ── Gelirler ──
    ("maas", "Maaş", "income", "#10B981"),
    ("freelance", "Freelance", "income", "#0EA5E9"),
    ("kira-geliri", "Kira Geliri", "income", "#22C55E"),
    ("faiz", "Faiz", "income", "#06B6D4"),
    ("yatirim-geliri", "Yatırım Satışı", "income", "#F59E0B"),
    ("diger-gelir", "Diğer", "income", "#64748B"),
]
