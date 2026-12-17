"""Ownership-enforced routes for serving private profile images and student backgrounds."""
from flask import Response, abort, current_app
from flask_login import current_user, login_required
from app.models.system import ProfileImage, StudentBackground
from app.models.user import StudentProfile
from app.services.analytics_service import is_faculty_authorized_for_student
from app.services.storage_service import StorageError, read_private_object
from app.storage import storage_bp


@storage_bp.route("/avatar/<int:user_id>")
@login_required
def get_avatar(user_id: int):
    """Serve private profile picture only to owner, authorized faculty, or Main Admin."""
    allowed = current_user.id == user_id or current_user.role == "admin"
    if not allowed and current_user.role == "faculty" and current_user.faculty_profile:
        stu = StudentProfile.query.filter_by(user_id=user_id).first()
        if stu and is_faculty_authorized_for_student(current_user.faculty_profile, stu.id):
            allowed = True

    if not allowed:
        abort(403)

    img = ProfileImage.query.filter_by(user_id=user_id).first()
    if not img:
        abort(404)

    bucket = current_app.config["SUPABASE_AVATAR_BUCKET"]
    try:
        data = read_private_object(img.storage_backend, bucket, img.storage_path)
    except StorageError:
        abort(404)

    return Response(
        data,
        mimetype=img.mime_type,
        headers={"Cache-Control": "private, max-age=300"},
    )


@storage_bp.route("/background/<int:student_id>")
@login_required
def get_student_background(student_id: int):
    """Serve private personal background ONLY to the owning student."""
    if (
        current_user.role != "student"
        or not current_user.student_profile
        or current_user.student_profile.id != student_id
    ):
        abort(403)

    bg = StudentBackground.query.filter_by(student_id=student_id, is_active=True).first()
    if not bg:
        abort(404)

    bucket = current_app.config["SUPABASE_BACKGROUND_BUCKET"]
    try:
        data = read_private_object(bg.storage_backend, bucket, bg.storage_path)
    except StorageError:
        abort(404)

    return Response(
        data,
        mimetype=bg.mime_type,
        headers={"Cache-Control": "private, max-age=300"},
    )
