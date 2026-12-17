"""PostgreSQL-backed analytics and scoped reporting services for Students, Faculty, and Admin."""
from datetime import datetime, timedelta, timezone
from sqlalchemy import and_, func, or_
from app.extensions import db
from app.models.assessment import QuizAnswer, QuizAttempt
from app.models.curriculum import Module, Topic, TopicActivity, TopicProgress
from app.models.user import (
    FacultyProfile,
    FacultyRegistrationRequest,
    FacultyStudentAssignment,
    StudentEnrollment,
    StudentProfile,
    User,
)


def format_duration(seconds: int) -> str:
    """Format active learning seconds into human-readable text."""
    seconds = max(0, int(seconds or 0))
    hours, rem = divmod(seconds, 3600)
    minutes, secs = divmod(rem, 60)
    if hours:
        return f"{hours}h {minutes}m"
    if minutes:
        return f"{minutes}m {secs}s"
    return f"{secs}s"


def get_student_dashboard_stats(student: StudentProfile) -> dict:
    """Compute real database-backed analytics for a single student."""
    total_topics = Topic.query.count()
    progress_rows = TopicProgress.query.filter_by(student_id=student.id).all()
    progress_by_topic = {row.topic_id: row for row in progress_rows}

    topics_visited = len(progress_rows)
    topics_completed = sum(1 for r in progress_rows if r.status == "completed")
    total_active_seconds = sum(r.active_seconds or 0 for r in progress_rows)

    attempts = (
        QuizAttempt.query.filter_by(student_id=student.id)
        .order_by(QuizAttempt.submitted_at.desc())
        .all()
    )
    quiz_attempts_count = len(attempts)
    avg_marks = (
        round(sum(a.percentage for a in attempts) / quiz_attempts_count, 1)
        if quiz_attempts_count
        else 0.0
    )
    total_correct = sum(a.correct_count for a in attempts)
    total_incorrect = sum(a.incorrect_count for a in attempts)

    overall_progress_pct = (
        round((topics_completed / total_topics) * 100, 1) if total_topics else 0.0
    )

    modules = Module.query.order_by(Module.order_index).all()
    module_breakdown = []
    for mod in modules:
        mod_topics = mod.topics
        mod_total = len(mod_topics)
        mod_visited = sum(1 for t in mod_topics if t.id in progress_by_topic)
        mod_completed = sum(
            1
            for t in mod_topics
            if t.id in progress_by_topic and progress_by_topic[t.id].status == "completed"
        )
        mod_pct = round((mod_completed / mod_total) * 100, 1) if mod_total else 0.0
        module_breakdown.append(
            {
                "id": mod.id,
                "number": mod.number,
                "title": mod.title,
                "total_topics": mod_total,
                "visited": mod_visited,
                "completed": mod_completed,
                "progress_pct": mod_pct,
            }
        )

    recent_activity = (
        TopicActivity.query.filter_by(student_id=student.id)
        .order_by(TopicActivity.created_at.desc())
        .limit(12)
        .all()
    )

    # Trend chart (chronological last 10 quiz attempts)
    trend_attempts = list(reversed(attempts[:10]))
    quiz_trend_labels = [
        a.submitted_at.strftime("%b %d") if a.submitted_at else f"Attempt {i+1}"
        for i, a in enumerate(trend_attempts)
    ]
    quiz_trend_scores = [round(a.percentage, 1) for a in trend_attempts]

    return {
        "total_topics": total_topics,
        "topics_visited": topics_visited,
        "topics_completed": topics_completed,
        "total_active_seconds": total_active_seconds,
        "formatted_active_time": format_duration(total_active_seconds),
        "quiz_attempts_count": quiz_attempts_count,
        "avg_marks": avg_marks,
        "total_correct": total_correct,
        "total_incorrect": total_incorrect,
        "overall_progress_pct": overall_progress_pct,
        "module_breakdown": module_breakdown,
        "recent_activity": recent_activity,
        "quiz_history": attempts,
        "quiz_trend_labels": quiz_trend_labels,
        "quiz_trend_scores": quiz_trend_scores,
        "progress_by_topic": progress_by_topic,
    }


