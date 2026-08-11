import re

_TR_MAP = str.maketrans("çğıöşüÇĞİÖŞÜ", "cgiosucgiosu")


def slugify(text: str) -> str:
    """Türkçe karakterleri sadeleştirip URL-dostu slug üretir."""
    text = text.translate(_TR_MAP).lower()
    text = re.sub(r"[^a-z0-9]+", "-", text).strip("-")
    return text or "kategori"
