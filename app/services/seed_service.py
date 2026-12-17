"""Administrative provisioning and sample student enrollment seeding helpers."""
from app.extensions import db
from app.models.user import StudentEnrollment, User
from app.services.security import hash_password, record_audit_log, validate_password_strength


def provision_main_admin(email: str, password: str, name: str = "Main Administrator") -> tuple[User, bool]:
    """Create or update the Main Admin user solely from environment-provided credentials."""
    clean_email = email.strip().lower()
    err = validate_password_strength(password)
    if err:
        raise ValueError(f"Admin password policy error: {err}")

    user = User.query.filter_by(email=clean_email, role="admin").first()
    created = False
    if not user:
        user = User(
            email=clean_email,
            password_hash=hash_password(password),
            role="admin",
            status="active",
            email_verified=True,
        )
        db.session.add(user)
        created = True
    else:
        user.password_hash = hash_password(password)
        user.status = "active"
        user.email_verified = True
        user.session_version += 1

    db.session.commit()
    record_audit_log(
        "main_admin_provisioned",
        target_type="user",
        target_id=user.id,
        details={"email": clean_email, "name": name, "created": created},
        actor_user_id=user.id,
    )
    return user, created


SAMPLE_ENROLLMENTS = [
    ("24CS101", "Aarav Sharma", "aarav.sharma@example.edu", "Computer Science", "2nd Year", "Semester 3"),
    ("24CS102", "Priya Nair", "priya.nair@example.edu", "Computer Science", "2nd Year", "Semester 3"),
    ("24CS103", "Rohan Verma", "rohan.verma@example.edu", "Computer Science", "2nd Year", "Semester 3"),
    ("24CS104", "Sneha Iyer", "sneha.iyer@example.edu", "Computer Science", "2nd Year", "Semester 4"),
    ("24IT201", "Karthik Reddy", "karthik.reddy@example.edu", "Information Technology", "2nd Year", "Semester 3"),
    ("24IT202", "Ananya Das", "ananya.das@example.edu", "Information Technology", "2nd Year", "Semester 4"),
    ("24AI301", "Vikram Joshi", "vikram.joshi@example.edu", "Artificial Intelligence", "3rd Year", "Semester 5"),
]


def seed_sample_enrollments() -> int:
    """Seed starter student roster rows idempotently so students can register in demos."""
    added = 0
    for reg_no, name, email, dept, year, sem in SAMPLE_ENROLLMENTS:
        if not StudentEnrollment.query.filter_by(registration_number=reg_no).first():
            db.session.add(
                StudentEnrollment(
                    registration_number=reg_no,
                    student_name=name,
                    email=email,
                    department=dept,
                    academic_year=year,
                    semester=sem,
                    is_active=True,
                )
            )
            added += 1
    if added:
        db.session.commit()
    return added
