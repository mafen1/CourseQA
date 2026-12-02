import pytest
from rest_framework.test import APIClient

from courses.models import Course, Student


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def course(db):
    return Course.objects.create(title="Python Basics", description="Learn Python.", capacity=2)


@pytest.fixture
def student(db):
    return Student.objects.create(name="Alex Rowan", email="alex@example.com")
