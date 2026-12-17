"""Server-side Java compiler execution route (keeps provider keys strictly private)."""
from flask import jsonify, request
from flask_login import current_user, login_required
from app.compiler import compiler_bp
from app.extensions import db, limiter
from app.models.curriculum import TopicActivity
from app.services.compiler_service import execute_java_code


@compiler_bp.route("/run", methods=["POST"])
@login_required
@limiter.limit("30 per minute")
def run_java():
    """Compile and execute student Java code via configured remote sandboxed compiler API."""
    payload = request.get_json(silent=True) or {}
    code = payload.get("code") or ""
    stdin_data = payload.get("stdin") or ""
    topic_id = payload.get("topic_id")

    result = execute_java_code(code, stdin_data)

    if current_user.role == "student" and current_user.student_profile and topic_id:
        try:
            tid = int(topic_id)
            db.session.add(
                TopicActivity(
                    student_id=current_user.student_profile.id,
                    topic_id=tid,
                    activity_type="compiler_run",
                    metadata_json={"ok": result.get("ok", False)},
                )
            )
            db.session.commit()
        except (TypeError, ValueError):
            db.session.rollback()

    status_code = 200 if not result.get("error_message") else 400
    return jsonify(result), status_code
