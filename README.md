# MediConnect

MediConnect is a Django-based hospital appointment management system with separate doctor and patient portals.

## Features

- Doctor and patient registration and login
- Doctor profiles and working-hour management
- Patient doctor directory with search
- Appointment booking and cancellation
- Doctor appointment confirmation, completion and cancellation
- Appointment slot generation and conflict checking
- Linear search, merge sort and binary-search-based slot conflict checking

## Requirements

- Python 3.10 or newer
- Django 6.1.4
- Pillow 13.0.0

## Setup

```bash
python -m venv .venv
```

Activate the virtual environment.

Windows:

```bash
.venv\Scripts\activate
```

macOS or Linux:

```bash
source .venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

The project ZIP excludes the local SQLite database and uploaded media files. Running migrations creates a fresh local database; existing user records and uploads should be kept from your original project if you need them.

Apply database migrations:

```bash
python manage.py migrate
```

Create an administrator:

```bash
python manage.py createsuperuser
```

Start the development server:

```bash
python manage.py runserver
```

Open `http://127.0.0.1:8000/`.

## Project structure

- `config/` contains Django project configuration.
- `accounts/` contains the accounts app.
- `doctors/` contains doctor profiles, scheduling, algorithms and doctor workflows.
- `patients/` contains patient profiles and appointment workflows.
- `static/css/` contains the shared stylesheet.
- `static/js/` contains shared JavaScript.
- `media/` stores uploaded profile images during local development.

## Environment settings

The project uses SQLite for local development. Set `DJANGO_SECRET_KEY`, `DJANGO_DEBUG` and `DJANGO_ALLOWED_HOSTS` as environment variables before deploying. The default secret key is for local development only.
