import pytest

from courses.models import Student

pytestmark = pytest.mark.django_db

STUDENTS = "/api/students/"


def test_create_and_list_student(api_client):
    data = {"name": "Casey Finch", "email": "casey@example.com"}

    created = api_client.post(STUDENTS, data, format="json")
    listed = api_client.get(STUDENTS)

    assert created.status_code == 201
    assert listed.status_code == 200
    assert listed.json() == [created.json()]
    assert listed.json()[0]["email"] == data["email"]


def test_invalid_email(api_client):
    response = api_client.post(STUDENTS, {"name": "Alex Rowan", "email": "invalid"}, format="json")

    assert response.status_code == 400
    assert "email" in response.json()
    assert not Student.objects.exists()


def test_duplicate_email(api_client, student):
    data = {"name": "Casey Finch", "email": student.email}

    response = api_client.post(STUDENTS, data, format="json")

    assert response.status_code == 400
    assert "email" in response.json()
    assert Student.objects.count() == 1
