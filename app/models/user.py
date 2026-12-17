"""User, profile, enrollment, token, and authorization assignment models."""
from datetime import datetime, timezone
from flask_login import UserMixin
from app.extensions import db


def utcnow() -> datetime:
    """Return timezone-aware UTC timestamp."""
    return datetime.now(timezone.utc)


class User(UserMixin, db.Model):
    """Core authenticated account shared across Student, Faculty, and Admin roles."""

    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(255), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=True)
    role = db.Column(db.String(20), nullable=False, index=True)  # student | faculty | admin
    status = db.Column(
        db.String(30),
        nullable=False,
        default="pending_verification",
        index=True,
    )  # pending_verification | pending_approval | pending_activation | active | suspended | rejected
    email_verified = db.Column(db.Boolean, nullable=False, default=False)
    failed_login_attempts = db.Column(db.Integer, nullable=False, default=0)
    locked_until = db.Column(db.DateTime(timezone=True), nullable=True)
    login_count = db.Column(db.Integer, nullable=False, default=0)
    last_login_at = db.Column(db.DateTime(timezone=True), nullable=True)
    session_version = db.Column(db.Integer, nullable=False, default=1)
    created_at = db.Column(db.DateTime(timezone=True), nullable=False, default=utcnow)
    updated_at = db.Column(
        db.DateTime(timezone=True), nullable=False, default=utcnow, onupdate=utcnow
    )

    student_profile = db.relationship(
        "StudentProfile", back_populates="user", uselist=False, cascade="all, delete-orphan"
    )
    faculty_profile = db.relationship(
        "FacultyProfile", back_populates="user", uselist=False, cascade="all, delete-orphan"
    )
    profile_image = db.relationship(
        "ProfileImage", back_populates="user", uselist=False, cascade="all, delete-orphan"
    )
    verification_tokens = db.relationship(
        "EmailVerificationToken", back_populates="user", cascade="all, delete-orphan"
    )
    password_reset_tokens = db.relationship(
        "PasswordResetToken", back_populates="user", cascade="all, delete-orphan"
    )

    def get_id(self) -> str:
        """Include session_version so password resets or suspensions invalidate old cookies."""
        return f"{self.id}:{self.session_version}"

    @property
    def is_active(self) -> bool:
        return self.status == "active"

    @property
    def display_name(self) -> str:
        if self.student_profile:
            return self.student_profile.full_name
        if self.faculty_profile:
            return self.faculty_profile.full_name
        return self.email.split("@")[0].title()


class StudentProfile(db.Model):
    """Student academic identity and learning ownership root."""

    __tablename__ = "student_profiles"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(
        db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False
    )
    registration_number = db.Column(db.String(64), unique=True, nullable=False, index=True)
    full_name = db.Column(db.String(150), nullable=False)
    department = db.Column(db.String(100), nullable=False, index=True)
    academic_year = db.Column(db.String(30), nullable=False, index=True)
    semester = db.Column(db.String(30), nullable=False, index=True)
    bio = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime(timezone=True), nullable=False, default=utcnow)
    updated_at = db.Column(
        db.DateTime(timezone=True), nullable=False, default=utcnow, onupdate=utcnow
    )

    user = db.relationship("User", back_populates="student_profile")
    background = db.relationship(
        "StudentBackground",
        back_populates="student",
        uselist=False,
        cascade="all, delete-orphan",
    )
    topic_progress = db.relationship(
        "TopicProgress", back_populates="student", cascade="all, delete-orphan"
    )
    topic_activities = db.relationship(
        "TopicActivity", back_populates="student", cascade="all, delete-orphan"
    )
    quiz_attempts = db.relationship(
        "QuizAttempt", back_populates="student", cascade="all, delete-orphan"
    )


class FacultyProfile(db.Model):
    """Approved faculty member details."""

    __tablename__ = "faculty_profiles"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(
        db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False
    )
    employee_id = db.Column(db.String(64), unique=True, nullable=True, index=True)
    full_name = db.Column(db.String(150), nullable=False)
    department = db.Column(db.String(100), nullable=False, index=True)
    designation = db.Column(db.String(100), nullable=False)
    contact_info = db.Column(db.String(150), nullable=False)
    created_at = db.Column(db.DateTime(timezone=True), nullable=False, default=utcnow)
    updated_at = db.Column(
        db.DateTime(timezone=True), nullable=False, default=utcnow, onupdate=utcnow
    )

    user = db.relationship("User", back_populates="faculty_profile")
    assignments = db.relationship(
        "FacultyStudentAssignment", back_populates="faculty", cascade="all, delete-orphan"
    )


