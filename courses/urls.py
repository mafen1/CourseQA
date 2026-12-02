from django.urls import include, path
from rest_framework.routers import DefaultRouter

from . import views

router = DefaultRouter()
router.register("courses", views.CourseViewSet)
router.register("students", views.StudentViewSet)
router.register("enrollments", views.EnrollmentViewSet)

urlpatterns = [
    path("", views.home, name="home"),
    path("courses/", views.catalog, name="catalog"),
    path("courses/<int:course_id>/", views.course_detail, name="course-detail-page"),
    path(
        "courses/<int:course_id>/enrollments/<int:enrollment_id>/cancel/",
        views.cancel_enrollment,
        name="cancel-enrollment",
    ),
    path("students/", views.students, name="students-page"),
    path("api/", include(router.urls)),
]
