"""
User repository for database operations
"""
from typing import Optional, List
from sqlalchemy.orm import Session
from app.models.user import User
from app.utils.logger import logger


class UserRepository:
    """Repository for User database operations"""
    
    def __init__(self, db: Session):
        self.db = db
    
    def create_user(self, email: str, name: str) -> User:
        """Create a new user"""
        user = User(email=email, name=name)
        self.db.add(user)
        self.db.commit()
        self.db.refresh(user)
        logger.info(f"Created user: {email}")
        return user
    
    def get_user_by_id(self, user_id: int) -> Optional[User]:
        """Get user by ID"""
        return self.db.query(User).filter(User.id == user_id).first()
    
    def get_user_by_email(self, email: str) -> Optional[User]:
        """Get user by email"""
        return self.db.query(User).filter(User.email == email).first()
    
    def get_all_active_users(self) -> List[User]:
        """Get all active users"""
        return self.db.query(User).filter(User.is_active == True).all()
    
    def update_user_stats(self, user_id: int, current_streak: int = None, 
                         longest_streak: int = None, total_completed: int = None) -> Optional[User]:
        """Update user statistics"""
        user = self.get_user_by_id(user_id)
        if not user:
            return None
        
        if current_streak is not None:
            user.current_streak = current_streak
        if longest_streak is not None:
            user.longest_streak = longest_streak
        if total_completed is not None:
            user.total_completed = total_completed
        
        self.db.commit()
        self.db.refresh(user)
        return user
    
    def increment_completed(self, user_id: int) -> Optional[User]:
        """Increment total completed questions"""
        user = self.get_user_by_id(user_id)
        if not user:
            return None
        
        user.total_completed += 1
        self.db.commit()
        self.db.refresh(user)
        return user
    
    def update_streak(self, user_id: int, streak: int) -> Optional[User]:
        """Update user streak"""
        user = self.get_user_by_id(user_id)
        if not user:
            return None
        
        user.current_streak = streak
        if streak > user.longest_streak:
            user.longest_streak = streak
        
        self.db.commit()
        self.db.refresh(user)
        return user
    
    def deactivate_user(self, user_id: int) -> bool:
        """Deactivate a user"""
        user = self.get_user_by_id(user_id)
        if not user:
            return False
        
        user.is_active = False
        self.db.commit()
        logger.info(f"Deactivated user: {user.email}")
        return True
