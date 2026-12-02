from django.contrib import messages
from django.db.models import Count, F, Prefetch
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_http_methods, require_POST
from rest_framework import mixins, viewsets

from .models import Course, Enrollment, Student
from .serializers import CourseSerializer, EnrollmentSerializer, StudentSerializer


class CourseViewSet(viewsets.ModelViewSet):
    queryset = Course.objects.order_by("id")
    serializer_class = CourseSerializer
    http_method_names = ["get", "post", "patch", "delete", "head", "options"]


class StudentViewSet(mixins.ListModelMixin, mixins.CreateModelMixin, viewsets.GenericViewSet):
    queryset = Student.objects.order_by("id")
    serializer_class = StudentSerializer


class EnrollmentViewSet(
    mixins.ListModelMixin, mixins.CreateModelMixin, mixins.DestroyModelMixin, viewsets.GenericViewSet
):
    queryset = Enrollment.objects.order_by("id")
    serializer_class = EnrollmentSerializer


def home(request):
    return render(request, "courses/home.html", {
        "course_count": Course.objects.count(),
        "student_count": Student.objects.count(),
        "enrollment_count": Enrollment.objects.count(),
    })


def catalog(request):
    courses = Course.objects.annotate(
        occupied=Count("enrollments"), free_seats=F("capacity") - Count("enrollments")
    ).order_by("id")
    return render(request, "courses/catalog.html", {"courses": courses})


def students(request):
    enrollments = Enrollment.objects.select_related("course").order_by("course__title", "id")
    roster = Student.objects.order_by("name", "id").prefetch_related(
        Prefetch("enrollments", queryset=enrollments)
    )
    return render(request, "courses/students.html", {"students": roster})


@require_http_methods(["GET", "HEAD", "POST"])
def course_detail(request, course_id):
    course = get_object_or_404(Course, pk=course_id)
    if request.method == "POST":
        enrollment = EnrollmentSerializer(data={"course": course.id, "student": request.POST.get("student")})
        if enrollment.is_valid():
            enrollment.save()
            messages.success(request, "Student enrolled. One seat has been reserved.")
        else:
            for errors in enrollment.errors.values():
                for error in errors:
                    messages.error(request, error)
        return redirect("course-detail-page", course_id=course.id)

    enrollments = list(course.enrollments.select_related("student").order_by("student__name", "id"))
    return render(request, "courses/detail.html", {
        "course": course,
        "enrollments": enrollments,
        "free_seats": course.capacity - len(enrollments),
        "students": Student.objects.order_by("name", "id"),
    })


@require_POST
def cancel_enrollment(request, course_id, enrollment_id):
    enrollment = get_object_or_404(Enrollment, pk=enrollment_id, course_id=course_id)
    enrollment.delete()
    messages.success(request, "Enrollment cancelled. The seat is available again.")
    return redirect("course-detail-page", course_id=course_id)
