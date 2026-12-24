from datetime import datetime
from typing import List, Literal, Optional

from pydantic import BaseModel

MissionStatus = Literal["completed", "available", "locked", "coming_soon"]


class RequirementOut(BaseModel):
    """A mission requirement and whether the current user meets it."""

    kind: Literal["unlock", "completion"]
    type: str
    value: str
    met: bool


class MissionOut(BaseModel):
    id: str
    slug: str
    title: str
    description: Optional[str]
    order: int
    xp_reward: int
    status: MissionStatus
    scenario: Optional[str] = None  # slug of the simulation scenario this mission is checked against, if any
    requirements: List[RequirementOut]


class MissionCompleteOut(BaseModel):
    status: Literal["completed"]
    xp_awarded: int
    total_xp: int
    new_achievements: List[str]  # achievement codes (or names) unlocked by this completion
