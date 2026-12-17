"""Transactional email service supporting Resend API, console output, and test outbox."""
from html import escape
import requests
from flask import current_app


def send_email(to_email: str, subject: str, html_body: str, text_body: str) -> tuple[bool, str]:
    """Send a transactional email via configured MAIL_BACKEND (resend | console | memory)."""
    backend = current_app.config.get("MAIL_BACKEND", "console")

    if backend == "memory":
        outbox = current_app.extensions.setdefault("outbox", [])
        outbox.append(
            {
                "to": to_email,
                "subject": subject,
                "html": html_body,
                "text": text_body,
            }
        )
        return True, "Queued in test memory outbox."

    if backend == "console":
        current_app.logger.info(
            "\n=== OOPsVerse DEV EMAIL ===\nTo: %s\nSubject: %s\n%s\n===========================",
            to_email,
            subject,
            text_body,
        )
        print(
            f"\n=== OOPsVerse DEV EMAIL ===\nTo: {to_email}\nSubject: {subject}\n{text_body}\n===========================",
            flush=True,
        )
        return True, "Logged email to console (MAIL_BACKEND=console)."

    if backend == "resend":
        api_key = current_app.config.get("RESEND_API_KEY", "")
        from_email = current_app.config.get("RESEND_FROM_EMAIL", "OOPsVerse <onboarding@resend.dev>")
        if not api_key:
            current_app.logger.error("RESEND_API_KEY is missing while MAIL_BACKEND=resend.")
            return False, "Email provider API key is not configured."

        try:
            resp = requests.post(
                "https://api.resend.com/emails",
                headers={
                    "Authorization": f"Bearer {api_key}",
                    "Content-Type": "application/json",
                },
                json={
                    "from": from_email,
                    "to": [to_email],
                    "subject": subject,
                    "html": html_body,
                    "text": text_body,
                },
                timeout=10,
            )
            if 200 <= resp.status_code < 300:
                return True, "Email sent via Resend."
            current_app.logger.error(
                "Resend API error %s: %s", resp.status_code, resp.text[:300]
            )
            return False, f"Resend returned status {resp.status_code}."
        except requests.RequestException as exc:
            current_app.logger.exception("Resend request failed: %s", exc)
            return False, "Unable to reach email provider."

    return False, f"Unsupported MAIL_BACKEND: {backend}"


def _wrap_email_html(title: str, greeting: str, body_html: str, cta_label: str, cta_url: str, footer_note: str) -> str:
    safe_title = escape(title)
    safe_greeting = escape(greeting)
    safe_cta = escape(cta_label)
    safe_url = escape(cta_url, quote=True)
    safe_footer = escape(footer_note)
    return f"""
    <div style="font-family: 'Segoe UI', Arial, sans-serif; background:#f4f7fb; padding:32px 16px;">
      <div style="max-width:580px; margin:0 auto; background:#ffffff; border-radius:12px; border:1px solid #e2e8f0; overflow:hidden;">
        <div style="background:linear-gradient(135deg,#1e3a8a,#2563eb); color:#ffffff; padding:24px 28px;">
          <h1 style="margin:0; font-size:22px; letter-spacing:0.4px;">OOPsVerse</h1>
          <p style="margin:6px 0 0; font-size:13px; opacity:0.9;">{safe_title}</p>
        </div>
        <div style="padding:28px; color:#1e293b; line-height:1.6;">
          <p style="margin-top:0;"><strong>{safe_greeting}</strong></p>
          {body_html}
          <p style="margin:26px 0;">
            <a href="{safe_url}" style="display:inline-block; background:#2563eb; color:#ffffff; text-decoration:none; padding:12px 22px; border-radius:8px; font-weight:600;">
              {safe_cta}
            </a>
          </p>
          <p style="font-size:12px; color:#64748b; word-break:break-all;">
            If the button does not work, copy and paste this link into your browser:<br>{safe_url}
          </p>
          <hr style="border:none; border-top:1px solid #e2e8f0; margin:24px 0;">
          <p style="font-size:12px; color:#64748b; margin-bottom:0;">{safe_footer}</p>
        </div>
      </div>
    </div>
    """


