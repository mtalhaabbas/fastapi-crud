"""Database seed script to populate SQLite database with realistic sample tasks."""

from datetime import date, timedelta
from app.database import SessionLocal, engine
from app import models

# Ensure tables exist
models.Base.metadata.create_all(bind=engine)

SAMPLE_TASKS = [
    {
        "title": "Design Glassmorphism Dashboard UI",
        "description": "Create responsive CSS design system with backdrop blur effects, neon accents, dark theme toggles, and modern typography.",
        "category": "Design",
        "priority": "high",
        "status": "completed",
        "due_date": str(date.today() - timedelta(days=1))
    },
    {
        "title": "Build FastAPI REST CRUD Routes",
        "description": "Implement GET, POST, PUT, PATCH, and DELETE endpoints with query filtering, sorting, pagination, and OpenAPI documentation.",
        "category": "Engineering",
        "priority": "critical",
        "status": "completed",
        "due_date": str(date.today())
    },
    {
        "title": "Setup SQLite Database Engine",
        "description": "Configure SQLAlchemy 2.0 ORM engine, session generators, multithreading connection args, and automatic schema initialization.",
        "category": "Backend",
        "priority": "high",
        "status": "completed",
        "due_date": str(date.today() - timedelta(days=2))
    },
    {
        "title": "Implement Client Real-time Filtering",
        "description": "Add debounced text search, category dropdowns, status pills, and sorting controls in vanilla JavaScript.",
        "category": "Frontend",
        "priority": "medium",
        "status": "in_progress",
        "due_date": str(date.today() + timedelta(days=2))
    },
    {
        "title": "Write Automated Pytest Test Suite",
        "description": "Cover all CRUD operations, error conditions (404s, invalid payloads), search filtering, and stats counters with HTTPX client tests.",
        "category": "Testing",
        "priority": "high",
        "status": "in_progress",
        "due_date": str(date.today() + timedelta(days=3))
    },
    {
        "title": "Deploy to Production Server",
        "description": "Containerize app with Docker, configure Uvicorn worker process manager, Nginx reverse proxy, and SSL certificates.",
        "category": "DevOps",
        "priority": "critical",
        "status": "pending",
        "due_date": str(date.today() + timedelta(days=7))
    },
    {
        "title": "Prepare User Documentation & Guide",
        "description": "Write clean README.md with setup instructions, API endpoint specs, architecture overview, and running guides.",
        "category": "Documentation",
        "priority": "low",
        "status": "pending",
        "due_date": str(date.today() + timedelta(days=5))
    }
]


def seed_data():
    db = SessionLocal()
    try:
        existing_count = db.query(models.Task).count()
        if existing_count > 0:
            print(f"Database already contains {existing_count} tasks. Skipping seed.")
            return

        print("Seeding SQLite database with sample tasks...")
        for task_data in SAMPLE_TASKS:
            task = models.Task(**task_data)
            db.add(task)
        
        db.commit()
        print(f"Successfully seeded {len(SAMPLE_TASKS)} tasks into tasks.db!")
    except Exception as e:
        db.rollback()
        print(f"Error seeding database: {e}")
    finally:
        db.close()


if __name__ == "__main__":
    seed_data()
