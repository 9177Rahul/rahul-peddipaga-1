"""Main Admin routes: faculty approvals, student & enrollment management, and audit logs."""
from datetime import datetime, timedelta, timezone
from flask import current_app, flash, redirect, render_template, request, url_for
from flask_login import current_user
from sqlalchemy import or_
from app.admin import admin_bp
from app.extensions import db
from app.models.system import AuditLog
from app.models.user import (
    EmailVerificationToken,
    FacultyProfile,
    FacultyRegistrationRequest,
    FacultyStudentAssignment,
    StudentEnrollment,
    StudentProfile,
    User,
)
from app.services.analytics_service import get_admin_platform_stats
from app.services.email_service import (
    send_faculty_approval_email,
    send_faculty_rejection_email,
)
from app.services.security import generate_token, record_audit_log, role_required


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


def _external_url(endpoint: str, **values) -> str:
    base = current_app.config.get("APP_BASE_URL", "").rstrip("/")
    path = url_for(endpoint, _external=False, **values)
    if base:
        return f"{base}{path}"
    return url_for(endpoint, _external=True, **values)


@admin_bp.route("/dashboard")
@role_required("admin")
def dashboard():
    """Main Admin overview showing platform KPIs, pending approvals, and system activity."""
    stats = get_admin_platform_stats()
    pending_requests = (
        FacultyRegistrationRequest.query.filter(
            FacultyRegistrationRequest.status.in_(["pending_email", "pending_approval"])
        )
        .order_by(FacultyRegistrationRequest.created_at.desc())
        .limit(8)
        .all()
    )
    recent_logs = AuditLog.query.order_by(AuditLog.created_at.desc()).limit(15).all()
    return render_template(
        "admin/dashboard.html",
        stats=stats,
        pending_requests=pending_requests,
        recent_logs=recent_logs,
    )


@admin_bp.route("/faculty")
@role_required("admin")
def manage_faculty():
    """Manage faculty requests, approved/suspended accounts, and student cohort scopes."""
    pending_requests = (
        FacultyRegistrationRequest.query.filter(
            FacultyRegistrationRequest.status.in_(["pending_email", "pending_approval"])
        )
        .order_by(FacultyRegistrationRequest.created_at.desc())
        .all()
    )
    reviewed_requests = (
        FacultyRegistrationRequest.query.filter(
            FacultyRegistrationRequest.status.in_(["approved", "rejected"])
        )
        .order_by(FacultyRegistrationRequest.reviewed_at.desc())
        .limit(30)
        .all()
    )
    faculty_accounts = (
        FacultyProfile.query.join(User, FacultyProfile.user_id == User.id)
        .order_by(FacultyProfile.full_name.asc())
        .all()
    )
    return render_template(
        "admin/faculty.html",
        pending_requests=pending_requests,
        reviewed_requests=reviewed_requests,
        faculty_accounts=faculty_accounts,
    )


@admin_bp.route("/faculty/request/<int:req_id>/approve", methods=["POST"])
@role_required("admin")
def approve_faculty_request(req_id: int):
    """Approve verified faculty request, assign initial department scope, and email activation link."""
    req = FacultyRegistrationRequest.query.get_or_404(req_id)
    if req.status == "approved":
        flash("This faculty request has already been approved.", "info")
        return redirect(url_for("admin.manage_faculty"))

    user = req.user
    if not user:
        flash("Associated user record not found.", "danger")
        return redirect(url_for("admin.manage_faculty"))

    if not user.email_verified:
        flash("Cannot approve until the faculty applicant verifies their official email.", "warning")
        return redirect(url_for("admin.manage_faculty"))

    now = _utcnow()
    req.status = "approved"
    req.reviewed_by_id = current_user.id
    req.reviewed_at = now
    req.review_notes = (request.form.get("review_notes") or "").strip()[:400]

    faculty = FacultyProfile.query.filter_by(user_id=user.id).first()
    if not faculty:
        faculty = FacultyProfile(
            user_id=user.id,
            employee_id=req.employee_id,
            full_name=req.full_name,
            department=req.department,
            designation=req.designation,
            contact_info=req.contact_info,
        )
        db.session.add(faculty)
        db.session.flush()

    # Assign default department cohort authorization unless already assigned
    existing_assign = FacultyStudentAssignment.query.filter_by(faculty_id=faculty.id).first()
    if not existing_assign:
        db.session.add(
            FacultyStudentAssignment(
                faculty_id=faculty.id,
                department=req.department,
                assigned_by_id=current_user.id,
            )
        )

    user.status = "pending_activation"
    raw_token, tok_hash = generate_token()
    db.session.add(
        EmailVerificationToken(
            user_id=user.id,
            token_hash=tok_hash,
            purpose="faculty_activate",
            expires_at=now + timedelta(hours=48),
        )
    )
    db.session.commit()

    activate_url = _external_url("auth.create_password", raw_token=raw_token)
    sent, _ = send_faculty_approval_email(req.official_email, req.full_name, activate_url)
    record_audit_log(
        "faculty_request_approved",
        target_type="faculty_request",
        target_id=req.id,
        details={"official_email": req.official_email, "email_sent": sent},
    )
    flash(
        f"Faculty request for {req.full_name} approved! Activation instructions sent to {req.official_email}.",
        "success",
    )
    return redirect(url_for("admin.manage_faculty"))


