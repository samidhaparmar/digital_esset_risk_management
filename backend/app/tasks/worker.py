import os
import socket

from rq import Worker

from app.core.config import settings
from app.tasks.job_registry import REGISTERED_TASKS
from app.tasks.queue import get_queue, redis_connection


def main() -> None:
    queue = get_queue()

    # Importing the registry here keeps task discovery explicit and easy to trace.
    _ = REGISTERED_TASKS

    worker_name = f"{settings.rq_queue_name}-worker-{socket.gethostname()}-{os.getpid()}"
    worker = Worker([queue], connection=redis_connection, name=worker_name)
    worker.work()


if __name__ == "__main__":
    main()
