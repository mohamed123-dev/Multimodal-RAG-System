from fastapi import APIRouter

from app.api.routes import documents, health, images, query

api_router = APIRouter()

api_router.include_router(health.router)
api_router.include_router(documents.router)
api_router.include_router(images.router)
api_router.include_router(query.router)

__all__ = ["api_router"]
