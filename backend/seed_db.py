"""
Seed database with initial lessons and gestures.
Run once during development setup.
"""

import asyncio
import json
import uuid
from datetime import datetime, timezone
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker

from app.core.config import settings
from app.core.database import Base
from app.models.base import Lesson, Gesture

async def seed_database():
    """Seed database with sample data"""
    
    # Create engine
    engine = create_async_engine(settings.DATABASE_URL, echo=False)
    
    # Create tables
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    # Create session
    async_session_maker = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    
    async with async_session_maker() as session:
        # Check if already seeded
        from sqlalchemy.future import select
        result = await session.execute(select(Lesson).limit(1))
        if result.scalars().first():
            print("Database already seeded. Skipping...")
            return
        
        # Create lessons
        lessons_data = [
            # ISL Alphabet Track (26 lessons, 1 per letter)
            {"track": "alphabet", "level": 1, "start_idx": 0, "count": 26, "title_template": "ISL Alphabet - {}"},
            # Numbers Track
            {"track": "numbers", "level": 1, "start_idx": 26, "count": 10, "title_template": "Number {}"},
            # Greetings Track
            {"track": "greetings", "level": 2, "start_idx": 36, "count": 10, "title_template": "Greeting - {}"},
            # Emotions Track
            {"track": "emotions", "level": 2, "start_idx": 46, "count": 8, "title_template": "Emotion - {}"},
            # Common Phrases
            {"track": "phrases", "level": 3, "start_idx": 54, "count": 15, "title_template": "Phrase - {}"},
        ]
        
        lesson_idx = 0
        for track_group in lessons_data:
            track = track_group["track"]
            level = track_group["level"]
            titles = {
                "alphabet": [chr(65 + i) for i in range(26)],  # A-Z
                "numbers": [str(i) for i in range(10)],  # 0-9
                "greetings": ["Hello", "Thank you", "Sorry", "Please", "Yes", "No", "Good morning", "Good night", "How are you", "I'm fine"],
                "emotions": ["Happy", "Sad", "Angry", "Confused", "Excited", "Tired", "Scared", "Bored"],
                "phrases": ["What is your name", "Where are you from", "Nice to meet you", "How old are you", "Do you speak ISL", "Can you help me", "I love you", "See you later", "Come here", "Go there", "Well done", "Thank you very much", "Congratulations", "Happy birthday", "Merry Christmas"],
            }
            
            titles_list = titles.get(track, [track_group["title_template"].format(i) for i in range(track_group["count"])])
            
            for i, title in enumerate(titles_list[:track_group["count"]]):
                lesson = Lesson(
                    id=uuid.uuid4(),
                    title=f"{track_group['title_template'].format(title)}",
                    description=f"Learn the ISL sign for {title}",
                    track=track,
                    level=level,
                    xp_reward=10,
                    order_idx=lesson_idx,
                )
                session.add(lesson)
                lesson_idx += 1
        
        # Create gestures (300 total to match model output size)
        gesture_labels = [
            "A", "B", "C", "D", "E", "F", "G", "H", "I", "J",  # 0-9
            "K", "L", "M", "N", "O", "P", "Q", "R", "S", "T",  # 10-19
            "U", "V", "W", "X", "Y", "Z",  # 20-25
            "0", "1", "2", "3", "4", "5", "6", "7", "8", "9",  # 26-35
            "Hello", "Thank_you", "Sorry", "Please", "Yes", "No",  # 36-41
            "Good_morning", "Good_night", "How_are_you", "I_am_fine",  # 42-45
            "What_is_your_name", "Where_are_you_from", "Nice_to_meet_you",  # 46-48
            "How_old_are_you", "Do_you_speak_ISL", "Can_you_help_me",  # 49-51
            "I_love_you", "See_you_later", "Come_here", "Go_there",  # 52-55
            "Well_done", "Thank_you_very_much", "Congratulations",  # 56-58
            "Happy_birthday", "Merry_Christmas",  # 59-60
        ]
        
        # Pad to 300 gestures
        while len(gesture_labels) < 300:
            gesture_labels.append(f"gesture_{len(gesture_labels)}")
        
        for idx, label in enumerate(gesture_labels[:300]):
            gesture = Gesture(
                id=uuid.uuid4(),
                label=label.replace("_", " "),
                category="common" if idx < 61 else "extended",
                description=f"ISL sign for {label.replace('_', ' ')}",
                class_idx=idx,
            )
            session.add(gesture)
        
        # Commit all changes
        await session.commit()
        print(f"✓ Seeded database with:")
        print(f"  - {lesson_idx} lessons")
        print(f"  - 300 gestures")

if __name__ == "__main__":
    asyncio.run(seed_database())
