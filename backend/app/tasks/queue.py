from redis import Redis
from rq import Queue

from app.core.config import settings


redis_connection = Redis.from_url(settings.redis_url)
default_queue = Queue(
    settings.rq_queue_name,
    connection=redis_connection,
    default_timeout=settings.rq_job_timeout,
)


def get_queue() -> Queue:
    return default_queue
