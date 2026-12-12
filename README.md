[English](README.en.md) | **فارسی**

# Django Books API

یک REST API برای مدیریت کتاب‌ها و نویسنده‌ها که با Django REST Framework ساخته شده است. این پروژه احراز هویت با JWT، مدل کاربر سفارشی با ورود از طریق ایمیل، جستجو و فیلتر و مرتب‌سازی، صفحه‌بندی و مستندات تعاملی API (Swagger و ReDoc) دارد.

## امکانات

- **احراز هویت JWT** — ثبت‌نام، دریافت، تمدید و اعتبارسنجی توکن (SimpleJWT)
- **مدل کاربر سفارشی** — ورود با آدرس ایمیل
- **تغییر رمز عبور** — کاربر واردشده می‌تواند رمز خودش را عوض کند
- **CRUD کتاب‌ها و نویسنده‌ها** — خواندن برای همه آزاد است و نوشتن نیاز به احراز هویت دارد
- **جستجو، فیلتر و مرتب‌سازی** روی لیست کتاب‌ها
- **صفحه‌بندی سفارشی** با اندازه صفحه قابل تنظیم
- **مستندات تعاملی** — Swagger UI و ReDoc با پشتیبانی از توکن Bearer
- **تنظیمات از طریق متغیرهای محیطی** — اطلاعات حساس داخل مخزن نمی‌ماند

## تکنولوژی‌ها

Python 3.12 · Django 6.1 · Django REST Framework 3.18 · SimpleJWT · django-filter · drf-yasg · python-dotenv · SQLite

## شروع کار

### ۱. دریافت پروژه و ساخت محیط مجازی

```bash
git clone https://github.com/milad1104/django-books-api.git
cd django-books-api

python -m venv venv
# Windows (PowerShell): .\venv\Scripts\Activate.ps1
# Windows (cmd):        venv\Scripts\activate
# macOS / Linux:        source venv/bin/activate
```

### ۲. نصب وابستگی‌ها

```bash
pip install -r requirements.txt
```

### ۳. تنظیم متغیرهای محیطی

```bash
cp .env.example .env        # Windows (cmd): copy .env.example .env
```

با دستور زیر یک کلید بسازید و آن را در فایل `.env` به‌عنوان مقدار `SECRET_KEY` قرار دهید:

```bash
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

| متغیر           | توضیح                                                           | مثال                     |
| --------------- | --------------------------------------------------------------- | ------------------------ |
| `SECRET_KEY`    | کلید مخفی Django (الزامی است؛ بدون آن برنامه اجرا نمی‌شود)      | *(کلید ساخته‌شده در بالا)* |
| `DEBUG`         | برای توسعه محلی `True` بگذارید (پیش‌فرض `False` است)            | `True`                   |
| `ALLOWED_HOSTS` | فهرست هاست‌های مجاز، جداشده با کاما                             | `localhost,127.0.0.1`    |

### ۴. ساخت دیتابیس و اجرای سرور

```bash
python manage.py migrate
python manage.py createsuperuser   # اختیاری، برای پنل ادمین
python manage.py runserver
```

حالا API روی `http://127.0.0.1:8000/` در دسترس است.

## مستندات API

| آدرس            | توضیح                        |
| --------------- | ---------------------------- |
| `/swagger/`     | Swagger UI                   |
| `/redoc/`       | ReDoc                        |
| `/swagger.json` | اسکیمای OpenAPI (JSON)       |
| `/swagger.yaml` | اسکیمای OpenAPI (YAML)       |
| `/admin/`       | پنل ادمین Django             |

برای صدا زدن endpoint های محافظت‌شده در Swagger UI: از `POST /accounts/api/jwt/create/` توکن بگیرید، روی **Authorize** بزنید و `Bearer <access_token>` را وارد کنید.

## Endpoint ها

