"""Java execution proxy blueprint."""
from flask import Blueprint

compiler_bp = Blueprint("compiler", __name__, url_prefix="/compiler")

from app.compiler import routes  # noqa: E402, F401