def get_authorized_students_query(faculty: FacultyProfile):
    """Return a SQLAlchemy query of StudentProfile rows authorized for this faculty member."""
    assignments = FacultyStudentAssignment.query.filter_by(faculty_id=faculty.id).all()
    if not assignments:
        return StudentProfile.query.filter(StudentProfile.id == -1)

    conditions = []
    for assign in assignments:
        if assign.student_id is not None:
            conditions.append(StudentProfile.id == assign.student_id)
        else:
            scope_parts = []
            if assign.department:
                scope_parts.append(StudentProfile.department == assign.department)
            if assign.academic_year:
                scope_parts.append(StudentProfile.academic_year == assign.academic_year)
            if assign.semester:
                scope_parts.append(StudentProfile.semester == assign.semester)
            if scope_parts:
                conditions.append(and_(*scope_parts))
            else:
                # Explicit global assignment granted by Admin
                conditions.append(StudentProfile.id.isnot(None))

    return StudentProfile.query.join(User, StudentProfile.user_id == User.id).filter(or_(*conditions))


def is_faculty_authorized_for_student(faculty: FacultyProfile, student_id: int) -> bool:
    """Verify whether a faculty member is permitted to view a specific student's records."""
    return (
        get_authorized_students_query(faculty)
        .filter(StudentProfile.id == student_id)
        .first()
        is not None
    )


def _performance_label(avg_marks: float, attempts_count: int) -> str:
    if attempts_count == 0:
        return "Not Assessed"
    if avg_marks >= 80:
        return "Excellent"
    if avg_marks >= 50:
        return "On Track"
    return "Needs Support"


