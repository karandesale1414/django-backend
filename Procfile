release: python manage.py migrate --noinput && python manage.py seed_admin
web: gunicorn hrms_project.wsgi:application --workers 3 --bind 0.0.0.0:$PORT --timeout 120
worker: celery -A hrms_project worker -l info
beat: celery -A hrms_project beat -l info
