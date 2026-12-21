# Campus Parking Slot Manager

## Academic Project Report

**Student name:** [Enter student name]  
**Registration number:** [Enter registration number]  
**Department:** [Enter department]  
**Institution:** [Enter institution name]  
**Project guide:** [Enter guide name]  
**Academic year:** [Enter academic year]

> Replace bracketed cover-page fields with verified information before submission. This report describes the implementation currently present in the project files; proposed work is identified separately from implemented functionality.

## Abstract

The Campus Parking Slot Manager is a local web application for recording and reviewing parking-slot occupancy by campus zone. Its user interface is built with Streamlit, while a FastAPI service provides the REST API and performs all database operations through SQLAlchemy. SQLite stores each slot with a unique, nullable vehicle number, an optional owner, a required zone, and a status restricted to `Occupied` or `Free`.

The application supports slot creation, listing, retrieval, update, and deletion. It also exposes statistics for registered vehicles, busiest zones, and zone-wise occupancy. Pydantic schemas validate and normalize data at the API boundary. The Streamlit frontend communicates with the API using the Requests library and does not connect directly to SQLite. The API test suite uses a temporary SQLite database for isolation.

## 1. Introduction

Parking management on a campus involves identifying available spaces, recording which vehicles occupy them, and understanding occupancy across different zones. This project implements a small local system that centralizes those records and exposes them through a browser-based interface.

The implementation separates presentation, API logic, and persistence:

- Streamlit presents the dashboard and slot-management pages.
- FastAPI validates requests, exposes REST endpoints, and coordinates database operations.
- SQLAlchemy maps the slot entity to SQLite.

The project is intended as an educational software-engineering implementation. No user-authentication mechanism, deployment environment, or external campus-system integration is included in the current code.

## 2. Problem Statement

When parking information is maintained manually, users may not have a consistent view of which slots are free, which vehicles are registered in occupied spaces, or how occupancy differs between zones. A centralized application is needed to store slot status and provide a consistent way to create, inspect, update, and remove records.

## 3. Objectives

1. Maintain parking-slot records in a persistent SQLite database.
2. Represent each slot as occupied or free and associate occupied slots with a vehicle and owner.
3. Group slots by a required zone name.
4. Provide CRUD operations through a REST API.
5. Summarize vehicle totals and zone occupancy.
6. Provide a usable Streamlit interface that communicates with the API rather than the database.
7. Validate API behavior with automated tests that do not use the project database.

## 4. Scope and Assumptions

### In scope

- One local SQLite database file named `parking.db` in the project root.
- Slot records with the fields documented in the database design.
- Local FastAPI and Streamlit processes.
- API validation, unique-vehicle handling, and occupancy statistics.
- Automated API tests using temporary database files.

### Assumptions and boundaries

- The intended user is a campus staff member or administrator responsible for parking records. This is an implementation assumption based on the project purpose, not the result of a reported user study.
- The frontend expects the API at `http://127.0.0.1:8000`.
- A free slot has no vehicle number or owner; an occupied slot requires both.
- Authentication, role-based permissions, deployment, backups, and performance/load testing are outside the current implementation.

## 5. Requirement Analysis

The system has two main software components: the Streamlit client and the FastAPI service. Users interact with the client; the API is the only application component that accesses persistent storage.

### 5.1 Functional Requirements

| ID | Requirement | Implemented behavior |
|---|---|---|
| FR-01 | Create a parking slot | `POST /slots/` accepts an occupied or free slot and returns `201 Created`. |
| FR-02 | List parking slots | `GET /slots/` returns all slots ordered by slot ID. |
| FR-03 | Retrieve one slot | `GET /slots/{slot_id}` returns a record or `404 Not Found`. |
| FR-04 | Update a slot | `PUT /slots/{slot_id}` supports a zone-only update; status, vehicle number, and owner changes are validated together. |
| FR-05 | Delete a slot | `DELETE /slots/{slot_id}` requires an existing ID and returns `204 No Content` on success. |
| FR-06 | Enforce slot data rules | Pydantic normalizes text and checks status-dependent vehicle/owner requirements; SQLite also enforces uniqueness and valid statuses. |
| FR-07 | Report registered vehicles | Statistics count occupied slots with a non-null vehicle number. |
| FR-08 | Identify busiest zone | Statistics return all zones tied for the highest occupied-slot count; the empty database returns an empty list and zero. |
| FR-09 | Summarize occupancy | Statistics return occupied and free counts for each zone. |
| FR-10 | Provide an operator interface | Streamlit offers dashboard, add, view, update, delete, and occupancy-summary pages. |

### 5.2 Non-Functional Requirements

