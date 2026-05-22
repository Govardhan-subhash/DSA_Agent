"""
Question management routes
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from app.utils.database import get_db
from app.services.question_service import QuestionService

router = APIRouter()


class QuestionResponse(BaseModel):
    user_question_id: int
    question_id: int
    title: str
    topic: str
    difficulty: str
    problem_link: str
    platform: str
    status: str
    assigned_date: datetime


class ProgressResponse(BaseModel):
    user_id: int
    name: str
    email: str
    current_streak: int
    longest_streak: int
    total_completed: int
    total_assigned: int
    pending_count: int
    completion_rate: float


class StreakResponse(BaseModel):
    user_id: int
    current_streak: int
    longest_streak: int
    total_completed: int


@router.get("/today/{user_id}", response_model=QuestionResponse)
def get_todays_question(user_id: int, db: Session = Depends(get_db)):
    """Get today's question for a user"""
    question_service = QuestionService(db)
    question = question_service.get_todays_question(user_id)
    
    if not question:
        raise HTTPException(status_code=404, detail="No question assigned for today")
    
    return question


@router.post("/complete/{user_id}/{question_id}")
def mark_question_completed(user_id: int, question_id: int, db: Session = Depends(get_db)):
    """Mark a question as completed"""
    question_service = QuestionService(db)
    success = question_service.mark_question_completed(user_id, question_id)
    
    if not success:
        raise HTTPException(status_code=404, detail="Question not found for user")
    
    return {
        "message": "Question marked as completed",
        "user_id": user_id,
        "question_id": question_id,
        "status": "completed"
    }


@router.post("/pending/{user_id}/{question_id}")
def mark_question_pending(user_id: int, question_id: int, db: Session = Depends(get_db)):
    """Mark a question as pending"""
    question_service = QuestionService(db)
    success = question_service.mark_question_pending(user_id, question_id)
    
    if not success:
        raise HTTPException(status_code=404, detail="Question not found for user")
    
    return {
        "message": "Question marked as pending",
        "user_id": user_id,
        "question_id": question_id,
        "status": "pending"
    }


@router.get("/progress/{user_id}", response_model=ProgressResponse)
def get_user_progress(user_id: int, db: Session = Depends(get_db)):
    """Get user progress statistics"""
    question_service = QuestionService(db)
    progress = question_service.get_user_progress(user_id)
    
    if not progress:
        raise HTTPException(status_code=404, detail="User not found")
    
    return progress


@router.get("/streak/{user_id}", response_model=StreakResponse)
def get_user_streak(user_id: int, db: Session = Depends(get_db)):
    """Get user streak information"""
    question_service = QuestionService(db)
    streak = question_service.get_user_streak(user_id)
    
    if not streak:
        raise HTTPException(status_code=404, detail="User not found")
    
    return streak
