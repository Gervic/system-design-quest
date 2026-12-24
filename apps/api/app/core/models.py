from datetime import datetime
from sqlalchemy import Index, UniqueConstraint, false, Column, String, Integer, Float, Boolean, DateTime, ForeignKey, Text, JSON, Enum as SQLEnum
from sqlalchemy.orm import relationship
from sqlalchemy.ext.declarative import declarative_base
import enum

Base = declarative_base()

class User(Base):
    __tablename__ = "users"
    
    id = Column(String(36), primary_key=True)
    email = Column(String(255), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    is_active = Column(Boolean, default=True)
    # Editorial/admin role. Never set through registration; see scripts/make_admin.py.
    is_admin = Column(Boolean, nullable=False, default=False, server_default=false())
    # Bumped on logout; a token is valid only while its `tv` claim equals this value (session revocation).
    token_version = Column(Integer, nullable=False, default=0, server_default="0")
    # Set when the owner proves control of the address (verification link) or resets the password through it.
    email_verified_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    @property
    def email_verified(self) -> bool:
        return self.email_verified_at is not None

    profile = relationship("Profile", back_populates="user", uselist=False, cascade="all, delete-orphan")
    missions = relationship("MissionProgress", back_populates="user", cascade="all, delete-orphan")
    xp_events = relationship("XPEvent", back_populates="user", cascade="all, delete-orphan")
    achievements = relationship("UserAchievement", back_populates="user", cascade="all, delete-orphan")
    architectures = relationship("ArchitectureProject", back_populates="user", cascade="all, delete-orphan")
    mentor_sessions = relationship("MentorSession", back_populates="user", cascade="all, delete-orphan")
    lesson_progress = relationship("LessonProgress", back_populates="user", cascade="all, delete-orphan")
    quiz_attempts = relationship("QuizAttempt", back_populates="user", cascade="all, delete-orphan")


class Profile(Base):
    __tablename__ = "profiles"
    
    id = Column(String(36), primary_key=True)
    user_id = Column(String(36), ForeignKey("users.id"), nullable=False, unique=True)
    username = Column(String(255), unique=True, nullable=False)
    display_name = Column(String(255))
    language = Column(String(10), default="en")  # en, pt-BR
    initial_knowledge_level = Column(String(50))  # beginner, intermediate, advanced
    current_career_level = Column(String(50), default="tech_explorer")  # From career progression
    total_xp = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    user = relationship("User", back_populates="profile")


class Track(Base):
    __tablename__ = "tracks"
    
    id = Column(String(36), primary_key=True)
    name = Column(String(255), nullable=False)
    description = Column(Text)
    slug = Column(String(255), unique=True, nullable=False)
    order = Column(Integer)
    is_active = Column(Boolean, default=True)
    
    modules = relationship("Module", back_populates="track", cascade="all, delete-orphan")


class Module(Base):
    __tablename__ = "modules"
    
    id = Column(String(36), primary_key=True)
    track_id = Column(String(36), ForeignKey("tracks.id"), nullable=False)
    name = Column(String(255), nullable=False)
    description = Column(Text)
    slug = Column(String(255), unique=True, nullable=False)
    order = Column(Integer)
    is_active = Column(Boolean, default=True)
    
    track = relationship("Track", back_populates="modules")
    lessons = relationship("Lesson", back_populates="module", cascade="all, delete-orphan")
    missions = relationship("Mission", back_populates="module", cascade="all, delete-orphan")


class Lesson(Base):
    __tablename__ = "lessons"
    
    id = Column(String(36), primary_key=True)
    module_id = Column(String(36), ForeignKey("modules.id"), nullable=False)
    title = Column(String(255), nullable=False)
    slug = Column(String(255), unique=True, nullable=False)
    description = Column(Text)
    order = Column(Integer)
    learning_objectives = Column(JSON)  # List of learning objectives
    is_active = Column(Boolean, default=True)
    
    module = relationship("Module", back_populates="lessons")
    content = relationship("ContentVersion", back_populates="lesson", cascade="all, delete-orphan")
    quizzes = relationship("Quiz", back_populates="lesson", cascade="all, delete-orphan")
    progress = relationship("LessonProgress", back_populates="lesson", cascade="all, delete-orphan")


class ContentVersion(Base):
    __tablename__ = "content_versions"
    
    id = Column(String(36), primary_key=True)
    lesson_id = Column(String(36), ForeignKey("lessons.id"), nullable=False)
    version = Column(Integer, default=1)
    language = Column(String(10))  # en, pt-BR
    title = Column(String(255))
    content = Column(JSON)  # Structured lesson content
    generation_model = Column(String(255))  # e.g., claude-opus-5-5
    generation_prompt_hash = Column(String(255))
    is_published = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    published_at = Column(DateTime, nullable=True)
    
    lesson = relationship("Lesson", back_populates="content")


class Quiz(Base):
    __tablename__ = "quizzes"
    
    id = Column(String(36), primary_key=True)
    lesson_id = Column(String(36), ForeignKey("lessons.id"), nullable=False)
    title = Column(String(255))
    description = Column(Text)
    language = Column(String(10), nullable=False, default="en", server_default="en")  # one quiz per language
    order = Column(Integer)
    
    lesson = relationship("Lesson", back_populates="quizzes")
    questions = relationship("QuizQuestion", back_populates="quiz", cascade="all, delete-orphan")
    attempts = relationship("QuizAttempt", back_populates="quiz", cascade="all, delete-orphan")


class QuizQuestion(Base):
    __tablename__ = "quiz_questions"
    
    id = Column(String(36), primary_key=True)
    quiz_id = Column(String(36), ForeignKey("quizzes.id"), nullable=False)
    question_text = Column(Text, nullable=False)
    question_type = Column(String(50))  # multiple_choice, true_false, short_answer
    options = Column(JSON)  # For multiple choice
    correct_answer = Column(String(255))
    explanation = Column(Text)  # Explanation for the correct answer
    order = Column(Integer)
    
    quiz = relationship("Quiz", back_populates="questions")
    attempts = relationship("QuizAttemptAnswer", back_populates="question", cascade="all, delete-orphan")


class QuizAttempt(Base):
    __tablename__ = "quiz_attempts"
    
    id = Column(String(36), primary_key=True)
    quiz_id = Column(String(36), ForeignKey("quizzes.id"), nullable=False)
    user_id = Column(String(36), ForeignKey("users.id"), nullable=False)
    score = Column(Float)
    passed = Column(Boolean)
    completed_at = Column(DateTime, default=datetime.utcnow)
    
    quiz = relationship("Quiz", back_populates="attempts")
    user = relationship("User", back_populates="quiz_attempts")
    answers = relationship("QuizAttemptAnswer", back_populates="attempt", cascade="all, delete-orphan")


class QuizAttemptAnswer(Base):
    __tablename__ = "quiz_attempt_answers"
    
    id = Column(String(36), primary_key=True)
    attempt_id = Column(String(36), ForeignKey("quiz_attempts.id"), nullable=False)
    question_id = Column(String(36), ForeignKey("quiz_questions.id"), nullable=False)
    user_answer = Column(String(255))
    is_correct = Column(Boolean)
    
    attempt = relationship("QuizAttempt", back_populates="answers")
    question = relationship("QuizQuestion", back_populates="attempts")


class Mission(Base):
    __tablename__ = "missions"
    
    id = Column(String(36), primary_key=True)
    module_id = Column(String(36), ForeignKey("modules.id"), nullable=False)
    title = Column(String(255), nullable=False)
    slug = Column(String(255), unique=True, nullable=False)
    description = Column(Text)
    story = Column(Text)  # Narrative context
    order = Column(Integer)
    xp_reward = Column(Integer, default=100)
    is_active = Column(Boolean, default=True)
    
    module = relationship("Module", back_populates="missions")
    requirements = relationship("MissionRequirement", back_populates="mission", cascade="all, delete-orphan")
    progress = relationship("MissionProgress", back_populates="mission", cascade="all, delete-orphan")
    evaluation_rubric = relationship("EvaluationRubric", back_populates="mission", uselist=False, cascade="all, delete-orphan")


class MissionRequirement(Base):
    __tablename__ = "mission_requirements"
    
    id = Column(String(36), primary_key=True)
    mission_id = Column(String(36), ForeignKey("missions.id"), nullable=False)
    type = Column(String(50))  # prerequisite_mission, min_xp, etc.
    value = Column(String(255))
    
    mission = relationship("Mission", back_populates="requirements")


class MissionProgress(Base):
    __tablename__ = "mission_progress"
    __table_args__ = (UniqueConstraint("user_id", "mission_id", name="uq_mission_progress_user_mission"),)
    
    id = Column(String(36), primary_key=True)
    mission_id = Column(String(36), ForeignKey("missions.id"), nullable=False)
    user_id = Column(String(36), ForeignKey("users.id"), nullable=False)
    status = Column(String(50), default="locked")  # locked, unlocked, in_progress, completed
    score = Column(Float, nullable=True)
    started_at = Column(DateTime, nullable=True)
    completed_at = Column(DateTime, nullable=True)
    attempts = Column(Integer, default=0)
    
    mission = relationship("Mission", back_populates="progress")
    user = relationship("User", back_populates="missions")


class LessonProgress(Base):
    __tablename__ = "lesson_progress"
    __table_args__ = (UniqueConstraint("user_id", "lesson_id", name="uq_lesson_progress_user_lesson"),)
    
    id = Column(String(36), primary_key=True)
    lesson_id = Column(String(36), ForeignKey("lessons.id"), nullable=False)
    user_id = Column(String(36), ForeignKey("users.id"), nullable=False)
    status = Column(String(50), default="not_started")  # not_started, in_progress, completed
    completed_at = Column(DateTime, nullable=True)
    
    lesson = relationship("Lesson", back_populates="progress")
    user = relationship("User", back_populates="lesson_progress")


class EvaluationRubric(Base):
    __tablename__ = "evaluation_rubrics"
    
    id = Column(String(36), primary_key=True)
    mission_id = Column(String(36), ForeignKey("missions.id"), nullable=False, unique=True)
    criteria = Column(JSON)  # {criterion: weight, ...}
    # Example: {
    #   "requirement_satisfaction": 0.25,
    #   "performance": 0.20,
    #   "reliability": 0.20,
    #   "cost_and_complexity": 0.20,
    #   "decision_justification": 0.15
    # }
    
    mission = relationship("Mission", back_populates="evaluation_rubric")


class XPEvent(Base):
    __tablename__ = "xp_events"
    # Idempotency: a given reward (event type + source) can be granted to a user only once.
    __table_args__ = (UniqueConstraint("user_id", "event_type", "source_id", name="uq_xp_events_user_type_source"),)
    
    id = Column(String(36), primary_key=True)
    user_id = Column(String(36), ForeignKey("users.id"), nullable=False)
    event_type = Column(String(50))  # lesson_completed, quiz_passed, mission_completed, etc.
    xp_amount = Column(Integer, nullable=False)
    source_id = Column(String(36))  # ID of lesson, mission, etc.
    description = Column(String(255))
    created_at = Column(DateTime, default=datetime.utcnow)
    
    user = relationship("User", back_populates="xp_events")


class Achievement(Base):
    __tablename__ = "achievements"
    __table_args__ = (UniqueConstraint("code", name="uq_achievements_code"),)
    
    id = Column(String(36), primary_key=True)
    code = Column(String(50), nullable=True)  # stable key used for localization
    name = Column(String(255), unique=True, nullable=False)
    description = Column(Text)
    icon = Column(String(255))
    criteria = Column(JSON)  # Conditions for unlocking
    is_active = Column(Boolean, default=True)
    
    user_achievements = relationship("UserAchievement", back_populates="achievement", cascade="all, delete-orphan")


class UserAchievement(Base):
    __tablename__ = "user_achievements"
    __table_args__ = (UniqueConstraint("user_id", "achievement_id", name="uq_user_achievements_user_achievement"),)
    
    id = Column(String(36), primary_key=True)
    user_id = Column(String(36), ForeignKey("users.id"), nullable=False)
    achievement_id = Column(String(36), ForeignKey("achievements.id"), nullable=False)
    unlocked_at = Column(DateTime, default=datetime.utcnow)
    
    user = relationship("User", back_populates="achievements")
    achievement = relationship("Achievement", back_populates="user_achievements")


class ArchitectureProject(Base):
    __tablename__ = "architecture_projects"
    
    id = Column(String(36), primary_key=True)
    user_id = Column(String(36), ForeignKey("users.id"), nullable=False)
    mission_id = Column(String(36), ForeignKey("missions.id"), nullable=True)
    title = Column(String(255))
    description = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    user = relationship("User", back_populates="architectures")
    versions = relationship("ArchitectureVersion", back_populates="project", cascade="all, delete-orphan")
    simulations = relationship("SimulationRun", back_populates="architecture", cascade="all, delete-orphan")


class ArchitectureVersion(Base):
    __tablename__ = "architecture_versions"
    __table_args__ = (UniqueConstraint("project_id", "version_number", name="uq_architecture_versions_project_number"),)
    
    id = Column(String(36), primary_key=True)
    project_id = Column(String(36), ForeignKey("architecture_projects.id"), nullable=False)
    version_number = Column(Integer, default=1)
    architecture = Column(JSON, nullable=False)  # Complete architecture graph (nodes and edges)
    description = Column(Text)
    score = Column(Float, nullable=True)
    is_active = Column(Boolean, default=False)  # Current active version
    created_at = Column(DateTime, default=datetime.utcnow)
    
    project = relationship("ArchitectureProject", back_populates="versions")
    simulations = relationship("SimulationRun", back_populates="architecture_version", cascade="all, delete-orphan")


class Scenario(Base):
    __tablename__ = "scenarios"
    __table_args__ = (UniqueConstraint("slug", name="uq_scenarios_slug"),)
    
    id = Column(String(36), primary_key=True)
    slug = Column(String(100), nullable=True)  # stable key; definitions live in version control
    version = Column(Integer, nullable=False, default=1, server_default="1")
    mission_id = Column(String(36), ForeignKey("missions.id"), nullable=True)
    name = Column(String(255), nullable=False)
    description = Column(Text)
    parameters = Column(JSON)  # Simulation parameters
    # Example: {
    #   "requests_per_second": 1000,
    #   "duration_seconds": 60,
    #   "failure_rate": 0.05
    # }
    
    simulations = relationship("SimulationRun", back_populates="scenario", cascade="all, delete-orphan")


class SimulationRun(Base):
    __tablename__ = "simulation_runs"
    
    id = Column(String(36), primary_key=True)
    architecture_id = Column(String(36), ForeignKey("architecture_projects.id"), nullable=False)
    architecture_version_id = Column(String(36), ForeignKey("architecture_versions.id"), nullable=True)
    scenario_id = Column(String(36), ForeignKey("scenarios.id"), nullable=False)
    simulation_engine_version = Column(String(50))
    input_hash = Column(String(64), nullable=True, index=True)  # sha256 of normalized input + engine version
    results = Column(JSON)  # Simulation results and metrics
    # Example: {
    #   "bottlenecks": [...],
    #   "metrics": {...},
    #   "recommendations": [...]
    # }
    execution_time_ms = Column(Integer)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    architecture = relationship("ArchitectureProject", back_populates="simulations")
    architecture_version = relationship("ArchitectureVersion", back_populates="simulations")
    scenario = relationship("Scenario", back_populates="simulations")


class MentorSession(Base):
    __tablename__ = "mentor_sessions"
    
    id = Column(String(36), primary_key=True)
    user_id = Column(String(36), ForeignKey("users.id"), nullable=False)
    mission_id = Column(String(36), ForeignKey("missions.id"), nullable=True)
    architecture_id = Column(String(36), ForeignKey("architecture_projects.id"), nullable=True)
    context = Column(JSON)  # Session context and state
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    user = relationship("User", back_populates="mentor_sessions")
    messages = relationship("MentorMessage", back_populates="session", cascade="all, delete-orphan")


class MentorMessage(Base):
    __tablename__ = "mentor_messages"
    
    id = Column(String(36), primary_key=True)
    session_id = Column(String(36), ForeignKey("mentor_sessions.id"), nullable=False)
    role = Column(String(50))  # user, mentor, system
    content = Column(Text, nullable=False)
    model_used = Column(String(255))  # For mentor responses, which model was used
    model_version = Column(String(50))
    tokens_used = Column(Integer, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    session = relationship("MentorSession", back_populates="messages")


class ContentDraft(Base):
    """An AI-generated lesson draft. It never becomes learner-visible content until an editor approves
    and publishes it (publishing copies it into lessons / content_versions / quizzes)."""
    __tablename__ = "content_drafts"
    __table_args__ = (
        Index("ix_content_drafts_created_by_created_at", "created_by", "created_at"),
        Index("ix_content_drafts_status", "status"),
    )

    id = Column(String(36), primary_key=True)
    created_by = Column(String(36), ForeignKey("users.id"), nullable=False)
    # generating input
    topic = Column(String(100), nullable=False)
    level = Column(String(20), nullable=False)
    language = Column(String(10), nullable=False)
    learning_objectives = Column(JSON, nullable=False)
    content_types = Column(JSON, nullable=False)
    approved_sources = Column(JSON, nullable=False)
    # workflow: ready_for_review | invalid | failed | approved | rejected | published
    status = Column(String(20), nullable=False)
    content = Column(JSON, nullable=True)  # validated GeneratedLesson (schema_version in `schema_version`)
    raw_output = Column(Text, nullable=True)  # kept only for unusable output, for the editor's diagnosis
    validation = Column(JSON, nullable=True)  # {"issues": [...]}
    error_code = Column(String(50), nullable=True)
    # provenance
    provider = Column(String(50), nullable=False)
    model = Column(String(255), nullable=True)
    prompt_version = Column(String(50), nullable=False)
    prompt_hash = Column(String(64), nullable=False)
    schema_version = Column(String(10), nullable=False)
    attempts = Column(Integer, nullable=False, default=1)
    input_tokens = Column(Integer, nullable=True)
    output_tokens = Column(Integer, nullable=True)
    # review
    reviewed_by = Column(String(36), ForeignKey("users.id"), nullable=True)
    reviewed_at = Column(DateTime, nullable=True)
    published_lesson_id = Column(String(36), ForeignKey("lessons.id"), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class AuthToken(Base):
    """Single-use, expiring token mailed to a user (e-mail verification, password reset). Only a hash is stored."""

    __tablename__ = "auth_tokens"

    id = Column(String(36), primary_key=True)
    user_id = Column(String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    purpose = Column(String(20), nullable=False)  # verify_email | reset_password
    token_hash = Column(String(64), nullable=False, unique=True)
    expires_at = Column(DateTime, nullable=False)
    used_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
