from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import func, desc

from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.models.base import User, Lesson, UserProgress
from app.schemas.models import LessonResponse

router = APIRouter()

@router.get("", response_model=list[LessonResponse])
async def list_lessons(
    track: str | None = None,
    level: int | None = None,
    skip: int = 0,
    limit: int = 10,
    db: AsyncSession = Depends(get_db)
):
    """
    List lessons with optional filtering by track and level.
    
    Args:
        track: Filter by track name
        level: Filter by level (1-5)
        skip: Number of records to skip
        limit: Number of records to return
        db: Database session
    
    Returns:
        List of LessonResponse
    """
    query = select(Lesson)
    
    if track:
        query = query.where(Lesson.track == track)
    if level:
        query = query.where(Lesson.level == level)
    
    query = query.order_by(Lesson.track, Lesson.order_idx).offset(skip).limit(limit)
    
    result = await db.execute(query)
    lessons = result.scalars().all()
    
    return [LessonResponse.model_validate(lesson) for lesson in lessons]

@router.get("/{lesson_id}", response_model=LessonResponse)
async def get_lesson(
    lesson_id: str,
    db: AsyncSession = Depends(get_db)
):
    """
    Get lesson detail.
    
    Args:
        lesson_id: UUID of lesson
        db: Database session
    
    Returns:
        LessonResponse
    
    Raises:
        HTTPException: If lesson not found
    """
    result = await db.execute(
        select(Lesson).where(Lesson.id == lesson_id)
    )
    lesson = result.scalars().first()
    
    if not lesson:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Lesson not found"
        )
    
    return LessonResponse.model_validate(lesson)

@router.post("/{lesson_id}/complete")
async def complete_lesson(
    lesson_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Mark lesson as complete and award XP.
    
    Args:
        lesson_id: UUID of lesson
        current_user: Current authenticated user
        db: Database session
    
    Returns:
        Success message with XP awarded
    
    Raises:
        HTTPException: If lesson not found
    """
    # Get lesson
    result = await db.execute(
        select(Lesson).where(Lesson.id == lesson_id)
    )
    lesson = result.scalars().first()
    
    if not lesson:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Lesson not found"
        )
    
    # Get or create user progress
    result = await db.execute(
        select(UserProgress).where(
            (UserProgress.user_id == current_user.id) &
            (UserProgress.lesson_id == lesson_id)
        )
    )
    progress = result.scalars().first()
    
    if not progress:
        progress = UserProgress(
            user_id=current_user.id,
            lesson_id=lesson_id,
            completed=True,
            score=1.0,
        )
        db.add(progress)
    else:
        if progress.completed:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Lesson already completed"
            )
        progress.completed = True
        progress.score = 1.0
    
    # Award XP (base reward × multipliers)
    xp_earned = lesson.xp_reward
    current_user.xp += xp_earned
    
    await db.commit()
    
    return {
        "message": "Lesson completed",
        "xp_earned": xp_earned,
        "total_xp": current_user.xp
    }

@router.get("/{lesson_id}/quiz")
async def get_lesson_quiz(
    lesson_id: str,
    db: AsyncSession = Depends(get_db)
):
    """
    Get quiz questions for a lesson.
    
    Args:
        lesson_id: UUID of lesson
        db: Database session
    
    Returns:
        List of quiz questions
    
    Raises:
        HTTPException: If lesson not found
    """
    from app.models.base import Quiz
    
    # Verify lesson exists
    result = await db.execute(
        select(Lesson).where(Lesson.id == lesson_id)
    )
    if not result.scalars().first():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Lesson not found"
        )
    
    # Get quizzes
    result = await db.execute(
        select(Quiz).where(Quiz.lesson_id == lesson_id)
    )
    quizzes = result.scalars().all()
    
    return [
        {
            "id": str(q.id),
            "question": q.question,
            "options": q.options
        }
        for q in quizzes
    ]

@router.post("/{lesson_id}/quiz")
async def submit_quiz(
    lesson_id: str,
    quiz_answers: dict,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Submit quiz answers.
    
    Args:
        lesson_id: UUID of lesson
        quiz_answers: Dict with quiz_id -> selected_option mapping
        current_user: Current authenticated user
        db: Database session
    
    Returns:
        Score and XP earned
    
    Raises:
        HTTPException: If lesson or quiz not found
    """
    from app.models.base import Quiz, QuizAttempt
    
    # Verify lesson exists
    result = await db.execute(
        select(Lesson).where(Lesson.id == lesson_id)
    )
    lesson = result.scalars().first()
    
    if not lesson:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Lesson not found"
        )
    
    # Score quiz answers
    total_correct = 0
    total_questions = len(quiz_answers)
    
    for quiz_id, selected_option in quiz_answers.items():
        result = await db.execute(
            select(Quiz).where(Quiz.id == quiz_id)
        )
        quiz = result.scalars().first()
        
        if not quiz:
            continue
        
        is_correct = quiz.correct_option == selected_option
        if is_correct:
            total_correct += 1
        
        # Record attempt
        attempt = QuizAttempt(
            user_id=current_user.id,
            quiz_id=quiz_id,
            selected_option=selected_option,
            is_correct=is_correct,
        )
        db.add(attempt)
    
    # Calculate score and XP
    score = total_correct / total_questions if total_questions > 0 else 0
    xp_earned = int(lesson.xp_reward * (1 + score))  # Bonus for correct answers
    
    current_user.xp += xp_earned
    
    await db.commit()
    
    return {
        "score": score,
        "correct_answers": total_correct,
        "total_questions": total_questions,
        "xp_earned": xp_earned,
        "total_xp": current_user.xp
    }
