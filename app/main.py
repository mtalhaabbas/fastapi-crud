import os
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from app import models
from app.api.tasks import router as tasks_router
from app.database import engine

# Create SQLite database tables on startup
models.Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="TaskFlow - Modern FastAPI CRUD Studio",
    description="A modern, high-performance CRUD management app powered by FastAPI & SQLite.",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Enable CORS for frontend integration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Base directory configuration
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
STATIC_DIR = os.path.join(BASE_DIR, "static")
TEMPLATES_DIR = os.path.join(BASE_DIR, "templates")

# Mount Static Files & Templates
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")
templates = Jinja2Templates(directory=TEMPLATES_DIR)

# Include API Router
app.include_router(tasks_router)


@app.get("/", response_class=HTMLResponse)
async def serve_index(request: Request):
    """Serve main interactive Glassmorphism Dashboard UI."""
    return templates.TemplateResponse("index.html", {"request": request})
