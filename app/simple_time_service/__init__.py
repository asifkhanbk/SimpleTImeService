"""Simple Time Service package initializer.

This package exposes the `create_app` factory via import so tools like
Gunicorn can locate `simple_time_service.main:create_app()`.
"""

from .main import create_app  # re-export for convenience
