from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List
from datetime import datetime
from uuid import UUID

# ==================== Auth Schemas ====================

class UserBase(BaseModel):
    email: EmailStr
    username: str = Field(..., min_length=3, max_length=80)

class UserCreate(UserBase):
    password: str = Field(..., min_length=8, max_length=255)

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class UserResponse(UserBase):
    id: UUID
    xp: int
    streak: int
    avatar_url: Optional[str] = None
    is_active: bool
    created_at: datetime
    
    class Config:
        from_attributes = True

class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    user: UserResponse

class RefreshTokenRequest(BaseModel):
    refresh_token: str

# ==================== Lesson Schemas ====================

class LessonBase(BaseModel):
    title: str
    description: Optional[str] = None
    track: str
    level: int = Field(default=1, ge=1, le=5)
    xp_reward: int = 10
    video_url: Optional[str] = None
    order_idx: int

class LessonCreate(LessonBase):
    pass

class LessonResponse(LessonBase):
    id: UUID
    created_at: datetime
    
    class Config:
        from_attributes = True

# ==================== Gesture Schemas ====================

class GestureResponse(BaseModel):
    id: UUID
    label: str
    category: Optional[str] = None
    description: Optional[str] = None
    video_url: Optional[str] = None
    class_idx: int
    
    class Config:
        from_attributes = True

# ==================== User Progress Schemas ====================

class UserProgressResponse(BaseModel):
    user_id: UUID
    lesson_id: UUID
    completed: bool
    score: Optional[float] = None
    completed_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True

# ==================== Session Schemas ====================

class SessionResponse(BaseModel):
    id: UUID
    user_id: UUID
    started_at: datetime
    ended_at: Optional[datetime] = None
    duration_s: Optional[int] = None
    transcript: Optional[List] = None
    
    class Config:
        from_attributes = True

# ==================== User Stats Schemas ====================

class UserProgressStats(BaseModel):
    lesson_id: UUID
    title: str
    completed: bool
    score: Optional[float] = None

class UserStatsResponse(BaseModel):
    id: UUID
    username: str
    xp: int
    streak: int
    total_sessions: int
    total_lessons_completed: int
    accuracy_percentage: Optional[float] = None
    current_track: Optional[str] = None
    progress: List[UserProgressStats] = []

class LeaderboardEntry(BaseModel):
    username: str
    xp: int
    rank: int
    streak: int
    
    class Config:
        from_attributes = True

# ==================== Quiz Schemas ====================

class QuizResponse(BaseModel):
    id: UUID
    question: str
    options: List[str]

class QuizSubmitRequest(BaseModel):
    quiz_id: UUID
    selected_option: int = Field(..., ge=0, le=3)

class QuizSubmitResponse(BaseModel):
    is_correct: bool
    xp_earned: int
    explanation: Optional[str] = None
