"""
Database initialization and seeding utilities
"""
import uuid
from app.database import SessionLocal
from app.database.migrations import run_migrations
from app.core.models import (
    Track, Module, Mission, Achievement, Scenario, EvaluationRubric
)

def init_database():
    """Apply Alembic migrations, then seed basic data if the database is empty."""
    run_migrations()
    db = SessionLocal()
    
    try:
        # Check if data already exists
        if db.query(Track).count() > 0:
            print("Database already seeded, skipping initialization")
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
        print("✅ Database initialized and seeded successfully!")
        
    except Exception as e:
        db.rollback()
        print(f"❌ Error initializing database: {e}")
        raise
    finally:
        db.close()

if __name__ == "__main__":
    init_database()
