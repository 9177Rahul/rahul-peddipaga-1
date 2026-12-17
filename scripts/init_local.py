"""One-step local development initializer for beginners."""
import os
from app import create_app
from app.extensions import db
from app.services.curriculum_seed import seed_full_curriculum
from app.services.seed_service import provision_main_admin, seed_sample_enrollments


def main():
    app = create_app("development")
    with app.app_context():
        db.create_all()
        counts = seed_full_curriculum()
        print(
            f"[OK] Seeded curriculum: {counts['modules']} modules, "
            f"{counts['units']} units, {counts['topics']} topics, {counts['questions']} questions."
        )

        if app.config.get("SEED_SAMPLE_ROSTER", True):
            added = seed_sample_enrollments()
            print(f"[OK] Sample student roster entries added: {added}")

        admin_email = (os.getenv("ADMIN_EMAIL") or app.config.get("ADMIN_EMAIL") or "").strip()
        admin_pw = os.getenv("ADMIN_PASSWORD") or app.config.get("ADMIN_PASSWORD") or ""
        if admin_email and admin_pw:
            user, created = provision_main_admin(admin_email, admin_pw)
            print(f"[OK] Main Admin {'created' if created else 'updated'}: {user.email}")
        else:
            print(
                "[INFO] ADMIN_EMAIL / ADMIN_PASSWORD not set in .env yet. "
                "Set them and run `flask init-admin` when ready."
            )


if __name__ == "__main__":
    main()
