FROM python:3.12-slim

# System deps
RUN apt-get update && apt-get install -y --no-install-recommends \
    ca-certificates \
  && rm -rf /var/lib/apt/lists/*

# Create app directory
WORKDIR /simple_time_service

# Install Python deps first for better caching
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Create non-root user and group
RUN groupadd -r appuser && useradd -r -g appuser appuser

# Copy application code
COPY . /simple_time_service

# Adjust permissions so non-root can read/execute
RUN chown -R appuser:appuser /simple_time_service

# Switch to non-root user
USER appuser

EXPOSE 8000

# Run the application using the package name with underscores
CMD ["gunicorn", "-c", "gunicorn.conf.py", "simple_time_service.main:create_app()"]