@admin_bp.route("/faculty/request/<int:req_id>/reject", methods=["POST"])
@role_required("admin")
def reject_faculty_request(req_id: int):
    """Reject a faculty registration request with optional reviewer notes."""
    req = FacultyRegistrationRequest.query.get_or_404(req_id)
    reason = (request.form.get("review_notes") or "").strip()[:400]

    req.status = "rejected"
    req.reviewed_by_id = current_user.id
    req.reviewed_at = _utcnow()
    req.review_notes = reason
    if req.user:
        req.user.status = "rejected"
        req.user.session_version += 1
    db.session.commit()

    send_faculty_rejection_email(req.official_email, req.full_name, reason)
    record_audit_log(
        "faculty_request_rejected",
        target_type="faculty_request",
        target_id=req.id,
        details={"reason": reason},
    )
    flash(f"Faculty request for {req.full_name} rejected.", "info")
    return redirect(url_for("admin.manage_faculty"))


@admin_bp.route("/faculty/<int:faculty_id>/status", methods=["POST"])
@role_required("admin")
def update_faculty_status(faculty_id: int):
    """Suspend or re-activate an existing faculty account."""
    faculty = FacultyProfile.query.get_or_404(faculty_id)
    action = request.form.get("action", "")
    user = faculty.user

    if action == "suspend":
        user.status = "suspended"
        user.session_version += 1
        flash(f"Faculty account for {faculty.full_name} suspended.", "warning")
    elif action == "activate":
        if user.password_hash:
            user.status = "active"
            flash(f"Faculty account for {faculty.full_name} activated.", "success")
        else:
            flash("Faculty member has not set their password yet.", "warning")
    db.session.commit()
    record_audit_log(
        f"faculty_status_{action}", target_type="faculty", target_id=faculty.id
    )
    return redirect(url_for("admin.manage_faculty"))


@admin_bp.route("/faculty/<int:faculty_id>/assign", methods=["POST"])
@role_required("admin")
def add_faculty_assignment(faculty_id: int):
    """Grant a faculty member scoped access to a cohort or specific student."""
    faculty = FacultyProfile.query.get_or_404(faculty_id)
    department = (request.form.get("department") or "").strip() or None
    academic_year = (request.form.get("academic_year") or "").strip() or None
    semester = (request.form.get("semester") or "").strip() or None
    reg_no = (request.form.get("registration_number") or "").strip().upper()

    student_id = None
    if reg_no:
        stu = StudentProfile.query.filter_by(registration_number=reg_no).first()
        if not stu:
            flash(f"Student registration number '{reg_no}' not found.", "danger")
            return redirect(url_for("admin.manage_faculty"))
        student_id = stu.id

    if not any([student_id, department, academic_year, semester]):
        flash("Specify at least a department, academic year, semester, or student reg no.", "warning")
        return redirect(url_for("admin.manage_faculty"))

    db.session.add(
        FacultyStudentAssignment(
            faculty_id=faculty.id,
            student_id=student_id,
            department=department,
            academic_year=academic_year,
            semester=semester,
            assigned_by_id=current_user.id,
        )
    )
    db.session.commit()
    record_audit_log(
        "faculty_scope_assigned",
        target_type="faculty",
        target_id=faculty.id,
        details={"department": department, "year": academic_year, "semester": semester, "student_id": student_id},
    )
    flash(f"Authorization scope added for {faculty.full_name}.", "success")
    return redirect(url_for("admin.manage_faculty"))


