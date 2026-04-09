import uuid
from datetime import datetime
from sqlalchemy import Column, String, Integer, Float, Boolean, DateTime, Text, ForeignKey, Enum, JSONB, Index
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from app.core.database import Base
import enum

class UserRole(str, enum.Enum):
    LEARNER = "learner"
    EDUCATOR = "educator"
    ADMIN = "admin"

class User(Base):
    __tablename__ = "users"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    email = Column(String(255), unique=True, nullable=False, index=True)
    username = Column(String(80), unique=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    avatar_url = Column(String(500), nullable=True)
    xp = Column(Integer, default=0)
    streak = Column(Integer, default=0)
    last_active = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=datetime.utcnow())
    is_active = Column(Boolean, default=True)
    role = Column(Enum(UserRole), default=UserRole.LEARNER)
    oauth_google_id = Column(String(255), nullable=True, unique=True)
    
    # Relationships
    user_progress = relationship("UserProgress", back_populates="user", cascade="all, delete-orphan")
    sessions = relationship("Session", back_populates="user", cascade="all, delete-orphan")
    quiz_attempts = relationship("QuizAttempt", back_populates="user", cascade="all, delete-orphan")

class Lesson(Base):
    __tablename__ = "lessons"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=True)
    track = Column(String(80), nullable=False)  # alphabet, numbers, greetings, etc.
    level = Column(Integer, default=1)  # 1-5
    xp_reward = Column(Integer, default=10)
    video_url = Column(String(500), nullable=True)
    order_idx = Column(Integer, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=datetime.utcnow())
    
    # Relationships
    user_progress = relationship("UserProgress", back_populates="lesson", cascade="all, delete-orphan")
    quizzes = relationship("Quiz", back_populates="lesson", cascade="all, delete-orphan")

class UserProgress(Base):
    __tablename__ = "user_progress"
    __table_args__ = (
        Index("ix_user_progress_user_lesson", "user_id", "lesson_id"),
    )
    
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), primary_key=True)
    lesson_id = Column(UUID(as_uuid=True), ForeignKey("lessons.id"), primary_key=True)
    completed = Column(Boolean, default=False)
    score = Column(Float, nullable=True)  # 0.0 - 1.0
    completed_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=datetime.utcnow())
    
    # Relationships
    user = relationship("User", back_populates="user_progress")
    lesson = relationship("Lesson", back_populates="user_progress")

class Gesture(Base):
    __tablename__ = "gestures"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    label = Column(String(100), unique=True, nullable=False, index=True)
    category = Column(String(80), nullable=True)
    description = Column(Text, nullable=True)
    video_url = Column(String(500), nullable=True)
    class_idx = Column(Integer, unique=True, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=datetime.utcnow())

class Session(Base):
    __tablename__ = "sessions"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False, index=True)
    started_at = Column(DateTime(timezone=True), server_default=datetime.utcnow())
    ended_at = Column(DateTime(timezone=True), nullable=True)
    transcript = Column(JSONB, default=[])  # [{gesture, confidence, ts}, ...]
    duration_s = Column(Integer, nullable=True)
    
    # Relationships
    user = relationship("User", back_populates="sessions")

class Quiz(Base):
    __tablename__ = "quizzes"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    lesson_id = Column(UUID(as_uuid=True), ForeignKey("lessons.id"), nullable=False, index=True)
    question = Column(Text, nullable=False)
    options = Column(JSONB, nullable=False)  # ["option1", "option2", "option3", "option4"]
    correct_option = Column(Integer, nullable=False)  # 0-3
    created_at = Column(DateTime(timezone=True), server_default=datetime.utcnow())
    
    # Relationships
    lesson = relationship("Lesson", back_populates="quizzes")
    attempts = relationship("QuizAttempt", back_populates="quiz", cascade="all, delete-orphan")

class QuizAttempt(Base):
    __tablename__ = "quiz_attempts"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False, index=True)
    quiz_id = Column(UUID(as_uuid=True), ForeignKey("quizzes.id"), nullable=False, index=True)
    selected_option = Column(Integer, nullable=False)  # 0-3
    is_correct = Column(Boolean, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=datetime.utcnow())
    
    # Relationships
    user = relationship("User", back_populates="quiz_attempts")
    quiz = relationship("Quiz", back_populates="attempts")