| متد                             | آدرس                              | احراز هویت                          | توضیح                              |
| ------------------------------- | --------------------------------- | ----------------------------------- | ---------------------------------- |
| `POST`                          | `/accounts/api/registration/`     | —                                   | ثبت‌نام کاربر جدید                  |
| `POST`                          | `/accounts/api/jwt/create/`       | —                                   | دریافت توکن‌های access و refresh    |
| `POST`                          | `/accounts/api/jwt/refresh/`      | —                                   | دریافت access توکن جدید            |
| `POST`                          | `/accounts/api/jwt/verify/`       | —                                   | اعتبارسنجی توکن                    |
| `PUT`, `PATCH`                  | `/accounts/api/change-password/`  | توکن Bearer                         | تغییر رمز کاربر فعلی               |
| `GET`, `POST`                   | `/library/api/books/`             | `GET` آزاد، `POST` با توکن Bearer   | لیست کتاب‌ها / ساخت کتاب            |
| `GET`, `PUT`, `PATCH`, `DELETE` | `/library/api/books/{id}/`        | `GET` آزاد، بقیه با توکن Bearer     | مشاهده / ویرایش / حذف کتاب         |
| `GET`, `POST`                   | `/library/api/authors/`           | `GET` آزاد، `POST` با توکن Bearer   | لیست نویسنده‌ها / ساخت نویسنده      |
| `GET`, `PUT`, `PATCH`, `DELETE` | `/library/api/authors/{id}/`      | `GET` آزاد، بقیه با توکن Bearer     | مشاهده / ویرایش / حذف نویسنده      |

توکن‌های access به مدت ۵ دقیقه و توکن‌های refresh به مدت ۱ روز معتبرند (مقدار پیش‌فرض SimpleJWT).

## نمونه درخواست‌ها

نمونه‌ها با `curl` در یک ترمینال bash نوشته شده‌اند. در ویندوز از Git Bash استفاده کنید یا همین درخواست‌ها را در Swagger UI امتحان کنید.

**ثبت‌نام و ورود**

```bash
curl -X POST http://127.0.0.1:8000/accounts/api/registration/ \
  -H "Content-Type: application/json" \
  -d '{"email": "reader@example.com", "password": "S3cure!Pass_2026", "password1": "S3cure!Pass_2026"}'

curl -X POST http://127.0.0.1:8000/accounts/api/jwt/create/ \
  -H "Content-Type: application/json" \
  -d '{"email": "reader@example.com", "password": "S3cure!Pass_2026"}'
```

پاسخ ورود شامل `access`، `refresh`، `email` و `user_id` است.

**ساخت نویسنده و کتاب**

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

هنگام ساخت یا ویرایش کتاب، فیلد `authors` فهرستی از شناسه (ID) نویسنده‌ها را می‌گیرد. در پاسخ‌ها نام نویسنده‌ها در فیلد `author_names` برگردانده می‌شود.

**تغییر رمز عبور**

```bash
curl -X PUT http://127.0.0.1:8000/accounts/api/change-password/ \
  -H "Authorization: Bearer <access_token>" \
  -H "Content-Type: application/json" \
  -d '{"old_password": "S3cure!Pass_2026", "new_password": "An0ther!Pass_2026", "new_password1": "An0ther!Pass_2026"}'
```

## جستجو، فیلتر و صفحه‌بندی

`GET /library/api/books/` این پارامترها را پشتیبانی می‌کند:

| پارامتر     | توضیح                                                                       |
| ----------- | --------------------------------------------------------------------------- |
| `search`    | جستجو در عنوان کتاب و در نام و نام خانوادگی نویسنده‌ها                       |
| `ordering`  | مرتب‌سازی بر اساس `price`، `created_at` یا `updated_at`؛ برای نزولی `-` در ابتدا بگذارید (پیش‌فرض: جدیدترین‌ها اول) |
| `title`     | فیلتر بر اساس عنوان دقیق                                                    |
| `authors`   | فیلتر بر اساس شناسه نویسنده                                                 |
| `page`      | شماره صفحه                                                                  |
| `page_size` | تعداد آیتم در هر صفحه (پیش‌فرض `10`، حداکثر `100`)                          |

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

## اجرای تست‌ها

```bash
python manage.py test
```

## ساختار پروژه

```
.
├── accounts/        # مدل کاربر سفارشی، ثبت‌نام، JWT، تغییر رمز
│   └── api/v1/      # serializer ها، view ها و آدرس‌ها
├── books/           # مدل‌ها و API کتاب و نویسنده
│   └── api/v1/      # serializer ها، view ها، صفحه‌بندی و آدرس‌ها
├── config/          # تنظیمات، آدرس‌های اصلی، WSGI / ASGI
├── manage.py
├── requirements.txt
└── .env.example
```