def get_faculty_dashboard_data(faculty: FacultyProfile, filters: dict) -> dict:
    """Compute scoped cohort analytics, filterable student table, and topic engagement."""
    query = get_authorized_students_query(faculty)

    dept = (filters.get("department") or "").strip()
    year = (filters.get("academic_year") or "").strip()
    sem = (filters.get("semester") or "").strip()
    search = (filters.get("search") or "").strip()
    perf_filter = (filters.get("performance_level") or "").strip()
    date_from_str = (filters.get("date_from") or "").strip()
    date_to_str = (filters.get("date_to") or "").strip()

    if dept:
        query = query.filter(StudentProfile.department == dept)
    if year:
        query = query.filter(StudentProfile.academic_year == year)
    if sem:
        query = query.filter(StudentProfile.semester == sem)
    if search:
        like_term = f"%{search}%"
        query = query.filter(
            or_(
                StudentProfile.registration_number.ilike(like_term),
                StudentProfile.full_name.ilike(like_term),
                User.email.ilike(like_term),
            )
        )

    students = query.order_by(StudentProfile.registration_number.asc()).all()
    student_ids = [s.id for s in students]

    date_from = None
    date_to = None
    if date_from_str:
        try:
            date_from = datetime.strptime(date_from_str, "%Y-%m-%d").replace(tzinfo=timezone.utc)
        except ValueError:
            date_from = None
    if date_to_str:
        try:
            date_to = (
                datetime.strptime(date_to_str, "%Y-%m-%d").replace(tzinfo=timezone.utc)
                + timedelta(days=1)
            )
        except ValueError:
            date_to = None

    total_topics = Topic.query.count()
    now_utc = datetime.now(timezone.utc)
    active_cutoff = now_utc - timedelta(days=14)

    student_rows = []
    total_topics_completed = 0
    all_student_avgs = []
    active_count = 0
    inactive_count = 0

    for stu in students:
        prog_q = TopicProgress.query.filter_by(student_id=stu.id)
        if date_from:
            prog_q = prog_q.filter(TopicProgress.last_visited_at >= date_from)
        if date_to:
            prog_q = prog_q.filter(TopicProgress.last_visited_at < date_to)
        progs = prog_q.all()
        completed_cnt = sum(1 for p in progs if p.status == "completed")
        active_secs = sum(p.active_seconds or 0 for p in progs)

        att_q = QuizAttempt.query.filter_by(student_id=stu.id)
        if date_from:
            att_q = att_q.filter(QuizAttempt.submitted_at >= date_from)
        if date_to:
            att_q = att_q.filter(QuizAttempt.submitted_at < date_to)
        atts = att_q.all()
        att_cnt = len(atts)
        avg_m = round(sum(a.percentage for a in atts) / att_cnt, 1) if att_cnt else 0.0
        status_label = _performance_label(avg_m, att_cnt)

        if perf_filter:
            if perf_filter == "excellent" and not (att_cnt > 0 and avg_m >= 80):
                continue
            if perf_filter == "on_track" and not (att_cnt > 0 and 50 <= avg_m < 80):
                continue
            if perf_filter == "needs_support" and not (att_cnt > 0 and avg_m < 50):
                continue
            if perf_filter == "not_assessed" and att_cnt != 0:
                continue

        last_login = stu.user.last_login_at
        if last_login and last_login.tzinfo is None:
            last_login = last_login.replace(tzinfo=timezone.utc)
        is_recently_active = bool(stu.user.status == "active" and last_login and last_login >= active_cutoff)
        if is_recently_active:
            active_count += 1
        else:
            inactive_count += 1

        total_topics_completed += completed_cnt
        if att_cnt > 0:
            all_student_avgs.append(avg_m)

        student_rows.append(
            {
                "id": stu.id,
                "registration_number": stu.registration_number,
                "full_name": stu.full_name,
                "email": stu.user.email,
                "department": stu.department,
                "academic_year": stu.academic_year,
                "semester": stu.semester,
                "topics_completed": completed_cnt,
                "total_topics": total_topics,
                "active_time": format_duration(active_secs),
                "quiz_attempts": att_cnt,
                "avg_marks": avg_m,
                "last_active": last_login,
                "performance_status": status_label,
                "account_status": stu.user.status,
            }
        )

    avg_quiz_marks = round(sum(all_student_avgs) / len(all_student_avgs), 1) if all_student_avgs else 0.0

    # Daily engagement stats over last 14 days
    daily_labels = []
    daily_counts = []
    for days_ago in range(13, -1, -1):
        day_start = (now_utc - timedelta(days=days_ago)).replace(
            hour=0, minute=0, second=0, microsecond=0
        )
        day_end = day_start + timedelta(days=1)
        daily_labels.append(day_start.strftime("%b %d"))
        if student_ids:
            cnt = (
                db.session.query(func.count(func.distinct(TopicActivity.student_id)))
                .filter(
                    TopicActivity.student_id.in_(student_ids),
                    TopicActivity.created_at >= day_start,
                    TopicActivity.created_at < day_end,
                )
                .scalar()
                or 0
            )
        else:
            cnt = 0
        daily_counts.append(cnt)

    # Topic-wise engagement & quiz performance
    topics = Topic.query.order_by(Topic.order_index).all()
    topic_stats = []
    for t in topics:
        if student_ids:
            visits = (
                TopicProgress.query.filter(
                    TopicProgress.student_id.in_(student_ids),
                    TopicProgress.topic_id == t.id,
                ).count()
            )
            completions = (
                TopicProgress.query.filter(
                    TopicProgress.student_id.in_(student_ids),
                    TopicProgress.topic_id == t.id,
                    TopicProgress.status == "completed",
                ).count()
            )
            t_atts = QuizAttempt.query.filter(
                QuizAttempt.student_id.in_(student_ids),
                QuizAttempt.topic_id == t.id,
            ).all()
            avg_t_score = round(sum(a.percentage for a in t_atts) / len(t_atts), 1) if t_atts else None
        else:
            visits = 0
            completions = 0
            avg_t_score = None

        topic_stats.append(
            {
                "id": t.id,
                "number": t.number,
                "title": t.title,
                "visits": visits,
                "completions": completions,
                "avg_score": avg_t_score,
            }
        )

    assessed_topics = [ts for ts in topic_stats if ts["avg_score"] is not None]
    weak_topics = sorted(assessed_topics, key=lambda x: x["avg_score"])[:5]
    strong_topics = sorted(assessed_topics, key=lambda x: x["avg_score"], reverse=True)[:5]

    # Available filter options from authorized pool
    all_auth = get_authorized_students_query(faculty).all()
    filter_options = {
        "departments": sorted({s.department for s in all_auth}),
        "years": sorted({s.academic_year for s in all_auth}),
        "semesters": sorted({s.semester for s in all_auth}),
    }

    return {
        "total_students": len(student_rows),
        "active_students": active_count,
        "inactive_students": inactive_count,
        "total_topics_completed": total_topics_completed,
        "avg_quiz_marks": avg_quiz_marks,
        "student_rows": student_rows,
        "daily_labels": daily_labels,
        "daily_counts": daily_counts,
        "topic_stats": topic_stats,
        "weak_topics": weak_topics,
        "strong_topics": strong_topics,
        "filter_options": filter_options,
    }


