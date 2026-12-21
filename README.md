# Campus Parking Slot Manager

A campus parking management application with a Streamlit user interface, a FastAPI REST backend, and a SQLite database.

## Problem statement

Managing campus parking spaces manually makes it difficult to see which slots are available, associate occupied slots with vehicles and owners, and understand how parking demand is distributed across zones. The Campus Parking Slot Manager provides a central way to record slot status and retrieve current occupancy information.

## Objectives

- Record parking slots as **Occupied** or **Free**.
- Associate occupied slots with a unique vehicle number and owner.
- Organize slots by campus zone.
- Provide live totals and zone-level occupancy statistics.
- Keep database access in the backend; the frontend communicates with it through the REST API.
- Validate API requests and exercise the backend with automated tests.

## Features

- Dashboard with registered-vehicle totals, busiest-zone information, occupied/free counts, and a zone chart.
- Add occupied or free parking slots.
- Browse and filter slot records by zone, vehicle number, or owner.
- Update slot details, including zone-only updates and full status/vehicle/owner changes.
- Confirm before deleting a slot.
- Occupancy summary table and chart.
- API validation and useful messages for connection failures and unsuccessful requests.
- FastAPI validation, duplicate-vehicle handling, and statistics endpoints.
- Automated API tests use temporary SQLite databases rather than the project database.

## Technology stack

| Technology | Use |
|---|---|
| Python 3.10 or newer | Application language |
| Streamlit | Frontend |
| FastAPI | REST API |
| Uvicorn | ASGI server for FastAPI |
| SQLite | Persistent local database |
| SQLAlchemy 2.x | ORM and database sessions |
| Pydantic 2.x | Request and response validation |
| Requests | Streamlit-to-FastAPI HTTP communication |
| Pytest | Automated tests |
| HTTPX and HTTPX2 | FastAPI TestClient dependencies |
| Virtual environment | Isolate Python dependencies |
| Git | Source control |

Dependency ranges are maintained in [`requirements.txt`](./requirements.txt).

## System architecture

```text
Browser
   |
   v
Streamlit frontend (frontend/app.py)
   |  HTTP requests using requests
   v
FastAPI REST API (backend/main.py)
   |  SQLAlchemy sessions and ORM
   v
SQLite database (parking.db in the project root)
```

The Streamlit frontend does not open a database connection. CRUD requests and dashboard statistics go through the FastAPI API at `http://127.0.0.1:8000`. FastAPI initializes the database at application startup. The API allows requests from the local Streamlit origins `http://localhost:8501` and `http://127.0.0.1:8501`.

## Project folder structure

```text
campus_parking_slot_manager/
├── backend/
│   ├── main.py           # FastAPI app, CRUD routes, statistics, and CORS
│   ├── database.py       # SQLite path, SQLAlchemy engine, sessions, and Base
│   ├── models.py         # SQLAlchemy Slot model
│   └── schemas.py        # Pydantic create, update, and response schemas
├── frontend/
│   └── app.py            # Streamlit pages; communicates through requests
├── tests/
│   └── test_api.py       # FastAPI endpoint tests with a temporary database
├── docs/
│   ├── ai_prompt_log.md  # AI development prompt and review log
│   └── project_report.md # Academic project report
├── parking.db            # SQLite database created in the project root
├── requirements.txt      # Python dependencies
├── README.md
└── .gitignore
```

The local `venv/` directory and Python/test cache files are excluded by `.gitignore`. `parking.db` is intentionally not ignored.

## Database schema

The database file is `parking.db` in the project root. Its location is derived from `backend/database.py`, so it does not depend on the directory from which the backend is launched. The table is created if it does not already exist.

### `slots`

| Column | SQLite type | Constraints |
|---|---|---|
| `slot_id` | INTEGER | Primary key, auto-increment |
| `vehicle_number` | TEXT | Nullable; unique when present |
| `owner_name` | TEXT | Nullable |
| `slot_zone` | TEXT | Not null |
| `status` | TEXT | Not null; must be `Occupied` or `Free` |

An occupied slot requires a vehicle number and owner name. A free slot stores both as `NULL`. Vehicle numbers are trimmed and converted to uppercase by the API schema validation.

## REST API endpoints

