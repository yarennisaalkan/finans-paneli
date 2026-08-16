from app.db import SessionLocal
from app.services.prices import refresh_all_prices


def run_refresh_prices_job() -> None:
    """APScheduler tarafından çağrılır — kendi DB session'ını açar."""
    db = SessionLocal()
    try:
        refresh_all_prices(db)
    finally:
        db.close()
