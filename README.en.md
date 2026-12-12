**English** | [فارسی](README.md)

# Django Books API

A REST API for managing books and authors, built with Django REST Framework. It features JWT authentication, a custom email-based user model, search / filtering / ordering, pagination, and interactive API documentation (Swagger and ReDoc).

## Features

- **JWT authentication** — register, obtain / refresh / verify tokens (SimpleJWT)
- **Custom user model** — users log in with their email address
- **Change password** — authenticated users can update their password
- **Books and authors CRUD** — read access is public, write access requires authentication
- **Search, filtering and ordering** on the books endpoint
- **Custom pagination** with an adjustable page size
- **Interactive docs** — Swagger UI and ReDoc, with Bearer token support
- **Environment-based configuration** — secrets stay out of the repository

## Tech stack

Python 3.12 · Django 6.1 · Django REST Framework 3.18 · SimpleJWT · django-filter · drf-yasg · python-dotenv · SQLite

## Getting started

### 1. Clone the repository and create a virtual environment

```bash
git clone https://github.com/milad1104/django-books-api.git
cd django-books-api

python -m venv venv
# Windows (PowerShell): .\venv\Scripts\Activate.ps1
# Windows (cmd):        venv\Scripts\activate
# macOS / Linux:        source venv/bin/activate
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure environment variables

```bash
cp .env.example .env        # Windows (cmd): copy .env.example .env
```

Generate a secret key and paste it into `.env` as the value of `SECRET_KEY`:

```bash
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

| Variable        | Description                                             | Example                  |
| --------------- | ------------------------------------------------------- | ------------------------ |
| `SECRET_KEY`    | Django secret key (required — the app won't start without it) | *(generated above)*      |
| `DEBUG`         | Set to `True` for local development (defaults to `False`) | `True`                   |
| `ALLOWED_HOSTS` | Comma-separated list of allowed hosts                   | `localhost,127.0.0.1`    |

### 4. Set up the database and run the server

```bash
python manage.py migrate
python manage.py createsuperuser   # optional, for the admin panel
python manage.py runserver
```

The API is now available at `http://127.0.0.1:8000/`.

## API documentation

| URL            | Description                  |
| -------------- | ---------------------------- |
| `/swagger/`    | Swagger UI                   |
| `/redoc/`      | ReDoc                        |
| `/swagger.json`| OpenAPI schema (JSON)        |
| `/swagger.yaml`| OpenAPI schema (YAML)        |
| `/admin/`      | Django admin panel           |

To call protected endpoints from Swagger UI: obtain a token from `POST /accounts/api/jwt/create/`, click **Authorize**, and enter `Bearer <access_token>`.

## Endpoints

| Method                      | URL                               | Auth                    | Description                    |
| --------------------------- | --------------------------------- | ----------------------- | ------------------------------ |
| `POST`                      | `/accounts/api/registration/`     | —                       | Register a new user            |
| `POST`                      | `/accounts/api/jwt/create/`       | —                       | Obtain access and refresh tokens |
| `POST`                      | `/accounts/api/jwt/refresh/`      | —                       | Get a new access token         |
| `POST`                      | `/accounts/api/jwt/verify/`       | —                       | Verify a token                 |
| `PUT`, `PATCH`              | `/accounts/api/change-password/`  | Bearer token            | Change the current user's password |
| `GET`, `POST`               | `/library/api/books/`             | `GET` public, `POST` Bearer token | List / create books  |
| `GET`, `PUT`, `PATCH`, `DELETE` | `/library/api/books/{id}/`    | `GET` public, others Bearer token | Retrieve / update / delete a book |
| `GET`, `POST`               | `/library/api/authors/`           | `GET` public, `POST` Bearer token | List / create authors |
| `GET`, `PUT`, `PATCH`, `DELETE` | `/library/api/authors/{id}/`  | `GET` public, others Bearer token | Retrieve / update / delete an author |

Access tokens are valid for 5 minutes and refresh tokens for 1 day (SimpleJWT defaults).

## Usage examples

The examples use `curl` in a bash-style shell. If you are on Windows, use Git Bash or try the same requests from Swagger UI.

**Register and log in**

```bash
curl -X POST http://127.0.0.1:8000/accounts/api/registration/ \
  -H "Content-Type: application/json" \
  -d '{"email": "reader@example.com", "password": "S3cure!Pass_2026", "password1": "S3cure!Pass_2026"}'

curl -X POST http://127.0.0.1:8000/accounts/api/jwt/create/ \
  -H "Content-Type: application/json" \
  -d '{"email": "reader@example.com", "password": "S3cure!Pass_2026"}'
```

The login response contains `access`, `refresh`, `email` and `user_id`.

**Create an author and a book**

```bash
curl -X POST http://127.0.0.1:8000/library/api/authors/ \
  -H "Authorization: Bearer <access_token>" \
  -H "Content-Type: application/json" \
  -d '{"first_name": "Frank", "last_name": "Herbert", "birth_date": "1920-10-08"}'

curl -X POST http://127.0.0.1:8000/library/api/books/ \
  -H "Authorization: Bearer <access_token>" \
  -H "Content-Type: application/json" \
  -d '{"title": "Dune", "description": "A desert planet saga.", "authors": [1], "published_date": "1965-08-01", "pages": 412, "price": "9.99"}'
```

When creating or updating a book, `authors` takes a list of author IDs. Responses return the authors' names in `author_names`.

**Change password**

```bash
curl -X PUT http://127.0.0.1:8000/accounts/api/change-password/ \
  -H "Authorization: Bearer <access_token>" \
  -H "Content-Type: application/json" \
  -d '{"old_password": "S3cure!Pass_2026", "new_password": "An0ther!Pass_2026", "new_password1": "An0ther!Pass_2026"}'
```

## Searching, filtering and pagination

`GET /library/api/books/` supports these query parameters:

| Parameter   | Description                                                                 |
| ----------- | --------------------------------------------------------------------------- |
| `search`    | Search in the title and in the authors' first and last names                |
| `ordering`  | Order by `price`, `created_at` or `updated_at`; prefix with `-` for descending (default: newest first) |
| `title`     | Filter by exact title                                                       |
| `authors`   | Filter by author ID                                                         |
| `page`      | Page number                                                                 |
| `page_size` | Items per page (default `10`, maximum `100`)                                |

```bash
curl "http://127.0.0.1:8000/library/api/books/?search=herbert&ordering=-price&page_size=5"
```

```json
{
  "links": {
    "next_page": null,
    "previous_page": null
  },
  "count": 2,
  "results": [
    {
      "id": 1,
      "author_names": ["Frank Herbert"],
      "title": "Dune",
      "description": "A desert planet saga.",
      "published_date": "1965-08-01",
      "pages": 412,
      "price": "9.99",
      "created_at": "2026-12-11T22:58:10.597443Z",
      "updated_at": "2026-12-11T22:58:10.597458Z"
    }
  ]
}
```

## Running the tests

```bash
python manage.py test
```

## Project structure

```
.
├── accounts/        # custom user model, registration, JWT, change password
│   └── api/v1/      # serializers, views and URLs
├── books/           # Book and Author models and API
│   └── api/v1/      # serializers, views, pagination and URLs
├── config/          # settings, root URL configuration, WSGI / ASGI
├── manage.py
├── requirements.txt
└── .env.example
```