The backend runs at `http://127.0.0.1:8000`. Interactive API documentation is available at `http://127.0.0.1:8000/docs`.

| Method | Path | Purpose | Successful response |
|---|---|---|---|
| `GET` | `/` | API information | `200 OK` |
| `POST` | `/slots/` | Create a slot | `201 Created`, slot object |
| `GET` | `/slots/` | List all slots | `200 OK`, array of slot objects |
| `GET` | `/slots/{slot_id}` | Retrieve a slot | `200 OK`, slot object |
| `PUT` | `/slots/{slot_id}` | Update a slot | `200 OK`, updated slot |
| `DELETE` | `/slots/{slot_id}` | Delete a slot | `204 No Content` |
| `GET` | `/stats/total-vehicles` | Count occupied slots with a vehicle number | `200 OK` |
| `GET` | `/stats/busiest-zone` | Return the busiest zone or tied zones | `200 OK` |
| `GET` | `/stats/zone-summary` | Return occupied/free counts per zone | `200 OK`, array |

The update schema permits a zone-only update. If changing the slot state, send `status`, `vehicle_number`, and `owner_name` together so the combination can be validated.

Typical error responses include `422 Unprocessable Entity` for invalid input, `409 Conflict` for a duplicate vehicle number, and `404 Not Found` for an unknown slot ID.

Example create request:

```json
{
  "vehicle_number": "KA-01-AB-1234",
  "owner_name": "Asha Rao",
  "slot_zone": "North",
  "status": "Occupied"
}
```

The busiest-zone response includes every tied zone, for example:

```json
{
  "busiest_zones": ["North", "South"],
  "occupied_count": 3
}
```

With no slots in the database, that endpoint returns `{"busiest_zones": [], "occupied_count": 0}`.

## Installation

Open PowerShell in the project directory. Python 3.10 or newer is required by the current source syntax.

Create and activate a virtual environment:

```powershell
py -m venv venv
.\venv\Scripts\Activate.ps1
```

If PowerShell blocks script activation, allow it for the current terminal only:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\venv\Scripts\Activate.ps1
```

Install the project dependencies:

```powershell
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

Alternatively, run commands through the virtual-environment interpreter without activating it:

```powershell
.\venv\Scripts\python.exe -m pip install -r requirements.txt
```

## Run the FastAPI backend

From the project root, activate the virtual environment if it is not already active, then start the backend:

```powershell
python -m uvicorn backend.main:app --reload --host 127.0.0.1 --port 8000
```

Keep this terminal open. The API root is `http://127.0.0.1:8000/`; interactive documentation is at `http://127.0.0.1:8000/docs`.

## Run the Streamlit frontend

Open a second terminal in the project root, activate the same virtual environment, and run:

```powershell
python -m streamlit run frontend/app.py --server.address 127.0.0.1 --server.port 8501
```

Open `http://127.0.0.1:8501` in a browser. Start the FastAPI backend first; the frontend reports a connection error if the API is unavailable.

## Run automated tests

From the project root with the virtual environment active:

```powershell
python -m pytest -q tests/test_api.py
```

The tests create a separate temporary SQLite database for each test, override the FastAPI database dependency, and disable the production startup initializer. They do not use or initialize the project-root `parking.db`.

## Screenshots

### Application Dashboard

![Application Dashboard](screenshots/01-dashboard.png)

### Dashboard Overview

![Dashboard Overview](screenshots/02-dashboard.png)

### Add Parking Slot

![Add Parking Slot](screenshots/03-add-slot.png)

### Add Parking Slot Validation

![Add Parking Slot Validation](screenshots/04-add-slot.png)

### View Parking Slots

![View Parking Slots](screenshots/05-view-slots.png)

### Update Parking Slot

![Update Parking Slot](screenshots/06-update-slot.png)

### Delete Parking Slot

![Delete Parking Slot](screenshots/07-delete-slot.png)

### Occupancy Chart

![Zone-wise Occupancy Chart](screenshots/08-occupancy.png)

### GitHub Repository

![GitHub Repository](screenshots/09-github-repo.png)

### Commit History

![Git Commit History](screenshots/10-commits.png)

## GitHub repository

[https://github.com/Bibek-111/campus-parking-slot-manager](https://github.com/Bibek-111/campus-parking-slot-manager)