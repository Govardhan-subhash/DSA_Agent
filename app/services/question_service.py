"""
Business logic for question management
"""
from typing import Optional, Dict
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from app.repositories.user_repository import UserRepository
from app.repositories.question_repository import QuestionRepository
from app.repositories.user_question_repository import UserQuestionRepository
from app.config import DIFFICULTY_DISTRIBUTION
from app.utils.logger import logger


class QuestionService:
    """Service for question-related business logic"""
    
    def __init__(self, db: Session):
        self.db = db
        self.user_repo = UserRepository(db)
        self.question_repo = QuestionRepository(db)
        self.user_question_repo = UserQuestionRepository(db)
    
    def assign_daily_question(self, user_id: int) -> Optional[Dict]:
        """
        Assign daily question to user based on ordered progression
        and difficulty distribution
        """
        user = self.user_repo.get_user_by_id(user_id)
        if not user or not user.is_active:
            logger.warning(f"User {user_id} not found or inactive")
            return None
        
        # Get latest question assigned to user
        latest_question = self.user_question_repo.get_latest_user_question(user_id)
        
        if latest_question:
            # Check if previous question is pending
            if latest_question.status == "pending":
                logger.info(f"User {user_id} has pending question, will send reminder")
            
            # Get next question in order
            current_question = self.question_repo.get_question_by_id(latest_question.question_id)
            next_question = self.question_repo.get_next_question_by_order(
                current_question.order_index if current_question else 0
            )
        else:
            # First question for user
            next_question = self.question_repo.get_next_question_by_order(0)
        
        if not next_question:
            logger.warning(f"No more questions available for user {user_id}")
            return None
        
        # Assign the question
        user_question = self.user_question_repo.assign_question(user_id, next_question.id)
        
        return {
            'user_question_id': user_question.id,
            'question_id': next_question.id,
            'title': next_question.title,
            'topic': next_question.topic,
            'difficulty': next_question.difficulty,
            'problem_link': next_question.problem_link,
            'platform': next_question.platform,
            'status': user_question.status,
            'assigned_date': user_question.assigned_date
        }
    
    def get_todays_question(self, user_id: int) -> Optional[Dict]:
        """Get today's question for user"""
        user_question = self.user_question_repo.get_todays_question(user_id)
        
        if not user_question:
            return None
        
        question = self.question_repo.get_question_by_id(user_question.question_id)
        
        if not question:
            return None
        
        return {
            'user_question_id': user_question.id,
            'question_id': question.id,
            'title': question.title,
            'topic': question.topic,
            'difficulty': question.difficulty,
            'problem_link': question.problem_link,
            'platform': question.platform,
            'status': user_question.status,
            'assigned_date': user_question.assigned_date
        }
    
    def mark_question_completed(self, user_id: int, question_id: int) -> bool:
        """Mark question as completed and update user stats"""
        user_question = self.user_question_repo.mark_completed(user_id, question_id)
        
        if not user_question:
            return False
        
        # Update user stats
        self.user_repo.increment_completed(user_id)
        
        # Calculate and update streak
        self._update_user_streak(user_id)
        
        return True
    
    def mark_question_pending(self, user_id: int, question_id: int) -> bool:
        """Mark question as pending"""
        user_question = self.user_question_repo.mark_pending(user_id, question_id)
        return user_question is not None
    
    def get_user_progress(self, user_id: int) -> Dict:
        """Get comprehensive user progress"""
        user = self.user_repo.get_user_by_id(user_id)
        
        if not user:
            return {}
        
        all_questions = self.user_question_repo.get_all_user_questions(user_id)
        pending_questions = self.user_question_repo.get_pending_questions(user_id)
        completed_count = self.user_question_repo.get_completed_count(user_id)
        
        return {
            'user_id': user_id,
            'name': user.name,
            'email': user.email,
            'current_streak': user.current_streak,
            'longest_streak': user.longest_streak,
            'total_completed': user.total_completed,
            'total_assigned': len(all_questions),
            'pending_count': len(pending_questions),
            'completion_rate': round(completed_count / len(all_questions) * 100, 2) if all_questions else 0
        }
    
    def get_user_streak(self, user_id: int) -> Dict:
        """Get user streak information"""
        user = self.user_repo.get_user_by_id(user_id)
        
        if not user:
            return {}
        
        return {
            'user_id': user_id,
            'current_streak': user.current_streak,
            'longest_streak': user.longest_streak,
            'total_completed': user.total_completed
        }
    
    def _update_user_streak(self, user_id: int):
        """Calculate and update user streak"""
        completed_questions = self.user_question_repo.get_streak_data(user_id)
        
        if not completed_questions:
            self.user_repo.update_streak(user_id, 0)
            return
        
        current_streak = 0
        today = datetime.utcnow().date()
        
        # Check streak from most recent completion
        for i, uq in enumerate(completed_questions):
            if not uq.completed_date:
                continue
            
            completed_date = uq.completed_date.date()
            
            if i == 0:
                # Most recent completion
                if completed_date == today or completed_date == today - timedelta(days=1):
                    current_streak = 1
                else:
                    break
            else:
                prev_date = completed_questions[i-1].completed_date.date()
                diff = (prev_date - completed_date).days
                
                if diff <= 1:
                    current_streak += 1
                else:
                    break
        
        self.user_repo.update_streak(user_id, current_streak)
        logger.info(f"Updated streak for user {user_id}: {current_streak}")