@admin_bp.route("/students")
@role_required("admin")
def manage_students():
    """Search/filter students, toggle account status, and manage authorized enrollment roster."""
    search = (request.args.get("search") or "").strip()
    dept = (request.args.get("department") or "").strip()
    year = (request.args.get("academic_year") or "").strip()

    q = StudentProfile.query.join(User, StudentProfile.user_id == User.id)
    if search:
        like_term = f"%{search}%"
        q = q.filter(
            or_(
                StudentProfile.registration_number.ilike(like_term),
                StudentProfile.full_name.ilike(like_term),
                User.email.ilike(like_term),
            )
        )
    if dept:
        q = q.filter(StudentProfile.department == dept)
    if year:
        q = q.filter(StudentProfile.academic_year == year)

    students = q.order_by(StudentProfile.registration_number.asc()).all()
    enrollments = StudentEnrollment.query.order_by(StudentEnrollment.registration_number.asc()).all()

    all_students = StudentProfile.query.all()
    departments = sorted({s.department for s in all_students} | {e.department for e in enrollments})
    years = sorted({s.academic_year for s in all_students} | {e.academic_year for e in enrollments})

    return render_template(
        "admin/students.html",
        students=students,
        enrollments=enrollments,
        departments=departments,
        years=years,
        filters={"search": search, "department": dept, "academic_year": year},
    )


@admin_bp.route("/students/<int:student_id>/status", methods=["POST"])
@role_required("admin")
def update_student_status(student_id: int):
    """Activate or suspend a student account."""
    student = StudentProfile.query.get_or_404(student_id)
    action = request.form.get("action", "")
    user = student.user

    if action == "suspend":
        user.status = "suspended"
        user.session_version += 1
        flash(f"Student {student.registration_number} suspended.", "warning")
    elif action == "activate":
        if user.password_hash:
            user.status = "active"
            flash(f"Student {student.registration_number} activated.", "success")
        else:
            flash("Student has not completed email verification and password setup yet.", "warning")

    db.session.commit()
    record_audit_log(f"student_status_{action}", target_type="student", target_id=student.id)
    return redirect(url_for("admin.manage_students"))


@admin_bp.route("/enrollments/add", methods=["POST"])
@role_required("admin")
def add_enrollment():
    """Add an authorized student registration number to the enrollment roster."""
    reg_no = (request.form.get("registration_number") or "").strip().upper()
    student_name = (request.form.get("student_name") or "").strip()
    email = (request.form.get("email") or "").strip().lower() or None
    department = (request.form.get("department") or "").strip()
    academic_year = (request.form.get("academic_year") or "").strip()
    semester = (request.form.get("semester") or "").strip()

    if not all([reg_no, student_name, department, academic_year, semester]):
        flash("All enrollment fields except optional email are required.", "danger")
        return redirect(url_for("admin.manage_students"))

    if StudentEnrollment.query.filter_by(registration_number=reg_no).first():
        flash(f"Registration number {reg_no} is already in the roster.", "warning")
        return redirect(url_for("admin.manage_students"))

    db.session.add(
        StudentEnrollment(
            registration_number=reg_no,
            student_name=student_name,
            email=email,
            department=department,
            academic_year=academic_year,
            semester=semester,
            is_active=True,
            created_by_id=current_user.id,
        )
    )
    db.session.commit()
    record_audit_log(
        "student_enrollment_added",
        target_type="student_enrollment",
        target_id=reg_no,
        details={"department": department},
    )
    flash(f"Added {reg_no} ({student_name}) to the authorized enrollment roster.", "success")
    return redirect(url_for("admin.manage_students"))


@admin_bp.route("/enrollments/<int:enrollment_id>/toggle", methods=["POST"])
@role_required("admin")
def toggle_enrollment(enrollment_id: int):
    """Enable or disable a student enrollment entry."""
    enr = StudentEnrollment.query.get_or_404(enrollment_id)
    enr.is_active = not enr.is_active
    db.session.commit()
    record_audit_log(
        "student_enrollment_toggled",
        target_type="student_enrollment",
        target_id=enr.registration_number,
        details={"is_active": enr.is_active},
    )
    flash(f"Enrollment {enr.registration_number} updated.", "info")
    return redirect(url_for("admin.manage_students"))


@admin_bp.route("/audit-logs")
@role_required("admin")
def audit_logs():
    """Inspect administrative and security audit logs."""
    action_filter = (request.args.get("action") or "").strip()
    q = AuditLog.query
    if action_filter:
        q = q.filter(AuditLog.action.ilike(f"%{action_filter}%"))
    logs = q.order_by(AuditLog.created_at.desc()).limit(150).all()
    return render_template("admin/audit_logs.html", logs=logs, action_filter=action_filter)