| Requirement | Implementation / status |
|---|---|
| Separation of concerns | Frontend, API, schemas, ORM model, and database configuration are in separate modules. |
| Data integrity | Pydantic validation, a unique vehicle-number constraint, a status check constraint, and transaction rollback on database write errors. |
| Usability | Sidebar navigation, forms, filters, confirmation before deletion, charts, and visible success/error feedback. |
| Reliability | Requests have a timeout; connection, API, and validation errors are presented in the frontend. Database write failures are rolled back and reported by the API. |
| Testability | Each API test receives a temporary SQLite file and a dependency override. |
| Portability | The database path is based on the source-file location rather than the process working directory. |
| Performance | No benchmark or load test has been performed; performance targets have not been established. |
| Security | The current local application has no authentication or authorization. It should not be exposed as a public service without additional security controls. |

## 6. Five Core Implemented Feature Groups

1. **Parking-slot lifecycle:** Create, list, retrieve, update, and delete slot records through FastAPI.
2. **Occupied/free state validation:** Occupied slots require a vehicle number and owner; free slots store both as `NULL`. Vehicle numbers are trimmed and uppercased, and owner/zone text is trimmed and cannot be empty.
3. **Live dashboard:** Fetches registered-vehicle totals, busiest-zone information, and per-zone occupancy from API statistics endpoints; displays metrics and a chart.
4. **Zone occupancy analysis:** Displays occupied/free counts by zone and includes all tied busiest zones in the statistics response.
5. **Operational feedback:** Provides searchable/filterable slot viewing, deletion confirmation, success messages after writes, API validation feedback, and clear connection-error messages.

## 7. Technology Stack

| Technology | Role in the project |
|---|---|
| Python 3.10 or newer | Application language; the source uses modern union type syntax. |
| Streamlit | Browser-based frontend. |
| FastAPI | REST API and request/response handling. |
| Uvicorn | ASGI server for the backend. |
| SQLite | Local persistent database. |
| SQLAlchemy 2.x | ORM, engine, and session management. |
| Pydantic 2.x | Request and response schemas and validation. |
| Requests | HTTP communication from Streamlit to FastAPI. |
| Pytest | Automated API tests. |
| HTTPX and HTTPX2 | Test-client dependencies used by the installed FastAPI/Starlette stack. |
| Virtual environment | Isolates project Python packages. |
| Git | Intended source-control workflow; see Section 15. |

Version ranges are specified in `requirements.txt`.

## 8. System Architecture

```text
┌────────────────────────────┐
│ Browser                    │
└─────────────┬──────────────┘
              │ Streamlit UI
              v
┌────────────────────────────┐
│ frontend/app.py            │
│ requests → FastAPI         │
└─────────────┬──────────────┘
              │ HTTP / JSON
              v
┌────────────────────────────┐
│ backend/main.py            │
│ FastAPI routes and stats   │
└─────────────┬──────────────┘
              │ SQLAlchemy session
              v
┌────────────────────────────┐
│ backend/database.py        │
│ backend/models.py          │
└─────────────┬──────────────┘
              │ SQLite
              v
┌────────────────────────────┐
│ parking.db (project root)  │
└────────────────────────────┘
```

`backend/main.py` initializes the database through the application lifespan. It uses the `get_db` dependency to provide a SQLAlchemy session to API routes. The frontend imports neither SQLite nor SQLAlchemy; its data operations use the shared Requests-based API helper in `frontend/app.py`.

## 9. Project Structure

```text
campus_parking_slot_manager/
├── backend/
│   ├── main.py           # FastAPI routes, startup, CORS, and statistics
│   ├── database.py       # Root database path, engine, Base, sessions
│   ├── models.py         # SQLAlchemy Slot model
│   └── schemas.py        # Pydantic request/response validation
├── frontend/
│   └── app.py            # Streamlit dashboard and management pages
├── tests/
│   └── test_api.py       # Isolated FastAPI endpoint tests
├── docs/
│   ├── ai_prompt_log.md  # Prompt and AI-development record
│   └── project_report.md # This report
├── parking.db            # Project SQLite database
├── requirements.txt
├── README.md
└── .gitignore
```

The local `venv/` directory and generated Python/test caches are excluded by `.gitignore`. The project database is intentionally not ignored.

## 10. Database Design

The database file is resolved as `PROJECT_ROOT / "parking.db"` from `backend/database.py`. At application startup, `init_db()` loads model metadata and calls SQLAlchemy `create_all`, which creates missing tables without requiring the current working directory to be the project root.

### 10.1 `slots` Table

| Column | Type | Nullability / constraint | Meaning |
|---|---|---|---|
| `slot_id` | `INTEGER` | Primary key, auto-increment | Unique slot identifier. |
| `vehicle_number` | `TEXT` | Nullable, unique when non-null | Vehicle assigned to an occupied slot. |
| `owner_name` | `TEXT` | Nullable | Owner of the assigned vehicle. |
| `slot_zone` | `TEXT` | Not null | Campus zone for the slot. |
| `status` | `TEXT` | Not null; check: `Occupied` or `Free` | Current slot state. |

