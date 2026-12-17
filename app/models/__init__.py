"""Export all SQLAlchemy models so Alembic/Flask-Migrate detects every table."""
from app.models.user import (
    User,
    StudentProfile,
    FacultyProfile,
    FacultyRegistrationRequest,
    StudentEnrollment,
    EmailVerificationToken,
    PasswordResetToken,
    FacultyStudentAssignment,
)
from app.models.curriculum import (
    Module,
    Unit,
    Topic,
    TopicProgress,
    TopicActivity,
)
from app.models.assessment import (
    Question,
    QuestionOption,
    QuizAttempt,
    QuizAnswer,
)
from app.models.system import (
    StudentBackground,
    ProfileImage,
    AuditLog,
)

__all__ = [
    "User",
    "StudentProfile",
    "FacultyProfile",
    "FacultyRegistrationRequest",
    "StudentEnrollment",
    "EmailVerificationToken",
    "PasswordResetToken",
    "FacultyStudentAssignment",
    "Module",
    "Unit",
    "Topic",
    "TopicProgress",
    "TopicActivity",
    "Question",
    "QuestionOption",
    "QuizAttempt",
    "QuizAnswer",
    "StudentBackground",
    "ProfileImage",
    "AuditLog",
]
