"""WSGI entry point for Gunicorn (Render), Vercel, and local development server."""
import os
from app import create_app

_default_env = (
    "production"
    if os.getenv("VERCEL") or os.getenv("VERCEL_ENV") == "production"
    else "development"
)
app = create_app(os.getenv("FLASK_ENV") or _default_env)

if __name__ == "__main__":
    port = int(os.getenv("PORT", "5000"))
    app.run(host="127.0.0.1", port=port, debug=app.config.get("DEBUG", False))
