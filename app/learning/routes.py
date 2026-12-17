"""Syllabus navigation, dedicated lesson pages, active-time tracking, and completion."""
from datetime import datetime, timezone
from flask import abort, flash, jsonify, redirect, render_template, request, url_for
from flask_login import current_user, login_required
from app.extensions import db
from app.learning import learning_bp
from app.models.curriculum import Module, Topic, TopicActivity, TopicProgress
from app.services.security import role_required


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


def _student_progress_map() -> dict[int, TopicProgress]:
    if current_user.is_authenticated and current_user.role == "student" and current_user.student_profile:
        rows = TopicProgress.query.filter_by(student_id=current_user.student_profile.id).all()
        return {r.topic_id: r for r in rows}
    return {}


@learning_bp.route("/")
@login_required
def syllabus():
    """Display the 5-module, 43-topic interactive Java OOP syllabus."""
    modules = Module.query.order_by(Module.order_index).all()
    progress_map = _student_progress_map()
    return render_template(
        "learning/syllabus.html",
        modules=modules,
        progress_map=progress_map,
    )


@learning_bp.route("/topic/<slug>")
@login_required
def topic_detail(slug: str):
    """Dedicated lesson page with story, explanation, SVG diagram, Java code, practice, and compiler."""
    topic = Topic.query.filter_by(slug=slug).first()
    if not topic:
        abort(404)

    modules = Module.query.order_by(Module.order_index).all()
    all_topics = Topic.query.order_by(Topic.order_index).all()
    idx = next((i for i, t in enumerate(all_topics) if t.id == topic.id), 0)
    prev_topic = all_topics[idx - 1] if idx > 0 else None
    next_topic = all_topics[idx + 1] if idx + 1 < len(all_topics) else None

    topic_prog = None
    if current_user.role == "student" and current_user.student_profile:
        student = current_user.student_profile
        now = _utcnow()
        topic_prog = TopicProgress.query.filter_by(
            student_id=student.id, topic_id=topic.id
        ).first()
        if not topic_prog:
            topic_prog = TopicProgress(
                student_id=student.id,
                topic_id=topic.id,
                status="visited",
                visit_count=1,
                first_visited_at=now,
                last_visited_at=now,
            )
            db.session.add(topic_prog)
        else:
            topic_prog.visit_count += 1
            topic_prog.last_visited_at = now
        db.session.add(
            TopicActivity(
                student_id=student.id,
                topic_id=topic.id,
                activity_type="visit",
                duration_seconds=0,
                metadata_json={"title": topic.title},
            )
        )
        db.session.commit()

    progress_map = _student_progress_map()
    return render_template(
        "learning/topic.html",
        topic=topic,
        modules=modules,
        prev_topic=prev_topic,
        next_topic=next_topic,
        topic_prog=topic_prog,
        progress_map=progress_map,
    )


@learning_bp.route("/topic/<slug>/heartbeat", methods=["POST"])
@role_required("student")
def topic_heartbeat(slug: str):
    """Record genuine active study time (ignores idle browser tabs; caps delta at 60s)."""
    topic = Topic.query.filter_by(slug=slug).first_or_404()
    student = current_user.student_profile
    payload = request.get_json(silent=True) or {}
    try:
        seconds = int(payload.get("seconds", 0))
    except (TypeError, ValueError):
        seconds = 0

    seconds = max(0, min(seconds, 60))
    if seconds == 0:
        return jsonify({"ok": True, "active_seconds": 0}), 200

    now = _utcnow()
    prog = TopicProgress.query.filter_by(student_id=student.id, topic_id=topic.id).first()
    if not prog:
        prog = TopicProgress(
            student_id=student.id,
            topic_id=topic.id,
            status="in_progress",
            visit_count=1,
            active_seconds=seconds,
            first_visited_at=now,
            last_visited_at=now,
        )
        db.session.add(prog)
    else:
        prog.active_seconds = (prog.active_seconds or 0) + seconds
        prog.last_visited_at = now
        if prog.status == "visited" and prog.active_seconds >= 20:
            prog.status = "in_progress"

    db.session.add(
        TopicActivity(
            student_id=student.id,
            topic_id=topic.id,
            activity_type="heartbeat",
            duration_seconds=seconds,
        )
    )
    db.session.commit()
    return jsonify({"ok": True, "active_seconds": prog.active_seconds, "status": prog.status}), 200


@learning_bp.route("/topic/<slug>/complete", methods=["POST"])
@role_required("student")
def mark_completed(slug: str):
    """Mark a syllabus topic as completed by the student."""
    topic = Topic.query.filter_by(slug=slug).first_or_404()
    student = current_user.student_profile
    now = _utcnow()

    prog = TopicProgress.query.filter_by(student_id=student.id, topic_id=topic.id).first()
    if not prog:
        prog = TopicProgress(
            student_id=student.id,
            topic_id=topic.id,
            status="completed",
            visit_count=1,
            first_visited_at=now,
            last_visited_at=now,
            completed_at=now,
        )
        db.session.add(prog)
    else:
        prog.status = "completed"
        prog.last_visited_at = now
        if not prog.completed_at:
            prog.completed_at = now

    db.session.add(
        TopicActivity(
            student_id=student.id,
            topic_id=topic.id,
            activity_type="complete",
            metadata_json={"title": topic.title},
        )
    )
    db.session.commit()

    if request.is_json:
        return jsonify({"ok": True, "status": "completed"}), 200
    flash(f"Topic {topic.number}: '{topic.title}' marked as completed!", "success")
    return redirect(url_for("learning.topic_detail", slug=slug))
