# Roommate explained for your viva

## What this project does

Roommate helps hostel students find another student whose room and location preferences may suit them. A student makes an account, adds their current room, searches other listings, and sends an exchange request. The room owner can accept or decline. This makes the room-exchange process easier to follow than arranging it through scattered messages.

## The Django apps

- **accounts** handles registration, login routes, the student profile, and the private dashboard. Passwords are saved using Django's password hashing; the original password is never stored.
- **rooms** holds room information and handles room creation, editing, search filters, and room detail pages.
- **exchanges** stores requests and applies rules for sending, accepting, rejecting, and cancelling them.
- **config** is the project configuration: settings, root URL routes, and the WSGI entry point used by a web server.

An app groups related code. For example, room search belongs in `rooms`, rather than mixing it into the account or exchange code.

## Important files

- `models.py` describes the database tables and relationships.
- `forms.py` defines fields and validates submitted information.
- `views.py` receives a request, checks permission and data, then chooses a response.
- `urls.py` connects readable web addresses to view functions.
- `templates/` contains the HTML pages rendered by Django. `base.html` is shared navigation and footer; other pages extend it.
- `static/css/site.css` styles the site, and `static/js/site.js` handles a small alert behavior.
- `admin.py` makes the app's records manageable in Django Admin.
- `exchanges/tests.py` tests the main registration, search, ownership, and request workflow.

## Database relationships

1. Django's built-in `User` stores sign-in details and a name.
2. Each `StudentProfile` is connected to exactly one `User`. It stores the university ID and phone number.
3. A `Room` belongs to one `User`. Its hostel (one of 10 options), block (A, B, or C), room number, floor (1–8), room type, capacity, preferences, and availability are stored together.
4. Each `ExchangeRequest` points to two rooms: the room offered by the requesting student and the room they want. The room's owner tells us who sent or received the request.

These are relational database links, so the exchange record doesn't duplicate student names or room details.

## Room exchange workflow

1. A student registers with their name, email, university ID, and phone number. Django's standard authentication handles password storage and sessions.
2. After signing in, they add their existing room. The application allows one listing per student and checks that the same hostel/block/room identifier is not listed twice.
3. Students browse available rooms and optionally filter by hostel, block, floor, room type, or a search phrase. Their own listing is hidden from their browse results.
4. To request an exchange, they choose another student's available room and can add a note. The server verifies that the request is not for their own room and that the room pair doesn't already have a pending or accepted request.
5. Only the target room's owner can accept or reject a pending request. Only the sender can cancel it. These actions use POST forms with Django CSRF protection.
6. On acceptance, the app checks that neither room is already committed to another accepted exchange, saves the accepted status, and marks both listings unavailable.

The application records an accepted agreement; students should still follow their institution's official room-transfer process.

## Run and demonstrate it

In PowerShell, from the project directory:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

Open `http://127.0.0.1:8000/`, register two student accounts, add a room from each, then sign into one account to send an exchange request. Sign into the other account to accept it. You can also create an admin login using `python manage.py createsuperuser` and visit `/admin/`.

## Deployment summary

The project includes a `build.sh` script for Render to install packages, collect static files, and apply migrations. Configure `DJANGO_SECRET_KEY`, turn `DJANGO_DEBUG` off, and set `DJANGO_ALLOWED_HOSTS` to the Render hostname. SQLite is convenient for practice, but a production site needs durable database storage (usually managed PostgreSQL) because some free-host filesystems are temporary.
