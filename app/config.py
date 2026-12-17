"""Application configuration classes for OOPsVerse."""
import os
from datetime import timedelta
from pathlib import Path
import tempfile
from dotenv import load_dotenv
from sqlalchemy.pool import NullPool

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")
_IS_VERCEL = bool(os.getenv("VERCEL") or os.getenv("VERCEL_ENV"))
_TEMP_DIR = Path(tempfile.gettempdir())


def _normalize_database_url(url: str) -> str:
    """Normalize postgres:// URLs for SQLAlchemy 2.x compatibility."""
    url = url.strip()
    if url.startswith("postgres://"):
        return "postgresql://" + url[len("postgres://"):]
    return url


def _env_bool(name: str, default: bool = False) -> bool:
    val = os.getenv(name)
    if val is None:
        return default
    return val.strip().lower() in {"1", "true", "yes", "on"}


class Config:
    """Base configuration shared across environments."""

    SECRET_KEY = os.getenv("SECRET_KEY") or ("dev-insecure-change-me-before-production" if not _IS_VERCEL else None)
    _vercel_url = os.getenv("VERCEL_URL", "").strip()
    _default_base_url = f"https://{_vercel_url}" if _vercel_url else "http://127.0.0.1:5000"
    APP_BASE_URL = (os.getenv("APP_BASE_URL") or _default_base_url).rstrip("/")

    _default_db_path = (
        (_TEMP_DIR / "oopsverse_dev.db")
        if _IS_VERCEL
        else (BASE_DIR / "instance" / "oopsverse_dev.db")
    )
    _default_db = f"sqlite:///{_default_db_path.as_posix()}"
    SQLALCHEMY_DATABASE_URI = _normalize_database_url(os.getenv("DATABASE_URL") or _default_db)
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ENGINE_OPTIONS = (
        {"poolclass": NullPool}
        if _IS_VERCEL
        else {
            "pool_pre_ping": True,
            "pool_recycle": 300,
        }
    )

    # Session & Cookie Security
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    SESSION_COOKIE_SECURE = _env_bool("SESSION_COOKIE_SECURE", False)
    REMEMBER_COOKIE_HTTPONLY = True
    REMEMBER_COOKIE_SAMESITE = "Lax"
    REMEMBER_COOKIE_SECURE = _env_bool("SESSION_COOKIE_SECURE", False)
    PERMANENT_SESSION_LIFETIME = timedelta(hours=12)
    PREFERRED_URL_SCHEME = os.getenv("PREFERRED_URL_SCHEME", "http")

    # CSRF & Upload Limits
    WTF_CSRF_ENABLED = True
    WTF_CSRF_TIME_LIMIT = 3600
    MAX_UPLOAD_MB = int(os.getenv("MAX_UPLOAD_MB", "3"))
    MAX_CONTENT_LENGTH = (MAX_UPLOAD_MB + 1) * 1024 * 1024

    # Email (Resend or console)
    MAIL_BACKEND = os.getenv("MAIL_BACKEND", "resend" if _IS_VERCEL else "console").lower()
    RESEND_API_KEY = os.getenv("RESEND_API_KEY", "")
    RESEND_FROM_EMAIL = os.getenv("RESEND_FROM_EMAIL", "OOPsVerse <onboarding@resend.dev>")

    # Storage (Supabase or local dev)
    STORAGE_BACKEND = os.getenv("STORAGE_BACKEND", "supabase" if _IS_VERCEL else "local").lower()
    LOCAL_STORAGE_DIR = os.getenv("LOCAL_STORAGE_DIR") or (
        str(_TEMP_DIR / "local_storage") if _IS_VERCEL else str(BASE_DIR / "local_storage")
    )
    SUPABASE_URL = os.getenv("SUPABASE_URL", "").rstrip("/")
    SUPABASE_SERVICE_ROLE_KEY = os.getenv("SUPABASE_SERVICE_ROLE_KEY", "")
    SUPABASE_AVATAR_BUCKET = os.getenv("SUPABASE_AVATAR_BUCKET", "oopsverse-avatars")
    SUPABASE_BACKGROUND_BUCKET = os.getenv("SUPABASE_BACKGROUND_BUCKET", "oopsverse-backgrounds")

    # Java Compiler API
    COMPILER_PROVIDER = os.getenv("COMPILER_PROVIDER", "piston_compatible").lower()
    COMPILER_API_URL = os.getenv("COMPILER_API_URL", "https://api.onlinecompiler.io/api/v2/execute")
    COMPILER_API_KEY = os.getenv("COMPILER_API_KEY", "")
    COMPILER_JAVA_VERSION = os.getenv("COMPILER_JAVA_VERSION", "17")
    COMPILER_TIMEOUT_SECONDS = int(os.getenv("COMPILER_TIMEOUT_SECONDS", "12"))
    JUDGE0_API_URL = os.getenv("JUDGE0_API_URL", "https://judge0-ce.p.rapidapi.com").rstrip("/")
    JUDGE0_API_KEY = os.getenv("JUDGE0_API_KEY", "")
    JUDGE0_API_HOST = os.getenv("JUDGE0_API_HOST", "judge0-ce.p.rapidapi.com")

    # Rate Limiting
    RATELIMIT_STORAGE_URI = os.getenv("RATELIMIT_STORAGE_URI", "memory://")
    RATELIMIT_HEADERS_ENABLED = True

    # Admin Provisioning
    ADMIN_EMAIL = os.getenv("ADMIN_EMAIL", "")
    ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "")
    ADMIN_NAME = os.getenv("ADMIN_NAME", "OOPsVerse Main Administrator")
    SEED_SAMPLE_ROSTER = _env_bool("SEED_SAMPLE_ROSTER", False)


class DevelopmentConfig(Config):
    """Local development settings."""

    DEBUG = True


class ProductionConfig(Config):
    """Production settings for Vercel / Render + Supabase."""

    DEBUG = False
    SESSION_COOKIE_SECURE = True
    REMEMBER_COOKIE_SECURE = True
    PREFERRED_URL_SCHEME = "https"


class TestingConfig(Config):
    """Automated test suite configuration."""

    TESTING = True
    DEBUG = False
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    SQLALCHEMY_ENGINE_OPTIONS = {}
    WTF_CSRF_ENABLED = False
    MAIL_BACKEND = "memory"
    STORAGE_BACKEND = "local"
    RATELIMIT_ENABLED = False
    SESSION_COOKIE_SECURE = False


CONFIG_MAP = {
    "development": DevelopmentConfig,
    "production": ProductionConfig,
    "testing": TestingConfig,
}
