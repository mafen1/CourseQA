[English version](README.md)

# CourseQA

[![Тесты](https://github.com/mafen1/CourseQA/actions/workflows/tests.yml/badge.svg?branch=main)](https://github.com/mafen1/CourseQA/actions/workflows/tests.yml)

CourseQA — небольшой каталог курсов с управлением записями и автоматизированными тестами REST API, бизнес-правил, SQLite и HTML-страниц.

![Главная страница CourseQA](docs/screenshots/home.png)

## Возможности

- Просматривайте курсы, занятые и свободные места и записи студентов.
- Записывайте существующего студента на курс и освобождайте место при отмене записи.
- Управляйте курсами, студентами и записями через REST API. Он отклоняет повторную запись, запись на заполненный курс и уменьшение вместимости ниже числа записанных студентов.
- Загружайте шесть курсов, четырёх вымышленных студентов и семь записей через Django fixture.

## Демонстрация

Откройте Python Foundations и запишите студента. Число свободных мест снизится с двух до одного. После отмены записи место снова освободится.

![Запись студента и отмена записи в браузере](docs/demo.gif)

<details>
<summary>Другие скриншоты</summary>

![Каталог](docs/screenshots/catalog.png)

![Студенты и записи](docs/screenshots/students.png)

![Интерфейс REST API](docs/screenshots/api.png)

![Результаты Pytest](docs/screenshots/pytest.png)

</details>

## Быстрый старт

Используйте Python 3.12. Команды проверены на macOS ARM64.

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

Откройте [приложение](http://127.0.0.1:8000/) или [интерфейс REST API](http://127.0.0.1:8000/api/). Чтобы повторить демонстрацию, загрузите fixture в новую базу. SQLite работает локально без отдельного сервиса.

## Архитектура

```mermaid
flowchart LR
    U[Пользователь] --> H[HTML-интерфейс]
    U --> A[REST API]
    H --> D[Django]
    A --> D
    D --> S[(SQLite)]
    T[Pytest] --> H
    T --> A
    T --> D
```

Стек проекта — Python 3.12, Django 5.2, Django REST Framework, SQLite, Django Templates, HTML и CSS. Для тестирования используются Pytest, pytest-django, DRF APIClient, HTTPX и asyncio. Исходный код хранится в Git. GitHub Actions запускает проверки при push и pull request.

| Путь | Назначение |
| --- | --- |
| `config/` | Настройки Django, корневые маршруты и точка входа ASGI |
| `courses/models.py` | Модели курса, студента и записи с ограничениями базы данных |
| `courses/serializers.py` | Валидация данных и общие правила записи для HTML и API |
| `courses/views.py`, `courses/urls.py` | Страницы Django, API viewsets и маршруты |
| `courses/templates/`, `courses/static/` | HTML-шаблоны и CSS |
| `courses/migrations/`, `courses/fixtures/` | Схема базы и вымышленные демонстрационные данные |
| `tests/` | Фикстуры и автоматизированные сценарии |
| `.github/workflows/tests.yml` | Системная проверка Django и запуск Pytest в CI |
| `docs/` | Скриншоты из браузера и демонстрационный GIF |

## REST API

| Путь | Методы |
| --- | --- |
| `/api/courses/` | GET, POST |
| `/api/courses/{id}/` | GET, PATCH, DELETE |
| `/api/students/` | GET, POST |
| `/api/enrollments/` | GET, POST |
| `/api/enrollments/{id}/` | DELETE |

Чтение и изменение возвращают `200 OK`, создание — `201 Created`, удаление — `204 No Content`. Некорректные данные дают `400 Bad Request`. Запрос к URL несуществующего объекта даёт `404 Not Found`.

Следующий запрос записывает четвёртого демонстрационного студента на первый курс.

```bash
curl -X POST http://127.0.0.1:8000/api/enrollments/ \
  -H 'Content-Type: application/json' \
  -d '{"student":4,"course":1}'
```

Пример тела ответа со статусом `201`. Идентификатор и дата зависят от состояния базы и времени запроса.

```json
{"id":8,"student":4,"course":1,"created_at":"2026-01-15T10:05:00Z"}
```

При повторе запроса вернётся `400` с таким телом ответа.

```json
{"non_field_errors":["This student is already enrolled in this course."]}
```

## Тесты

```bash
python -m pytest -q
python -m pytest -q tests/test_async.py
```

**Локальный результат:** 25 тестов прошли на macOS ARM64 с Python 3.12.16. `manage.py check` завершился без замечаний. Набор использует изолированную тестовую базу SQLite и запускается без демонстрационных данных и сервера. Асинхронный сценарий выполняет три запроса к реальному приложению Django через `asyncio.gather` и транспорт HTTPX для ASGI.

| Область | Сценарии |
| --- | --- |
| Курсы | Список, чтение, создание, изменение, удаление, отсутствующий курс |
| Валидация | Пустое название, нулевая или отрицательная вместимость, пропущенные поля, некорректный или повторный email |
| Студенты и записи | Создание и список студентов, создание и список записей, отказ при дубле, заполненном курсе или неизвестном студенте, отмена и повторное использование места, отказ при снижении вместимости |
| База данных | Сохранение после запроса, связи моделей, ограничение уникальности, параметризованный SQL |
| HTML | Главная страница, данные и заполненность каталога, формы записи и отмены |
| Асинхронность | Параллельное чтение курса, списка студентов и списка записей |

## Ограничения

Локальная демонстрация работает без авторизации и регистрации. Проект использует сервер разработки Django и отладочные настройки. Проверки вместимости рассчитаны на последовательные операции. При одновременных запросах на запись возможна гонка, поскольку выделение мест работает без блокировок и гарантий конкурентного бронирования.
