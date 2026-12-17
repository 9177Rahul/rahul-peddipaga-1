"""Quiz question bank, options, student attempts, and submitted answers."""
from app.extensions import db
from app.models.user import utcnow


class Question(db.Model):
    """Topic-linked assessment question supporting 6 types and 3 difficulty levels."""

    __tablename__ = "questions"

    id = db.Column(db.Integer, primary_key=True)
    topic_id = db.Column(
        db.Integer, db.ForeignKey("topics.id", ondelete="CASCADE"), nullable=False, index=True
    )
    question_type = db.Column(
        db.String(30), nullable=False, index=True
    )  # mcq | true_false | output_prediction | code_correction | concept | practical_coding
    difficulty = db.Column(
        db.String(20), nullable=False, index=True
    )  # beginner | intermediate | advanced
    prompt = db.Column(db.Text, nullable=False)
    code_snippet = db.Column(db.Text, nullable=True)
    expected_output = db.Column(db.Text, nullable=True)
    explanation = db.Column(db.Text, nullable=False)
    marks = db.Column(db.Integer, nullable=False, default=1)
    is_active = db.Column(db.Boolean, nullable=False, default=True)
    created_at = db.Column(db.DateTime(timezone=True), nullable=False, default=utcnow)

    topic = db.relationship("Topic", back_populates="questions")
    options = db.relationship(
        "QuestionOption",
        back_populates="question",
        order_by="QuestionOption.order_index",
        cascade="all, delete-orphan",
    )


class QuestionOption(db.Model):
    """Answer choices for objective/multiple-choice/true-false questions."""

    __tablename__ = "question_options"

    id = db.Column(db.Integer, primary_key=True)
    question_id = db.Column(
        db.Integer, db.ForeignKey("questions.id", ondelete="CASCADE"), nullable=False, index=True
    )
    label = db.Column(db.String(10), nullable=False)
    option_text = db.Column(db.Text, nullable=False)
    is_correct = db.Column(db.Boolean, nullable=False, default=False)
    order_index = db.Column(db.Integer, nullable=False, default=0)

    question = db.relationship("Question", back_populates="options")


class QuizAttempt(db.Model):
    """Recorded quiz submission for a student."""

    __tablename__ = "quiz_attempts"

    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(
        db.Integer,
        db.ForeignKey("student_profiles.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    topic_id = db.Column(
        db.Integer, db.ForeignKey("topics.id", ondelete="SET NULL"), nullable=True, index=True
    )
    title = db.Column(db.String(200), nullable=False)
    total_questions = db.Column(db.Integer, nullable=False)
    correct_count = db.Column(db.Integer, nullable=False, default=0)
    incorrect_count = db.Column(db.Integer, nullable=False, default=0)
    score_obtained = db.Column(db.Float, nullable=False, default=0.0)
    max_score = db.Column(db.Float, nullable=False, default=0.0)
    percentage = db.Column(db.Float, nullable=False, default=0.0)
    started_at = db.Column(db.DateTime(timezone=True), nullable=False, default=utcnow)
    submitted_at = db.Column(db.DateTime(timezone=True), nullable=False, default=utcnow, index=True)

    student = db.relationship("StudentProfile", back_populates="quiz_attempts")
    topic = db.relationship("Topic")
    answers = db.relationship(
        "QuizAnswer", back_populates="attempt", cascade="all, delete-orphan"
    )


class QuizAnswer(db.Model):
    """Individual question response within a quiz attempt."""

    __tablename__ = "quiz_answers"

    id = db.Column(db.Integer, primary_key=True)
    attempt_id = db.Column(
        db.Integer,
        db.ForeignKey("quiz_attempts.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    question_id = db.Column(
        db.Integer, db.ForeignKey("questions.id", ondelete="CASCADE"), nullable=False, index=True
    )
    selected_option_id = db.Column(
        db.Integer, db.ForeignKey("question_options.id", ondelete="SET NULL"), nullable=True
    )
    submitted_text = db.Column(db.Text, nullable=True)
    is_correct = db.Column(db.Boolean, nullable=False, default=False)
    marks_awarded = db.Column(db.Float, nullable=False, default=0.0)
    answered_at = db.Column(db.DateTime(timezone=True), nullable=False, default=utcnow)

    attempt = db.relationship("QuizAttempt", back_populates="answers")
    question = db.relationship("Question")
    selected_option = db.relationship("QuestionOption")
