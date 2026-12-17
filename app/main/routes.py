"""Public homepage, health check, and role-based dashboard dispatcher."""
from flask import jsonify, redirect, render_template, url_for
from flask_login import current_user
from app.main import main_bp
from app.models.curriculum import Module, Topic


@main_bp.route("/")
def index():
    """Render OOPsVerse landing page with syllabus preview and role login entry points."""
    modules = Module.query.order_by(Module.order_index).all()
    total_topics = Topic.query.count()
    return render_template(
        "main/index.html",
        modules=modules,
        total_topics=total_topics,
    )


@main_bp.route("/health")
def health():
    """Lightweight health check endpoint for Render."""
    return jsonify({"status": "ok", "service": "OOPsVerse"}), 200


@main_bp.route("/dashboard")
def dashboard_redirect():
    """Send authenticated user to their role-appropriate portal."""
    if not current_user.is_authenticated:
        return redirect(url_for("auth.student_login"))
    if current_user.role == "student":
        return redirect(url_for("students.dashboard"))
    if current_user.role == "faculty":
        return redirect(url_for("faculty.dashboard"))
    if current_user.role == "admin":
        return redirect(url_for("admin.dashboard"))
    return redirect(url_for("main.index"))
