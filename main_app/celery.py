from celery import Celery

from main_app.core.config import settings

app = Celery(settings.APP_NAME,
             broker=settings.CELERY_BROKER_URL,
             task_default_queue='async-queue',
             worker_concurrency=4,
             worker_prefetch_multiplier=1,
             )
app.conf.update(
    task_acks_late=True,
    result_expires=3600,
    task_default_routing_key='async-tasks',
    task_default_exchange='async-exchange'
)


app.autodiscover_tasks(packages=['main_app.tasks'])
