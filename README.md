# Bookstore Management System — REST API

A production-ready RESTful backend built with **Python 3.11**, **Django 5**, and **Django REST Framework**.

---

## Features

| Feature | Details |
|---|---|
| Authentication | JWT (access + refresh tokens, rotation, blacklist) |
| Role-Based Access | Customer / Admin with custom permissions |
| Book Management | Full CRUD, search, filter, pagination |
| Order Management | Place orders, stock deduction, status tracking |
| Book Reviews | Rating (1–5) + comment, average rating per book |
| Payment | Mock gateway + Stripe skeleton |
| API Docs | Swagger UI at `/api/docs/` (drf-spectacular) |
| Admin Panel | Customized Django Admin at `/admin/` |
| Rate Limiting | DRF throttling (5/min register, 10/min login) |
| Tests | Pytest with full coverage of auth, books, orders |

---

## Project Structure

```
bookstore/               ← Django project config
apps/
  users/                 ← Custom User model, JWT auth, permissions
    management/commands/create_admin.py
    management/commands/change_admin_password.py
    management/commands/create_extra_admin.py
  books/                 ← Book & Review models, CRUD, filters
  orders/                ← Order model, place/list/status APIs
    payment/gateway.py   ← Mock + Stripe payment abstraction
  utils/
    exception_handler.py ← Structured error responses
    responses.py         ← Unified success response helper
tests/
  test_auth.py
  test_books.py
  test_orders.py
fixtures/
postman_collection.json
requirements.txt
.env
```

---

## Quick Start

### 1. Clone / Navigate to Project

```bash
cd "Book Management"
cd frontend
npm.cmd run dev
```

### 2. Create & Activate Virtual Environment

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# If the project uses .venv instead of venv:
# .venv\Scripts\activate

# macOS / Linux
python3 -m venv venv
source venv/bin/activate
```

> ⚠️ If you already have a virtual environment folder like `.venv/` or `venv/`, activate that environment before running `python manage.py runserver`.

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure PostgreSQL

#### Install PostgreSQL
Download from https://www.postgresql.org/download/ and install.

#### Create Database

```sql
-- In psql shell or pgAdmin
CREATE DATABASE bookstore_db;
CREATE USER bookstore_user WITH PASSWORD 'yourpassword';
GRANT ALL PRIVILEGES ON DATABASE bookstore_db TO bookstore_user;
```

#### Configure .env

Edit `.env` in the project root:

```env
SECRET_KEY=django-insecure-change-this-in-production-use-a-long-random-string
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

DB_ENGINE=django.db.backends.postgresql
DB_NAME=bookstore_db
DB_USER=bookstore_user
DB_PASSWORD=yourpassword
DB_HOST=localhost
DB_PORT=5432
```

If you do not have PostgreSQL installed locally, you can use SQLite for quick testing:

```env
DB_ENGINE=django.db.backends.sqlite3
```

Then run:

```bash
python manage.py migrate
python manage.py runserver
```

### 5. Run Migrations

```bash
python manage.py makemigrations users books orders
python manage.py migrate
```

### 6. Create Default Admin User

```bash
python manage.py create_admin
```

This creates the following account with a **securely PBKDF2-hashed** password:

| Field | Value |
|---|---|
| Email | `admin@bookstore.com` |
| Password | `Admin@1234` |
| Role | `Admin` |

> ⚠️ **These are development credentials only. Change the password immediately after first login.**

You can also pass custom values:

```bash
python manage.py create_admin --email myemail@example.com --password MyPass@999 --name "My Admin"
```

### 7. Start the Server

```bash
python manage.py runserver
```

Server runs at: http://127.0.0.1:8000

---

## API Endpoints

### Authentication

| Method | Endpoint | Access | Description |
|---|---|---|---|
| POST | `/api/register/` | Public | Register new user |
| POST | `/api/login/` | Public | Login, returns JWT tokens |
| POST | `/api/token/refresh/` | Public | Refresh access token |

### Books

| Method | Endpoint | Access | Description |
|---|---|---|---|
| GET | `/api/books/` | Public | List books (search, filter, paginate) |
| POST | `/api/books/` | Admin | Create book |
| GET | `/api/books/{id}/` | Public | Book detail with reviews |
| PUT | `/api/books/{id}/` | Admin | Full update |
| PATCH | `/api/books/{id}/` | Admin | Partial update |
| DELETE | `/api/books/{id}/` | Admin | Delete book |
| GET | `/api/books/{id}/reviews/` | Public | List reviews |
| POST | `/api/books/{id}/reviews/add/` | Authenticated | Add review |

#### Book Search & Filter Query Params
- `?search=clean` — search title, author, genre
- `?genre=Technology`
- `?min_price=10&max_price=50`
- `?in_stock=true`
- `?ordering=price` or `?ordering=-created_at`
- `?page=2`

### Orders

| Method | Endpoint | Access | Description |
|---|---|---|---|
| GET | `/api/orders/` | Admin | List all orders |
| POST | `/api/orders/place/` | Customer | Place new order |
| GET | `/api/orders/{id}/` | Owner or Admin | Order detail |
| PUT | `/api/orders/{id}/status/` | Admin | Update order/payment status |

---

## Swagger Documentation

Access the interactive API docs at:

```
http://127.0.0.1:8000/api/docs/
```

### Authenticate in Swagger
1. Call `POST /api/login/` to get your access token
2. Click the **Authorize** button (top right)
3. Enter: `Bearer <your_access_token>`
4. All subsequent requests will include the token

ReDoc alternative: http://127.0.0.1:8000/api/redoc/

---

## Django Admin Panel

```
http://127.0.0.1:8000/admin/
```

Login with the admin credentials. You can manage:
- Users (view, edit roles, activate/deactivate)
- Books (inline edit price and stock)
- Orders (inline order items, edit status)
- Reviews

---

## Running Tests

```bash
# Run all tests
pytest

