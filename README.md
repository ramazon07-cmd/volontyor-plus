# Volontyor+

**Volunteer event registration, QR check-in, and a points leaderboard in one app.**

Volontyor+ gives organizers a way to run events without keeping separate signup sheets, attendance lists, and points spreadsheets.

[Open the web app](https://volontyor-plus.vercel.app/)

## How it works

1. **Organizers create a session.** Volunteers sign up and receive a QR code for that registration.
2. **Mentors confirm attendance.** They scan the QR code or check a volunteer in manually.
3. **The app tracks participation.** Volunteers can see their points and event history. Organizers can award extra points and view a leaderboard by region.

## Stack

- **Backend:** Python, Django, Django REST Framework, and JWT authentication.
- **Frontend:** HTML, CSS, and JavaScript, with QR generation and scanning.
- **Database:** SQLite for local development; PostgreSQL for deployment.

The current login flow uses a phone number and password. Google and Telegram sign-in buttons are UI placeholders, not working authentication options.

## Run locally

Requires Python 3.12+.

```bash
git clone https://github.com/ramazon07-cmd/volontyor-plus.git
cd volontyor-plus
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
export DJANGO_SECRET_KEY="$(python -c 'import secrets; print(secrets.token_urlsafe(48))')"
export STAFF_ACCESS_CODE="$(python -c 'import secrets; print(secrets.token_urlsafe(18))')"
python manage.py migrate
python manage.py runserver
```

Open [localhost:8000](http://localhost:8000/). To create a local organizer account, use the **Admin / Mentor** signup and enter the value of your local `STAFF_ACCESS_CODE`.

## API and checks

The API lives under `/api/v1/`. It covers authentication, sessions, registration, check-in, and points awards. Start with `GET /api/v1/health/`.

```bash
python manage.py check
python manage.py test
```

The [test suite](core/tests.py) covers the main flow from registration through mentor check-in and points awards.

For Vercel deployment, set `DATABASE_URL`, `DJANGO_SECRET_KEY`, `STAFF_ACCESS_CODE`, `ALLOWED_HOSTS`, and `DEBUG=0` in the deployment environment. Give previews their own database rather than sharing production data or credentials.
