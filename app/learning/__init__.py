"""Interactive Java OOP learning portal blueprint."""
from flask import Blueprint

learning_bp = Blueprint("learning", __name__, url_prefix="/learn")

from app.learning import routes  # noqa: E402, F401
