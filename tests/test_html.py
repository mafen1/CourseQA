import pytest
from django.urls import reverse

from courses.models import Enrollment

pytestmark = pytest.mark.django_db


def test_home_page(client):
    response = client.get("/")

    assert response.status_code == 200
    assert "Browse courses" in response.content.decode()


def test_catalog_shows_course_information(client, course, student):
    Enrollment.objects.create(course=course, student=student)

    response = client.get("/courses/")

    assert response.status_code == 200
    html = response.content.decode()
    assert course.title in html
    assert course.description in html
    assert 'value="1" max="2"' in html
    assert "1 available" in html


def test_html_enrollment_and_cancellation(client, course, student):
    detail = reverse("course-detail-page", args=[course.id])

    created = client.post(detail, {"student": student.id}, follow=True)
    enrollment = course.enrollments.get(student=student)
    cancel = reverse("cancel-enrollment", args=[course.id, enrollment.id])
    cancelled = client.post(cancel, follow=True)

    assert created.status_code == cancelled.status_code == 200
    assert "Student enrolled" in created.content.decode()
    assert "1 available" in created.content.decode()
    assert "Enrollment cancelled" in cancelled.content.decode()
    assert "2 available" in cancelled.content.decode()
    assert not course.enrollments.exists()
