"""
Database initialization and seeding utilities
"""
import uuid
from app.database import SessionLocal
from app.database.migrations import run_migrations
from app.core.models import (
    Track, Module, Mission, Achievement, Scenario, EvaluationRubric,
    ContentVersion, Lesson, Quiz, QuizQuestion,
)
from app.core.seed_content import LESSONS
from datetime import datetime

def seed_lessons(db):
    """Seed lessons, published content and quizzes. Idempotent per lesson slug."""
    modules = {m.slug: m for m in db.query(Module).all()}
    for spec in LESSONS:
        if db.query(Lesson).filter_by(slug=spec["slug"]).first():
            continue
        module = modules[spec["module"]]
        english = spec["content"]["en"]
        lesson = Lesson(
            id=str(uuid.uuid4()), module_id=module.id, title=english["title"], slug=spec["slug"],
            order=spec["order"], is_active=True,
        )
        db.add(lesson)
        db.flush()
        for language, data in spec["content"].items():
            db.add(ContentVersion(
                id=str(uuid.uuid4()), lesson_id=lesson.id, version=1, language=language,
                title=data["title"],
                content={
                    "schema_version": 1,
                    "learning_objectives": data["objectives"],
                    "blocks": data["blocks"],
                },
                is_published=True, published_at=datetime.utcnow(),
            ))
            quiz = Quiz(
                id=str(uuid.uuid4()), lesson_id=lesson.id, title=data["quiz"]["title"],
                language=language, order=1,
            )
            db.add(quiz)
            db.flush()
            for i, q in enumerate(data["quiz"]["questions"], 1):
                db.add(QuizQuestion(
                    id=str(uuid.uuid4()), quiz_id=quiz.id, question_text=q["text"],
                    question_type=q.get("type", "multiple_choice"), options=q["options"],
                    correct_answer=str(q["answer"]), explanation=q["explanation"], order=i,
                ))
    db.commit()


def init_database():
    """Apply Alembic migrations, then seed basic data if the database is empty."""
    run_migrations()
    db = SessionLocal()
    
    try:
        # Check if data already exists
        if db.query(Track).count() > 0:
            print("Base data already seeded, skipping")
            seed_lessons(db)
            return
        
        # Create Tech Foundations track
        track = Track(
            id=str(uuid.uuid4()),
            name="Technology Foundations",
            description="Learn the fundamentals of computers, internet, web, applications, databases, and infrastructure",
            slug="tech-foundations",
            order=1,
            is_active=True
        )
        db.add(track)
        db.flush()
        
        # Create modules
        modules_data = [
            ("Computers", "CPU, RAM, Storage, OS", "computers"),
            ("Internet", "Networks, IP, DNS, TCP/IP", "internet"),
            ("Web", "HTTP, HTTPS, Requests, Responses", "web"),
            ("Applications", "Client, Server, API", "applications"),
            ("Databases", "SQL, NoSQL, Storage", "databases"),
            ("Infrastructure", "Servers, Cloud, Containers", "infrastructure"),
        ]
        
        modules = []
        for i, (name, desc, slug) in enumerate(modules_data, 1):
            module = Module(
                id=str(uuid.uuid4()),
                track_id=track.id,
                name=name,
                description=desc,
                slug=slug,
                order=i,
                is_active=True
            )
            modules.append(module)
            db.add(module)
        
        db.flush()
        
        # Create initial missions
        missions_data = [
            ("How the Internet Works", "Connect two computers over the internet", "how-internet-works", 100),
            ("Build Your First App", "Create a simple Client-Server-Database architecture", "build-first-app", 150),
            ("Handle the Traffic", "Support user growth with scaling and load balancing", "handle-traffic", 200),
            ("Make It Faster", "Improve performance with caching strategies", "make-it-faster", 180),
            ("Never Go Down", "Build reliability with redundancy and failover", "never-go-down", 220),
        ]
        
        for i, (title, desc, slug, xp) in enumerate(missions_data, 1):
            mission = Mission(
                id=str(uuid.uuid4()),
                module_id=modules[0].id,  # First module
                title=title,
                slug=slug,
                description=desc,
                order=i,
                xp_reward=xp,
                is_active=True
            )
            db.add(mission)
            
            # Add evaluation rubric
            rubric = EvaluationRubric(
                id=str(uuid.uuid4()),
                mission_id=mission.id,
                criteria={
                    "requirement_satisfaction": 0.25,
                    "performance": 0.20,
                    "reliability": 0.20,
                    "cost_and_complexity": 0.20,
                    "decision_justification": 0.15
                }
            )
            db.add(rubric)
        
        db.flush()
        
        # Create some basic achievements
        achievements_data = [
            ("First Steps", "Complete your first lesson", "first-steps.png"),
            ("Architecture Builder", "Create your first architecture diagram", "architect.png"),
            ("Simulator Pro", "Run your first simulation", "simulator.png"),
            ("XP Collector", "Earn 500 XP", "xp-collector.png"),
            ("Mentor's Favorite", "Reflect on 10 architecture decisions", "mentor.png"),
        ]
        
        for name, desc, icon in achievements_data:
            achievement = Achievement(
                id=str(uuid.uuid4()),
                name=name,
                description=desc,
                icon=icon,
                criteria={},
                is_active=True
            )
            db.add(achievement)
        
        db.commit()
        seed_lessons(db)
        print("✅ Database initialized and seeded successfully!")
        
    except Exception as e:
        db.rollback()
        print(f"❌ Error initializing database: {e}")
        raise
    finally:
        db.close()

if __name__ == "__main__":
    init_database()