SQLite permits multiple `NULL` values under a `UNIQUE` constraint, allowing multiple free slots with no vehicle number. The database-level check constraint restricts status values. Pydantic validation enforces the relationship between status, vehicle number, and owner name at the API boundary.

### 10.2 Data Relationships

The current schema contains one table and no foreign-key relationships. Each slot is an independent record; `slot_zone` is stored as text rather than a separate zone entity.

## 11. REST API

The FastAPI application is served at `http://127.0.0.1:8000`. Interactive documentation is available at `/docs`.

| Method | Endpoint | Purpose | Success status |
|---|---|---|---|
| `GET` | `/` | Return API name, status, and documentation path. | `200` |
| `POST` | `/slots/` | Create a parking slot. | `201` |
| `GET` | `/slots/` | Retrieve every slot, ordered by ID. | `200` |
| `GET` | `/slots/{slot_id}` | Retrieve a specific slot. | `200` |
| `PUT` | `/slots/{slot_id}` | Update an existing slot. | `200` |
| `DELETE` | `/slots/{slot_id}` | Delete an existing slot. | `204` |
| `GET` | `/stats/total-vehicles` | Count occupied slots with a non-null vehicle number. | `200` |
| `GET` | `/stats/busiest-zone` | Return tied busiest zones and their occupied-slot count. | `200` |
| `GET` | `/stats/zone-summary` | Return occupied/free counts for every zone with slots. | `200` |

### 11.1 Validation and Error Handling

- Request bodies are validated using `SlotCreate` and `SlotUpdate`.
- Invalid input receives FastAPI's `422 Unprocessable Entity`.
- Duplicate vehicle numbers receive `409 Conflict`.
- Unknown slot IDs receive `404 Not Found`.
- Successful deletion returns `204 No Content`.
- Database write errors trigger rollback; integrity conflicts and database errors are returned as conflict or server-error responses.
- CORS allows the local Streamlit origins `http://localhost:8501` and `http://127.0.0.1:8501`.

### 11.2 Statistics Response Shapes

Total-vehicle response:

```json
{"total_vehicles": 4}
```

Busiest-zone response (ties are represented as a list):

```json
{"busiest_zones": ["A", "B"], "occupied_count": 2}
```

Zone-summary response:

```json
[
  {"slot_zone": "A", "occupied_slots": 2, "free_slots": 1},
  {"slot_zone": "B", "occupied_slots": 1, "free_slots": 0}
]
```

The numbers above illustrate the response format; they are not reported as live project data or test results.

## 12. Streamlit Frontend

`frontend/app.py` uses Streamlit and Requests. The API base URL is set to `http://127.0.0.1:8000`, and requests use a timeout. API connection failures, timeouts, HTTP errors, validation details, and invalid JSON responses are displayed in the interface.

The sidebar contains six pages:

1. **Dashboard:** Live registered-vehicle total, busiest zone, occupied/free totals, occupancy chart, and utilization indicator.
2. **Add Parking Slot:** Form for an occupied or free slot; free slots are sent with null vehicle/owner fields.
3. **View Parking Slots:** Fetches `GET /slots/` and displays records in a searchable, zone-filterable table.
4. **Update Parking Slot:** Selects by ID, retrieves the selected record, and submits updates to the API.
5. **Delete Parking Slot:** Displays the selected slot and requires explicit confirmation before deletion.
6. **Occupancy Summary:** Fetches zone-wise counts and renders a chart and summary table.

After a successful mutation, the app reruns to fetch current data and display a success message. No dashboard statistic or parking record is hardcoded.

## 13. CRUD Operations

### Create

The frontend submits a JSON body to `POST /slots/`. The API validates the data, creates the ORM record, commits the transaction, and returns the new slot. Occupied slots require both vehicle and owner information; free slots store both as `NULL`.

### Read

`GET /slots/` lists records. `GET /slots/{slot_id}` retrieves one record. Missing IDs produce `404`.

### Update

`PUT /slots/{slot_id}` applies submitted fields to an existing record. A zone-only update is allowed. If status, vehicle number, or owner name is changed, those three fields must be supplied together so that the resulting slot state can be checked. Setting a slot to free requires null vehicle and owner values.

### Delete

The UI asks for confirmation, then submits `DELETE /slots/{slot_id}`. Success returns `204`; an unknown ID returns `404`.

## 14. Testing Methodology and Actual Results

### 14.1 Method

The API tests use Pytest and FastAPI `TestClient`. A function-scoped fixture creates a SQLite database under pytest's `tmp_path`, creates the ORM schema on that test engine, and overrides the FastAPI `get_db` dependency. The fixture patches the production startup initializer to a no-op while the test client starts. This prevents the tests from initializing or writing to the project-root `parking.db`. Each test receives a fresh temporary database, so outcomes do not depend on test execution order.

