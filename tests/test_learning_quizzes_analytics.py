"""Tests for 43-topic syllabus, progress tracking, quizzes, marks, and student analytics."""
from app.models.assessment import Question, QuizAttempt
from app.models.curriculum import Module, Topic, TopicProgress
from tests.conftest import create_active_student


def test_curriculum_has_5_modules_and_43_topics(app):
    with app.app_context():
        assert Module.query.count() == 5
        topics = Topic.query.order_by(Topic.number).all()
        assert len(topics) == 43
        assert Question.query.count() >= 215
        for t in topics:
            assert t.story_text
            assert t.intro_text
            assert "<svg" in t.diagram_svg
            assert t.example_code
            assert t.starter_code


def test_topic_progress_heartbeat_completion_and_analytics(app, client):
    stu = create_active_student(app, "24CS101", "cs@test.edu")
    client.post("/auth/student/login", data={"registration_number": "24CS101", "password": "Student!123"})

    slug = "procedural-vs-object-oriented-programming"
    lesson_r = client.get(f"/learn/topic/{slug}")
    assert lesson_r.status_code == 200
    assert b"Real-World Story" in lesson_r.data
    assert b"Integrated Java Compiler" in lesson_r.data

    # Visiting records 'visited' (NOT completed)
    with app.app_context():
        prog = TopicProgress.query.filter_by(student_id=stu.id).first()
        assert prog is not None
        assert prog.status == "visited"
        assert prog.visit_count == 1

    # Heartbeat caps at 60s max per ping and accumulates active time
    hb_r = client.post(f"/learn/topic/{slug}/heartbeat", json={"seconds": 999})
    assert hb_r.status_code == 200
    assert hb_r.get_json()["active_seconds"] == 60

    # Mark completed
    comp_r = client.post(f"/learn/topic/{slug}/complete", follow_redirects=True)
    assert comp_r.status_code == 200
    with app.app_context():
        prog = TopicProgress.query.filter_by(student_id=stu.id).first()
        assert prog.status == "completed"
        assert prog.completed_at is not None

    # Student analytics reflects real DB counts
    ana_r = client.get("/student/analytics")
    assert ana_r.status_code == 200
    assert b"1m 0s" in ana_r.data


def test_quiz_submission_grading_and_cross_student_isolation(app, client):
    stu_a = create_active_student(app, "24CS101", "a@test.edu")
    create_active_student(app, "24CS102", "b@test.edu")

    slug = "core-principles-of-oop"
    client.post("/auth/student/login", data={"registration_number": "24CS101", "password": "Student!123"})

    with app.app_context():
        topic = Topic.query.filter_by(slug=slug).first()
        questions = Question.query.filter_by(topic_id=topic.id).all()
        post_data = {"question_ids": []}
        expected_max = 0
        for q in questions:
            post_data["question_ids"].append(str(q.id))
            expected_max += q.marks
            if q.options:
                correct_opt = next(o for o in q.options if o.is_correct)
                post_data[f"answer_{q.id}"] = str(correct_opt.id)
            else:
                if q.question_type == "output_prediction":
                    post_data[f"answer_{q.id}"] = "B"
                elif q.question_type == "concept":
                    post_data[f"answer_{q.id}"] = "encapsulation inheritance polymorphism abstraction"
                else:
                    post_data[f"answer_{q.id}"] = "extends"

    submit_r = client.post(f"/quizzes/topic/{slug}", data=post_data, follow_redirects=False)
    assert submit_r.status_code == 302
    result_url = submit_r.headers["Location"]

    with app.app_context():
        attempt = QuizAttempt.query.filter_by(student_id=stu_a.id).first()
        assert attempt is not None
        assert attempt.percentage == 100.0
        assert attempt.score_obtained == expected_max

    # Student A can view own result
    assert client.get(result_url).status_code == 200
    client.post("/auth/logout")

    # Student B CANNOT view Student A's quiz attempt
    client.post("/auth/student/login", data={"registration_number": "24CS102", "password": "Student!123"})
    assert client.get(result_url).status_code == 403
