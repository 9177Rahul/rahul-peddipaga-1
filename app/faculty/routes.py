"""Faculty dashboard, scoped student drill-down, and CSV/Excel report exports."""
import csv
from io import BytesIO, StringIO
from flask import Response, abort, render_template, request
from flask_login import current_user
from openpyxl import Workbook
from app.faculty import faculty_bp
from app.models.user import StudentProfile
from app.services.analytics_service import (
    get_faculty_dashboard_data,
    get_student_detail_for_faculty,
    is_faculty_authorized_for_student,
)
from app.services.security import record_audit_log, role_required


def _extract_filters() -> dict:
    return {
        "department": request.args.get("department", ""),
        "academic_year": request.args.get("academic_year", ""),
        "semester": request.args.get("semester", ""),
        "search": request.args.get("search", ""),
        "performance_level": request.args.get("performance_level", ""),
        "date_from": request.args.get("date_from", ""),
        "date_to": request.args.get("date_to", ""),
    }


@faculty_bp.route("/dashboard")
@role_required("faculty")
def dashboard():
    """Faculty analytics dashboard scoped strictly to authorized students."""
    faculty = current_user.faculty_profile
    if not faculty:
        abort(403)
    filters = _extract_filters()
    data = get_faculty_dashboard_data(faculty, filters)
    return render_template(
        "faculty/dashboard.html",
        faculty=faculty,
        data=data,
        filters=filters,
    )


@faculty_bp.route("/students/<reg_no>")
@role_required("faculty")
def student_detail(reg_no: str):
    """Detailed individual student performance view for authorized faculty."""
    faculty = current_user.faculty_profile
    if not faculty:
        abort(403)

    student = StudentProfile.query.filter_by(registration_number=reg_no.upper()).first_or_404()
    if not is_faculty_authorized_for_student(faculty, student.id):
        record_audit_log(
            "faculty_unauthorized_student_access",
            target_type="student",
            target_id=student.id,
            details={"registration_number": reg_no},
        )
        abort(403)

    detail = get_student_detail_for_faculty(student)
    return render_template(
        "faculty/student_detail.html",
        faculty=faculty,
        student=student,
        stats=detail,
    )


@faculty_bp.route("/export/csv")
@role_required("faculty")
def export_csv():
    """Export authorized filtered student performance summary as CSV."""
    faculty = current_user.faculty_profile
    if not faculty:
        abort(403)

    filters = _extract_filters()
    data = get_faculty_dashboard_data(faculty, filters)

    buf = StringIO()
    writer = csv.writer(buf)
    writer.writerow(
        [
            "Registration Number",
            "Student Name",
            "Email",
            "Department",
            "Academic Year",
            "Semester",
            "Topics Completed",
            "Total Topics",
            "Active Learning Time",
            "Quiz Attempts",
            "Average Marks (%)",
            "Last Active",
            "Performance Status",
        ]
    )
    for row in data["student_rows"]:
        writer.writerow(
            [
                row["registration_number"],
                row["full_name"],
                row["email"],
                row["department"],
                row["academic_year"],
                row["semester"],
                row["topics_completed"],
                row["total_topics"],
                row["active_time"],
                row["quiz_attempts"],
                row["avg_marks"],
                row["last_active"].strftime("%Y-%m-%d %H:%M UTC") if row["last_active"] else "Never",
                row["performance_status"],
            ]
        )

    record_audit_log("faculty_export_csv", details={"row_count": len(data["student_rows"])})
    return Response(
        buf.getvalue(),
        mimetype="text/csv",
        headers={"Content-Disposition": "attachment; filename=oopsverse_student_report.csv"},
    )


@faculty_bp.route("/export/xlsx")
@role_required("faculty")
def export_xlsx():
    """Export authorized filtered student performance summary as Excel (.xlsx)."""
    faculty = current_user.faculty_profile
    if not faculty:
        abort(403)

    filters = _extract_filters()
    data = get_faculty_dashboard_data(faculty, filters)

    wb = Workbook()
    ws = wb.active
    ws.title = "Student Performance"
    ws.append(
        [
            "Registration Number",
            "Student Name",
            "Email",
            "Department",
            "Academic Year",
            "Semester",
            "Topics Completed",
            "Total Topics",
            "Active Learning Time",
            "Quiz Attempts",
            "Average Marks (%)",
            "Last Active",
            "Performance Status",
        ]
    )
    for row in data["student_rows"]:
        ws.append(
            [
                row["registration_number"],
                row["full_name"],
                row["email"],
                row["department"],
                row["academic_year"],
                row["semester"],
                row["topics_completed"],
                row["total_topics"],
                row["active_time"],
                row["quiz_attempts"],
                row["avg_marks"],
                row["last_active"].strftime("%Y-%m-%d %H:%M UTC") if row["last_active"] else "Never",
                row["performance_status"],
            ]
        )

    out = BytesIO()
    wb.save(out)
    out.seek(0)
    record_audit_log("faculty_export_xlsx", details={"row_count": len(data["student_rows"])})
    return Response(
        out.getvalue(),
        mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": "attachment; filename=oopsverse_student_report.xlsx"},
    )
