"""
Question repository for database operations
"""
from typing import Optional, List
from sqlalchemy.orm import Session
from app.models.question import Question
from app.utils.logger import logger


class QuestionRepository:
    """Repository for Question database operations"""
    
    def __init__(self, db: Session):
        self.db = db
    
    def create_question(self, title: str, topic: str, difficulty: str,
                       order_index: int, problem_link: str, platform: str) -> Question:
        """Create a new question"""
        question = Question(
            title=title,
            topic=topic,
            difficulty=difficulty,
            order_index=order_index,
            problem_link=problem_link,
            platform=platform
        )
        self.db.add(question)
        self.db.commit()
        self.db.refresh(question)
        return question
    
    def get_question_by_id(self, question_id: int) -> Optional[Question]:
        """Get question by ID"""
        return self.db.query(Question).filter(Question.id == question_id).first()
    
    def get_all_questions(self) -> List[Question]:
        """Get all questions ordered by index"""
        return self.db.query(Question).order_by(Question.order_index).all()
    
    def get_questions_by_topic(self, topic: str) -> List[Question]:
        """Get questions by topic"""
        return self.db.query(Question).filter(
            Question.topic == topic
        ).order_by(Question.order_index).all()
    
    def get_questions_by_difficulty(self, difficulty: str) -> List[Question]:
        """Get questions by difficulty"""
        return self.db.query(Question).filter(
            Question.difficulty == difficulty
        ).order_by(Question.order_index).all()
    
    def get_next_question_by_order(self, current_order: int) -> Optional[Question]:
        """Get the next question by order index"""
        return self.db.query(Question).filter(
            Question.order_index > current_order
        ).order_by(Question.order_index).first()
    
    def get_question_count(self) -> int:
        """Get total question count"""
        return self.db.query(Question).count()
    
    def get_question_count_by_difficulty(self, difficulty: str) -> int:
        """Get question count by difficulty"""
        return self.db.query(Question).filter(
            Question.difficulty == difficulty
        ).count()
