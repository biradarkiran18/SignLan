# Import all models to ensure they're registered with Base
from app.models.base import User, Lesson, UserProgress, Gesture, Session, Quiz, QuizAttempt, UserRole

__all__ = ["User", "Lesson", "UserProgress", "Gesture", "Session", "Quiz", "QuizAttempt", "UserRole"]
