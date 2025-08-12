#!/bin/bash

# Exit immediately if a command exits with a non-zero status
set -e

echo "Starting Organizations Directory API..."

# Wait for database to be ready
echo "Waiting for database to be ready..."
while ! nc -z $DB_HOST $DB_PORT; do
  echo "Waiting for database at $DB_HOST:$DB_PORT..."
  sleep 2
done

echo "Database is ready!"

# Run database migrations
echo "Running database migrations..."
alembic upgrade head

# Populate test data if in development mode
if [ "$ENVIRONMENT" = "development" ]; then
    echo "Populating test data..."
    python scripts/populate_data.py || echo "Test data population failed or already exists"
fi

# Start the application
echo "Starting FastAPI application..."
if [ "$ENVIRONMENT" = "development" ]; then
    exec uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
else
    exec uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4
fi 