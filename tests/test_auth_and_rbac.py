"""Tests for student/faculty auth flows, verification, password resets, and RBAC."""
from datetime import datetime, timedelta, timezone
from app.extensions import db
from app.models.user import PasswordResetToken, User
from tests.conftest import create_active_faculty, create_active_student, extract_first_url


def test_student_registration_verification_and_login(app, client):
    # Unlisted registration number must be rejected
    bad_resp = client.post(
        "/auth/student/register",
        data={
            "registration_number": "99XX999",
            "full_name": "Unknown Student",
            "email": "unknown@example.com",
            "department": "Computer Science",
            "academic_year": "2nd Year",
            "semester": "Semester 3",
        },
        follow_redirects=True,
    )
    assert bad_resp.status_code == 400
    assert b"not in the authorized student roster" in bad_resp.data

    # Valid registration from roster
    resp = client.post(
        "/auth/student/register",
        data={
            "registration_number": "24CS101",
            "full_name": "Aarav Sharma",
            "email": "aarav@example.com",
            "department": "Computer Science",
            "academic_year": "2nd Year",
            "semester": "Semester 3",
        },
        follow_redirects=True,
    )
    assert resp.status_code == 200
    outbox = app.extensions["outbox"]
    assert len(outbox) == 1
    verify_path = extract_first_url(outbox[0]["text"], "/auth/verify-email/")

    # Duplicate registration must be blocked
    dup_resp = client.post(
        "/auth/student/register",
        data={
            "registration_number": "24CS101",
            "full_name": "Aarav Duplicate",
            "email": "other@example.com",
            "department": "Computer Science",
            "academic_year": "2nd Year",
            "semester": "Semester 3",
        },
    )
    assert dup_resp.status_code == 409

    # Verify email -> redirects to create password
    v_resp = client.get(verify_path, follow_redirects=False)
    assert v_resp.status_code == 302
    setup_path = v_resp.headers["Location"]
    assert "/auth/create-password/" in setup_path

    # Set password and activate account
    p_resp = client.post(
        setup_path,
        data={"password": "StrongPass!99", "confirm_password": "StrongPass!99"},
        follow_redirects=True,
    )
    assert p_resp.status_code == 200
    assert b"account activated" in p_resp.data

    # Single-use link cannot be reused
    reuse_resp = client.get(setup_path, follow_redirects=True)
    assert b"invalid, already used, or expired" in reuse_resp.data

    # Invalid password login fails
    bad_login = client.post(
        "/auth/student/login",
        data={"registration_number": "24CS101", "password": "WrongPassword!1"},
    )
    assert bad_login.status_code == 401

    # Valid login succeeds and opens Student Dashboard
    good_login = client.post(
        "/auth/student/login",
        data={"registration_number": "24CS101", "password": "StrongPass!99"},
        follow_redirects=True,
    )
    assert good_login.status_code == 200
    assert b"Welcome back, Aarav Sharma" in good_login.data


def test_password_reset_single_use_expiry_and_session_invalidation(app, client):
    create_active_student(app, "24CS101", "aarav@example.com", password="OldPassword!1")

    # Log in first to establish an active session
    login_r = client.post(
        "/auth/student/login",
        data={"registration_number": "24CS101", "password": "OldPassword!1"},
    )
    assert login_r.status_code == 302
    assert client.get("/student/dashboard").status_code == 200

    # Generic response even for non-existent email
    unknown_r = client.post(
        "/auth/forgot-password",
        data={"email": "nobody@example.com"},
        follow_redirects=True,
    )
    assert unknown_r.status_code == 200
    assert b"If an active account is registered" in unknown_r.data
    assert len(app.extensions.get("outbox", [])) == 0

    # Real user receives reset email (existing password NOT included)
    reset_req = client.post(
        "/auth/forgot-password",
        data={"email": "aarav@example.com"},
        follow_redirects=True,
    )
    assert reset_req.status_code == 200
    mail = app.extensions["outbox"][0]
    assert "OldPassword!1" not in mail["text"]
    reset_path = extract_first_url(mail["text"], "/auth/reset-password/")

    # Complete reset -> increments session_version, invalidating existing session!
    done = client.post(
        reset_path,
        data={"password": "NewPassword!2", "confirm_password": "NewPassword!2"},
        follow_redirects=True,
    )
    assert done.status_code == 200
    assert b"all prior sessions signed out" in done.data

    # Prior session cookie is now rejected
    dash_after_reset = client.get("/student/dashboard", follow_redirects=False)
    assert dash_after_reset.status_code == 302

    # Expired token test
    client.post("/auth/forgot-password", data={"email": "aarav@example.com"})
    reset_path_2 = extract_first_url(app.extensions["outbox"][1]["text"], "/auth/reset-password/")
    with app.app_context():
        tok = PasswordResetToken.query.filter_by(used_at=None).first()
        tok.expires_at = datetime.now(timezone.utc) - timedelta(minutes=1)
        db.session.commit()
    exp_resp = client.get(reset_path_2, follow_redirects=True)
    assert b"invalid, expired" in exp_resp.data

    # Login with new password works and preserves student account
    ok_login = client.post(
        "/auth/student/login",
        data={"registration_number": "24CS101", "password": "NewPassword!2"},
        follow_redirects=True,
    )
    assert b"24CS101" in ok_login.data


