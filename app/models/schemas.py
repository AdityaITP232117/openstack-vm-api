"""
Pydantic models for request validation and response serialization.
These define the exact shape of data coming in and going out of the API.
"""

from pydantic import BaseModel, Field
from typing import Optional, Dict, Any
from enum import Enum


# --------------------------------------------------------------------------- #
#  Enums
# --------------------------------------------------------------------------- #

class VMStatus(str, Enum):
    BUILD = "BUILD"
    ACTIVE = "ACTIVE"
    SHUTOFF = "SHUTOFF"
    REBOOT = "REBOOT"
    ERROR = "ERROR"
    DELETED = "DELETED"
    VERIFY_RESIZE = "VERIFY_RESIZE"
    RESIZE = "RESIZE"
    PAUSED = "PAUSED"


class RebootType(str, Enum):
    SOFT = "SOFT"   # graceful restart
    HARD = "HARD"   # force restart (like power cycle)


# --------------------------------------------------------------------------- #
#  VM Models
# --------------------------------------------------------------------------- #

class VMBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=255, description="VM hostname/name", example="web-server-01")
    flavor_id: str = Field(..., description="Hardware flavor ID (CPU/RAM/disk config)", example="2")
    image_id: str = Field(..., description="OS image ID to boot from", example="img-001")
    key_name: Optional[str] = Field(None, description="SSH keypair name for access", example="my-keypair")
    metadata: Optional[Dict[str, str]] = Field(default_factory=dict, description="Custom key-value tags", example={"env": "production"})


class VMCreateRequest(VMBase):
    """Request body for creating a new VM."""
    pass


class VMResponse(BaseModel):
    """Full VM representation returned by the API."""
    id: str = Field(..., description="Unique VM identifier", example="vm-aaa-111")
    name: str
    status: VMStatus
    flavor_id: str
    image_id: str
    ip_address: Optional[str] = Field(None, description="Assigned IP address")
    created_at: str
    updated_at: str
    key_name: Optional[str] = None
    metadata: Dict[str, Any] = {}

    class Config:
        from_attributes = True


class VMListResponse(BaseModel):
    """Paginated list of VMs."""
    total: int
    vms: list[VMResponse]


class VMActionResponse(BaseModel):
    """Response after a VM action (start/stop/reboot)."""
    vm_id: str
    action: str
    status: str
    message: str


class VMResizeRequest(BaseModel):
    """Request body for resizing a VM."""
    flavor_id: str = Field(..., description="New flavor ID to resize to", example="4")


class RebootRequest(BaseModel):
    """Request body for rebooting a VM."""
    reboot_type: RebootType = Field(RebootType.SOFT, description="SOFT=graceful, HARD=force")


# --------------------------------------------------------------------------- #
#  Flavor Models
# --------------------------------------------------------------------------- #

class FlavorResponse(BaseModel):
    id: str
    name: str
    vcpus: int = Field(..., description="Number of virtual CPUs")
    ram: int = Field(..., description="RAM in MB")
    disk: int = Field(..., description="Root disk in GB")


class FlavorListResponse(BaseModel):
    total: int
    flavors: list[FlavorResponse]


# --------------------------------------------------------------------------- #
#  Image Models
# --------------------------------------------------------------------------- #

class ImageResponse(BaseModel):
    id: str
    name: str
    status: str
    size: Optional[int] = Field(None, description="Image size in bytes")


class ImageListResponse(BaseModel):
    total: int
    images: list[ImageResponse]


# --------------------------------------------------------------------------- #
#  Common / Error Models
# --------------------------------------------------------------------------- #

class ErrorResponse(BaseModel):
    detail: str
    error_code: Optional[str] = None


class SuccessResponse(BaseModel):
    message: str
    success: bool = True
