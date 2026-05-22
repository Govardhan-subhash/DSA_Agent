"""
UserQuestion repository for database operations
"""
from typing import Optional, List
from sqlalchemy.orm import Session
from sqlalchemy import and_, desc
from datetime import datetime, timedelta
from app.models.user_question import UserQuestion
from app.utils.logger import logger


class UserQuestionRepository:
    """Repository for UserQuestion database operations"""
    
    def __init__(self, db: Session):
        self.db = db
    
    def assign_question(self, user_id: int, question_id: int) -> UserQuestion:
        """Assign a question to a user"""
        user_question = UserQuestion(
            user_id=user_id,
            question_id=question_id,
            status="pending"
        )
        self.db.add(user_question)
        self.db.commit()
        self.db.refresh(user_question)
        logger.info(f"Assigned question {question_id} to user {user_id}")
        return user_question
    
    def get_user_question(self, user_id: int, question_id: int) -> Optional[UserQuestion]:
        """Get specific user question"""
        return self.db.query(UserQuestion).filter(
            and_(
                UserQuestion.user_id == user_id,
                UserQuestion.question_id == question_id
            )
        ).first()
    
    def get_latest_user_question(self, user_id: int) -> Optional[UserQuestion]:
        """Get latest assigned question for user"""
        return self.db.query(UserQuestion).filter(
            UserQuestion.user_id == user_id
        ).order_by(desc(UserQuestion.assigned_date)).first()
    
    def get_todays_question(self, user_id: int) -> Optional[UserQuestion]:
        """Get today's question for user"""
        today_start = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
        return self.db.query(UserQuestion).filter(
            and_(
                UserQuestion.user_id == user_id,
                UserQuestion.assigned_date >= today_start
            )
        ).order_by(desc(UserQuestion.assigned_date)).first()
    
    def get_pending_questions(self, user_id: int) -> List[UserQuestion]:
        """Get all pending questions for user"""
        return self.db.query(UserQuestion).filter(
            and_(
                UserQuestion.user_id == user_id,
                UserQuestion.status == "pending"
            )
        ).order_by(UserQuestion.assigned_date).all()
    
    def get_all_user_questions(self, user_id: int) -> List[UserQuestion]:
        """Get all questions for user"""
        return self.db.query(UserQuestion).filter(
            UserQuestion.user_id == user_id
        ).order_by(UserQuestion.assigned_date).all()
    
    def mark_completed(self, user_id: int, question_id: int) -> Optional[UserQuestion]:
        """Mark question as completed"""
        user_question = self.get_user_question(user_id, question_id)
        if not user_question:
            return None
        
        user_question.status = "completed"
        user_question.completed_date = datetime.utcnow()
        self.db.commit()
        self.db.refresh(user_question)
        logger.info(f"User {user_id} completed question {question_id}")
        return user_question
    
    def mark_pending(self, user_id: int, question_id: int) -> Optional[UserQuestion]:
        """Mark question as pending"""
        user_question = self.get_user_question(user_id, question_id)
        if not user_question:
            return None
        
        user_question.status = "pending"
        user_question.completed_date = None
        self.db.commit()
        self.db.refresh(user_question)
        return user_question
    
    def mark_reminder_sent(self, user_question_id: int) -> Optional[UserQuestion]:
        """Mark that reminder was sent"""
        user_question = self.db.query(UserQuestion).filter(
            UserQuestion.id == user_question_id
        ).first()
        
        if not user_question:
            return None
        
        user_question.reminder_sent = True
        self.db.commit()
        self.db.refresh(user_question)
        return user_question
    
    def get_completed_count(self, user_id: int) -> int:
        """Get count of completed questions"""
        return self.db.query(UserQuestion).filter(
            and_(
                UserQuestion.user_id == user_id,
                UserQuestion.status == "completed"
            )
        ).count()
    
    def get_streak_data(self, user_id: int) -> List[UserQuestion]:
        """Get completed questions ordered by completion date for streak calculation"""
        return self.db.query(UserQuestion).filter(
            and_(
                UserQuestion.user_id == user_id,
                UserQuestion.status == "completed"
            )
        ).order_by(desc(UserQuestion.completed_date)).all()
    
    def get_questions_needing_reminder(self) -> List[UserQuestion]:
        """Get pending questions that need reminders (older than 1 day, reminder not sent)"""
        yesterday = datetime.utcnow() - timedelta(days=1)
        return self.db.query(UserQuestion).filter(
            and_(
                UserQuestion.status == "pending",
                UserQuestion.reminder_sent == False,
                UserQuestion.assigned_date < yesterday
            )
        ).all()
