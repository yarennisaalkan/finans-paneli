from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger

from app.jobs.notifications import run_notification_sync_job
from app.jobs.prices import run_refresh_prices_job
from app.jobs.recurring import run_due_recurring_job
from app.jobs.subscriptions import run_due_subscriptions_job

# In-process cron — Europe/Istanbul saatiyle her gün işlenir
scheduler = BackgroundScheduler(timezone="Europe/Istanbul")


def start_scheduler() -> None:
    if scheduler.running:
        return
    scheduler.add_job(
        run_due_recurring_job,
        trigger=CronTrigger(hour=3, minute=0),
        id="due_recurring",
        replace_existing=True,
    )
    scheduler.add_job(
        run_due_subscriptions_job,
        trigger=CronTrigger(hour=3, minute=5),
        id="due_subscriptions",
        replace_existing=True,
    )
    scheduler.add_job(
        run_refresh_prices_job,
        trigger=CronTrigger(hour=3, minute=10),
        id="refresh_prices",
        replace_existing=True,
    )
    scheduler.add_job(
        run_notification_sync_job,
        trigger=CronTrigger(hour=3, minute=15),
        id="notification_sync",
        replace_existing=True,
    )
    scheduler.start()


def shutdown_scheduler() -> None:
    if scheduler.running:
        scheduler.shutdown(wait=False)
