# Production container for TenderLens AI FastAPI Backend
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /app

# Create non-root user and private storage directory
RUN addgroup --system tenderlens && adduser --system --ingroup tenderlens tenderlens \
    && mkdir -p /app/storage/uploads && chown -R tenderlens:tenderlens /app

COPY requirements.txt ./
RUN pip install --upgrade pip && pip install -r requirements.txt

COPY --chown=tenderlens:tenderlens app ./app
COPY --chown=tenderlens:tenderlens migrations ./migrations
COPY --chown=tenderlens:tenderlens alembic.ini ./alembic.ini

USER tenderlens

EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=5s --start-period=15s --retries=3 \
    CMD python -c "import os, urllib.request; p=os.environ.get('PORT','8000'); urllib.request.urlopen(f'http://127.0.0.1:{p}/api/v1/health/live', timeout=3)"

# Migrations must be executed as a controlled release step (alembic upgrade head), not on every worker boot.
CMD ["sh", "-c", "uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000}"]
