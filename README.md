# CityCare Hospital Management System

A simple, beginner-friendly Hospital Management System built with **Python, Django, Django REST Framework, HTML, CSS, JavaScript, Bootstrap 5, and PostgreSQL**.

## Features

- **Patient Accounts (`accounts`)**: Register, log in, log out, and update your own profile (phone number and address).
- **Doctors & Departments (`hospital`)**: Browse active departments and doctors, filter doctors by department or search query, and view doctor availability.
- **Appointments (`appointments`)**: Request an appointment with an active doctor, prevent past dates or double-booked slots, view your appointment history, and cancel `Pending` appointments.
- **Staff Admin Site**: Staff members (`is_staff=True`) manage departments, doctors, and appointment statuses (`Pending`, `Approved`, `Completed`, `Cancelled`) via Django's built-in `/admin/` site.
- **REST API + JWT**: DRF `ModelViewSet` endpoints for departments, doctors, and appointments, plus JWT login and refresh endpoints.

---

## 1. Prerequisites

- Python 3.11+
- PostgreSQL 14+

---

## 2. Project Setup

### Create and activate a virtual environment

**Windows (PowerShell):**

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

**macOS / Linux:**

```bash
python3 -m venv venv
source venv/bin/activate
```

### Install dependencies

```bash
pip install -r requirements.txt
```

---

## 3. Configure PostgreSQL

Open `psql` (or pgAdmin) as the `postgres` superuser and create a database and user:

```sql
CREATE USER hospital_user WITH PASSWORD 'replace-with-your-postgres-password';
CREATE DATABASE hospital_db OWNER hospital_user;
```

> **Note:** On PostgreSQL 15+, if `hospital_user` gets a permission error creating tables, also run:
> ```sql
> \c hospital_db
> GRANT ALL ON SCHEMA public TO hospital_user;
> ```

---

## 4. Configure Environment Variables

Copy `.env.example` to `.env`:

**Windows (PowerShell):**

```powershell
Copy-Item .env.example .env
```

**macOS / Linux:**

```bash
cp .env.example .env
```

Edit `.env` and fill in your values:

```ini
DJANGO_SECRET_KEY=your-long-random-secret-key
DJANGO_DEBUG=True
DJANGO_ALLOWED_HOSTS=localhost,127.0.0.1

DB_NAME=hospital_db
DB_USER=hospital_user
DB_PASSWORD=your-postgres-password
DB_HOST=localhost
DB_PORT=5432
```

Generate a strong `DJANGO_SECRET_KEY` with Python:

```bash
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

---

## 5. Run Migrations and Create a Staff Account

```bash
python manage.py makemigrations
python manage.py migrate
python manage.py createsuperuser
```

### How Staff Access Works

- Patients who register on `/accounts/register/` have `is_staff = False` and cannot access `/admin/`.
- Superusers created via `createsuperuser` have `is_staff = True` and `is_superuser = True`.
- To promote another account to staff, log into `http://127.0.0.1:8000/admin/`, open **Users**, select the user, and check **Staff status**.

---

## 6. Start the Development Server

```bash
python manage.py runserver
```

- Website: `http://127.0.0.1:8000/`
- Django Admin: `http://127.0.0.1:8000/admin/`
- Browsable API: `http://127.0.0.1:8000/api/`

---

## 7. Adding Sample Records (Optional)

1. Log into `http://127.0.0.1:8000/admin/` with your staff account.
2. Under **Hospital -> Departments**, add a couple of active departments (for example, *Cardiology* and *Pediatrics*).
3. Under **Hospital -> Doctors**, add active doctors linked to those departments with their contact details and availability (for example, `Mon-Fri, 9:00 AM - 4:00 PM`).
4. Log out of admin (or open an incognito window), register a patient account at `/accounts/register/`, and book an appointment!

---

## 8. REST API Reference

### Endpoints Overview

