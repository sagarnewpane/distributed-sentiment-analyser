from celery import Celery

# "worker" is the name of current module.
# broker: The URL where Celery sends tasks (our Redis container).
# backend: The URL where Celery stores the results so FastAPI can read them later.
celery_app = Celery(
    "worker",
    broker="redis://localhost:6379/0",
    backend="redis://localhost:6379/0",
    include=["worker.tasks"]
)
