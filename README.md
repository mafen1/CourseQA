[Русская версия](README.ru.md)

# CourseQA

[![Tests](https://github.com/mafen1/CourseQA/actions/workflows/tests.yml/badge.svg?branch=main)](https://github.com/mafen1/CourseQA/actions/workflows/tests.yml)

CourseQA is a small course catalog and enrollment app with automated tests for the REST API, business rules, SQLite and HTML pages.

![CourseQA home page](docs/screenshots/home.png)

## Features

- Browse courses, see occupied and available seats, and view student enrollments.
- Enroll an existing student and cancel an enrollment to free a seat.
- Manage courses, students and enrollments through the REST API. It rejects duplicate enrollments, enrollment in full courses and capacity reductions below current occupancy.
- Load six courses, four fictional students and seven enrollments with a Django fixture.

## Demo

Open Python Foundations, enroll a student, watch available seats drop from two to one, then cancel to restore the seat.

![Enrollment and cancellation in the browser](docs/demo.gif)

<details>
<summary>More screenshots</summary>

![Course catalog](docs/screenshots/catalog.png)

![Students and enrollments](docs/screenshots/students.png)

![Browsable REST API](docs/screenshots/api.png)

![Pytest output](docs/screenshots/pytest.png)

</details>

## Quick start

Use Python 3.12. The commands below work on macOS ARM64.

```bash
git clone https://github.com/mafen1/CourseQA.git
cd CourseQA
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py loaddata demo_data
python manage.py check
python manage.py runserver
```

Open [the application](http://127.0.0.1:8000/) or [the browsable API](http://127.0.0.1:8000/api/). Load the fixture into a fresh database to reproduce the demo. SQLite runs locally without a separate service.

## Architecture

```mermaid
flowchart LR
    U[User] --> H[HTML interface]
    U --> A[REST API]
    H --> D[Django]
    A --> D
    D --> S[(SQLite)]
    T[Pytest] --> H
    T --> A
    T --> D
```

The stack is Python 3.12, Django 5.2, Django REST Framework, SQLite, Django Templates, HTML and CSS. Tests use Pytest, pytest-django, DRF APIClient, HTTPX and asyncio. Git tracks the source, and GitHub Actions runs checks on pushes and pull requests.

| Path | Purpose |
| --- | --- |
| `config/` | Django settings, root URLs and ASGI entry point |
| `courses/models.py` | Course, student and enrollment models with database constraints |
| `courses/serializers.py` | Input validation and enrollment rules shared by HTML and API |
| `courses/views.py`, `courses/urls.py` | Django pages, API viewsets and routes |
| `courses/templates/`, `courses/static/` | HTML templates and CSS |
| `courses/migrations/`, `courses/fixtures/` | Database schema and fictional demo data |
| `tests/` | Fixtures and automated scenarios |
| `.github/workflows/tests.yml` | Django system check and Pytest in CI |
| `docs/` | Browser captures and demo GIF |

## REST API

| Path | Methods |
| --- | --- |
| `/api/courses/` | GET, POST |
| `/api/courses/{id}/` | GET, PATCH, DELETE |
| `/api/students/` | GET, POST |
| `/api/enrollments/` | GET, POST |
| `/api/enrollments/{id}/` | DELETE |

Read and update requests return `200 OK`, creates return `201 Created`, and deletes return `204 No Content`. Invalid input returns `400 Bad Request`. A missing resource at a detail URL returns `404 Not Found`.

The following request enrolls the fourth demo student in the first course.

```bash
curl -X POST http://127.0.0.1:8000/api/enrollments/ \
  -H 'Content-Type: application/json' \
  -d '{"student":4,"course":1}'
```

Example response body with status `201`. The ID and timestamp depend on the database and request time.

```json
{"id":8,"student":4,"course":1,"created_at":"2026-01-15T10:05:00Z"}
```

Repeating the request returns `400` with this response body.

```json
{"non_field_errors":["This student is already enrolled in this course."]}
```

## Tests

```bash
python -m pytest -q
python -m pytest -q tests/test_async.py
```

**Local result:** 25 passed on macOS ARM64 with Python 3.12.16. `manage.py check` reported zero issues. The suite creates an isolated SQLite test database and needs neither the demo fixture nor a running server. The async case uses `asyncio.gather` and HTTPX's ASGI transport to send three requests through the actual Django application.

| Area | Scenarios |
| --- | --- |
| Courses | List, retrieve, create, update, delete, missing course |
| Validation | Blank title, zero or negative capacity, missing fields, invalid or duplicate email |
| Students and enrollments | Create and list students, enroll and list enrollments, duplicate/full/unknown-student rejection, cancellation and seat reuse, capacity reduction rejection |
| Database | Persistence after a request, relationships, uniqueness constraint, parameterized SQL |
| HTML | Home page, catalog data and occupancy, enrollment and cancellation forms |
| Async | Concurrent reads of course, student and enrollment resources |

## Limits

Authentication and registration are outside the scope of this local demo. The project uses Django's development server and debug settings. Capacity checks assume sequential operations. Concurrent writes can race because seat allocation has no locking or concurrency guarantees.
