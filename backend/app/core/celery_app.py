"""Celery application configuration and utilities."""

import asyncio
from functools import wraps
from celery import Celery

from app.core.config import settings
from app.db.postgres import init_postgres, engine

# Initialize Celery app
celery_app = Celery(
    "learning_companion",
    broker=settings.CELERY_BROKER_URL,
    backend=settings.CELERY_RESULT_BACKEND,
)

# Configure Celery
celery_app.conf.update(
    task_track_started=True,
    task_serializer="json",
    result_serializer="json",
    accept_content=["json"],
    timezone="UTC",
    enable_utc=True,
)

# Discover tasks under app.tasks packages
celery_app.autodiscover_tasks(["app"])


def async_task(f):
    """
    Decorator to run an async task within a synchronous Celery worker process.
    Ensures that the database engine and connection pool are initialized.
    """
    @wraps(f)
    def wrapper(*args, **kwargs):
        try:
            loop = asyncio.get_event_loop()
        except RuntimeError:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)

        # Automatically initialize postgres if engine is not set up
        global engine
        from app.db import postgres
        if postgres.engine is None:
            loop.run_until_complete(init_postgres())

        return loop.run_until_complete(f(*args, **kwargs))

    return wrapper
