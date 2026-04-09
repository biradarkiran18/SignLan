from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.core.database import get_db
from app.models.base import Gesture
from app.schemas.models import GestureResponse

router = APIRouter()

@router.get("", response_model=list[GestureResponse])
async def list_gestures(
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(get_db)
):
    """
    Get paginated gesture dictionary.
    
    Args:
        skip: Number of records to skip
        limit: Number of records to return
        db: Database session
    
    Returns:
        List of GestureResponse
    """
    result = await db.execute(
        select(Gesture).offset(skip).limit(limit)
    )
    gestures = result.scalars().all()
    
    return [GestureResponse.model_validate(gesture) for gesture in gestures]

@router.get("/{gesture_id}", response_model=GestureResponse)
async def get_gesture(
    gesture_id: str,
    db: AsyncSession = Depends(get_db)
):
    """
    Get gesture detail with reference video.
    
    Args:
        gesture_id: UUID of gesture
        db: Database session
    
    Returns:
        GestureResponse
    """
    result = await db.execute(
        select(Gesture).where(Gesture.id == gesture_id)
    )
    gesture = result.scalars().first()
    
    if not gesture:
        return {"error": "Gesture not found"}
    
    return GestureResponse.model_validate(gesture)

@router.post("/{gesture_id}/example")
async def submit_gesture_example(
    gesture_id: str,
    db: AsyncSession = Depends(get_db)
):
    """
    Submit community gesture example.
    
    Args:
        gesture_id: UUID of gesture
        db: Database session
    
    Returns:
        Success message
    """
    return {"message": "Gesture example submitted (coming in v1.1)"}
