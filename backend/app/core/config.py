from pydantic_settings import BaseSettings
from typing import List

class Settings(BaseSettings):
    # App
    APP_NAME: str = "Vaani-Verse"
    APP_VERSION: str = "0.1.0"
    DEBUG: bool = False
    
    # Database
    DATABASE_URL: str = "postgresql+asyncpg://vv_user:vaani_password@localhost:5432/vaaniverse"
    
    # Redis
    REDIS_URL: str = "redis://:redis_password@localhost:6379/0"
    
    # JWT
    SECRET_KEY: str = "your-secret-key-change-in-production-minimum-32-chars-long"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 15
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    
    # CORS
    ALLOWED_ORIGINS: List[str] = ["http://localhost:5173", "http://localhost:3000"]
    
    # MinIO
    MINIO_ENDPOINT: str = "minio:9000"
    MINIO_ACCESS_KEY: str = "minio"
    MINIO_SECRET_KEY: str = "minio_secret_key"
    MINIO_BUCKET: str = "vaaniverse"
    MINIO_USE_SSL: bool = False
    
    # ML Model
    ONNX_MODEL_PATH: str = "/app/ml/models/gesture_net.onnx"
    LABEL_MAP_PATH: str = "/app/ml/models/label_map.json"
    CONFIDENCE_THRESHOLD: float = 0.60
    
    # OAuth2 (optional)
    GOOGLE_CLIENT_ID: str = ""
    GOOGLE_CLIENT_SECRET: str = ""
    
    class Config:
        env_file = ".env"
        case_sensitive = True

settings = Settings()
