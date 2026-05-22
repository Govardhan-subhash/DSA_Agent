"""
Business logic for user management
"""
from typing import Optional, Dict
from sqlalchemy.orm import Session
from app.repositories.user_repository import UserRepository
from app.utils.logger import logger


class UserService:
    """Service for user-related business logic"""
    
    def __init__(self, db: Session):
        self.db = db
        self.user_repo = UserRepository(db)
    
    def create_user(self, email: str, name: str) -> Dict:
        """Create a new user"""
        existing_user = self.user_repo.get_user_by_email(email)
        
        if existing_user:
            logger.warning(f"User with email {email} already exists")
            raise ValueError(f"User with email {email} already exists")
        
        user = self.user_repo.create_user(email, name)
        
        return {
            'user_id': user.id,
            'email': user.email,
            'name': user.name,
            'is_active': user.is_active,
            'current_streak': user.current_streak,
            'total_completed': user.total_completed
        }
    
    def get_user(self, user_id: int) -> Optional[Dict]:
        """Get user by ID"""
        user = self.user_repo.get_user_by_id(user_id)
        
        if not user:
            return None
        
        return {
            'user_id': user.id,
            'email': user.email,
            'name': user.name,
            'is_active': user.is_active,
            'current_streak': user.current_streak,
            'longest_streak': user.longest_streak,
            'total_completed': user.total_completed
        }
    
    def get_all_active_users(self):
        """Get all active users"""
        users = self.user_repo.get_all_active_users()
        return [
            {
                'user_id': user.id,
                'email': user.email,
                'name': user.name
            }
            for user in users
        ]
