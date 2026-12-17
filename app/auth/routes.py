"""Authentication routes for Students, Faculty, and Main Admin."""
from datetime import datetime, timedelta, timezone
from flask import current_app, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required, login_user, logout_user
from app.auth import auth_bp
from app.extensions import db, limiter
from app.models.user import (
    EmailVerificationToken,
    FacultyRegistrationRequest,
    PasswordResetToken,
    StudentEnrollment,
    StudentProfile,
    User,
)
from app.services.email_service import (
    send_faculty_verification_email,
    send_password_reset_email,
    send_student_verification_email,
)
from app.services.security import (
    generate_token,
    hash_password,
    hash_token,
    record_audit_log,
    validate_password_strength,
    verify_password,
)


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


def _ensure_aware(dt: datetime | None) -> datetime | None:
    if dt is None:
        return None
    if dt.tzinfo is None:
        return dt.replace(tzinfo=timezone.utc)
    return dt


def _external_url(endpoint: str, **values) -> str:
    base = current_app.config.get("APP_BASE_URL", "").rstrip("/")
    path = url_for(endpoint, _external=False, **values)
    if base:
        return f"{base}{path}"
    return url_for(endpoint, _external=True, **values)


@auth_bp.route("/student/register", methods=["GET", "POST"])
@limiter.limit("20 per hour")
def student_register():
    """Student self-registration validated against authorized student roster."""
    if current_user.is_authenticated:
        return redirect(url_for("main.dashboard_redirect"))

    if request.method == "POST":
        reg_no = (request.form.get("registration_number") or "").strip().upper()
        full_name = (request.form.get("full_name") or "").strip()
        email = (request.form.get("email") or "").strip().lower()
        department = (request.form.get("department") or "").strip()
        academic_year = (request.form.get("academic_year") or "").strip()
        semester = (request.form.get("semester") or "").strip()

        if not all([reg_no, full_name, email, department, academic_year, semester]):
            flash("All registration fields are required.", "danger")
            return render_template("auth/student_register.html", form_data=request.form), 400

        # 1. Validate against authorized student enrollment roster
        enrollment = StudentEnrollment.query.filter_by(
            registration_number=reg_no, is_active=True
        ).first()
        if not enrollment:
            flash(
                "Registration number is not in the authorized student roster. "
                "Contact your administrator to enroll your registration number.",
                "danger",
            )
            return render_template("auth/student_register.html", form_data=request.form), 400

        # 2. Prevent duplicate registration by registration number or email
        existing_profile = StudentProfile.query.filter_by(registration_number=reg_no).first()
        existing_user = User.query.filter_by(email=email).first()
        if existing_profile or existing_user:
            flash(
                "An account with this registration number or email address is already registered.",
                "danger",
            )
            return render_template("auth/student_register.html", form_data=request.form), 409

        # 3. Create pending student account & profile
        user = User(
            email=email,
            role="student",
            status="pending_verification",
            email_verified=False,
        )
        db.session.add(user)
        db.session.flush()

        profile = StudentProfile(
            user_id=user.id,
            registration_number=reg_no,
            full_name=full_name,
            department=department,
            academic_year=academic_year,
            semester=semester,
        )
        db.session.add(profile)

        raw_token, tok_hash = generate_token()
        vtoken = EmailVerificationToken(
            user_id=user.id,
            token_hash=tok_hash,
            purpose="student_verify",
            expires_at=_utcnow() + timedelta(hours=24),
        )
        db.session.add(vtoken)
        db.session.commit()

        verify_url = _external_url("auth.verify_email", raw_token=raw_token)
        sent, msg = send_student_verification_email(email, full_name, verify_url)
        record_audit_log(
            "student_registration_submitted",
            target_type="user",
            target_id=user.id,
            details={"registration_number": reg_no, "email_sent": sent},
            actor_user_id=user.id,
        )
        if not sent:
            flash(
                f"Account created, but email delivery failed ({msg}). Contact admin or check email config.",
                "warning",
            )
        else:
            flash(
                "Verification link sent! Check your email inbox to verify your address and create your password.",
                "success",
            )
        return redirect(url_for("auth.student_login"))

    return render_template("auth/student_register.html", form_data={})