class FacultyRegistrationRequest(db.Model):
    """Faculty registration request awaiting email verification and Main Admin review."""

    __tablename__ = "faculty_registration_requests"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(
        db.Integer, db.ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    full_name = db.Column(db.String(150), nullable=False)
    official_email = db.Column(db.String(255), nullable=False, index=True)
    department = db.Column(db.String(100), nullable=False)
    employee_id = db.Column(db.String(64), nullable=True)
    designation = db.Column(db.String(100), nullable=False)
    contact_info = db.Column(db.String(150), nullable=False)
    status = db.Column(
        db.String(30), nullable=False, default="pending_email", index=True
    )  # pending_email | pending_approval | approved | rejected
    reviewed_by_id = db.Column(
        db.Integer, db.ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    review_notes = db.Column(db.Text, nullable=True)
    reviewed_at = db.Column(db.DateTime(timezone=True), nullable=True)
    created_at = db.Column(db.DateTime(timezone=True), nullable=False, default=utcnow)

    user = db.relationship("User", foreign_keys=[user_id])
    reviewed_by = db.relationship("User", foreign_keys=[reviewed_by_id])


class StudentEnrollment(db.Model):
    """Admin-approved student enrollment roster used to validate registrations."""

    __tablename__ = "student_enrollments"

    id = db.Column(db.Integer, primary_key=True)
    registration_number = db.Column(db.String(64), unique=True, nullable=False, index=True)
    student_name = db.Column(db.String(150), nullable=False)
    email = db.Column(db.String(255), nullable=True)
    department = db.Column(db.String(100), nullable=False, index=True)
    academic_year = db.Column(db.String(30), nullable=False)
    semester = db.Column(db.String(30), nullable=False)
    is_active = db.Column(db.Boolean, nullable=False, default=True)
    created_by_id = db.Column(
        db.Integer, db.ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    created_at = db.Column(db.DateTime(timezone=True), nullable=False, default=utcnow)


class EmailVerificationToken(db.Model):
    """Single-use hashed token for email verification and faculty activation."""

    __tablename__ = "email_verification_tokens"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(
        db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    token_hash = db.Column(db.String(128), unique=True, nullable=False, index=True)
    purpose = db.Column(
        db.String(30), nullable=False
    )  # student_verify | faculty_verify | faculty_activate
    expires_at = db.Column(db.DateTime(timezone=True), nullable=False)
    used_at = db.Column(db.DateTime(timezone=True), nullable=True)
    created_at = db.Column(db.DateTime(timezone=True), nullable=False, default=utcnow)

    user = db.relationship("User", back_populates="verification_tokens")


class PasswordResetToken(db.Model):
    """Single-use, 15-minute hashed token for password resets."""

    __tablename__ = "password_reset_tokens"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(
        db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    token_hash = db.Column(db.String(128), unique=True, nullable=False, index=True)
    expires_at = db.Column(db.DateTime(timezone=True), nullable=False)
    used_at = db.Column(db.DateTime(timezone=True), nullable=True)
    created_at = db.Column(db.DateTime(timezone=True), nullable=False, default=utcnow)

    user = db.relationship("User", back_populates="password_reset_tokens")


class FacultyStudentAssignment(db.Model):
    """Scoped authorization mapping faculty to cohorts (dept/year/sem) or specific students."""

    __tablename__ = "faculty_student_assignments"

    id = db.Column(db.Integer, primary_key=True)
    faculty_id = db.Column(
        db.Integer,
        db.ForeignKey("faculty_profiles.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    student_id = db.Column(
        db.Integer,
        db.ForeignKey("student_profiles.id", ondelete="CASCADE"),
        nullable=True,
        index=True,
    )
    department = db.Column(db.String(100), nullable=True, index=True)
    academic_year = db.Column(db.String(30), nullable=True)
    semester = db.Column(db.String(30), nullable=True)
    assigned_by_id = db.Column(
        db.Integer, db.ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    created_at = db.Column(db.DateTime(timezone=True), nullable=False, default=utcnow)

    faculty = db.relationship("FacultyProfile", back_populates="assignments")
    student = db.relationship("StudentProfile")
