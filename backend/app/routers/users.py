from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import func

from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.models.base import User, UserProgress, Lesson, Session
from app.schemas.models import UserStatsResponse, UserProgressStats

router = APIRouter()

@router.get("/{user_id}/stats", response_model=UserStatsResponse)
async def get_user_stats(
    user_id: str,
    db: AsyncSession = Depends(get_db)
):
    """
    Get user statistics (XP, streak, completion percentage, etc).
    
    Args:
        user_id: UUID of user
        db: Database session
    
    Returns:
        UserStatsResponse with stats
    
    Raises:
        HTTPException: If user not found
    """
    # Fetch user
    result = await db.execute(
        select(User).where(User.id == user_id)
    )
    user = result.scalars().first()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    # Get user progress
    result = await db.execute(
        select(UserProgress, Lesson).join(Lesson).where(UserProgress.user_id == user_id)
    )
    progress_records = result.all()
    
    progress_list = [
        UserProgressStats(
            lesson_id=p[0].lesson_id,
            title=p[1].title,
            completed=p[0].completed,
            score=p[0].score
        )
        for p in progress_records
    ]
    
    # Get session count
    result = await db.execute(
        select(func.count(Session.id)).where(Session.user_id == user_id)
    )
    session_count = result.scalar() or 0
    
    # Get completed lessons count
    completed_count = sum(1 for p in progress_list if p.completed)
    
    # Calculate accuracy
    scores = [p.score for p in progress_list if p.score is not None]
    accuracy = (sum(scores) / len(scores) * 100) if scores else None
    
    return UserStatsResponse(
        id=user.id,
        username=user.username,
        xp=user.xp,
        streak=user.streak,
        total_sessions=session_count,
        total_lessons_completed=completed_count,
        accuracy_percentage=accuracy,
        current_track=None,  # TODO: implement current track detection
        progress=progress_list
    )

@router.patch("/me", response_model="UserResponse")
async def update_current_user(
    update_data: dict,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Update current user profile (avatar, username, etc).
    
    Args:
        update_data: Fields to update
        current_user: Current authenticated user
        db: Database session
    
    Returns:
        Updated user response
    
    Raises:
        HTTPException: If update fails
    """
    # Allow only specific fields to be updated
    allowed_fields = {"avatar_url", "username"}
    
    for field, value in update_data.items():
        if field not in allowed_fields:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Cannot update field: {field}"
            )
        
        if field == "username" and value != current_user.username:
            # Check if new username is available
            result = await db.execute(
                select(User).where(User.username == value)
            )
            if result.scalars().first():
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Username already taken"
                )
        
        setattr(current_user, field, value)
    
    await db.commit()
    await db.refresh(current_user)
    
    from app.schemas.models import UserResponse
    return UserResponse.model_validate(current_user)
