import pytest

from courses.models import Enrollment, Student

pytestmark = pytest.mark.django_db

ENROLLMENTS = "/api/enrollments/"


def test_enroll_student(api_client, course, student):
    data = {"course": course.id, "student": student.id}

    created = api_client.post(ENROLLMENTS, data, format="json")
    listed = api_client.get(ENROLLMENTS)

    assert created.status_code == 201
    assert listed.status_code == 200
    assert listed.json() == [created.json()]
    assert created.json()["student"] == student.id
    assert created.json()["course"] == course.id
    assert created.json()["created_at"]


def test_duplicate_enrollment(api_client, course, student):
    Enrollment.objects.create(course=course, student=student)

    response = api_client.post(ENROLLMENTS, {"course": course.id, "student": student.id}, format="json")

    assert response.status_code == 400
    assert "already enrolled" in response.json()["non_field_errors"][0]
    assert Enrollment.objects.count() == 1


def test_full_course(api_client, course, student):
    course.capacity = 1
    course.save(update_fields=["capacity"])
    other = Student.objects.create(name="Casey Finch", email="casey@example.com")
    first = api_client.post(ENROLLMENTS, {"course": course.id, "student": other.id}, format="json")

    response = api_client.post(ENROLLMENTS, {"course": course.id, "student": student.id}, format="json")

    assert first.status_code == 201
    assert response.status_code == 400
    assert "course is full" in response.json()["non_field_errors"][0]
    assert Enrollment.objects.count() == 1


def test_enroll_unknown_student(api_client, course):
    response = api_client.post(ENROLLMENTS, {"course": course.id, "student": 9999}, format="json")

    assert response.status_code == 400
    assert "student" in response.json()
    assert not Enrollment.objects.exists()


def test_cancel_enrollment_releases_seat(api_client, course, student):
    course.capacity = 1
    course.save(update_fields=["capacity"])
    enrollment = Enrollment.objects.create(course=course, student=student)
    other = Student.objects.create(name="Casey Finch", email="casey@example.com")

    cancelled = api_client.delete(f"{ENROLLMENTS}{enrollment.id}/")
    created = api_client.post(ENROLLMENTS, {"course": course.id, "student": other.id}, format="json")

    assert cancelled.status_code == 204
    assert not Enrollment.objects.filter(pk=enrollment.id).exists()
    assert created.status_code == 201
    assert course.enrollments.get().student == other


def test_capacity_cannot_drop_below_enrollment_count(api_client, course, student):
    other = Student.objects.create(name="Casey Finch", email="casey@example.com")
    Enrollment.objects.create(course=course, student=student)
    Enrollment.objects.create(course=course, student=other)

    response = api_client.patch(f"/api/courses/{course.id}/", {"capacity": 1}, format="json")

    assert response.status_code == 400
    assert "capacity" in response.json()
    course.refresh_from_db()
    assert course.capacity == 2