def test_faculty_registration_approval_and_rbac(app, client):
    # 1. Faculty submits registration request
    reg_r = client.post(
        "/auth/faculty/register",
        data={
            "full_name": "Prof. Meera Rao",
            "official_email": "meera@college.edu",
            "department": "Computer Science",
            "employee_id": "FAC-42",
            "designation": "Associate Professor",
            "contact_info": "Room 304",
        },
        follow_redirects=True,
    )
    assert reg_r.status_code == 200
    verify_url = extract_first_url(app.extensions["outbox"][0]["text"], "/auth/verify-email/")

    # Cannot log in before verifying email or approval
    pre_login = client.post(
        "/auth/staff/login",
        data={"email": "meera@college.edu", "password": "AnyPassword!1"},
    )
    assert pre_login.status_code == 403

    # Verify official email -> pending_approval
    client.get(verify_url, follow_redirects=True)
    pending_login = client.post(
        "/auth/staff/login",
        data={"email": "meera@college.edu", "password": "AnyPassword!1"},
    )
    assert pending_login.status_code == 403
    assert b"awaiting Main Admin approval" in pending_login.data

    # 2. Main Admin logs in and approves request
    client.post(
        "/auth/staff/login",
        data={"email": "admin@test.edu", "password": "AdminPass!123"},
    )
    with app.app_context():
        from app.models.user import FacultyRegistrationRequest

        req_id = FacultyRegistrationRequest.query.filter_by(official_email="meera@college.edu").first().id

    app_r = client.post(f"/admin/faculty/request/{req_id}/approve", follow_redirects=True)
    assert app_r.status_code == 200
    assert b"approved" in app_r.data

    # Faculty receives activation link, logs out admin, activates account
    client.post("/auth/logout")
    activate_url = extract_first_url(app.extensions["outbox"][1]["text"], "/auth/create-password/")
    client.post(
        activate_url,
        data={"password": "FacultyPass!99", "confirm_password": "FacultyPass!99"},
    )

    # Faculty logs in -> sees Faculty Dashboard, NOT Admin Portal
    fac_login = client.post(
        "/auth/staff/login",
        data={"email": "meera@college.edu", "password": "FacultyPass!99"},
        follow_redirects=True,
    )
    assert fac_login.status_code == 200
    assert b"Faculty Analytics Dashboard" in fac_login.data
    assert client.get("/admin/dashboard").status_code == 403


def test_role_isolation_and_faculty_student_scope(app, client):
    cs_stu = create_active_student(app, "24CS101", "cs@test.edu", dept="Computer Science")
    it_stu = create_active_student(app, "24IT201", "it@test.edu", dept="Information Technology")
    create_active_faculty(app, "csprof@test.edu", dept="Computer Science")

    # Student cannot access faculty or admin portals
    client.post("/auth/student/login", data={"registration_number": "24CS101", "password": "Student!123"})
    assert client.get("/faculty/dashboard").status_code == 403
    assert client.get("/admin/dashboard").status_code == 403
    client.post("/auth/logout")

    # CS Faculty can access CS student, CANNOT access IT student
    client.post("/auth/staff/login", data={"email": "csprof@test.edu", "password": "Faculty!123"})
    assert client.get(f"/faculty/students/{cs_stu.registration_number}").status_code == 200
    assert client.get(f"/faculty/students/{it_stu.registration_number}").status_code == 403

    # Export CSV & XLSX work cleanly
    csv_r = client.get("/faculty/export/csv")
    assert csv_r.status_code == 200
    assert b"24CS101" in csv_r.data
    assert b"24IT201" not in csv_r.data

    xlsx_r = client.get("/faculty/export/xlsx")
    assert xlsx_r.status_code == 200
    assert "spreadsheetml" in xlsx_r.content_type
