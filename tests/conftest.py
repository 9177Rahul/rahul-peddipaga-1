"""Shared pytest fixtures for OOPsVerse automated test suite."""
import re
import pytest
from app import create_app
from app.extensions import db
from app.models.user import (
    FacultyProfile,
    FacultyStudentAssignment,
    StudentEnrollment,
    StudentProfile,
    User,
)
from app.services.curriculum_seed import seed_full_curriculum
from app.services.security import hash_password


@pytest.fixture
def app(tmp_path):
    """Create a fresh isolated Flask test app with in-memory SQLite and temp local storage."""
    application = create_app("testing")
    application.config["LOCAL_STORAGE_DIR"] = str(tmp_path / "storage")

    with application.app_context():
        db.create_all()
        seed_full_curriculum()

        # Seed two authorized enrollments
        db.session.add_all(
            [
                StudentEnrollment(
                    registration_number="24CS101",
                    student_name="Aarav Sharma",
                    department="Computer Science",
                    academic_year="2nd Year",
                    semester="Semester 3",
                    is_active=True,
                ),
                StudentEnrollment(
                    registration_number="24CS102",
                    student_name="Priya Nair",
                    department="Computer Science",
                    academic_year="2nd Year",
                    semester="Semester 3",
                    is_active=True,
                ),
                StudentEnrollment(
                    registration_number="24IT201",
                    student_name="Karthik Reddy",
                    department="Information Technology",
                    academic_year="2nd Year",
                    semester="Semester 3",
                    is_active=True,
                ),
            ]
        )

        # Provision Main Admin
        admin_user = User(
            email="admin@test.edu",
            password_hash=hash_password("AdminPass!123"),
            role="admin",
            status="active",
            email_verified=True,
        )
        db.session.add(admin_user)
        db.session.commit()

    yield application

    with application.app_context():
        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()


def extract_first_url(text: str, path_prefix: str) -> str:
    """Extract the first matching URL path from an email body in test outbox."""
    match = re.search(rf"https?://[^/\s]+({re.escape(path_prefix)}[^\s<\"']+)", text)
    if match:
        return match.group(1)
    match2 = re.search(rf"({re.escape(path_prefix)}[^\s<\"']+)", text)
    assert match2, f"Expected URL starting with {path_prefix} in:\n{text}"
    return match2.group(1)


def create_active_student(app, reg_no: str, email: str, dept: str = "Computer Science", password: str = "Student!123") -> StudentProfile:
    with app.app_context():
        user = User(
            email=email,
            password_hash=hash_password(password),
            role="student",
            status="active",
            email_verified=True,
        )
        db.session.add(user)
        db.session.flush()
        stu = StudentProfile(
            user_id=user.id,
            registration_number=reg_no,
            full_name=f"Student {reg_no}",
            department=dept,
            academic_year="2nd Year",
            semester="Semester 3",
        )
        db.session.add(stu)
        db.session.commit()
        return db.session.get(StudentProfile, stu.id)


def create_active_faculty(app, email: str, dept: str = "Computer Science", password: str = "Faculty!123") -> FacultyProfile:
    with app.app_context():
        user = User(
            email=email,
            password_hash=hash_password(password),
            role="faculty",
            status="active",
            email_verified=True,
        )
        db.session.add(user)
        db.session.flush()
        fac = FacultyProfile(
            user_id=user.id,
            employee_id=f"EMP-{user.id}",
            full_name="Dr. Faculty",
            department=dept,
            designation="Professor",
            contact_info="Ext 101",
        )
        db.session.add(fac)
        db.session.flush()
        db.session.add(FacultyStudentAssignment(faculty_id=fac.id, department=dept))
        db.session.commit()
        return db.session.get(FacultyProfile, fac.id)
