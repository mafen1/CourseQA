import pytest
from django.db import IntegrityError, connection, transaction

from courses.models import Enrollment

pytestmark = pytest.mark.django_db


def test_enrollment_relationships_and_unique_constraint(course, student):
    enrollment = Enrollment.objects.create(student=student, course=course)

    assert student.enrollments.get() == enrollment
    assert course.enrollments.get() == enrollment
    with pytest.raises(IntegrityError), transaction.atomic():
        Enrollment.objects.create(student=student, course=course)


def test_seat_count_with_parameterized_sql(course, student):
    Enrollment.objects.create(student=student, course=course)

    with connection.cursor() as cursor:
        cursor.execute("SELECT COUNT(*) FROM courses_enrollment WHERE course_id = %s", [course.id])
        count = cursor.fetchone()[0]

    assert count == 1
