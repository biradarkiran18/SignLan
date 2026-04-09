from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import asyncio

from app.core.config import settings
from app.core.database import init_db, engine, Base
from app.routers import auth, users, lessons, gestures, sessions, websocket

# Startup event
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    # Initialize gesture pipeline for WebSocket
    try:
        await websocket.init_gesture_pipeline()
    except Exception as e:
        print(f"Warning: Gesture pipeline initialization failed: {e}")
    
    yield
    
    # Shutdown
    pass

# Create FastAPI app
app = FastAPI(
    title="Vaani-Verse API",
    description="AI-Powered Sign Language Interpretation & Learning Platform",
    version="0.1.0",
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.ALLOWED_ORIGINS] if isinstance(settings.ALLOWED_ORIGINS, str) else settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth.router, prefix="/api/v1/auth", tags=["auth"])
app.include_router(users.router, prefix="/api/v1/users", tags=["users"])
app.include_router(lessons.router, prefix="/api/v1/lessons", tags=["lessons"])
app.include_router(gestures.router, prefix="/api/v1/gestures", tags=["gestures"])
app.include_router(sessions.router, prefix="/api/v1/sessions", tags=["sessions"])
app.include_router(websocket.router, tags=["interpret"])

@app.get("/api/v1/health")
async def health_check():
    return {"status": "healthy", "version": "0.1.0"}

@app.get("/")
async def root():
    return {"message": "Vaani-Verse API v0.1.0"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
