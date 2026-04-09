from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import desc

from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.models.base import User, Session
from app.schemas.models import SessionResponse

router = APIRouter()

@router.get("", response_model=list[SessionResponse])
async def get_user_sessions(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get user's past interpretation sessions.
    
    Args:
        current_user: Current authenticated user
        db: Database session
    
    Returns:
        List of SessionResponse
    """
    result = await db.execute(
        select(Session)
        .where(Session.user_id == current_user.id)
        .order_by(desc(Session.started_at))
        .limit(20)
    )
    sessions = result.scalars().all()
    
    return [SessionResponse.model_validate(session) for session in sessions]

@router.get("/{session_id}", response_model=SessionResponse)
async def get_session_detail(
    session_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get session transcript detail.
    
    Args:
        session_id: UUID of session
        current_user: Current authenticated user
        db: Database session
    
    Returns:
        SessionResponse
    """
    result = await db.execute(
        select(Session).where(
            (Session.id == session_id) & (Session.user_id == current_user.id)
        )
    )
    session = result.scalars().first()
    
    if not session:
        return {"error": "Session not found"}
    
    return SessionResponse.model_validate(session)

@router.get("/leaderboard/")
async def get_leaderboard(
    db: AsyncSession = Depends(get_db)
):
    """
    Get top 50 users by XP (weekly/all-time).
    
    Args:
        db: Database session
    
    Returns:
        List of leaders with rank and stats
    """
    result = await db.execute(
        select(User)
        .order_by(desc(User.xp))
        .limit(50)
    )
    users = result.scalars().all()
    
    return [
        {
            "rank": idx + 1,
            "username": u.username,
            "xp": u.xp,
            "streak": u.streak
        }
        for idx, u in enumerate(users)
    ]
