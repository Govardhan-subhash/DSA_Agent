"""
Admin routes for system management
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.utils.database import get_db
from app.scraper.striver_scraper import scrape_and_save
from app.scheduler.daily_scheduler import scheduler
from app.utils.logger import logger

router = APIRouter()


@router.post("/scrape-questions")
def trigger_question_scraping(db: Session = Depends(get_db)):
    """Manually trigger question scraping"""
    try:
        count = scrape_and_save(db)
        return {
            "message": "Question scraping completed",
            "questions_saved": count
        }
    except Exception as e:
        logger.error(f"Scraping failed: {e}")
        raise HTTPException(status_code=500, detail=f"Scraping failed: {str(e)}")


@router.post("/distribute-questions")
def trigger_question_distribution():
    """Manually trigger daily question distribution"""
    try:
        scheduler.distribute_daily_questions()
        return {"message": "Question distribution triggered"}
    except Exception as e:
        logger.error(f"Distribution failed: {e}")
        raise HTTPException(status_code=500, detail=f"Distribution failed: {str(e)}")


@router.post("/send-reminders")
def trigger_reminders():
    """Manually trigger reminder emails"""
    try:
        scheduler.send_reminders()
        return {"message": "Reminders sent"}
    except Exception as e:
        logger.error(f"Reminder sending failed: {e}")
        raise HTTPException(status_code=500, detail=f"Reminder sending failed: {str(e)}")


@router.get("/scheduler-jobs")
def get_scheduler_jobs():
    """Get list of scheduled jobs"""
    jobs = scheduler.get_jobs()
    return {"jobs": jobs}


@router.get("/health")
def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "scheduler_running": scheduler.scheduler.running
    }
