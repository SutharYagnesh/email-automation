import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "development-only-change-me")
    MONGODB_URI = os.getenv("MONGODB_URI", "mongodb://localhost:27017/")
    MONGODB_DB_NAME = os.getenv("MONGODB_DB_NAME", "email_automation")
    ENCRYPTION_KEY = os.getenv("ENCRYPTION_KEY", "development-only-change-me")
    
    # App URL for tracking pixel & unsubscribe link generation
    APP_BASE_URL = os.getenv("APP_BASE_URL", "http://localhost:5000")
    
    # File upload configurations (Use /tmp on Vercel / serverless)
    if os.getenv("VERCEL") or os.getenv("AWS_LAMBDA_FUNCTION_NAME"):
        UPLOAD_FOLDER = "/tmp"
    else:
        UPLOAD_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "app", "static", "uploads")
    MAX_CONTENT_LENGTH = 50 * 1024 * 1024  # 50 MB max upload limit
    ALLOWED_EXTENSIONS = {"csv", "xlsx", "xls", "pdf", "doc", "docx", "png", "jpg", "jpeg", "txt"}
    
    # Session config
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    SESSION_COOKIE_SECURE = False  # Set to True in production HTTPS
    
    # Email throttling defaults
    DEFAULT_DELAY_BETWEEN_EMAILS = 2.0  # seconds
    DEFAULT_MAX_BATCH_SIZE = 50
