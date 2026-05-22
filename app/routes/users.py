"""
User management routes
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel, EmailStr
from app.utils.database import get_db
from app.services.user_service import UserService

router = APIRouter()


class UserCreate(BaseModel):
    email: EmailStr
    name: str


class UserResponse(BaseModel):
    user_id: int
    email: str
    name: str
    is_active: bool
    current_streak: int
    total_completed: int


@router.post("/register", response_model=UserResponse)
def register_user(user_data: UserCreate, db: Session = Depends(get_db)):
    """Register a new user"""
    try:
        user_service = UserService(db)
        user = user_service.create_user(user_data.email, user_data.name)
        return user
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to create user: {str(e)}")


@router.get("/{user_id}", response_model=UserResponse)
def get_user(user_id: int, db: Session = Depends(get_db)):
    """Get user by ID"""
    user_service = UserService(db)
    user = user_service.get_user(user_id)
    
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    return user


@router.get("/")
def get_all_users(db: Session = Depends(get_db)):
    """Get all active users"""
    user_service = UserService(db)
    users = user_service.get_all_active_users()
    return {"users": users}
