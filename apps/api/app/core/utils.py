import uuid
from datetime import datetime
from typing import Any, Dict

def generate_id() -> str:
    """Generate a UUID string for primary keys"""
    return str(uuid.uuid4())

def get_current_timestamp() -> datetime:
    """Get current UTC timestamp"""
    return datetime.utcnow()

def model_to_dict(model: Any) -> Dict[str, Any]:
    """Convert SQLAlchemy model to dictionary"""
    return {
        c.name: getattr(model, c.name) 
        for c in model.__table__.columns
    }
