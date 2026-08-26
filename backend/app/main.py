from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import select

from app.config import settings
from app.db import SessionLocal
from app.jobs.recurring import process_due_recurring
from app.jobs.scheduler import shutdown_scheduler, start_scheduler
from app.jobs.subscriptions import process_due_subscriptions
from app.models.price_cache import PriceCache
from app.routers import (
    accounts,
    auth,
    budgets,
    calendar,
    calendar_notes,
    cards,
    categories,
    csv_import,
    dashboard,
    data,
    goals,
    health,
    investments,
    notifications,
    recurring,
    reports,
    subscriptions,
    transactions,
)
from app.services.prices import refresh_all_prices
from app.services.seed import seed_predefined_categories


@asynccontextmanager
async def lifespan(app: FastAPI):
    db = SessionLocal()
    try:
        # Predefined kategorileri ekle + açılışta geride kalan recurring/abonelikleri yakala
        seed_predefined_categories(db)
        process_due_recurring(db)
        process_due_subscriptions(db)
        # Fiyat cache boşsa (ilk açılış) doldur — her restart'ta dış API'ye gitmesin
        if db.execute(select(PriceCache)).first() is None:
            refresh_all_prices(db)
    finally:
        db.close()
    start_scheduler()
    yield
    shutdown_scheduler()


app = FastAPI(title="Finans Paneli API", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins.split(","),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health.router)
app.include_router(auth.router)
app.include_router(accounts.router)
app.include_router(categories.router)
app.include_router(transactions.router)
app.include_router(recurring.router)
app.include_router(cards.router)
app.include_router(budgets.router)
app.include_router(goals.router)
app.include_router(subscriptions.router)
app.include_router(investments.router)
app.include_router(dashboard.router)
app.include_router(reports.router)
app.include_router(notifications.router)
app.include_router(csv_import.router)
app.include_router(data.router)
app.include_router(calendar.router)
app.include_router(calendar_notes.router)
