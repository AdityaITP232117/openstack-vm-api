"""Health check endpoint - used by load balancers and monitoring."""

from fastapi import APIRouter
from app.core.config import settings
from app.core.openstack_client import openstack_client
from datetime import datetime

router = APIRouter()


@router.get("/health", summary="Health check", tags=["Health"])
async def health_check():
    """Returns API health status. Used by load balancers and uptime monitors."""
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "version": settings.APP_VERSION,
        "mode": "mock" if openstack_client.mock else "openstack",
        "openstack_connected": not openstack_client.mock,
    }
