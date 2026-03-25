# DevTrack

A minimal Django REST API for tracking engineering issues — bugs filed, priorities set, statuses updated.

---

## How to run

**Prerequisites:** Python 3.11+, [uv](https://github.com/astral-sh/uv) installed.

```bash
# 1. Activate the virtual environment (Windows)
.venv\Scripts\activate

# 2. Start the development server
python manage.py runserver
```

The API will be available at `http://127.0.0.1:8000/`.

> **Note:** No database migrations are required. Data is persisted in `reporters.json` and `issues.json` at the project root.

---

## Endpoints

### Reporters

| Method | URL | Description |
|--------|-----|-------------|
| `POST` | `/api/reporters/` | Create a new reporter |
| `GET` | `/api/reporters/` | Get all reporters |
| `GET` | `/api/reporters/?id=1` | Get a single reporter by ID |

#### POST /api/reporters/ — Request body
```json
{
  "id": 1,
  "name": "Alice Chen",
  "email": "alice@example.com",
  "team": "backend"
}
```

#### POST /api/reporters/ — Response 201
```json
{
  "id": 1,
  "name": "Alice Chen",
  "email": "alice@example.com",
  "team": "backend"
}
```

---

### Issues

| Method | URL | Description |
|--------|-----|-------------|
| `POST` | `/api/issues/` | Create a new issue |
| `GET` | `/api/issues/` | Get all issues |
| `GET` | `/api/issues/?id=1` | Get a single issue by ID |
| `GET` | `/api/issues/?status=open` | Get all issues filtered by status |

Valid `status` values: `open`, `in_progress`, `resolved`, `closed`  
Valid `priority` values: `low`, `medium`, `high`, `critical`

#### POST /api/issues/ — Request body
```json
{
  "id": 1,
  "title": "Login button not working on mobile",
  "description": "Users on iOS 17 cannot tap the login button",
  "status": "open",
  "priority": "critical",
  "reporter_id": 1
}
```

#### POST /api/issues/ — Response 201
```json
{
  "id": 1,
  "title": "Login button not working on mobile",
  "description": "Users on iOS 17 cannot tap the login button",
  "status": "open",
  "priority": "critical",
  "reporter_id": 1,
  "created_at": "2026-03-25 10:00:00.000000",
  "message": "[URGENT] Login button not working on mobile — needs immediate attention"
}
```

#### Response 400 — Validation failure
```json
{
  "error": "Title cannot be empty"
}
```

#### Response 404 — Not found
```json
{
  "error": "Issue not found"
}
```

---

## Design decision

**JSON files instead of a relational database.**  
Data is stored in `reporters.json` and `issues.json` rather than SQLite/PostgreSQL. This means zero migration overhead and the data is instantly human-readable. The trade-off is that concurrent writes are not safe — acceptable for a single-developer tool where simplicity and speed of setup matter more than concurrency. Switching to a proper DB later would only require replacing the `_read_json`/`_write_json` helpers in `views.py` with Django ORM calls, leaving the OOP model layer (`issues/models.py`) completely untouched.
