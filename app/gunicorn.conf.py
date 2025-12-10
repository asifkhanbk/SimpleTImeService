import logging
import os

# Basic Gunicorn config
bind = "0.0.0.0:8000"
workers = int(os.environ.get("GUNICORN_WORKERS", "2"))
threads = int(os.environ.get("GUNICORN_THREADS", "2"))
worker_class = "gthread"

# Configure logging format to match application
loglevel = "info"
errorlog = "-"
accesslog = "-"


def on_starting(server):
    """Called just before the master process is initialized.

    Log a single startup message from the master process so that
    you don't get duplicate banners from each worker process.
    """
    logger = logging.getLogger("gunicorn.error")
    pid = os.getpid()
    logger.info("━" * 50)
    logger.info("SimpleTimeService starting (master pid=%s)", pid)
    logger.info("Listening on %s", server.cfg.bind)
    logger.info("Workers: %s, Threads: %s", server.cfg.workers, server.cfg.threads)
    logger.info("━" * 50)
