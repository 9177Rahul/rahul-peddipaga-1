"""Private authenticated storage proxy blueprint."""
from flask import Blueprint

storage_bp = Blueprint("storage", __name__, url_prefix="/storage")

from app.storage import routes  # noqa: E402, F401
