"""Faculty portal blueprint."""
from flask import Blueprint

faculty_bp = Blueprint("faculty", __name__, url_prefix="/faculty")

from app.faculty import routes  # noqa: E402, F401