| Endpoint | Methods | Access | Purpose |
| --- | --- | --- | --- |
| `/api/token/` | `POST` | Public | Obtain `access` and `refresh` JWT tokens |
| `/api/token/refresh/` | `POST` | Public | Obtain a new `access` token using `refresh` |
| `/api/departments/` | `GET`, `POST`, `PUT`, `PATCH`, `DELETE` | Read: Anyone, Write: Staff | List/view active departments or manage them |
| `/api/doctors/` | `GET`, `POST`, `PUT`, `PATCH`, `DELETE` | Read: Anyone, Write: Staff | List/view active doctors (supports `?department=<id>`) |
| `/api/appointments/` | `GET`, `POST` | Authenticated | List own appointments (all if staff) or create a new one |
| `/api/appointments/<id>/` | `GET`, `PUT`, `PATCH`, `DELETE` | Owner or Staff | View or update own appointment |
| `/api/appointments/<id>/cancel/` | `POST` | Owner or Staff | Cancel a `Pending` appointment |

---

### Example Requests & Responses

#### 1. Get a JWT Token (`POST /api/token/`)

**Request:**

```bash
curl -X POST http://127.0.0.1:8000/api/token/ \
  -H "Content-Type: application/json" \
  -d '{"username": "alice_patient", "password": "YourPassword123!"}'
```

**Response (`200 OK`):**

```json
{
  "refresh": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "access": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
}
```

#### 2. Refresh the Access Token (`POST /api/token/refresh/`)

**Request:**

```bash
curl -X POST http://127.0.0.1:8000/api/token/refresh/ \
  -H "Content-Type: application/json" \
  -d '{"refresh": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."}'
```

**Response (`200 OK`):**

```json
{
  "access": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
}
```

#### 3. List Active Doctors (`GET /api/doctors/`)

**Request:**

```bash
curl http://127.0.0.1:8000/api/doctors/
```

**Response (`200 OK`):**

```json
[
  {
    "id": 1,
    "name": "Dr. Maya Rao",
    "department": 1,
    "department_name": "Cardiology",
    "specialty": "Cardiologist",
    "phone": "555-1000",
    "email": "maya@hospital.test",
    "availability": "Mon-Fri, 9:00 AM - 3:00 PM",
    "is_active": true,
    "created_at": "2026-11-27T10:00:00Z"
  }
]
```

#### 4. Request an Appointment (`POST /api/appointments/`)

Include the `access` token in the `Authorization` header:

**Request:**

```bash
curl -X POST http://127.0.0.1:8000/api/appointments/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -d '{
    "doctor": 1,
    "appointment_datetime": "2026-12-05T10:30:00Z",
    "reason": "Annual checkup"
  }'
```

**Response (`201 Created`):**

```json
{
  "id": 1,
  "patient": 2,
  "patient_username": "alice_patient",
  "doctor": 1,
  "doctor_name": "Dr. Maya Rao",
  "appointment_datetime": "2026-12-05T10:30:00Z",
  "reason": "Annual checkup",
  "status": "pending",
  "status_display": "Pending",
  "created_at": "2026-11-27T10:05:00Z",
  "updated_at": "2026-11-27T10:05:00Z"
}
```

#### 5. List Your Appointments (`GET /api/appointments/`)

**Request:**

```bash
curl http://127.0.0.1:8000/api/appointments/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

**Response (`200 OK`):**

```json
[
  {
    "id": 1,
    "patient": 2,
    "patient_username": "alice_patient",
    "doctor": 1,
    "doctor_name": "Dr. Maya Rao",
    "appointment_datetime": "2026-12-05T10:30:00Z",
    "reason": "Annual checkup",
    "status": "pending",
    "status_display": "Pending",
    "created_at": "2026-11-27T10:05:00Z",
    "updated_at": "2026-11-27T10:05:00Z"
  }
]
```

#### 6. Cancel a Pending Appointment (`POST /api/appointments/1/cancel/`)

**Request:**

```bash
curl -X POST http://127.0.0.1:8000/api/appointments/1/cancel/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

**Response (`200 OK`):**

```json
{
  "id": 1,
  "patient": 2,
  "patient_username": "alice_patient",
  "doctor": 1,
  "doctor_name": "Dr. Maya Rao",
  "appointment_datetime": "2026-12-05T10:30:00Z",
  "reason": "Annual checkup",
  "status": "cancelled",
  "status_display": "Cancelled",
  "created_at": "2026-11-27T10:05:00Z",
  "updated_at": "2026-11-27T10:07:00Z"
}
```
