<<<<<<< HEAD
# Stubhub Lite — Event Ticket Booking System

Full-stack TDD kata: a FastAPI + SQLite REST API with JWT auth, and a React + Tailwind single-page app.

## Features
- Register / log in (JWT bearer tokens, PBKDF2-hashed passwords)
- Admin: add, update, delete events and add seats
- Users: browse upcoming events, search (name, venue, category, date range, price range), book N tickets, view and cancel own bookings
- Business rules enforced in the service layer: unique event code, whole-number ticket count within seats available, no booking past events, price locked at booking time, owner-only cancellation before the event starts, seats returned on cancel, no double cancel
- Seat updates use conditional SQL `UPDATE`s, so concurrent bookings cannot oversell

## Architecture
```
backend/app
  routers/   HTTP only (validation, auth guards)
  services/  business rules (auth, events, bookings)
  models.py  SQLAlchemy models   schemas.py  Pydantic models
  security.py  hashing + JWT     errors.py  domain errors -> HTTP codes
backend/tests   pytest (file-backed SQLite per test)
frontend/src    React app (Events, Bookings, Admin, AuthPage)
```

## Run locally
### Backend (Python 3.11+)
```bash
cd backend
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
export SECRET_KEY="a-long-random-string"
export ADMIN_EMAILS="admin@example.com"              # users registering with these emails become admins
uvicorn app.main:app --reload                        # http://127.0.0.1:8000/docs
```
The SQLite file `tickets.db` is created on first start. Set `DATABASE_URL` (e.g. a PostgreSQL URL) to change it.

### Frontend (Node 18+)
```bash
cd frontend
npm install
npm run dev                                          # http://localhost:5173 (proxies /api to :8000)
```
For a deployed API set `VITE_API_URL` at build time and add the site origin to CORS in `backend/app/main.py`.

### Try it
Register `admin@example.com` (admin) to add events, then register a normal user to book.

## Tests
```bash
cd backend && pytest --cov=app --cov-report=term-missing
```
Latest result: **35 passed, 96% coverage** — full output in [`docs/test-report.txt`](docs/test-report.txt).

## API
| Method | Path | Access |
|---|---|---|
| POST | /api/auth/register, /api/auth/login | public |
| GET | /api/events, /api/events/search | user |
| POST / PUT / DELETE | /api/events, /api/events/:id | admin |
| POST | /api/events/:id/add-seats | admin |
| POST | /api/events/:id/book  `{ "tickets": 2 }` | user |
| GET | /api/bookings/me | user |
| POST | /api/bookings/:id/cancel | booking owner |

Errors return `{ "detail": "..." }` with 400 (rule violation), 401, 403, 404, 409 (duplicate code / already cancelled), or 422 (malformed input).

## Screenshots
| Login | Events + search |
|---|---|
| ![Login](screenshots/01-login.png) | ![Events](screenshots/02-events.png) |

| Book dialog | My bookings |
|---|---|
| ![Book](screenshots/03-book-dialog.png) | ![My bookings](screenshots/04-my-bookings.png) |

| Admin | Mobile |
|---|---|
| ![Admin](screenshots/05-admin.png) | ![Mobile](screenshots/06-mobile.png) |

## My AI Usage

**Tools used:** Claude (Anthropic) via the Claude chat app. No other AI tools.

**How I used it:** I gave Claude the assessment PDF and asked it to build everything it describes. Claude generated the FastAPI backend, the pytest suite, the React/Tailwind frontend, this README and the git history. The commit history was assembled after the code was written: the tests were committed first and run to confirm they failed (red), then the implementation was added and run to confirm they passed (green). It is a reconstruction of a red-green flow, not a record of writing the tests before the code. Every commit carries the Claude co-author trailer.

**Reflection:** AI made this the fastest way to get a complete, tested full-stack app from a written spec: the backend rules, 35 tests and a responsive UI came together in one sitting. The cost is that I did not write this code myself, so my main job now is to read it, understand the design choices (service layer, atomic seat updates, price locked at booking time) and be able to explain and change them. Next time I would write the failing tests myself first and use AI for the implementation, so the red-green history reflects my own process.

**Chat history:** This archive does not include a complete AI chat export. Add the original, unedited assessment-related AI conversation export to `prompts/` before submission. Do not use a summary or reconstructed transcript.
=======
# event-ticket-booking-system
Event ticket booking system built for the Incubyte Software Craftsperson Apprenticeship assessment
>>>>>>> 25abcd302be34ee7d8353cd6cea8e895d336da89
