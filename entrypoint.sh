#!/bin/sh
set -eu

mkdir -p "${DATA_DIR:-/var/data}" "${MEDIA_ROOT:-/var/data/media}"

python manage.py collectstatic --noinput
python manage.py migrate --noinput
python manage.py seed_site

exec gunicorn ltidevs.wsgi:application --bind "0.0.0.0:${PORT:-8000}" --workers "${WEB_CONCURRENCY:-2}" --timeout 60
