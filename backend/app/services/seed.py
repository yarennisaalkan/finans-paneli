from sqlalchemy import select, update
from sqlalchemy.orm import Session

from app.data.categories import PREDEFINED_CATEGORIES
from app.models.category import Category
from app.models.recurring_transaction import RecurringTransaction
from app.models.transaction import Transaction


def seed_predefined_categories(db: Session) -> None:
    """Sistem geneli (user_id=NULL) kategorileri liste ile senkron tutar.

    - Listedeki slug varsa ad/renk/kind günceller, yoksa ekler.
    - Listede olmayan eski predefined kategorileri temizler; onlara bağlı
      işlemlerin kategorisini NULL yapar (öksüz FK kalmasın). Idempotent.
    """
    wanted = {slug: (name, kind, color) for slug, name, kind, color in PREDEFINED_CATEGORIES}

    existing = {
        cat.slug: cat
        for cat in db.execute(
            select(Category).where(Category.user_id.is_(None))
        ).scalars().all()
    }

    # Upsert
    for slug, (name, kind, color) in wanted.items():
        cat = existing.get(slug)
        if cat is None:
            db.add(
                Category(
                    user_id=None, slug=slug, name=name, kind=kind,
                    color=color, is_custom=False,
                )
            )
        else:
            cat.name, cat.kind, cat.color = name, kind, color

    # Prune — listede olmayan eski predefined kategoriler
    stale_ids = [cat.id for slug, cat in existing.items() if slug not in wanted]
    if stale_ids:
        db.execute(
            update(Transaction)
            .where(Transaction.category_id.in_(stale_ids))
            .values(category_id=None)
        )
        db.execute(
            update(RecurringTransaction)
            .where(RecurringTransaction.category_id.in_(stale_ids))
            .values(category_id=None)
        )
        for cat in existing.values():
            if cat.id in stale_ids:
                db.delete(cat)

    db.commit()
