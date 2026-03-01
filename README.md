# RBAC + Payment Workflow Backend (Django)

Project scaffold demonstrating role-based access control (RBAC), JWT authentication, protected API routes, and a simulated payment workflow.

Tech stack
- Python, Django, Django REST Framework
- JWT via `djangorestframework-simplejwt`

Setup (quick)
1. Create virtualenv and install:

```bash
python -m venv .venv
source .venv/Scripts/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

2. Configure environment (copy `.env.example` to `.env` and set `SECRET_KEY`).
3. Run migrations:

```bash
python manage.py migrate
python manage.py createsuperuser
```

4. Run server:

```bash
python manage.py runserver
```

API Endpoints
- POST `/api/auth/register/` {username,email,password,role}
- POST `/api/auth/login/` {username, password} -> returns access/refresh tokens
- POST `/api/auth/token/refresh/` {refresh}
- GET `/api/me/` -> current user (JWT)
- POST `/api/payments/` {amount,currency} -> create payment (authenticated)
- POST `/api/payments/{id}/initiate/` (admin/manager only)
- POST `/api/payments/{id}/confirm/` (admin/manager only)
- POST `/api/payments/{id}/fail/` (admin/manager only)

RBAC
- Users have `role` field: `admin`, `manager`, `customer`.
- Use `RolePermission` to restrict endpoints. Views set `allowed_roles` list.

Payment workflow
- Create a `Payment` with status `pending`.
- `initiate` sets status to `initiated` and adds a `reference`.
- `confirm` sets status to `completed` (must be initiated first).
- `fail` sets status to `failed`.

Security considerations
- JWT authentication for APIs
- Custom user model
- Server-side RBAC enforcement via permission class
- Sensitive config loaded from environment variables

Database schema
- `User` extends `AbstractUser` adding `role` (CharField)
- `Payment` references `User`, stores amount, currency, status, timestamps

Assumptions
- This is a backend-focused assignment with minimal business logic.
- Payments are simulated; no third-party gateway integration.

Sample dataset
- Run the included management command to create sample users and payments:

```bash
python manage.py create_sample_data
```

Users created (if not existing): `admin` (password: `adminpass`), `manager` (password: `managerpass`), `alice` (password: `alicepass`).
Payments: several payments are created for `alice` in different statuses (pending, initiated, completed).

SQLite (development)

- The project defaults to SQLite for local development. The database file is `db.sqlite3` at the project root.

- Quick setup and inspection

```powershell
# Install dependencies (activate venv if used)
pip install -r requirements.txt

# Run migrations
python manage.py makemigrations
python manage.py migrate

# Create a superuser (optional)
python manage.py createsuperuser

# Create sample data
python manage.py create_sample_data

# List tables (Django introspection)
python manage.py shell -c "from django.db import connection; print(sorted(connection.introspection.table_names()))"
```

- Backup / Reset (development only)

```powershell
# Backup the sqlite DB file
copy db.sqlite3 db.sqlite3.bak

# Reset (deletes DB) — remove only in development
del db.sqlite3
Get-ChildItem -Path .\api\migrations\ -File | Where-Object Name -ne '__init__.py' | Remove-Item -Force
python manage.py makemigrations
python manage.py migrate
python manage.py create_sample_data
```

- If you prefer the sqlite CLI (WSL / Linux / installed sqlite3):

```bash
sqlite3 db.sqlite3 ".tables"
sqlite3 db.sqlite3 ".schema api_user"
```

- Troubleshooting
	- If you changed `AUTH_USER_MODEL` after running initial migrations, you may need to recreate the dev DB (reset above) because Django doesn't support swapping user models after initial migrate without special steps.
	- If `python manage.py migrate` reports errors, paste the error here and I'll help debug.
