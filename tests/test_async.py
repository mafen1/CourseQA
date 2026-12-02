import asyncio

import httpx
import pytest

from config.asgi import application


@pytest.mark.django_db(transaction=True)
def test_fetch_resources_concurrently(course, student):
    async def fetch_resources():
        transport = httpx.ASGITransport(app=application)
        async with httpx.AsyncClient(transport=transport, base_url="http://localhost") as client:
            return await asyncio.gather(
                client.get(f"/api/courses/{course.id}/"),
                client.get("/api/students/"),
                client.get("/api/enrollments/"),
            )

    course_response, students_response, enrollments_response = asyncio.run(fetch_resources())

    assert [course_response.status_code, students_response.status_code, enrollments_response.status_code] == [200, 200, 200]
    assert course_response.json()["title"] == course.title
    assert students_response.json()[0]["email"] == student.email
    assert enrollments_response.json() == []
