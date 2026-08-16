"""CSV içe aktarma — Garanti/İş Bankası ve benzer TR banka export formatları.

Gerçek export formatı bankadan bankaya (ve zamanla) değişebiliyor, bu yüzden
katı bir şablona bağlı kalınmaz: yaygın TR banka CSV'lerinde görülen başlık
isimlerine göre otomatik kolon algılama yapılır (Tarih/İşlem Tarihi, Açıklama,
Tutar). Otomatik algılama yanlış çıkarsa kullanıcı kolonları elle eşleştirir
(frontend'de 3 dropdown), bu yüzden sunucu tarafı dosyayı kaydetmez — her
adımda (sniff/preview) dosya yeniden gönderilir, stateless kalır.
"""

import csv
import io
from dataclasses import dataclass
from datetime import date, datetime
from decimal import Decimal, InvalidOperation
from typing import Callable

DATE_HEADER_HINTS = ["tarih", "date"]
DESC_HEADER_HINTS = ["açıklama", "aciklama", "description", "işlem", "islem"]
AMOUNT_HEADER_HINTS = ["tutar", "amount"]


@dataclass
class ParsedCsv:
    headers: list[str]
    rows: list[list[str]]
    suggested_date_col: int | None
    suggested_desc_col: int | None
    suggested_amount_col: int | None


def _sniff_delimiter(sample: str) -> str:
    try:
        return csv.Sniffer().sniff(sample, delimiters=";,").delimiter
    except csv.Error:
        return ";" if sample.count(";") > sample.count(",") else ","


def parse_csv_file(content: bytes) -> ParsedCsv:
    # utf-8-sig: Excel'in BOM'lu export ettiği CSV'lere dayanıklı olsun
    text = content.decode("utf-8-sig", errors="replace")
    delimiter = _sniff_delimiter(text[:2000])
    reader = csv.reader(io.StringIO(text), delimiter=delimiter)
    all_rows = [r for r in reader if any(cell.strip() for cell in r)]
    if not all_rows:
        return ParsedCsv([], [], None, None, None)

    headers = all_rows[0]
    rows = all_rows[1:]

    def find_col(hints: list[str]) -> int | None:
        for i, h in enumerate(headers):
            low = h.strip().lower()
            if any(hint in low for hint in hints):
                return i
        return None

    return ParsedCsv(
        headers=headers,
        rows=rows,
        suggested_date_col=find_col(DATE_HEADER_HINTS),
        suggested_desc_col=find_col(DESC_HEADER_HINTS),
        suggested_amount_col=find_col(AMOUNT_HEADER_HINTS),
    )


def parse_tr_amount(raw: str) -> Decimal:
    """'1.234,56' (TR) veya '-1234.56' (EN) gibi karışık formatları normalize eder."""
    s = raw.strip().replace("₺", "").replace(" ", "").replace("TL", "")
    if "," in s and "." in s:
        s = s.replace(".", "").replace(",", ".")  # TR: nokta binlik, virgül ondalık
    elif "," in s:
        s = s.replace(",", ".")
    try:
        return Decimal(s)
    except InvalidOperation as e:
        raise ValueError(f"Geçersiz tutar: {raw}") from e


def parse_flexible_date(raw: str) -> date:
    s = raw.strip()
    for fmt in ("%d.%m.%Y", "%d/%m/%Y", "%Y-%m-%d"):
        try:
            return datetime.strptime(s, fmt).date()
        except ValueError:
            continue
    raise ValueError(f"Geçersiz tarih: {raw}")


@dataclass
class DraftTransaction:
    row_index: int
    date: date | None
    description: str
    amount: Decimal | None
    type: str  # income | expense
    category_id: int | None
    category_name: str | None
    error: str | None
    is_duplicate: bool = False


def build_drafts(
    parsed_rows: list[list[str]],
    date_col: int,
    desc_col: int,
    amount_col: int,
    categorize_fn: Callable[[str, str], tuple[int | None, str | None]],
) -> list[DraftTransaction]:
    drafts = []
    for i, row in enumerate(parsed_rows):
        try:
            row_date = parse_flexible_date(row[date_col])
        except (ValueError, IndexError):
            row_date = None
        description = row[desc_col].strip() if desc_col < len(row) else ""
        try:
            amount = parse_tr_amount(row[amount_col])
        except (ValueError, IndexError):
            amount = None

        error = None
        if row_date is None:
            error = "Tarih ayrıştırılamadı"
        elif amount is None:
            error = "Tutar ayrıştırılamadı"
        elif amount == 0:
            error = "Tutar sıfır"

        tx_type = "income" if (amount is not None and amount >= 0) else "expense"
        category_id, category_name = (None, None)
        if error is None:
            category_id, category_name = categorize_fn(description, tx_type)

        drafts.append(
            DraftTransaction(
                row_index=i,
                date=row_date,
                description=description,
                amount=abs(amount) if amount is not None else None,
                type=tx_type,
                category_id=category_id,
                category_name=category_name,
                error=error,
            )
        )
    return drafts


def mark_duplicates(
    drafts: list[DraftTransaction],
    existing: set[tuple[date, Decimal, str, str | None]],
) -> None:
    """Kullanıcının mevcut işlemleriyle (tarih, tutar, tür, açıklama) eşleşen

    satırları `is_duplicate=True` işaretler — aynı CSV yanlışlıkla iki kez
    yüklenirse fark edilsin diye (yerinde günceller, DB'ye dokunmaz)."""
    for d in drafts:
        if d.error is not None or d.date is None or d.amount is None:
            continue
        key = (d.date, d.amount, d.type, d.description or None)
        if key in existing:
            d.is_duplicate = True
