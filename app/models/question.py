"""
Question model
"""
from sqlalchemy import Column, Integer, String, DateTime
from datetime import datetime
from .base import Base


class Question(Base):
    __tablename__ = "questions"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    topic = Column(String, nullable=False, index=True)
    difficulty = Column(String, nullable=False, index=True)  # Easy, Medium, Hard
    order_index = Column(Integer, nullable=False, index=True)
    problem_link = Column(String, nullable=False)
    platform = Column(String, nullable=False)  # LeetCode, GFG, CodeStudio, etc.
    created_at = Column(DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f"<Question(title='{self.title}', difficulty='{self.difficulty}')>"