@auth_bp.route("/verify-email/<raw_token>")
def verify_email(raw_token: str):
    """Consume single-use email verification token for student or faculty."""
    tok_hash = hash_token(raw_token)
    record = EmailVerificationToken.query.filter_by(token_hash=tok_hash).first()

    if not record or record.used_at is not None or _ensure_aware(record.expires_at) <= _utcnow():
        flash("This verification link is invalid or has expired.", "danger")
        return redirect(url_for("auth.student_login"))

    user = record.user
    now = _utcnow()

    if record.purpose == "student_verify":
        record.used_at = now
        user.email_verified = True
        # Issue a single-use password-setup token so the student sets their password next
        setup_raw, setup_hash = generate_token()
        setup_tok = EmailVerificationToken(
            user_id=user.id,
            token_hash=setup_hash,
            purpose="student_setup",
            expires_at=now + timedelta(hours=2),
        )
        db.session.add(setup_tok)
        db.session.commit()
        record_audit_log(
            "student_email_verified", target_type="user", target_id=user.id, actor_user_id=user.id
        )
        flash("Email verified! Now create a secure password for your account.", "success")
        return redirect(url_for("auth.create_password", raw_token=setup_raw))

    if record.purpose == "faculty_verify":
        record.used_at = now
        user.email_verified = True
        user.status = "pending_approval"
        req = FacultyRegistrationRequest.query.filter_by(user_id=user.id).first()
        if req:
            req.status = "pending_approval"
        db.session.commit()
        record_audit_log(
            "faculty_email_verified", target_type="user", target_id=user.id, actor_user_id=user.id
        )
        flash(
            "Official email verified! Your faculty request is now pending Main Admin approval.",
            "info",
        )
        return redirect(url_for("auth.staff_login"))

    if record.purpose in {"student_setup", "faculty_activate"}:
        return redirect(url_for("auth.create_password", raw_token=raw_token))

    flash("Invalid verification purpose.", "danger")
    return redirect(url_for("main.index"))


@auth_bp.route("/create-password/<raw_token>", methods=["GET", "POST"])
def create_password(raw_token: str):
    """Allow verified student or admin-approved faculty to set their initial password."""
    tok_hash = hash_token(raw_token)
    record = EmailVerificationToken.query.filter_by(token_hash=tok_hash).first()

    if (
        not record
        or record.used_at is not None
        or record.purpose not in {"student_setup", "faculty_activate"}
        or _ensure_aware(record.expires_at) <= _utcnow()
    ):
        flash("This activation link is invalid, already used, or expired.", "danger")
        return redirect(url_for("main.index"))

    user = record.user
    if request.method == "POST":
        password = request.form.get("password") or ""
        confirm = request.form.get("confirm_password") or ""
        if password != confirm:
            flash("Passwords do not match.", "danger")
            return render_template("auth/create_password.html", token=raw_token, user=user), 400

        err = validate_password_strength(password)
        if err:
            flash(err, "danger")
            return render_template("auth/create_password.html", token=raw_token, user=user), 400

        user.password_hash = hash_password(password)
        user.email_verified = True
        user.status = "active"
        user.session_version += 1
        record.used_at = _utcnow()
        db.session.commit()

        record_audit_log(
            "account_activated_password_set",
            target_type="user",
            target_id=user.id,
            actor_user_id=user.id,
        )
        flash("Password created and account activated! You may now sign in.", "success")
        if user.role == "student":
            return redirect(url_for("auth.student_login"))
        return redirect(url_for("auth.staff_login"))

    return render_template("auth/create_password.html", token=raw_token, user=user)


@auth_bp.route("/student/login", methods=["GET", "POST"])
@limiter.limit("12 per minute")
def student_login():
    """Student login using Registration Number and Password."""
    if current_user.is_authenticated:
        return redirect(url_for("main.dashboard_redirect"))

    if request.method == "POST":
        reg_no = (request.form.get("registration_number") or "").strip().upper()
        password = request.form.get("password") or ""

        profile = StudentProfile.query.filter_by(registration_number=reg_no).first()
        user = profile.user if profile else None

        if not user or user.role != "student":
            flash("Invalid registration number or password.", "danger")
            return render_template("auth/student_login.html", reg_no=reg_no), 401

        now = _utcnow()
        locked_until = _ensure_aware(user.locked_until)
        if locked_until and locked_until > now:
            flash("Account temporarily locked due to repeated failed logins. Try again later.", "danger")
            return render_template("auth/student_login.html", reg_no=reg_no), 429

        if user.status == "pending_verification":
            flash("Please verify your email address and create a password first.", "warning")
            return render_template("auth/student_login.html", reg_no=reg_no), 403

        if user.status != "active":
            flash("Your student account is currently inactive or suspended. Contact Admin.", "danger")
            return render_template("auth/student_login.html", reg_no=reg_no), 403

        if not verify_password(user.password_hash, password):
            user.failed_login_attempts += 1
            if user.failed_login_attempts >= 5:
                user.locked_until = now + timedelta(minutes=15)
            db.session.commit()
            record_audit_log(
                "student_login_failed",
                target_type="user",
                target_id=user.id,
                details={"registration_number": reg_no},
                actor_user_id=user.id,
            )
            flash("Invalid registration number or password.", "danger")
            return render_template("auth/student_login.html", reg_no=reg_no), 401

        user.failed_login_attempts = 0
        user.locked_until = None
        user.login_count += 1
        user.last_login_at = now
        db.session.commit()

        login_user(user, remember=False)
        record_audit_log("student_login_success", target_type="user", target_id=user.id, actor_user_id=user.id)
        next_page = request.args.get("next")
        if next_page and next_page.startswith("/"):
            return redirect(next_page)
        return redirect(url_for("students.dashboard"))

    return render_template("auth/student_login.html", reg_no="")


