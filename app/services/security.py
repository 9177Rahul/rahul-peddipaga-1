"""Security helpers: Argon2 password hashing, single-use tokens, RBAC, and audit logging."""
from functools import wraps
import hashlib
import re
import secrets
from typing import Callable, Optional
from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError, VerificationError, InvalidHashError
from flask import abort, current_app, flash, redirect, request, url_for
from flask_login import current_user
from app.extensions import db
from app.models.system import AuditLog

_ph = PasswordHasher(time_cost=2, memory_cost=65536, parallelism=2)

PASSWORD_POLICY_REGEX = re.compile(
    r"^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[^A-Za-z0-9]).{8,128}$"
)


def hash_password(plain_password: str) -> str:
    """Hash a plaintext password using Argon2id."""
    return _ph.hash(plain_password)


def verify_password(password_hash: Optional[str], plain_password: str) -> bool:
    """Verify a plaintext password against a stored Argon2id hash."""
    if not password_hash or not plain_password:
        return False
    try:
        return _ph.verify(password_hash, plain_password)
    except (VerifyMismatchError, VerificationError, InvalidHashError):
        return False


def validate_password_strength(password: str) -> Optional[str]:
    """Return an error message if password fails complexity policy, else None."""
    if not password or len(password) < 8:
        return "Password must be at least 8 characters long."
    if len(password) > 128:
        return "Password must not exceed 128 characters."
    if not PASSWORD_POLICY_REGEX.match(password):
        return (
            "Password must include at least one uppercase letter, one lowercase letter, "
            "one digit, and one special character."
        )
    return None


def generate_token() -> tuple[str, str]:
    """Generate a (raw_urlsafe_token, sha256_hex_hash) pair for single-use links."""
    raw = secrets.token_urlsafe(32)
    return raw, hash_token(raw)


def hash_token(raw_token: str) -> str:
    """Hash a raw verification/reset token with SHA-256 before storing or querying."""
    return hashlib.sha256(raw_token.encode("utf-8")).hexdigest()


def role_required(*roles: str) -> Callable:
    """Enforce authentication and role-based access control on Flask routes."""

    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(*args, **kwargs):
            if not current_user.is_authenticated:
                flash("Please sign in to continue.", "warning")
                if "admin" in roles or "faculty" in roles:
                    return redirect(url_for("auth.staff_login", next=request.path))
                return redirect(url_for("auth.student_login", next=request.path))
            if current_user.status != "active":
                abort(403)
            if current_user.role not in roles:
                record_audit_log(
                    action="unauthorized_role_access",
                    target_type="route",
                    target_id=request.path,
                    details={"required_roles": list(roles), "actual_role": current_user.role},
                    actor_user_id=current_user.id,
                )
                abort(403)
            return func(*args, **kwargs)

        return wrapper

    return decorator


def get_client_ip() -> str:
    """Extract client IP respecting reverse-proxy X-Forwarded-For cleanly."""
    forwarded = request.headers.get("X-Forwarded-For", "")
    if forwarded:
        return forwarded.split(",")[0].strip()[:64]
    return (request.remote_addr or "unknown")[:64]


def record_audit_log(
    action: str,
    target_type: Optional[str] = None,
    target_id: Optional[str] = None,
    details: Optional[dict] = None,
    actor_user_id: Optional[int] = None,
    commit: bool = True,
) -> AuditLog:
    """Persist an immutable audit log entry for security/admin events."""
    uid = actor_user_id
    if uid is None and current_user and getattr(current_user, "is_authenticated", False):
        uid = current_user.id

    entry = AuditLog(
        actor_user_id=uid,
        action=action,
        target_type=target_type,
        target_id=str(target_id) if target_id is not None else None,
        details_json=details or {},
        ip_address=get_client_ip() if request else "cli",
        user_agent=(request.user_agent.string[:255] if request and request.user_agent else "cli"),
    )
    db.session.add(entry)
    if commit:
        try:
            db.session.commit()
        except Exception:
            db.session.rollback()
            current_app.logger.exception("Failed to commit audit log for action=%s", action)
    return entry
