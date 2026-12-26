# Citizen International Hotel Management College — Digital Platform

Production-ready web platform built with **Django 6**, **Django Unfold CMS**, **Installable PWA**, and **Automatic Web Push Notifications** (`pywebpush` + Celery/Redis with async thread fallback).

## Project Structure

- `citizen_college/` — Django settings, URLs, Celery app, WSGI/ASGI.
- `core/` — Website settings, pages, facilities, practical training, testimonials, contact inbox, activity logs, Unfold dashboard callback, public views.
- `academics/` — Programs (DHM, ADHM, etc.), curriculum modules, faculty, career & internship pathways.
- `notices/` — News & notices (with automatic Web Push trigger on publish), events, gallery albums/photos/videos, admission inquiries (with CSV export).
- `notifications/` — Push subscriptions, notification delivery logs, VAPID API endpoints, Celery task + thread fallback dispatcher.
- `static/` — Design system CSS (`css/main.css`), animations (`js/app.js`), PWA/Push client (`js/pwa.js`), Service Worker (`js/sw.js`), Web App Manifest (`manifest.webmanifest`), official logo, and generated app icons.
- `templates/` — Reusable Django templates + custom Django Unfold dashboard.

## Local Setup

```bash
source venv/bin/activate
cp .env.example .env
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Visit:
- Website: `http://127.0.0.1:8000/`
- Django Unfold CMS: `http://127.0.0.1:8000/admin/`

## Web Push VAPID Keys Setup

Generate a VAPID keypair and add both values to `.env`:

```bash
python -c "
from py_vapid import Vapid
v = Vapid()
v.generate_keys()
print('VAPID_PRIVATE_KEY=' + v.private_key_pem().decode())
print('VAPID_PUBLIC_KEY=' + v.public_key.public_bytes_raw().hex())
"
```

*(Recommended in production: use standard base64url-encoded public key format supported by browsers' `applicationServerKey`.)*

## Celery Worker (Production)

When `CELERY_BROKER_URL` (Redis) is configured in `.env`, run:

```bash
celery -A citizen_college worker -l info
```

When `CELERY_BROKER_URL` is blank locally, automatic Web Push notifications fall back cleanly to a non-blocking background thread.

## Database & Production Notes

- SQLite is used locally when `POSTGRES_DB` is unset.
- Set `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_HOST`, and `POSTGRES_PORT` in `.env` for PostgreSQL in production.
- Set `DJANGO_DEBUG=False` to enable HTTPS redirect, secure cookies, and HSTS headers.
- Run `python manage.py collectstatic` before deploying with WhiteNoise.
