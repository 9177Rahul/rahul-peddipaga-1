"""Student portal blueprint."""
from flask import Blueprint

students_bp = Blueprint("students", __name__, url_prefix="/student")

from app.students import routes  # noqa: E402, F401
