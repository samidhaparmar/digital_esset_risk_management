from fastapi import APIRouter, Depends

from app.api.dependencies import get_current_active_user
from app.api.routes.alerts import router as alerts_router
from app.api.routes.assets import router as assets_router
from app.api.routes.auth import router as auth_router
from app.api.routes.health import router as health_router
from app.api.routes.investigations import router as investigations_router
from app.api.routes.signals import router as signals_router
from app.api.routes.wallets import router as wallets_router


api_router = APIRouter()
protected_api_router = APIRouter(dependencies=[Depends(get_current_active_user)])

api_router.include_router(health_router, tags=["health"])
api_router.include_router(auth_router)
protected_api_router.include_router(assets_router)
protected_api_router.include_router(wallets_router)
protected_api_router.include_router(alerts_router)
protected_api_router.include_router(investigations_router)
protected_api_router.include_router(signals_router)
api_router.include_router(protected_api_router)
