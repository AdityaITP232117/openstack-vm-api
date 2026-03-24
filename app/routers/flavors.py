"""Flavors router - Hardware configuration profiles."""

from fastapi import APIRouter
from app.models.schemas import FlavorListResponse
from app.core.openstack_client import openstack_client

router = APIRouter()


@router.get(
    "/flavors",
    response_model=FlavorListResponse,
    summary="List available flavors",
    description="Returns all available hardware profiles (CPU/RAM/disk configurations) for VMs.",
)
async def list_flavors():
    flavors = openstack_client.list_flavors()
    return {"total": len(flavors), "flavors": flavors}