### 14.2 Coverage

The suite covers:

- Creating occupied and free slots.
- Listing slots and retrieving a slot by ID.
- Updating and deleting a slot.
- Duplicate vehicle-number conflicts.
- Invalid statuses and occupied slots missing vehicle or owner data.
- Missing slot IDs for read, update, and delete requests.
- Total registered-vehicle count.
- Busiest-zone calculation, ties, and empty database behavior.
- Zone-wise occupied and free counts.

### 14.3 Actual Test Result

The most recent run in the project virtual environment was:

```text
15 passed in 2.75s
```

Command:

```powershell
.\venv\Scripts\python.exe -m pytest -q tests\test_api.py
```

This result reports the current API test suite only. No load, penetration, usability, or production-environment testing is claimed.

## 15. AI-Assisted Development

GitHub Copilot in VS Code assisted with project scaffolding, dependency configuration, database and ORM implementation, Pydantic schemas, API routes, the Streamlit interface, API tests, and project documentation. The prompts and recorded corrections are listed in `docs/ai_prompt_log.md`.

Generated code was reviewed against the project requirements and source files. Pylance diagnostics, focused runtime checks, FastAPI TestClient tests, and Streamlit AppTest with mocked API responses were used during development. Observed compatibility and validation issues were corrected and retested.

## 16. Git and GitHub Workflow

Git is part of the project technology stack. The following is a suggested workflow for maintaining and publishing the work; it does not claim that a remote repository has already been created or configured:

```powershell
git status
git add README.md requirements.txt backend frontend tests docs .gitignore parking.db
git commit -m "Build campus parking slot manager"
```

The project is published on GitHub. Its configured remote is `origin`; the repository URL is:

```powershell
git remote -v
```

Before sharing the repository, verify that `.env`, `venv/`, Python caches, and `.pytest_cache/` are excluded. The project database is intentionally not ignored.

**GitHub repository:** [https://github.com/Bibek-111/campus-parking-slot-manager](https://github.com/Bibek-111/campus-parking-slot-manager)

## 17. Challenges and Solutions

| Observed challenge | Resolution |
|---|---|
| SQLAlchemy `String` generated `VARCHAR` declarations where the design called for `TEXT`. | ORM columns were changed to SQLAlchemy `Text`. |
| A response schema could treat omitted nullable fields as `None`. | Response vehicle/owner fields were made required-but-nullable. |
| Pylance identified an unused-import pattern and a deprecated lifespan return annotation. | Model registration uses `import_module`; lifespan uses `AsyncGenerator`. |
| The installed Streamlit API rejected `stack="zero"` and warned about deprecated `use_container_width`. | Chart stacking and width arguments were updated to supported values. |
| Starlette warned that its `TestClient` was using deprecated `httpx`. | Added the Starlette-preferred `httpx2` test-client package; the subsequent API test run completed without the warning. |

These are implementation and tooling issues observed during development. No personal experiences or unverified problems are asserted.

## 18. Screenshots

The following screenshots are from the project’s `screenshots/` folder.

### Application Dashboard

![Application Dashboard](../screenshots/01-dashboard.png)

### Dashboard Overview

![Dashboard Overview](../screenshots/02-dashboard.png)

### Add Parking Slot

![Add Parking Slot](../screenshots/03-add-slot.png)

### Add Parking Slot Validation

![Add Parking Slot Validation](../screenshots/04-add-slot.png)

### Parking Records

![Parking Records](../screenshots/05-view-slots.png)

### Update Parking Slot

![Update Parking Slot](../screenshots/06-update-slot.png)

### Delete Parking Slot

![Delete Parking Slot](../screenshots/07-delete-slot.png)

### Zone-wise Occupancy Chart

![Zone-wise Occupancy Chart](../screenshots/08-occupancy.png)

### GitHub Repository

![GitHub Repository](../screenshots/09-github-repo.png)

### Git Commit History

![Git Commit History](../screenshots/10-commits.png)

## 19. Current Limitations and Possible Future Work

The following items are not implemented in the current source:

- User login, authentication, and role-based access.
- Separate zone records or capacity configuration.
- Pagination or export of slot records.
- Automated database backups and migration management.
- Deployment configuration beyond local development.

These are potential future enhancements, not existing features.

## 20. Conclusion

The Campus Parking Slot Manager demonstrates a modular local application in which a Streamlit frontend communicates with a FastAPI REST service, and the backend persists validated slot records using SQLAlchemy and SQLite. The API supports CRUD operations, validation, duplicate handling, and live occupancy statistics. The Streamlit interface provides the requested workflows and visual summaries without direct database access.

The current API test suite passed all 15 tests using isolated temporary databases. Student/institution details remain to be supplied by the project owner before final academic submission.
