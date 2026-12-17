"""Idempotent curriculum & question-bank seeder for all 5 Modules and 43 Java OOP Topics."""
from app.extensions import db
from app.models.assessment import Question, QuestionOption
from app.models.curriculum import Module, Topic, Unit
from app.services.curriculum_data_part1 import MODULES_DATA, TOPICS_PART_1
from app.services.curriculum_data_part2 import TOPICS_PART_2
from app.services.svg_diagrams import get_diagram_svg


def seed_full_curriculum() -> dict[str, int]:
    """Seed all 5 modules, units, 43 topics, SVG diagrams, and question bank idempotently."""
    mod_map: dict[int, Module] = {}
    unit_map: dict[tuple[int, str], Unit] = {}

    for m_data in MODULES_DATA:
        mod = Module.query.filter_by(number=m_data["number"]).first()
        if not mod:
            mod = Module(
                number=m_data["number"],
                slug=m_data["slug"],
                title=m_data["title"],
                description=m_data["description"],
                order_index=m_data["number"],
            )
            db.session.add(mod)
            db.session.flush()
        else:
            mod.slug = m_data["slug"]
            mod.title = m_data["title"]
            mod.description = m_data["description"]
        mod_map[m_data["number"]] = mod

        for u_idx, (u_title, u_desc) in enumerate(m_data["units"], start=1):
            unit = Unit.query.filter_by(module_id=mod.id, title=u_title).first()
            if not unit:
                unit = Unit(
                    module_id=mod.id,
                    title=u_title,
                    description=u_desc,
                    order_index=u_idx,
                )
                db.session.add(unit)
                db.session.flush()
            unit_map[(m_data["number"], u_title)] = unit

    all_topics = TOPICS_PART_1 + TOPICS_PART_2
    questions_created = 0

    for t_data in all_topics:
        mod = mod_map[t_data["module_number"]]
        unit = unit_map[(t_data["module_number"], t_data["unit_title"])]
        diagram_svg = get_diagram_svg(t_data["number"])

        topic = Topic.query.filter_by(number=t_data["number"]).first()
        if not topic:
            topic = Topic(
                module_id=mod.id,
                unit_id=unit.id,
                number=t_data["number"],
                slug=t_data["slug"],
                title=t_data["title"],
                order_index=t_data["number"],
                estimated_minutes=t_data["estimated_minutes"],
                story_text=t_data["story_text"],
                intro_text=t_data["intro_text"],
                explanation_json=t_data["explanation"],
                diagram_svg=diagram_svg,
                diagram_caption=t_data["diagram_caption"],
                example_code=t_data["example_code"],
                example_explanation_json=t_data["example_explanation"],
                example_output=t_data["example_output"],
                real_world_app=t_data["real_world_app"],
                practice_json=t_data["practice"],
                starter_code=t_data["starter_code"],
            )
            db.session.add(topic)
            db.session.flush()
        else:
            topic.module_id = mod.id
            topic.unit_id = unit.id
            topic.slug = t_data["slug"]
            topic.title = t_data["title"]
            topic.story_text = t_data["story_text"]
            topic.intro_text = t_data["intro_text"]
            topic.explanation_json = t_data["explanation"]
            topic.diagram_svg = diagram_svg
            topic.diagram_caption = t_data["diagram_caption"]
            topic.example_code = t_data["example_code"]
            topic.example_explanation_json = t_data["example_explanation"]
            topic.example_output = t_data["example_output"]
            topic.real_world_app = t_data["real_world_app"]
            topic.practice_json = t_data["practice"]
            topic.starter_code = t_data["starter_code"]

        if Question.query.filter_by(topic_id=topic.id).count() == 0:
            for q_type, diff, prompt, code_snip, expected, explanation, opts in t_data["questions"]:
                q = Question(
                    topic_id=topic.id,
                    question_type=q_type,
                    difficulty=diff,
                    prompt=prompt,
                    code_snippet=code_snip,
                    expected_output=expected,
                    explanation=explanation,
                    marks=2 if diff == "advanced" else 1,
                    is_active=True,
                )
                db.session.add(q)
                db.session.flush()
                questions_created += 1
                for o_idx, (opt_text, is_corr) in enumerate(opts):
                    db.session.add(
                        QuestionOption(
                            question_id=q.id,
                            label=chr(65 + o_idx),
                            option_text=opt_text,
                            is_correct=is_corr,
                            order_index=o_idx + 1,
                        )
                    )

    db.session.commit()
    return {
        "modules": Module.query.count(),
        "units": Unit.query.count(),
        "topics": Topic.query.count(),
        "questions": Question.query.count(),
        "questions_newly_created": questions_created,
    }
