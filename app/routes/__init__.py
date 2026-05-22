"""
API routes
"""
from fastapi import APIRouter
from app.routes import users, questions, admin

api_router = APIRouter()

api_router.include_router(users.router, prefix="/users", tags=["users"])
api_router.include_router(questions.router, prefix="/questions", tags=["questions"])
api_router.include_router(admin.router, prefix="/admin", tags=["admin"])
