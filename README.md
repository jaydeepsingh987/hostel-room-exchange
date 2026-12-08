# Roommate — Hostel Room Exchange System

Roommate is a student-focused Django website for finding other students interested in exchanging hostel rooms. Students can list a room, browse and filter available listings, send exchange requests, and accept, reject, or cancel requests. The site uses Django templates and Bootstrap rather than a JavaScript frontend framework.

## Features

- Student registration with a unique university ID and securely hashed password; Django login/logout.
- Simple passwords are allowed for easy student demos; Django still hashes passwords before storing them.
- Private dashboard and editable student contact profile.
- One room listing per student, room detail pages, and hostel/block/floor/type/search filters.
- A fixed room location catalog: Hostel 1–10, blocks A–C, and floors 1–8.
- Student-to-student exchange requests with status tracking and ownership checks.
- Accepting an exchange marks both rooms unavailable and prevents conflicting accepted exchanges.
- Django Admin for student profiles, rooms, and exchange requests.
- Responsive navy, white, and light-blue interface.

## Technologies

- Python 3.10+ and Django
- SQLite for local development
- Django templates, HTML, CSS, Bootstrap 5, Bootstrap Icons, and small vanilla JavaScript
- Gunicorn and WhiteNoise for the Render deployment recipe

## Project layout

```text
config/                 Django settings and project URLs
accounts/               Student profile, signup, dashboard, and profile editing
rooms/                  Room model, listing, search, filters, and details
exchanges/               Exchange request model and workflow
templates/               Shared layout and app pages
static/css/site.css      Responsive site styling
static/js/site.js        Small UI behavior
manage.py
requirements.txt
build.sh                 Render build command
```

## Data model

- `User` is Django's built-in authentication user. `StudentProfile` has a one-to-one relationship with a user and stores their unique university ID and phone number.
- `Room` belongs to one user. Each hostel/block/room number combination can only be listed once. A student can manage one room listing.
- `ExchangeRequest` links the student's offered room to the requested room. Its status is Pending, Accepted, Rejected, or Cancelled.

## Run locally

Open PowerShell in the project directory:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Visit [http://127.0.0.1:8000/](http://127.0.0.1:8000/). The admin is at [http://127.0.0.1:8000/admin/](http://127.0.0.1:8000/admin/).

To run tests and Django checks:

```powershell
python manage.py test
python manage.py check
```

## Deploy to Render

1. Push this project to a GitHub repository and create a Render **Web Service** from it.
2. Select the Python runtime, use `bash build.sh` as the build command, and use `gunicorn config.wsgi:application` as the start command.
3. Add environment variables: `DJANGO_SECRET_KEY` (a long random secret), `DJANGO_DEBUG=False`, and `DJANGO_ALLOWED_HOSTS=<your-render-service>.onrender.com`.
4. Deploy and open the `.onrender.com` address Render provides.

The included SQLite database is appropriate for local learning and demonstration, but a Render filesystem can be ephemeral. For durable production data, configure a managed PostgreSQL database and update Django's database settings before relying on the service for long-term data. Use HTTPS and a real email provider for a production deployment.
