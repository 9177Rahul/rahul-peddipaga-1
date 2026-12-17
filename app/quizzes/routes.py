"""Topic quizzes, randomized question delivery, automatic grading, and isolated quiz history."""
from datetime import datetime, timezone
import random
import re
from flask import abort, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required
from app.extensions import db
from app.models.assessment import Question, QuestionOption, QuizAnswer, QuizAttempt
from app.models.curriculum import Module, Topic, TopicActivity
from app.services.analytics_service import is_faculty_authorized_for_student
from app.services.security import role_required
from app.quizzes import quizzes_bp


def _normalize_text_answer(text: str) -> str:
    return re.sub(r"\s+", " ", (text or "").strip().lower())


def _evaluate_text_question(question: Question, submitted_text: str) -> bool:
    """Evaluate output_prediction, code_correction, concept, or practical_coding responses."""
    expected = (question.expected_output or "").strip()
    if not expected:
        return False
    norm_sub = _normalize_text_answer(submitted_text)
    if not norm_sub:
        return False

    # Support pipe-delimited acceptable keyword/output alternatives if present
    alternatives = [alt.strip() for alt in expected.split("||") if alt.strip()]
    for alt in alternatives:
        if alt.startswith("KEYWORDS:"):
            keywords = [k.strip().lower() for k in alt[9:].split(",") if k.strip()]
            if keywords and all(kw in norm_sub for kw in keywords):
                return True
        else:
            if _normalize_text_answer(alt) == norm_sub:
                return True
    return False


@quizzes_bp.route("/")
@role_required("student")
def quiz_hub():
    """Quiz center showing all topics and the student's personal attempt history."""
    student = current_user.student_profile
    modules = Module.query.order_by(Module.order_index).all()
    attempts = (
        QuizAttempt.query.filter_by(student_id=student.id)
        .order_by(QuizAttempt.submitted_at.desc())
        .all()
    )
    return render_template("quizzes/hub.html", modules=modules, attempts=attempts)


@quizzes_bp.route("/topic/<slug>", methods=["GET", "POST"])
@role_required("student")
def take_topic_quiz(slug: str):
    """Render randomized topic quiz and evaluate submission server-side."""
    topic = Topic.query.filter_by(slug=slug).first_or_404()
    student = current_user.student_profile

    if request.method == "POST":
        question_ids_raw = request.form.getlist("question_ids")
        if not question_ids_raw:
            flash("No quiz questions were submitted.", "warning")
            return redirect(url_for("quizzes.take_topic_quiz", slug=slug))

        try:
            q_ids = [int(qid) for qid in question_ids_raw]
        except ValueError:
            abort(400)

        questions = Question.query.filter(
            Question.id.in_(q_ids), Question.topic_id == topic.id, Question.is_active.is_(True)
        ).all()
        if not questions:
            flash("Invalid quiz submission.", "danger")
            return redirect(url_for("quizzes.take_topic_quiz", slug=slug))

        now = datetime.now(timezone.utc)
        attempt = QuizAttempt(
            student_id=student.id,
            topic_id=topic.id,
            title=f"Topic {topic.number}: {topic.title}",
            total_questions=len(questions),
            started_at=now,
            submitted_at=now,
        )
        db.session.add(attempt)
        db.session.flush()

        correct_count = 0
        incorrect_count = 0
        score_obtained = 0.0
        max_score = 0.0

        for q in questions:
            max_score += float(q.marks)
            field_name = f"answer_{q.id}"
            selected_option_id = None
            submitted_text = None
            is_correct = False

            if q.options:
                raw_opt = request.form.get(field_name)
                if raw_opt:
                    try:
                        opt_id = int(raw_opt)
                        opt = QuestionOption.query.filter_by(id=opt_id, question_id=q.id).first()
                        if opt:
                            selected_option_id = opt.id
                            is_correct = bool(opt.is_correct)
                    except ValueError:
                        pass
            else:
                submitted_text = (request.form.get(field_name) or "").strip()
                is_correct = _evaluate_text_question(q, submitted_text)

            marks_awarded = float(q.marks) if is_correct else 0.0
            if is_correct:
                correct_count += 1
                score_obtained += marks_awarded
            else:
                incorrect_count += 1

            db.session.add(
                QuizAnswer(
                    attempt_id=attempt.id,
                    question_id=q.id,
                    selected_option_id=selected_option_id,
                    submitted_text=submitted_text,
                    is_correct=is_correct,
                    marks_awarded=marks_awarded,
                    answered_at=now,
                )
            )

        attempt.correct_count = correct_count
        attempt.incorrect_count = incorrect_count
        attempt.score_obtained = score_obtained
        attempt.max_score = max_score
        attempt.percentage = round((score_obtained / max_score) * 100, 1) if max_score else 0.0

        db.session.add(
            TopicActivity(
                student_id=student.id,
                topic_id=topic.id,
                activity_type="quiz_attempt",
                metadata_json={
                    "attempt_id": attempt.id,
                    "percentage": attempt.percentage,
                    "score": score_obtained,
                    "max_score": max_score,
                },
            )
        )
        db.session.commit()
        flash(
            f"Quiz submitted! You scored {score_obtained:.0f}/{max_score:.0f} ({attempt.percentage}%).",
            "success" if attempt.percentage >= 60 else "info",
        )
        return redirect(url_for("quizzes.view_attempt", attempt_id=attempt.id))

    difficulty = (request.args.get("difficulty") or "").strip().lower()
    q_query = Question.query.filter_by(topic_id=topic.id, is_active=True)
    if difficulty in {"beginner", "intermediate", "advanced"}:
        q_query = q_query.filter_by(difficulty=difficulty)

    questions = q_query.all()
    random.shuffle(questions)
    questions = questions[:8]

    randomized_items = []
    for q in questions:
        opts = list(q.options)
        if q.question_type != "true_false":
            random.shuffle(opts)
        randomized_items.append({"question": q, "options": opts})

    return render_template(
        "quizzes/take_quiz.html",
        topic=topic,
        items=randomized_items,
        difficulty=difficulty,
    )


@quizzes_bp.route("/attempt/<int:attempt_id>")
@login_required
def view_attempt(attempt_id: int):
    """View detailed quiz evaluation; strictly enforce student/faculty/admin ownership."""
    attempt = QuizAttempt.query.get_or_404(attempt_id)

    if current_user.role == "student":
        if not current_user.student_profile or attempt.student_id != current_user.student_profile.id:
            abort(403)
    elif current_user.role == "faculty":
        if not current_user.faculty_profile or not is_faculty_authorized_for_student(
            current_user.faculty_profile, attempt.student_id
        ):
            abort(403)
    elif current_user.role != "admin":
        abort(403)

    return render_template("quizzes/attempt_result.html", attempt=attempt)
