# Torbat University Event Tickets

A Django backend for the University of Torbat-e Heydarieh event ticket site. Visitors browse upcoming events, add tickets to a cart, sign in, and reserve them. After a purchase the user sees a confirmation page with a QR code to present at the venue entrance.

Built with Django and SQLite on top of plain HTML/CSS/JS templates (Django templates, no REST API, no frontend framework).

## Features

- Event listing with categories, search, sold-out and low-stock states, and a countdown to the nearest event
- Dates rendered in the Jalali calendar (stored as normal datetimes)
- Cart that survives the login redirect (stored in the browser)
- Login with mobile number **or** email, plus registration
- Login required to buy; **one ticket per user per event**
- Capacity checks, so an event cannot be oversold
- Confirmation page with an inline SVG QR code, and a "My tickets" page
- Django admin for events, categories, users and tickets
- No payment gateway (prices are informational for now)

## Tech stack

| Part | Choice |
| --- | --- |
| Framework | Django 5.2+ |
| Database | SQLite |
| QR codes | [segno](https://pypi.org/project/segno/) (pure Python) |
| Frontend | Django templates, plain CSS and JavaScript |

Python 3.10 or newer is required.

## Project structure

```
config/            settings, root URLs, WSGI/ASGI
apps/
  core/            shared helpers: Jalali date filters, digit normalisation, error views
  accounts/        custom User model, login/register/logout, auth backend
  events/          Category and Event models, home page, seed_events command
  tickets/         Ticket model, purchase service, success and "my tickets" pages, QR tag
templates/         base.html, includes/, one folder per app, errors/
static/            css/, js/, images/
manage.py
requirements.txt
```

Each app has its own models, views, URLs, forms, admin and tests. Business logic for purchasing lives in `apps/tickets/services.py`.

## Getting started

```bash
python -m venv .venv
source .venv/bin/activate            # Windows: .venv\Scripts\activate
pip install -r requirements.txt

python manage.py makemigrations accounts events tickets
python manage.py migrate
python manage.py createsuperuser     # asks for mobile number, full name and password
python manage.py seed_events         # optional: sample events from the template design
python manage.py runserver
```

Then open:

- Site: http://127.0.0.1:8000/
- Admin: http://127.0.0.1:8000/admin/ (sign in with the superuser's **mobile number**)

Run the test suite with:

```bash
python manage.py test
```

## Managing events

Add events in the admin under **Events**. First create at least one **Category**.

An event appears on the home page only when **both** are true:

1. `Is published` is checked.
2. `Starts at` is in the future.

Notes:

- The admin takes **Gregorian** dates. The site converts them to Jalali when displaying. For example, 19 Azar 1405 is entered as `2026-12-10`.
- `Price` is in Toman. `0` shows the event as free.
- `Capacity` is the total number of tickets. With `0` the event shows as sold out.
- Past events are hidden from the home page but kept in the database. Events that already have tickets cannot be deleted (protected), so unpublish them instead.

## Business rules

- Browsing and adding tickets to the cart is open to everyone. **Buying requires login.** An anonymous user is sent to the login page and returns to the site afterwards, with the cart intact.
- A user can hold **one ticket per event**. This is enforced by a database `UniqueConstraint` and checked inside the purchase transaction.
- A purchase is all-or-nothing: if one selected event fails (already owned, sold out, no longer available), no tickets are created.
- Only published, upcoming events can be bought.
- Capacity is checked inside the same transaction. SQLite is configured with `transaction_mode: IMMEDIATE` so concurrent buyers cannot oversell.

## Tickets and QR codes

Every ticket gets a random UUID (`Ticket.code`). The QR code on the confirmation page and on **My tickets** encodes that UUID.

To validate a ticket at the door, search the code in the admin under **Tickets** (the search box matches the code, the user's mobile number, name and the event title).

## Configuration

Settings are read from environment variables:

| Variable | Default | Meaning |
| --- | --- | --- |
| `DJANGO_DEBUG` | `1` | Set to `0` in production |
| `DJANGO_SECRET_KEY` | dev key when debugging | **Required** when `DJANGO_DEBUG=0` |
| `DJANGO_ALLOWED_HOSTS` | `localhost,127.0.0.1` | Comma-separated host names |
| `DJANGO_CSRF_TRUSTED_ORIGINS` | empty | Comma-separated origins, e.g. `https://tickets.example.ac.ir` |

Language is intentionally `en-us` (admin and system messages stay in English) and the time zone is `Asia/Tehran`.

### Deploying

```bash
export DJANGO_DEBUG=0
export DJANGO_SECRET_KEY='a-long-random-string'
export DJANGO_ALLOWED_HOSTS='tickets.example.ac.ir'
python manage.py migrate
python manage.py collectstatic
```

Serve `staticfiles/` with your web server (Nginx, Apache, ...) and run the app with Gunicorn or another WSGI/ASGI server. With `DJANGO_DEBUG=0`, cookies are marked secure, so the site must be served over HTTPS.

## Customising the design

All visual styling comes from the supplied templates:

- `static/css/theme.css`: colors, fonts, radii, shadows
- `static/css/style.css`: main page styles
- `static/css/auth.css`: login and registration pages
- `static/css/app.css`: additions made for the backend (messages, ticket pass, success page)
- `static/js/main.js`: filtering, search, cart and drawer behaviour

Page content is rendered by Django, so edit the HTML in `templates/` (event cards are in `templates/includes/event_card.html`).

## Troubleshooting

- **An event I added is not shown.** Check that it is published and that its start date is in the future. A Jalali year such as `1405` typed into the admin is read as the Gregorian year 1405 and counts as a past date.
- **Styles, logo or fonts are missing.** Make sure `DJANGO_DEBUG=1` for local development (Django serves static files only in debug mode), and hard-refresh the browser. The Vazirmatn font is loaded from a CDN, so it needs an internet connection.
- **`no such table` errors.** Run `python manage.py makemigrations accounts events tickets` and then `python manage.py migrate`.
- **Cannot sign in to the admin.** The username is the superuser's mobile number (for example `09123456789`), not a separate username.

## Not included yet

- Online payment gateway
- SMS code login and password reset (these need an SMS or email provider)
- Rate limiting for failed logins
- A staff-side screen for scanning QR codes at the entrance
- Ticket cancellation by users

## Tests

The suite covers the Jalali conversion, authentication (phone and email login, registration, safe redirects), the event listing, and the purchase rules (login required, one ticket per event, capacity, all-or-nothing purchases, access to other users' tickets).
