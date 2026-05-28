"""
Main application file for DSA Daily Question Agent
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from app.config import APP_NAME, APP_VERSION, DEBUG
from app.routes import api_router
from app.utils.database import init_db
from app.scheduler.daily_scheduler import scheduler
from app.utils.logger import logger


def auto_setup():
    """
    Runs once on first startup:
      1. Seeds DSA questions if the questions table is empty
      2. Registers users from register_users.py if no users exist
    Safe to run on every restart — skips if data already exists.
    """
    from app.utils.database import SessionLocal
    from app.models.question import Question
    from app.models.user import User
    from app.repositories.question_repository import QuestionRepository
    from app.services.user_service import UserService
    from app.utils.database import get_db_context
    from register_users import USERS

    # ── Seed questions ────────────────────────────────────
    db = SessionLocal()
    try:
        count = db.query(Question).count()
    finally:
        db.close()

    if count == 0:
        logger.info("No questions found — seeding database...")
        try:
            from seed_questions import QUESTIONS
            with get_db_context() as db:
                repo = QuestionRepository(db)
                for idx, q in enumerate(QUESTIONS, start=1):
                    repo.create_question(
                        title=q["title"], topic=q["topic"],
                        difficulty=q["difficulty"], order_index=idx,
                        problem_link=q["link"], platform=q["platform"],
                    )
            logger.info(f"Seeded {len(QUESTIONS)} questions successfully")
        except Exception as e:
            logger.error(f"Question seeding failed: {e}")
    else:
        logger.info(f"Questions already seeded ({count} found) — skipping")

    # ── Register users ────────────────────────────────────
    db = SessionLocal()
    try:
        user_count = db.query(User).count()
    finally:
        db.close()

    if user_count == 0:
        logger.info("No users found — registering users...")
        try:
            with get_db_context() as db:
                svc = UserService(db)
                registered = 0
                for u in USERS:
                    try:
                        svc.create_user(u["email"], u["name"])
                        registered += 1
                    except Exception:
                        pass
            logger.info(f"Registered {registered} users successfully")
        except Exception as e:
            logger.error(f"User registration failed: {e}")
    else:
        logger.info(f"Users already registered ({user_count} found) — skipping")


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifespan events for startup and shutdown"""
    logger.info(f"Starting {APP_NAME} v{APP_VERSION}")

    # Initialize database tables
    init_db()
    logger.info("Database initialized")

    # Auto-seed questions and users on first run
    auto_setup()

    # Start scheduler
    scheduler.start()
    logger.info("Scheduler started")

    yield

    # Shutdown
    scheduler.shutdown()
    logger.info(f"{APP_NAME} stopped")


app = FastAPI(
    title=APP_NAME,
    version=APP_VERSION,
    description="Automated DSA question distribution system using Striver A2Z Sheet",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(api_router, prefix="/api/v1")


@app.get("/")
def root():
    """Root endpoint"""
    return {
        "app": APP_NAME,
        "version": APP_VERSION,
        "status": "running",
        "docs": "/docs"
    }


@app.get("/health")
def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "app": APP_NAME,
        "version": APP_VERSION
    }
# ─── EasyCron Trigger Endpoints ──────────────────────────────
@app.get("/cron/daily-questions")
def trigger_daily_questions():
    """Trigger daily question distribution (call from EasyCron at 8 AM IST)"""
    from app.utils.logger import logger
    logger.info("🔔 CRON TRIGGER: Daily question distribution triggered")
    
    try:
        scheduler.distribute_daily_questions()
        return {
            "status": "success",
            "message": "Daily question distribution triggered",
            "timestamp": __import__('datetime').datetime.now().isoformat()
        }
    except Exception as e:
        logger.error(f"Error in cron trigger: {e}")
        return {
            "status": "error",
            "message": str(e)
        }


@app.get("/cron/reminders")
def trigger_reminders():
    """Trigger reminders (call from EasyCron at 6 PM IST)"""
    from app.utils.logger import logger
    logger.info("⏰ CRON TRIGGER: Reminders triggered")
    
    try:
        scheduler.send_reminders()
        return {
            "status": "success",
            "message": "Reminders triggered",
            "timestamp": __import__('datetime').datetime.now().isoformat()
        }
    except Exception as e:
        logger.error(f"Error in cron trigger: {e}")
        return {
            "status": "error",
            "message": str(e)
        }


@app.get("/cron/weekly-summary")
def trigger_weekly_summary():
    """Trigger weekly summary (call from EasyCron on Sunday 8 PM IST)"""
    from app.utils.logger import logger
    logger.info("📊 CRON TRIGGER: Weekly summary triggered")
    
    try:
        scheduler.send_weekly_summary()
        return {
            "status": "success",
            "message": "Weekly summary triggered",
            "timestamp": __import__('datetime').datetime.now().isoformat()
        }
    except Exception as e:
        logger.error(f"Error in cron trigger: {e}")
        return {
            "status": "error",
            "message": str(e)
}

if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=DEBUG
    )
