"""Images router - OS image catalog."""

from fastapi import APIRouter
from app.models.schemas import ImageListResponse
from app.core.openstack_client import openstack_client

router = APIRouter()


@router.get(
    "/images",
    response_model=ImageListResponse,
    summary="List available OS images",
    description="Returns all available OS images that can be used to boot VMs.",
)
async def list_images():
    images = openstack_client.list_images()
    return {"total": len(images), "images": images}
