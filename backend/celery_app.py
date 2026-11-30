from celery import Celery
from celery.schedules import crontab
from config import Config

celery = Celery(
    "app",
    broker=Config.REDIS_URL,
    backend=Config.REDIS_URL,
    include=["jobs"],
)
celery.conf.update(
    timezone="UTC",
    enable_utc=True,
    result_expires=7 * 24 * 60 * 60,
    beat_schedule={
        "daily-reminders": {
            "task": "jobs.trek_reminders",
            "schedule": crontab(minute="*"),
        },
        "close-expired-treks": {
            "task": "jobs.close_expired_treks",
            "schedule": crontab(minute="*"),
        },
        "monthly-report": {
            "task": "jobs.monthly_report",
            "schedule": crontab(minute="*"),
        },
    },
)

class FlaskTask(celery.Task):
    abstract = True
    def __call__(self, *args, **kwargs):
        from app import app as flask_app
        with flask_app.app_context():
            return self.run(*args, **kwargs)
celery.Task = FlaskTask