@auth_bp.route("/staff/login", methods=["GET", "POST"])
@limiter.limit("12 per minute")
def staff_login():
    """Faculty and Main Admin login using Email and Password."""
    if current_user.is_authenticated:
        return redirect(url_for("main.dashboard_redirect"))

    if request.method == "POST":
        email = (request.form.get("email") or "").strip().lower()
        password = request.form.get("password") or ""

        user = User.query.filter_by(email=email).first()
        if not user or user.role not in {"faculty", "admin"}:
            flash("Invalid credentials.", "danger")
            return render_template("auth/staff_login.html", email=email), 401

        now = _utcnow()
        locked_until = _ensure_aware(user.locked_until)
        if locked_until and locked_until > now:
            flash("Account temporarily locked due to repeated failed attempts.", "danger")
            return render_template("auth/staff_login.html", email=email), 429

        if user.status == "pending_verification":
            flash("Please verify your official email address first.", "warning")
            return render_template("auth/staff_login.html", email=email), 403
        if user.status == "pending_approval":
            flash("Your faculty account is awaiting Main Admin approval.", "info")
            return render_template("auth/staff_login.html", email=email), 403
        if user.status == "pending_activation":
            flash("Your request was approved! Check your email for the account activation link.", "info")
            return render_template("auth/staff_login.html", email=email), 403
        if user.status != "active":
            flash("This account is suspended or inactive.", "danger")
            return render_template("auth/staff_login.html", email=email), 403

        if not verify_password(user.password_hash, password):
            user.failed_login_attempts += 1
            if user.failed_login_attempts >= 5:
                user.locked_until = now + timedelta(minutes=15)
            db.session.commit()
            record_audit_log(
                "staff_login_failed",
                target_type="user",
                target_id=user.id,
                actor_user_id=user.id,
            )
            flash("Invalid credentials.", "danger")
            return render_template("auth/staff_login.html", email=email), 401

        user.failed_login_attempts = 0
        user.locked_until = None
        user.login_count += 1
        user.last_login_at = now
        db.session.commit()

        login_user(user, remember=False)
        record_audit_log(
            f"{user.role}_login_success",
            target_type="user",
            target_id=user.id,
            actor_user_id=user.id,
        )
        next_page = request.args.get("next")
        if next_page and next_page.startswith("/"):
            return redirect(next_page)
        if user.role == "admin":
            return redirect(url_for("admin.dashboard"))
        return redirect(url_for("faculty.dashboard"))

    return render_template("auth/staff_login.html", email="")


@auth_bp.route("/faculty/register", methods=["GET", "POST"])
@limiter.limit("10 per hour")
def faculty_register():
    """Faculty registration request (requires email verification + Main Admin approval)."""
    if current_user.is_authenticated:
        return redirect(url_for("main.dashboard_redirect"))

    if request.method == "POST":
        full_name = (request.form.get("full_name") or "").strip()
        official_email = (request.form.get("official_email") or "").strip().lower()
        department = (request.form.get("department") or "").strip()
        employee_id = (request.form.get("employee_id") or "").strip() or None
        designation = (request.form.get("designation") or "").strip()
        contact_info = (request.form.get("contact_info") or "").strip()

        if not all([full_name, official_email, department, designation, contact_info]):
            flash("Please complete all required faculty registration fields.", "danger")
            return render_template("auth/faculty_register.html", form_data=request.form), 400

        if User.query.filter_by(email=official_email).first():
            flash("An account or request with this official email already exists.", "danger")
            return render_template("auth/faculty_register.html", form_data=request.form), 409

        user = User(
            email=official_email,
            role="faculty",
            status="pending_verification",
            email_verified=False,
        )
        db.session.add(user)
        db.session.flush()

        req = FacultyRegistrationRequest(
            user_id=user.id,
            full_name=full_name,
            official_email=official_email,
            department=department,
            employee_id=employee_id,
            designation=designation,
            contact_info=contact_info,
            status="pending_email",
        )
        db.session.add(req)

        raw_token, tok_hash = generate_token()
        vtoken = EmailVerificationToken(
            user_id=user.id,
            token_hash=tok_hash,
            purpose="faculty_verify",
            expires_at=_utcnow() + timedelta(hours=24),
        )
        db.session.add(vtoken)
        db.session.commit()

        verify_url = _external_url("auth.verify_email", raw_token=raw_token)
        sent, _ = send_faculty_verification_email(official_email, full_name, verify_url)
        record_audit_log(
            "faculty_registration_requested",
            target_type="faculty_request",
            target_id=req.id,
            details={"department": department, "email_sent": sent},
            actor_user_id=user.id,
        )
        flash(
            "Faculty request submitted! Verify your official email first, then wait for Main Admin approval.",
            "success",
        )
        return redirect(url_for("auth.staff_login"))

    return render_template("auth/faculty_register.html", form_data={})


