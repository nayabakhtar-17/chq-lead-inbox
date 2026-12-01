# Mini Lead Inbox

A small full stack app for the ClientoraHQ Studio test task (Ref CHQ-INT-2026-022-T1).
It stores social media leads, scores each one on the server, and shows them on a simple page.

**Stack:** Python 3.10+, Flask, built-in `sqlite3` (own SQL, no ORM), plain HTML/CSS/JavaScript (`fetch`), pytest.

## Setup

```
git clone <your-repo-url> chq-lead-inbox
cd chq-lead-inbox
python -m venv .venv
.venv\Scripts\activate          # Windows
source .venv/bin/activate       # Mac / Linux
pip install -r requirements.txt
```

## Run

```
flask --app app seed            # empties the table and loads leads-seed.json
flask --app app run
```

The seed prints `18 saved, 2 skipped` and the reason for each skipped row.
Then open http://127.0.0.1:5000/

## Test

```
pytest
```

The tests use a temporary database file, never the real `leads.db`.

## Routes

| Route | What it does |
|---|---|
| `GET /` | The lead inbox page |
| `GET /api/leads` | All leads, highest score first. Filters (can be combined): `?label=`, `?status=`, `?platform=`, `?q=` (searches name, business, post text) |
| `POST /api/leads` | Adds a lead. `name` and `post_text` are required (1 to 500 characters), `platform` must be linkedin, instagram or facebook. Answers `201` with the saved lead, or `400` with `{"errors": [...]}` |
| `PATCH /api/leads/<id>` | Changes only `status` (new, contacted, won, lost). `404` for an unknown id, `400` for any other status or field |
| `DELETE /api/leads/<id>` | Removes one lead. `204`, or `404` if it does not exist |
| `GET /api/stats` | `total`, `by_label`, `by_status`, `by_platform`, `average_score` |

Wrong JSON or a wrong `Content-Type` answers `400`, never a 500 error page.

## How a lead is scored (on the server)

Words count as whole words, not case-sensitive. The `$` sign counts anywhere.

| Rule | Words that count | Points |
|---|---|---|
| Asks to buy | looking for, need a, need someone, hiring, recommend, anyone know | +40 |
| Names a service we offer | website, web app, logo, seo, app, marketing, video | +20 |
| Mentions money | budget, pkr, rs, or the `$` sign | +15 |
| Has a contact | contact is not empty | +15 |
| Has a city | city is not empty | +10 |

Label: **hot** at 80 or more, **warm** from 50 to 79, **cold** below 50.
The browser never sends a score. The server always works it out (`scoring.py`).

## Project files

| File | Purpose |
|---|---|
| `app.py` | Creates the Flask app and the `seed` command |
| `routes.py` | The page route and the `/api` routes |
| `db.py` | Opens the database, creates the table, saves a lead |
| `validation.py` | One `validate_lead` function, used by the API and the seed |
| `scoring.py` | `score_lead(lead)` returns the score and label |
| `schema.sql` | The `leads` table |
| `static/` | `index.html`, `style.css`, `app.js` |
| `tests/` | pytest tests |

## Safety notes

- Every SQL query uses `?` placeholders. SQL is never built from user text.
- The page shows user text with `textContent`, never `innerHTML`, so the `<script>` and `<img>` in the seed show as plain text.
- The score is calculated on the server. A score sent by the browser is ignored.
- `leads.db`, `.venv` and `.env` are in `.gitignore`. There are no keys or passwords in the repository.
Live demo: https://nayabakhtar17.pythonanywhere.com/
