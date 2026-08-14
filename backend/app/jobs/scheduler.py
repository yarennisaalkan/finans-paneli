from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger

from app.jobs.recurring import run_due_recurring_job
from app.jobs.subscriptions import run_due_subscriptions_job

# In-process cron — Europe/Istanbul saatiyle her gün 03:00'te tekrarlayanları/abonelikleri işler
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
    scheduler.start()


def shutdown_scheduler() -> None:
    if scheduler.running:
        scheduler.shutdown(wait=False)
