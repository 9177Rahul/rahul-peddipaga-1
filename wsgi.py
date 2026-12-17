"""Vercel Flask WSGI entrypoint for OOPsVerse."""
import os
from app import create_app

_default_env = (
    "production"
    if os.getenv("VERCEL") or os.getenv("VERCEL_ENV") == "production"
    else "development"
)
app = create_app(os.getenv("FLASK_ENV") or _default_env)
