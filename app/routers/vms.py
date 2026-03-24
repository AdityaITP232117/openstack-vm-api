"""
VM Router - HTTP endpoints for VM lifecycle management.
All endpoints follow REST conventions and return consistent responses.
"""

from fastapi import APIRouter, HTTPException, Query, Path
from typing import Optional

from app.models.schemas import (
    VMCreateRequest, VMResponse, VMListResponse,
    VMActionResponse, VMResizeRequest, RebootRequest,
    SuccessResponse
)
from app.services.vm_service import vm_service

router = APIRouter()


# --------------------------------------------------------------------------- #
#  List VMs
# --------------------------------------------------------------------------- #

@router.get(
    "/vms",
    response_model=VMListResponse,
    summary="List all VMs",
    description="Returns all virtual machines. Optionally filter by status.",
)
async def list_vms(
    status: Optional[str] = Query(None, description="Filter by status: ACTIVE, SHUTOFF, BUILD, etc.")
):
    result = vm_service.list_vms(status_filter=status)
    return result


# --------------------------------------------------------------------------- #
#  Get VM
# --------------------------------------------------------------------------- #

@router.get(
    "/vms/{vm_id}",
    response_model=VMResponse,
    summary="Get VM details",
    description="Returns full details of a single VM by its ID.",
)
async def get_vm(
    vm_id: str = Path(..., description="The VM's unique ID", example="vm-aaa-111")
):
    vm = vm_service.get_vm(vm_id)
    if not vm:
        raise HTTPException(status_code=404, detail=f"VM '{vm_id}' not found")
    return vm


# --------------------------------------------------------------------------- #
#  Create VM
# --------------------------------------------------------------------------- #

@router.post(
    "/vms",
    response_model=VMResponse,
    status_code=201,
    summary="Create a new VM",
    description="""
Provisions a new virtual machine.

**Required fields:**
- `name`: Hostname for the VM
- `flavor_id`: Hardware profile (get IDs from GET /api/v1/flavors)
- `image_id`: OS image (get IDs from GET /api/v1/images)
    """,
)
async def create_vm(request: VMCreateRequest):
    try:
        vm = vm_service.create_vm(request)
        return vm
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


# --------------------------------------------------------------------------- #
#  Delete VM
# --------------------------------------------------------------------------- #

@router.delete(
    "/vms/{vm_id}",
    response_model=SuccessResponse,
    summary="Delete a VM",
    description="Permanently deletes a VM. This action is irreversible.",
)
async def delete_vm(vm_id: str = Path(..., description="VM ID to delete")):
    deleted = vm_service.delete_vm(vm_id)
    if not deleted:
        raise HTTPException(status_code=404, detail=f"VM '{vm_id}' not found")
    return {"message": f"VM '{vm_id}' deleted successfully", "success": True}


# --------------------------------------------------------------------------- #
#  Start VM
# --------------------------------------------------------------------------- #

@router.post(
    "/vms/{vm_id}/start",
    response_model=VMActionResponse,
    summary="Start a VM",
    description="Powers on a stopped (SHUTOFF) virtual machine.",
)
async def start_vm(vm_id: str = Path(..., description="VM ID to start")):
    try:
        vm = vm_service.start_vm(vm_id)
        if not vm:
            raise HTTPException(status_code=404, detail=f"VM '{vm_id}' not found")
        return {
            "vm_id": vm_id,
            "action": "start",
            "status": vm["status"],
            "message": f"VM '{vm_id}' is starting",
        }
    except ValueError as e:
        raise HTTPException(status_code=409, detail=str(e))


# --------------------------------------------------------------------------- #
#  Stop VM
# --------------------------------------------------------------------------- #

@router.post(
    "/vms/{vm_id}/stop",
    response_model=VMActionResponse,
    summary="Stop a VM",
    description="Gracefully powers off a running (ACTIVE) virtual machine.",
)
async def stop_vm(vm_id: str = Path(..., description="VM ID to stop")):
    try:
        vm = vm_service.stop_vm(vm_id)
        if not vm:
            raise HTTPException(status_code=404, detail=f"VM '{vm_id}' not found")
        return {
            "vm_id": vm_id,
            "action": "stop",
            "status": vm["status"],
            "message": f"VM '{vm_id}' is stopping",
        }
    except ValueError as e:
        raise HTTPException(status_code=409, detail=str(e))


# --------------------------------------------------------------------------- #
#  Reboot VM
# --------------------------------------------------------------------------- #

@router.post(
    "/vms/{vm_id}/reboot",
    response_model=VMActionResponse,
    summary="Reboot a VM",
    description="""
Restarts a virtual machine.

- **SOFT**: Graceful restart (OS shutdown then start) — preferred
- **HARD**: Force restart (like unplugging the power) — use if SOFT fails
    """,
)
async def reboot_vm(
    vm_id: str = Path(..., description="VM ID to reboot"),
    body: RebootRequest = RebootRequest(),
):
    vm = vm_service.reboot_vm(vm_id, body.reboot_type)
    if not vm:
        raise HTTPException(status_code=404, detail=f"VM '{vm_id}' not found")
    return {
        "vm_id": vm_id,
        "action": f"reboot ({body.reboot_type})",
        "status": vm["status"],
        "message": f"VM '{vm_id}' is rebooting ({body.reboot_type})",
    }


# --------------------------------------------------------------------------- #
#  Resize VM
# --------------------------------------------------------------------------- #

@router.post(
    "/vms/{vm_id}/resize",
    response_model=VMActionResponse,
    summary="Resize a VM",
    description="Changes the hardware profile (flavor) of a VM. VM will enter VERIFY_RESIZE state.",
)
async def resize_vm(
    vm_id: str = Path(..., description="VM ID to resize"),
    body: VMResizeRequest = ...,
):
    try:
        vm = vm_service.resize_vm(vm_id, body.flavor_id)
        if not vm:
            raise HTTPException(status_code=404, detail=f"VM '{vm_id}' not found")
        return {
            "vm_id": vm_id,
            "action": "resize",
            "status": vm["status"],
            "message": f"VM '{vm_id}' is being resized to flavor '{body.flavor_id}'",
        }
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