@auth_bp.route("/forgot-password", methods=["GET", "POST"])
@limiter.limit("6 per minute")
def forgot_password():
    """Send 15-minute single-use password reset link with generic non-enumerating response."""
    if request.method == "POST":
        email = (request.form.get("email") or "").strip().lower()
        generic_msg = (
            "If an active account is registered with that email address, "
            "a single-use password reset link (valid for 15 minutes) has been sent."
        )
        if email:
            user = User.query.filter_by(email=email, status="active").first()
            if user:
                # Invalidate any prior unused reset tokens for this user
                PasswordResetToken.query.filter_by(user_id=user.id, used_at=None).update(
                    {"used_at": _utcnow()}
                )
                raw_token, tok_hash = generate_token()
                reset_tok = PasswordResetToken(
                    user_id=user.id,
                    token_hash=tok_hash,
                    expires_at=_utcnow() + timedelta(minutes=15),
                )
                db.session.add(reset_tok)
                db.session.commit()

                reset_url = _external_url("auth.reset_password", raw_token=raw_token)
                send_password_reset_email(user.email, user.display_name, reset_url)
                record_audit_log(
                    "password_reset_requested",
                    target_type="user",
                    target_id=user.id,
                    actor_user_id=user.id,
                )
        flash(generic_msg, "info")
        return redirect(url_for("auth.forgot_password"))

    return render_template("auth/forgot_password.html")


@auth_bp.route("/reset-password/<raw_token>", methods=["GET", "POST"])
def reset_password(raw_token: str):
    """Consume 15-minute single-use password reset token and invalidate active sessions."""
    tok_hash = hash_token(raw_token)
    record = PasswordResetToken.query.filter_by(token_hash=tok_hash).first()

    if not record or record.used_at is not None or _ensure_aware(record.expires_at) <= _utcnow():
        flash("This password reset link is invalid, expired, or has already been used.", "danger")
        return redirect(url_for("auth.forgot_password"))

    user = record.user
    if request.method == "POST":
        password = request.form.get("password") or ""
        confirm = request.form.get("confirm_password") or ""
        if password != confirm:
            flash("Passwords do not match.", "danger")
            return render_template("auth/reset_password.html", token=raw_token), 400

        err = validate_password_strength(password)
        if err:
            flash(err, "danger")
            return render_template("auth/reset_password.html", token=raw_token), 400

        user.password_hash = hash_password(password)
        user.session_version += 1  # Invalidate all existing sessions across devices
        user.failed_login_attempts = 0
        user.locked_until = None
        record.used_at = _utcnow()
        db.session.commit()

        record_audit_log(
            "password_reset_completed",
            target_type="user",
            target_id=user.id,
            actor_user_id=user.id,
        )
        flash("Password updated and all prior sessions signed out. Please sign in.", "success")
        if user.role == "student":
            return redirect(url_for("auth.student_login"))
        return redirect(url_for("auth.staff_login"))

    return render_template("auth/reset_password.html", token=raw_token)


@auth_bp.route("/logout", methods=["POST"])
@login_required
def logout():
    """Sign out current user cleanly."""
    uid = current_user.id
    role = current_user.role
    record_audit_log("user_logout", target_type="user", target_id=uid, actor_user_id=uid)
    logout_user()
    flash("You have been signed out securely.", "info")
    if role in {"faculty", "admin"}:
        return redirect(url_for("auth.staff_login"))
    return redirect(url_for("auth.student_login"))
