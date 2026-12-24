from pydantic import BaseModel, EmailStr
from typing import Optional, List, Dict, Any
from datetime import datetime

# User Schemas
class UserCreate(BaseModel):
    email: EmailStr
    password: str

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class UserResponse(BaseModel):
    id: str
    email: str
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True

# Profile Schemas
class ProfileCreate(BaseModel):
    username: str
    display_name: Optional[str] = None
    language: str = "en"
    initial_knowledge_level: str = "beginner"

class ProfileResponse(BaseModel):
    id: str
    username: str
    display_name: Optional[str]
    language: str
    current_career_level: str
    total_xp: int

    class Config:
        from_attributes = True

# Architecture Schemas
class ArchitectureNode(BaseModel):
    id: str
    type: str  # client, api_server, load_balancer, etc.
    position: Dict[str, float]  # {x, y}
    config: Optional[Dict[str, Any]] = {}

class ArchitectureEdge(BaseModel):
    id: str
    source: str
    target: str

class ArchitectureSubmit(BaseModel):
    schema_version: str = "1.0"
    nodes: List[ArchitectureNode]
    edges: List[ArchitectureEdge]

class ArchitectureResponse(BaseModel):
    id: str
    title: str
    description: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True

# Simulation Schemas
class SimulationScenario(BaseModel):
    requests_per_second: int
    duration_seconds: int
    failure_rate: Optional[float] = 0.0

class SimulationRequest(BaseModel):
    scenario: SimulationScenario

class SimulationResultMetrics(BaseModel):
    total_requests: int
    successful_requests: int
    failed_requests: int
    average_latency_ms: float
    bottleneck_component: Optional[str]

class SimulationResponse(BaseModel):
    id: str
    metrics: SimulationResultMetrics
    bottlenecks: List[str]
    recommendations: List[str]
    execution_time_ms: int

    class Config:
        from_attributes = True

# Mission Schemas
class MissionResponse(BaseModel):
    id: str
    title: str
    description: Optional[str]
    xp_reward: int
    is_active: bool

    class Config:
        from_attributes = True

class MissionProgressResponse(BaseModel):
    mission_id: str
    status: str  # locked, unlocked, in_progress, completed
    score: Optional[float]
    attempts: int

    class Config:
        from_attributes = True

# Quiz Schemas
class QuizQuestionResponse(BaseModel):
    id: str
    question_text: str
    question_type: str
    options: Optional[List[str]]

    class Config:
        from_attributes = True

class QuizAttemptSubmit(BaseModel):
    answers: Dict[str, str]  # {question_id: answer}

class QuizAttemptResponse(BaseModel):
    id: str
    score: float
    passed: bool
    completed_at: datetime

    class Config:
        from_attributes = True

# Mentor Schemas
class MentorMessageRequest(BaseModel):
    content: str

class MentorMessageResponse(BaseModel):
    id: str
    role: str
    content: str
    created_at: datetime

    class Config:
        from_attributes = True

# Learning Progress
class LessonProgressResponse(BaseModel):
    lesson_id: str
    status: str  # not_started, in_progress, completed
    completed_at: Optional[datetime]

    class Config:
        from_attributes = True

# Token Schema
class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"

class TokenData(BaseModel):
    email: Optional[str] = None