def send_student_verification_email(to_email: str, student_name: str, verify_url: str) -> tuple[bool, str]:
    """Send verification link to student so they can confirm email and set a password."""
    body_html = (
        "<p>Thank you for registering with <strong>OOPsVerse</strong>. "
        "Please verify your email address to activate your student account and create your password.</p>"
    )
    html = _wrap_email_html(
        "Verify Your Student Email",
        f"Hello {student_name},",
        body_html,
        "Verify Email & Set Password",
        verify_url,
        "This single-use link expires in 24 hours. If you did not register on OOPsVerse, ignore this email.",
    )
    text = (
        f"Hello {student_name},\n\n"
        f"Verify your OOPsVerse student email and create your password using this link:\n{verify_url}\n\n"
        "This single-use link expires in 24 hours."
    )
    return send_email(to_email, "OOPsVerse - Verify Your Student Account", html, text)


def send_password_reset_email(to_email: str, display_name: str, reset_url: str) -> tuple[bool, str]:
    """Send 15-minute single-use password reset link (never includes existing password)."""
    body_html = (
        "<p>We received a request to reset your OOPsVerse password. "
        "Click the button below to choose a new password. Your learning progress and marks remain preserved.</p>"
    )
    html = _wrap_email_html(
        "Password Reset Request",
        f"Hello {display_name},",
        body_html,
        "Reset Password",
        reset_url,
        "This link is single-use and expires in 15 minutes. If you did not request a reset, ignore this email.",
    )
    text = (
        f"Hello {display_name},\n\n"
        f"Reset your OOPsVerse password using this single-use link (valid for 15 minutes):\n{reset_url}\n\n"
        "If you did not request this, you can safely ignore this message."
    )
    return send_email(to_email, "OOPsVerse - Password Reset (15-Minute Link)", html, text)


def send_faculty_verification_email(to_email: str, full_name: str, verify_url: str) -> tuple[bool, str]:
    """Send email verification link for a new faculty registration request."""
    body_html = (
        "<p>We received your OOPsVerse faculty registration request. "
        "Please confirm your official email address first. After verification, the Main Admin will review your request.</p>"
    )
    html = _wrap_email_html(
        "Faculty Email Verification",
        f"Hello {full_name},",
        body_html,
        "Verify Official Email",
        verify_url,
        "This single-use link expires in 24 hours.",
    )
    text = (
        f"Hello {full_name},\n\n"
        f"Verify your official email for OOPsVerse faculty registration:\n{verify_url}\n\n"
        "After verification, your request will be queued for Main Admin approval."
    )
    return send_email(to_email, "OOPsVerse - Verify Your Faculty Request Email", html, text)


def send_faculty_approval_email(to_email: str, full_name: str, activate_url: str) -> tuple[bool, str]:
    """Notify approved faculty with a single-use link to set their password and activate."""
    body_html = (
        "<p>Good news! The OOPsVerse Main Administrator has <strong>approved</strong> your faculty account. "
        "Use the link below to set your password and access the Faculty Dashboard.</p>"
    )
    html = _wrap_email_html(
        "Faculty Account Approved",
        f"Hello {full_name},",
        body_html,
        "Activate Account & Set Password",
        activate_url,
        "This single-use activation link expires in 48 hours.",
    )
    text = (
        f"Hello {full_name},\n\n"
        f"Your OOPsVerse faculty account has been approved! Set your password and activate here:\n{activate_url}\n"
    )
    return send_email(to_email, "OOPsVerse - Faculty Account Approved", html, text)


def send_faculty_rejection_email(to_email: str, full_name: str, reason: str = "") -> tuple[bool, str]:
    """Notify applicant when a faculty registration request is rejected."""
    note_html = f"<p><strong>Reviewer Note:</strong> {escape(reason)}</p>" if reason else ""
    body_html = (
        "<p>Your recent OOPsVerse faculty registration request could not be approved at this time.</p>"
        f"{note_html}"
        "<p>Please contact your institution's Main Administrator if you believe this was in error.</p>"
    )
    html = f"""
    <div style="font-family: 'Segoe UI', Arial, sans-serif; padding:24px; color:#1e293b;">
      <h2>OOPsVerse Faculty Request Update</h2>
      <p>Hello {escape(full_name)},</p>
      {body_html}
    </div>
    """
    text = (
        f"Hello {full_name},\n\n"
        "Your recent OOPsVerse faculty registration request was not approved.\n"
        + (f"Reviewer Note: {reason}\n" if reason else "")
    )
    return send_email(to_email, "OOPsVerse - Faculty Registration Update", html, text)