def get_student_detail_for_faculty(student: StudentProfile) -> dict:
    """Detailed individual student learning and quiz history for authorized faculty."""
    stats = get_student_dashboard_stats(student)
    topics = Topic.query.order_by(Topic.order_index).all()
    progress_map = stats["progress_by_topic"]

    topic_details = []
    for t in topics:
        prog = progress_map.get(t.id)
        t_atts = [a for a in stats["quiz_history"] if a.topic_id == t.id]
        best_score = max((a.percentage for a in t_atts), default=None)
        topic_details.append(
            {
                "number": t.number,
                "title": t.title,
                "module_title": t.module.title,
                "status": prog.status if prog else "not_started",
                "visit_count": prog.visit_count if prog else 0,
                "active_time": format_duration(prog.active_seconds if prog else 0),
                "completed_at": prog.completed_at if prog else None,
                "quiz_attempts": len(t_atts),
                "best_score": round(best_score, 1) if best_score is not None else None,
            }
        )

    stats["topic_details"] = topic_details
    return stats


def get_admin_platform_stats() -> dict:
    """Platform-wide telemetry for Main Admin Dashboard."""
    total_students = StudentProfile.query.count()
    total_faculty = FacultyProfile.query.count()
    active_accounts = User.query.filter_by(status="active").count()
    pending_faculty_requests = FacultyRegistrationRequest.query.filter(
        FacultyRegistrationRequest.status.in_(["pending_email", "pending_approval"])
    ).count()
    awaiting_approval_requests = FacultyRegistrationRequest.query.filter_by(
        status="pending_approval"
    ).count()
    total_enrollments = StudentEnrollment.query.filter_by(is_active=True).count()
    total_completions = TopicProgress.query.filter_by(status="completed").count()
    total_quiz_attempts = QuizAttempt.query.count()
    avg_platform_score = db.session.query(func.avg(QuizAttempt.percentage)).scalar()
    avg_platform_score = round(float(avg_platform_score), 1) if avg_platform_score is not None else 0.0

    return {
        "total_students": total_students,
        "total_faculty": total_faculty,
        "active_accounts": active_accounts,
        "pending_faculty_requests": pending_faculty_requests,
        "awaiting_approval_requests": awaiting_approval_requests,
        "total_enrollments": total_enrollments,
        "total_completions": total_completions,
        "total_quiz_attempts": total_quiz_attempts,
        "avg_platform_score": avg_platform_score,
    }
