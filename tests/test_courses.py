import pytest

from courses.models import Course

pytestmark = pytest.mark.django_db

COURSES = "/api/courses/"


def test_list_courses(api_client, course):
    response = api_client.get(COURSES)

    assert response.status_code == 200
    assert [item["title"] for item in response.json()] == [course.title]


def test_get_course(api_client, course):
    response = api_client.get(f"{COURSES}{course.id}/")

    assert response.status_code == 200
    assert response.json() == {
        "id": course.id,
        "title": course.title,
        "description": course.description,
        "capacity": course.capacity,
    }


def test_create_course(api_client):
    data = {"title": "Testing with Pytest", "description": "Use fixtures.", "capacity": 10}

    response = api_client.post(COURSES, data, format="json")

    assert response.status_code == 201
    assert response.json()["title"] == data["title"]
    assert Course.objects.get(pk=response.json()["id"]).capacity == 10


def test_update_course(api_client, course):
    response = api_client.patch(f"{COURSES}{course.id}/", {"capacity": 3}, format="json")

    assert response.status_code == 200
    assert response.json()["capacity"] == 3
    assert response.json()["title"] == course.title
    course.refresh_from_db()
    assert course.capacity == 3


def test_delete_course(api_client, course):
    response = api_client.delete(f"{COURSES}{course.id}/")

    assert response.status_code == 204
    assert not Course.objects.filter(pk=course.id).exists()


def test_course_not_found(api_client):
    response = api_client.get(f"{COURSES}9999/")

    assert response.status_code == 404


@pytest.mark.parametrize(
    ("data", "error_fields"),
    [
        ({"title": "", "description": "Details", "capacity": 3}, {"title"}),
        ({"title": "Python", "description": "Details", "capacity": -1}, {"capacity"}),
        ({"title": "Python", "description": "Details", "capacity": 0}, {"capacity"}),
        ({}, {"title", "description", "capacity"}),
    ],
    ids=["blank-title", "negative-capacity", "zero-capacity", "missing-fields"],
)
def test_validate_course(api_client, data, error_fields):
    response = api_client.post(COURSES, data, format="json")

    assert response.status_code == 400
    assert response.json().keys() == error_fields
    assert not Course.objects.exists()
