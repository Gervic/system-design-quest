from fastapi import APIRouter

from app.api.v1 import auth
from app.modules.ai.content.router import router as content_router
from app.modules.ai.mentor.router import router as mentor_router
from app.modules.architecture.router import router as architecture_router
from app.modules.gamification.router import router as gamification_router
from app.modules.learning.router import router as learning_router
from app.modules.simulation.router import router as simulation_router
from app.modules.missions.router import router as missions_router

api_router = APIRouter()
api_router.include_router(auth.router)
api_router.include_router(learning_router)
api_router.include_router(missions_router)
api_router.include_router(gamification_router)
api_router.include_router(architecture_router)
api_router.include_router(simulation_router)
api_router.include_router(mentor_router)
api_router.include_router(content_router)
