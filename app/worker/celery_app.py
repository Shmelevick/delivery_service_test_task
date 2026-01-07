from celery import Celery

from app.settings import get_settings

settings = get_settings()


app = Celery(
    "delivery_worker",
    broker=settings.celery.celery_broker_url,
    include=["app.worker.tasks"],
    broker_connection_retry_on_startup=True,
)

app.conf.beat_schedule = {
    "calculate-every-5-min": {
        "task": "app.worker.tasks.calculate_parcels_del_prices",
        "schedule": settings.celery.beat_schedule,
    },
}
