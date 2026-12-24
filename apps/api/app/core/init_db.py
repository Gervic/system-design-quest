"""
Database initialization and seeding utilities
"""
import uuid
from app.database import SessionLocal
from app.database.migrations import run_migrations
from app.core.models import (
    Track, Module, Mission, Achievement, Scenario, EvaluationRubric,
    ContentVersion, Lesson, Quiz, QuizQuestion, MissionRequirement,
)
from app.core.seed_content import LESSONS
from app.modules.simulation.service import sync_scenarios
from datetime import datetime

# code -> (name, description, icon, criteria). Criteria types the engine does not know yet
# (builder, simulator, mentor) simply never unlock until those features exist.
ACHIEVEMENTS = [
    ("first_steps", "First Steps", "Complete your first lesson", "first-steps.png", {"type": "lessons_completed", "count": 1}),
    ("first_mission", "Mission Accomplished", "Complete your first mission", "mission.png", {"type": "missions_completed", "count": 1}),
    ("architecture_builder", "Architecture Builder", "Create your first architecture diagram", "architect.png", {"type": "architectures_created", "count": 1}),
    ("simulator_pro", "Simulator Pro", "Run your first simulation", "simulator.png", {"type": "simulations_run", "count": 1}),
    ("xp_collector", "XP Collector", "Earn 500 XP", "xp-collector.png", {"type": "total_xp", "min": 500}),
    ("mentors_favorite", "Mentor's Favorite", "Reflect on 10 architecture decisions", "mentor.png", {"type": "decisions_reflected", "count": 10}),
]

# mission slug -> [(requirement type, value)]. Missions without completion requirements are
# shown as "coming soon" until their content exists.
MISSION_REQUIREMENTS = {
    "how-internet-works": [
        ("complete_lesson", "what-is-the-internet"),
        ("complete_lesson", "ip-addresses-and-dns"),
        ("complete_lesson", "how-http-works"),
        ("build_architecture", "how-internet-works"),
    ],
    "build-first-app": [
        ("prerequisite_mission", "how-internet-works"),
        ("complete_lesson", "client-server-database"),
        ("complete_lesson", "how-http-works"),
        ("build_architecture", "build-first-app"),
        ("simulation_passed", "build-first-app"),
    ],
    "handle-traffic": [
        ("prerequisite_mission", "build-first-app"),
        ("complete_lesson", "scaling-up-and-out"),
        ("complete_lesson", "load-balancer-basics"),
        ("build_architecture", "handle-traffic"),
        ("simulation_passed", "handle-traffic"),
    ],
    "make-it-faster": [
        ("prerequisite_mission", "handle-traffic"),
        ("complete_lesson", "latency-and-bottlenecks"),
        ("complete_lesson", "caching-basics"),
        ("build_architecture", "make-it-faster"),
        ("simulation_passed", "make-it-faster"),
    ],
    "never-go-down": [
        ("prerequisite_mission", "make-it-faster"),
        ("complete_lesson", "redundancy-and-failover"),
        ("complete_lesson", "availability-and-spare-capacity"),
        ("build_architecture", "never-go-down"),
        ("simulation_passed", "never-go-down"),
    ],
}


def seed_gamification(db):
    """Achievement keys/criteria and mission requirements. Idempotent; backfills older databases."""
    for code, name, desc, icon, criteria in ACHIEVEMENTS:
        achievement = db.query(Achievement).filter((Achievement.code == code) | (Achievement.name == name)).first()
        if achievement is None:
            db.add(Achievement(id=str(uuid.uuid4()), code=code, name=name, description=desc,
                               icon=icon, criteria=criteria, is_active=True))
        elif achievement.code is None or not achievement.criteria:
            achievement.code, achievement.criteria = code, criteria
    missions = {m.slug: m for m in db.query(Mission).all()}
    for slug, reqs in MISSION_REQUIREMENTS.items():
        mission = missions.get(slug)
        if mission is None:
            continue
        existing = {(r.type, r.value) for r in mission.requirements}
        for req_type, value in reqs:
            if (req_type, value) not in existing:
                db.add(MissionRequirement(id=str(uuid.uuid4()), mission_id=mission.id, type=req_type, value=value))
    db.commit()


def seed_extras(db):
    seed_lessons(db)
    seed_gamification(db)
    sync_scenarios(db)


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
            seed_extras(db)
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
        
        # Achievements and mission requirements are seeded by seed_gamification().
        db.commit()
        seed_extras(db)
        print("✅ Database initialized and seeded successfully!")
        
    except Exception as e:
        db.rollback()
        print(f"❌ Error initializing database: {e}")
        raise
    finally:
        db.close()

if __name__ == "__main__":
    init_database()
