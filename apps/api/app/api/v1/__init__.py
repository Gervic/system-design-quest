from fastapi import APIRouter

from app.api.v1 import auth
from app.modules.learning.router import router as learning_router

api_router = APIRouter()
api_router.include_router(auth.router)
api_router.include_router(learning_router)