# Run with verbose output
pytest -v

# Run specific test file
pytest tests/test_auth.py -v
pytest tests/test_books.py -v
pytest tests/test_orders.py -v

# Run with coverage (install pytest-cov first)
pip install pytest-cov
pytest --cov=apps --cov-report=term-missing
```

---

## Postman Collection

### Import Steps
1. Open Postman
2. Click **Import** → select `postman_collection.json`
3. The collection includes pre-configured variables:
   - `base_url` = `http://127.0.0.1:8000/api`
   - `access_token` — auto-set after Login request
   - `refresh_token` — auto-set after Login request
   - `book_id` — auto-set after Create Book
   - `order_id` — auto-set after Place Order

### Recommended Test Flow
1. **Register** a customer and an admin
2. **Login as Admin** → token auto-saved
3. **Create Book** → `book_id` auto-saved
4. **Login as Customer** → token auto-saved
5. **Place Order** → `order_id` auto-saved
6. **Login as Admin** → update order status

---

## Error Response Format

All errors follow this structure:

```json
{
  "error": true,
  "message": "Detailed explanation of what went wrong"
}
```

| Status | Meaning |
|---|---|
| 400 | Bad Request / Validation Error |
| 401 | Unauthorized (missing or invalid JWT) |
| 403 | Forbidden (insufficient role) |
| 404 | Resource Not Found |
| 429 | Too Many Requests (rate limited) |
| 500 | Internal Server Error |

## Success Response Format

```json
{
  "error": false,
  "message": "Success",
  "data": { ... }
}
```

---

## Payment Integration

The system uses a **mock payment gateway** by default (always succeeds).

To switch to Stripe:
1. `pip install stripe`
2. Add to `.env`: `STRIPE_SECRET_KEY=sk_test_...`
3. Add to `settings.py`: `PAYMENT_BACKEND = 'stripe'`

The gateway abstraction is in `apps/orders/payment/gateway.py`.

---

## Security Notes

- JWT tokens expire in **1 hour** (access) and **7 days** (refresh)
- Refresh token rotation + blacklisting is enabled
- Passwords are hashed with Django's PBKDF2 algorithm
- Rate limiting: 5 req/min on register, 10 req/min on login
- Input validation on all serializers
- `select_for_update()` prevents race conditions on stock deduction

---

---

## Admin Management

### How the Default Admin is Created

The `create_admin` command uses Django's `create_superuser()` which internally calls `set_password()`. This means:
- The password is **never stored in plain text**
- It is hashed using Django's **PBKDF2-SHA256** algorithm with a random salt
- The hash is stored in the `password` column of the `users` table

> ⚠️ **Security Note:** The credentials `admin@bookstore.com / Admin@1234` are for development/demo only. Never use these in production.

---

### Change Admin Email

Use the Django shell:

```bash
python manage.py shell
```

```python
from apps.users.models import User
user = User.objects.get(email='admin@bookstore.com')
user.email = 'new-admin@yourdomain.com'
user.save(update_fields=['email'])
```

---

### Change Admin Password

Use the built-in management command (validates against Django's password rules):

```bash
python manage.py change_admin_password --email admin@bookstore.com --password NewSecurePass@999
```

Or via Django Admin UI:
1. Go to `http://127.0.0.1:8000/admin/`
2. Click **Users** → select the admin
3. Click **"this form"** link next to the password field
4. Enter and confirm the new password → Save

---

### Create Additional Admins

**Option 1 — Management command (recommended):**

```bash
python manage.py create_extra_admin \
  --email second-admin@example.com \
  --password SecondAdmin@999 \
  --name "Second Admin"
```

**Option 2 — Django shell:**

```bash
python manage.py shell
```

```python
from apps.users.models import User
User.objects.create_superuser(
    email='another@example.com',
    name='Another Admin',
    password='AnotherPass@123',
)
```

**Option 3 — Promote existing user to Admin:**

```python
from apps.users.models import User
user = User.objects.get(email='someone@example.com')
user.role = User.Role.ADMIN
user.is_staff = True
user.is_superuser = True
user.save(update_fields=['role', 'is_staff', 'is_superuser'])
```

---

### Admin JWT Login

Admin users authenticate via the same JWT endpoint as customers:

```bash
curl -X POST http://127.0.0.1:8000/api/login/ \
  -H "Content-Type: application/json" \
  -d '{"email": "admin@bookstore.com", "password": "Admin@1234"}'
```

Response:
```json
{
  "access": "<jwt_access_token>",
  "refresh": "<jwt_refresh_token>",
  "user": {
    "id": 1,
    "name": "Super Admin",
    "email": "admin@bookstore.com",
    "role": "Admin"
  }
}
```

Use the `access` token as `Authorization: Bearer <token>` on all admin-protected endpoints.
