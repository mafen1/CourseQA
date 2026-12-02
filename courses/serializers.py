from rest_framework import serializers
from rest_framework.validators import UniqueTogetherValidator

from .models import Course, Enrollment, Student


class CourseSerializer(serializers.ModelSerializer):
    class Meta:
        model = Course
        fields = ["id", "title", "description", "capacity"]

    def validate_capacity(self, capacity):
        if self.instance and capacity < self.instance.enrollments.count():
            raise serializers.ValidationError("Capacity cannot be lower than the number of enrolled students.")
        return capacity


class StudentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Student
        fields = ["id", "name", "email"]


class EnrollmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Enrollment
        fields = ["id", "student", "course", "created_at"]
        validators = [
            UniqueTogetherValidator(
                queryset=Enrollment.objects.all(),
                fields=["student", "course"],
                message="This student is already enrolled in this course.",
            ),
        ]

    def validate(self, attrs):
        if attrs["course"].available <= 0:
            raise serializers.ValidationError("This course is full.")
        return attrs
