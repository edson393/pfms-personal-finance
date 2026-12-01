from fastapi import APIRouter

from app.api.v1 import account, catalog, insights, records

api_router = APIRouter()
api_router.include_router(account.router)
api_router.include_router(catalog.router)
api_router.include_router(records.router)
api_router.include_router(insights.router)
