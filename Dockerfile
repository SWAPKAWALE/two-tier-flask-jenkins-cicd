FROM python:3.12-slim AS base

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /app

RUN groupadd --system appgroup \
    && useradd --system --gid appgroup --create-home appuser

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt


FROM base AS test

COPY requirements-dev.txt .

RUN pip install --no-cache-dir -r requirements-dev.txt

COPY app.py .
COPY templates ./templates
COPY tests ./tests

USER appuser

CMD ["python", "-m", "pytest", "-v", "-p", "no:cacheprovider", "tests"]


FROM base AS production

COPY --chown=appuser:appgroup app.py .
COPY --chown=appuser:appgroup templates ./templates
COPY --chown=appuser:appgroup entrypoint.sh .

RUN chmod +x /app/entrypoint.sh

USER appuser

EXPOSE 5000

HEALTHCHECK --interval=30s --timeout=5s --start-period=20s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:5000/health', timeout=3)"

ENTRYPOINT ["/app/entrypoint.sh"]