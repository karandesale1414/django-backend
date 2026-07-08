import pytest
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient

User = get_user_model()


@pytest.fixture
def admin_user(db):
    return User.objects.create_superuser(
        username="admin", email="admin@example.com", password="Admin@12345"
    )


@pytest.fixture
def auth_client(admin_user):
    client = APIClient()
    response = client.post(
        "/api/auth/login/",
        {"username": "admin", "password": "Admin@12345"},
        format="json",
    )
    assert response.status_code == 200
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {response.data['access']}")
    return client


@pytest.mark.django_db
def test_compat_login_returns_tokens(admin_user):
    client = APIClient()
    response = client.post(
        "/api/login",
        {"username": "admin", "password": "Admin@12345"},
        format="json",
    )
    assert response.status_code == 200
    assert response.data["success"] is True
    assert "access" in response.data


@pytest.mark.django_db
def test_protected_endpoint_requires_auth():
    client = APIClient()
    assert client.get("/api/employees").status_code == 401


@pytest.mark.django_db
def test_dashboard_ok(auth_client):
    response = auth_client.get("/api/dashboard")
    assert response.status_code == 200
    assert response.data["success"] is True


@pytest.mark.django_db
def test_employee_crud(auth_client):
    create = auth_client.post(
        "/api/employees",
        {
            "employee_code": "E900",
            "name": "Test User",
            "email": "test.user@example.com",
            "base_salary": "40000",
        },
        format="json",
    )
    assert create.status_code == 201
    employee_id = create.data["id"]

    assert auth_client.get(f"/api/employees/{employee_id}").status_code == 200

    patch = auth_client.patch(
        f"/api/employees/{employee_id}",
        {"designation": "Engineer"},
        format="json",
    )
    assert patch.status_code == 200
    assert patch.data["designation"] == "Engineer"

    assert auth_client.delete(f"/api/employees/{employee_id}").status_code == 204


@pytest.mark.django_db
def test_health_is_public():
    client = APIClient()
    response = client.get("/api/health/")
    assert response.status_code == 200
    assert response.data["status"] == "ok"
