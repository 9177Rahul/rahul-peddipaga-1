"""Student dashboard, profile management, and isolated background customization routes."""
from flask import current_app, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_user
from app.extensions import db
from app.models.system import ProfileImage, StudentBackground
from app.services.analytics_service import get_student_dashboard_stats
from app.services.security import (
    hash_password,
    record_audit_log,
    role_required,
    validate_password_strength,
    verify_password,
)
from app.services.storage_service import (
    StorageError,
    build_object_path,
    delete_private_object,
    save_private_object,
    validate_and_sanitize_image,
)
from app.students import students_bp


@students_bp.route("/dashboard")
@role_required("student")
def dashboard():
    """Personalized student dashboard with real analytics and private background."""
    student = current_user.student_profile
    stats = get_student_dashboard_stats(student)
    return render_template("students/dashboard.html", student=student, stats=stats)


@students_bp.route("/analytics")
@role_required("student")
def analytics():
    """Detailed personal learning analytics and quiz history for the student."""
    student = current_user.student_profile
    stats = get_student_dashboard_stats(student)
    return render_template("students/analytics.html", student=student, stats=stats)


@students_bp.route("/profile", methods=["GET", "POST"])
@role_required("student")
def profile():
    """View and update only the authenticated student's profile and password."""
    student = current_user.student_profile

    if request.method == "POST":
        action = request.form.get("action", "update_profile")

        if action == "update_profile":
            full_name = (request.form.get("full_name") or "").strip()
            department = (request.form.get("department") or "").strip()
            academic_year = (request.form.get("academic_year") or "").strip()
            semester = (request.form.get("semester") or "").strip()
            bio = (request.form.get("bio") or "").strip()[:500]

            if not all([full_name, department, academic_year, semester]):
                flash("Name, department, academic year, and semester are required.", "danger")
                return redirect(url_for("students.profile"))

            student.full_name = full_name
            student.department = department
            student.academic_year = academic_year
            student.semester = semester
            student.bio = bio
            db.session.commit()
            record_audit_log("student_profile_updated", "student", student.id)
            flash("Your profile has been updated.", "success")
            return redirect(url_for("students.profile"))

        if action == "change_password":
            current_pw = request.form.get("current_password") or ""
            new_pw = request.form.get("new_password") or ""
            confirm_pw = request.form.get("confirm_password") or ""

            if not verify_password(current_user.password_hash, current_pw):
                flash("Current password is incorrect.", "danger")
                return redirect(url_for("students.profile"))
            if new_pw != confirm_pw:
                flash("New passwords do not match.", "danger")
                return redirect(url_for("students.profile"))
            err = validate_password_strength(new_pw)
            if err:
                flash(err, "danger")
                return redirect(url_for("students.profile"))

            current_user.password_hash = hash_password(new_pw)
            current_user.session_version += 1
            db.session.commit()
            login_user(current_user, remember=False)
            record_audit_log("student_password_changed", "user", current_user.id)
            flash("Password updated securely.", "success")
            return redirect(url_for("students.profile"))

    return render_template("students/profile.html", student=student)


@students_bp.route("/profile/avatar", methods=["POST"])
@role_required("student")
def upload_avatar():
    """Upload or replace student's private profile image."""
    file = request.files.get("avatar")
    max_mb = int(current_app.config.get("MAX_UPLOAD_MB", 3))
    bucket = current_app.config["SUPABASE_AVATAR_BUCKET"]

    try:
        data, mime, ext, orig_name = validate_and_sanitize_image(file, max_mb=max_mb)
        obj_path = build_object_path("users", current_user.id, ext)
        backend = save_private_object(bucket, obj_path, data, mime)
    except StorageError as exc:
        flash(str(exc), "danger")
        return redirect(url_for("students.profile"))

    existing = current_user.profile_image
    if existing:
        delete_private_object(existing.storage_backend, bucket, existing.storage_path)
        existing.storage_backend = backend
        existing.storage_path = obj_path
        existing.original_filename = orig_name
        existing.mime_type = mime
        existing.file_size = len(data)
    else:
        db.session.add(
            ProfileImage(
                user_id=current_user.id,
                storage_backend=backend,
                storage_path=obj_path,
                original_filename=orig_name,
                mime_type=mime,
                file_size=len(data),
            )
        )
    db.session.commit()
    record_audit_log("student_avatar_updated", "user", current_user.id)
    flash("Profile picture updated.", "success")
    return redirect(url_for("students.profile"))


@students_bp.route("/background", methods=["POST"])
@role_required("student")
def upload_background():
    """Upload and apply a personal background scoped strictly to the logged-in student."""
    student = current_user.student_profile
    file = request.files.get("background")
    max_mb = int(current_app.config.get("MAX_UPLOAD_MB", 3))
    bucket = current_app.config["SUPABASE_BACKGROUND_BUCKET"]

    try:
        data, mime, ext, orig_name = validate_and_sanitize_image(file, max_mb=max_mb)
        obj_path = build_object_path("students", student.id, ext)
        backend = save_private_object(bucket, obj_path, data, mime)
    except StorageError as exc:
        flash(str(exc), "danger")
        return redirect(url_for("students.profile"))

    existing = student.background
    if existing:
        delete_private_object(existing.storage_backend, bucket, existing.storage_path)
        existing.storage_backend = backend
        existing.storage_path = obj_path
        existing.original_filename = orig_name
        existing.mime_type = mime
        existing.file_size = len(data)
        existing.is_active = True
    else:
        db.session.add(
            StudentBackground(
                student_id=student.id,
                storage_backend=backend,
                storage_path=obj_path,
                original_filename=orig_name,
                mime_type=mime,
                file_size=len(data),
                is_active=True,
            )
        )
    db.session.commit()
    record_audit_log("student_background_updated", "student", student.id)
    flash("Personal dashboard background saved and applied!", "success")
    return redirect(url_for("students.dashboard"))


@students_bp.route("/background/manage", methods=["POST"])
@role_required("student")
def manage_background():
    """Toggle or permanently remove the student's own personal background."""
    student = current_user.student_profile
    bg = student.background
    if not bg:
        flash("No custom background is currently saved.", "info")
        return redirect(url_for("students.profile"))

    action = request.form.get("action", "remove")
    bucket = current_app.config["SUPABASE_BACKGROUND_BUCKET"]

    if action == "toggle":
        bg.is_active = not bg.is_active
        db.session.commit()
        flash("Background visibility updated.", "success")
    elif action == "remove":
        delete_private_object(bg.storage_backend, bucket, bg.storage_path)
        db.session.delete(bg)
        db.session.commit()
        record_audit_log("student_background_removed", "student", student.id)
        flash("Personal background removed.", "success")

    return redirect(url_for("students.profile"))
