"""FastAPI application entry point — StudyBuddy API."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from database import Base, engine
from auth import router as auth_router
from routers.tasks import router as tasks_router
from routers.schedule import router as schedule_router
from routers.timer import router as timer_router
from routers.progress import router as progress_router

app = FastAPI(
    title="StudyBuddy API",
    version="1.0.0",
    description="Backend API for the StudyBuddy study-management application.",
)

# ── CORS (allow all origins for development) ─────────────────

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Register routers ─────────────────────────────────────────

app.include_router(auth_router)
app.include_router(tasks_router)
app.include_router(schedule_router)
app.include_router(timer_router)
app.include_router(progress_router)


# ── Startup event: create DB tables ──────────────────────────


@app.on_event("startup")
def on_startup() -> None:
    """Create all database tables on application startup."""
    Base.metadata.create_all(bind=engine)


# ── Root & health-check endpoints ────────────────────────────


@app.get("/")
def root() -> dict:
    """Root endpoint confirming the API is running."""
    return {"message": "StudyBuddy API is running", "version": "1.0.0"}


@app.get("/health")
def health_check() -> dict:
    """Simple health-check endpoint."""
    return {"status": "ok"}
