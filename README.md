# Attend AI Django Backend

Production-style Django REST backend for AI attendance and HRMS.

## Features

- JWT authentication with Admin, HR and Employee roles
- Employee CRUD APIs
- Attendance APIs with office timing, late, half-day and overtime calculation
- Employee Self Service: profile, attendance, leaves and payslip list
- Leave apply, approve and reject flow
- Payroll salary-slip generation and PDF download
- Face recognition attendance with unknown person detection
- Real-time camera monitoring stats
- Excel attendance export
- Celery + Redis background jobs for daily absent calculation, salary generation and email reminders
- Swagger API docs at `/api/docs/`
- Docker Compose with PostgreSQL, Redis, web, Celery worker and Celery beat
- PyTest examples for attendance rules

## Run Locally

```bash
cp .env.example .env          # then edit ADMIN_PASSWORD etc.
python -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt
python manage.py migrate
ADMIN_PASSWORD='Admin@12345' python manage.py seed_admin   # creates/updates the admin superuser
python manage.py runserver
```

With no `DATABASE_URL` set the app uses SQLite locally; set `DATABASE_URL` to a
Postgres URL for production (Render injects this automatically).

Background jobs run inline by default (`CELERY_TASK_ALWAYS_EAGER=True`); set it to
`False` and provide `REDIS_URL` + a Celery worker to run them asynchronously.

Optional heavy face-recognition packages (not required to run the API):

```bash
pip install -r requirements-ai.txt
```

Run the test suite:

```bash
pytest
```

Open API docs:

```text
http://127.0.0.1:8000/api/docs/
```

## Docker

```powershell
cd django_backend
copy .env.example .env
docker compose up --build
```

## Main Endpoints

Router (ViewSet) routes have no trailing slash; explicit routes keep the slash shown.

- `GET /api/health/` public health check
- `POST /api/auth/login/` JWT login (also `POST /api/login` compat)
- `POST /api/auth/refresh/` token refresh
- `POST /api/auth/logout/` blacklist refresh token (logout)
- `GET /api/dashboard` admin/HR dashboard summary
- `GET/POST /api/employees`
- `POST /api/employees/{id}/register_face`
- `GET/POST /api/attendance`
- `POST /api/attendance/{id}/checkout`
- `GET /api/attendance/export_excel`
- `GET/POST /api/leaves`
- `POST /api/leaves/{id}/approve` and `/reject`
- `GET /api/payroll`
- `POST /api/payroll/generate`
- `GET /api/payroll/{id}/download`
- `GET /api/payroll/employee/{id}?month=YYYY-MM` compat payroll summary
- `POST /api/face/attendance/`
- `GET /api/camera/monitoring/`
- `GET/PATCH /api/ess/me/`
- `GET /api/analytics/monthly/`
- `GET /api/reports/monthly?month=YYYY-MM`

## Face Attendance Payload

```json
{
  "image_base64": "data:image/jpeg;base64,...",
  "camera_name": "Front Gate"
}
```

If the face matches a registered employee, attendance is marked automatically. If it does not match, an unknown-face event is stored for review.
