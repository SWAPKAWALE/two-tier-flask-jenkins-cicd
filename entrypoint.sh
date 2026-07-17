#!/bin/sh
set -e

echo "Initializing the database..."

python -c "from app import initialize_database; initialize_database()"

echo "Starting the Flask application with Gunicorn..."

exec gunicorn \
    --bind 0.0.0.0:5000 \
    --workers "${GUNICORN_WORKERS:-2}" \
    --threads "${GUNICORN_THREADS:-2}" \
    --timeout "${GUNICORN_TIMEOUT:-30}" \
    app:app