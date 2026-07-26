# 🚀 TaskFlow Studio - FastAPI SQLite CRUD Application

A production-ready, beautiful Single-Page CRUD Application built with **FastAPI**, **SQLite**, **SQLAlchemy 2.0**, **Pydantic v2**, and a modern **Glassmorphism Web UI**.

---

## ✨ Features

- **FastAPI Engine**: Lightning-fast asynchronous REST API server with automatic interactive OpenAPI Swagger documentation at `/docs`.
- **SQLite Database**: Persistent relational storage configured with SQLAlchemy 2.0 ORM.
- **Glassmorphism Web Interface**: Premium dark/light theme UI with smooth backdrop filters, neon gradients, stat counter dashboards, and dynamic card/list views.
- **Full CRUD Capabilities**: Create, Read, Update, Patch, and Delete tasks with instant client feedback.
- **Advanced Querying**: Search by keywords (title/description), filter by status/priority/category, and sort by due dates, priority, or creation timestamp.
- **Interactive Modals & Toast Alerts**: Built-in popup forms for task editing and toast notification notifications.
- **Dark / Light Mode**: Instant theme switching with `localStorage` state persistence.
- **Automated Test Suite**: Full `pytest` integration test suite using an in-memory SQLite database.
- **Database Seeding**: Ready-to-use seed script (`seed.py`) pre-populating realistic task records.

---

## 📁 Project Structure

```text
fastapi-crud/
├── app/
│   ├── api/
│   │   ├── __init__.py
│   │   └── tasks.py            # REST API endpoints for /api/tasks
│   ├── static/
│   │   ├── css/
│   │   │   └── styles.css      # Glassmorphism design system & CSS variables
│   │   └── js/
│   │       └── app.js          # REST Client JS logic & state handlers
│   ├── templates/
│   │   └── index.html          # Semantic HTML dashboard template
│   ├── __init__.py
│   ├── crud.py                 # Database CRUD logic & stats aggregation
│   ├── database.py             # SQLite connection engine & session maker
│   ├── main.py                 # FastAPI app entry point & route mounting
│   ├── models.py               # SQLAlchemy ORM Task model
│   └── schemas.py              # Pydantic v2 validation schemas
├── tests/
│   ├── __init__.py
│   └── test_tasks.py           # Pytest test suite for API endpoints
├── seed.py                     # Sample data population script
├── requirements.txt            # Python dependencies
└── README.md                   # Project documentation
```

---

## 🛠️ Quick Start Guide

### 1. Prerequisites
Ensure you have **Python 3.10+** installed on your system.

### 2. Setup Virtual Environment & Dependencies

```bash
# Create virtual environment
python3 -m venv .venv

# Activate virtual environment
# On macOS / Linux:
source .venv/bin/activate
# On Windows:
# .venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Seed Sample Database Records (Optional)

```bash
python seed.py
```

### 4. Start the FastAPI Development Server

```bash
uvicorn app.main:app --reload
```

The application will be running at:
- **Web UI Dashboard**: [http://127.0.0.1:8000](http://127.0.0.1:8000)
- **Interactive Swagger API Docs**: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)
- **ReDoc Documentation**: [http://127.0.0.1:8000/redoc](http://127.0.0.1:8000/redoc)

---

## 🧪 Running Automated Tests

Run the automated test suite with `pytest`:

```bash
pytest
```

---

## 📡 REST API Endpoint Reference

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/api/tasks/` | List tasks with search, filter, sort, & pagination |
| `GET` | `/api/tasks/stats` | Dashboard counters summary (Total, Completed, Pending, etc.) |
| `GET` | `/api/tasks/{id}` | Retrieve details of a single task |
| `POST` | `/api/tasks/` | Create a new task |
| `PUT` | `/api/tasks/{id}` | Update task details (full update) |
| `PATCH` | `/api/tasks/{id}` | Update task fields (partial update) |
| `DELETE` | `/api/tasks/{id}` | Delete a task by ID |

---

## 🎨 UI Preview & Aesthetics

The UI features:
- **Theme Switcher**: Smooth transition between Dark Mode and Light Mode.
- **Glassmorphic Cards**: Translucent surfaces with subtle borders and shadows.
- **Live Search**: Instant debounced filtering as you type.
- **Status Badges**: Visual indicators for Pending, In Progress, and Completed states.
- **Priority Indicators**: Color-coded chips for Low, Medium, High, and Critical priorities.
