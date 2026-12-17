"""Curriculum structure, lesson content, progress, and active learning activity models."""
from app.extensions import db
from app.models.user import utcnow


class Module(db.Model):
    """Top-level Java OOP syllabus module (5 core modules)."""

    __tablename__ = "modules"

    id = db.Column(db.Integer, primary_key=True)
    number = db.Column(db.Integer, unique=True, nullable=False)
    slug = db.Column(db.String(100), unique=True, nullable=False, index=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=False)
    order_index = db.Column(db.Integer, nullable=False, index=True)

    units = db.relationship(
        "Unit",
        back_populates="module",
        order_by="Unit.order_index",
        cascade="all, delete-orphan",
    )
    topics = db.relationship(
        "Topic",
        back_populates="module",
        order_by="Topic.order_index",
        cascade="all, delete-orphan",
    )


class Unit(db.Model):
    """Sub-unit grouping topics within a module."""

    __tablename__ = "units"

    id = db.Column(db.Integer, primary_key=True)
    module_id = db.Column(
        db.Integer, db.ForeignKey("modules.id", ondelete="CASCADE"), nullable=False, index=True
    )
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=True)
    order_index = db.Column(db.Integer, nullable=False, index=True)

    module = db.relationship("Module", back_populates="units")
    topics = db.relationship(
        "Topic",
        back_populates="unit",
        order_by="Topic.order_index",
        cascade="all, delete-orphan",
    )


class Topic(db.Model):
    """Dedicated Java OOP lesson page with story, explanation, diagram, Java code, and practice."""

    __tablename__ = "topics"

    id = db.Column(db.Integer, primary_key=True)
    module_id = db.Column(
        db.Integer, db.ForeignKey("modules.id", ondelete="CASCADE"), nullable=False, index=True
    )
    unit_id = db.Column(
        db.Integer, db.ForeignKey("units.id", ondelete="CASCADE"), nullable=False, index=True
    )
    number = db.Column(db.Integer, unique=True, nullable=False)
    slug = db.Column(db.String(120), unique=True, nullable=False, index=True)
    title = db.Column(db.String(220), nullable=False)
    order_index = db.Column(db.Integer, nullable=False, index=True)
    estimated_minutes = db.Column(db.Integer, nullable=False, default=15)

    # Section A: Real-world story
    story_text = db.Column(db.Text, nullable=False)
    # Section B: Introduction
    intro_text = db.Column(db.Text, nullable=False)
    # Section C: Detailed explanation structured dict
    explanation_json = db.Column(db.JSON, nullable=False)
    # Section D: Graphical representation (concept-specific inline SVG + caption)
    diagram_svg = db.Column(db.Text, nullable=False)
    diagram_caption = db.Column(db.String(300), nullable=False)
    # Section E: Java practical example
    example_code = db.Column(db.Text, nullable=False)
    example_explanation_json = db.Column(db.JSON, nullable=False)
    example_output = db.Column(db.Text, nullable=False)
    real_world_app = db.Column(db.Text, nullable=False)
    # Section F: Practice questions (beginner, intermediate, advanced)
    practice_json = db.Column(db.JSON, nullable=False)
    # Section G: Integrated compiler starter code
    starter_code = db.Column(db.Text, nullable=False)

    module = db.relationship("Module", back_populates="topics")
    unit = db.relationship("Unit", back_populates="topics")
    progress_records = db.relationship(
        "TopicProgress", back_populates="topic", cascade="all, delete-orphan"
    )
    questions = db.relationship(
        "Question", back_populates="topic", cascade="all, delete-orphan"
    )


class TopicProgress(db.Model):
    """Per-student per-topic learning progress distinguishing visit vs active completion."""

    __tablename__ = "topic_progress"
    __table_args__ = (
        db.UniqueConstraint("student_id", "topic_id", name="uq_student_topic_progress"),
    )

    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(
        db.Integer,
        db.ForeignKey("student_profiles.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    topic_id = db.Column(
        db.Integer, db.ForeignKey("topics.id", ondelete="CASCADE"), nullable=False, index=True
    )
    status = db.Column(
        db.String(20), nullable=False, default="visited"
    )  # not_started | visited | in_progress | completed
    active_seconds = db.Column(db.Integer, nullable=False, default=0)
    visit_count = db.Column(db.Integer, nullable=False, default=0)
    first_visited_at = db.Column(db.DateTime(timezone=True), nullable=False, default=utcnow)
    last_visited_at = db.Column(db.DateTime(timezone=True), nullable=False, default=utcnow)
    completed_at = db.Column(db.DateTime(timezone=True), nullable=True)

    student = db.relationship("StudentProfile", back_populates="topic_progress")
    topic = db.relationship("Topic", back_populates="progress_records")


class TopicActivity(db.Model):
    """Fine-grained activity log for visits, active heartbeats, completions, and compiler runs."""

    __tablename__ = "topic_activity"

    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(
        db.Integer,
        db.ForeignKey("student_profiles.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    topic_id = db.Column(
        db.Integer, db.ForeignKey("topics.id", ondelete="CASCADE"), nullable=False, index=True
    )
    activity_type = db.Column(
        db.String(30), nullable=False, index=True
    )  # visit | heartbeat | complete | compiler_run | quiz_attempt
    duration_seconds = db.Column(db.Integer, nullable=False, default=0)
    metadata_json = db.Column(db.JSON, nullable=True)
    created_at = db.Column(db.DateTime(timezone=True), nullable=False, default=utcnow, index=True)

    student = db.relationship("StudentProfile", back_populates="topic_activities")
    topic = db.relationship("Topic")
