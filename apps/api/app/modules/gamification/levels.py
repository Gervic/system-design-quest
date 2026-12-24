"""Career stages and levels. Pure, deterministic functions of total XP (no I/O)."""
from typing import List, Optional, Tuple

# Career stages from the PRD (section 5.1): (code, minimum total XP). Thresholds are tunable.
CAREER_STAGES: List[Tuple[str, int]] = [
    ("tech_explorer", 0),
    ("junior_engineer", 150),
    ("software_engineer", 500),
    ("senior_engineer", 1200),
    ("solution_architect", 2500),
]
XP_PER_LEVEL = 100


def career_for(total_xp: int) -> str:
    stage = CAREER_STAGES[0][0]
    for code, minimum in CAREER_STAGES:
        if total_xp >= minimum:
            stage = code
    return stage


def next_career(total_xp: int) -> Optional[Tuple[str, int]]:
    """The next stage and the XP still needed to reach it, or None at the top."""
    for code, minimum in CAREER_STAGES:
        if total_xp < minimum:
            return code, minimum - total_xp
    return None


def level_for(total_xp: int) -> int:
    return 1 + max(total_xp, 0) // XP_PER_LEVEL


def xp_into_level(total_xp: int) -> int:
    return max(total_xp, 0) % XP_PER_LEVEL
