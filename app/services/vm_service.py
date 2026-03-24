"""
VM Service - Business logic layer for VM lifecycle operations.
Sits between the HTTP routers and the OpenStack client.
"""

from typing import Optional
from app.core.openstack_client import openstack_client
from app.models.schemas import VMCreateRequest


class VMService:
    """Handles all VM lifecycle business logic."""

    def list_vms(self, status_filter: Optional[str] = None) -> dict:
        vms = openstack_client.list_vms()
        if status_filter:
            vms = [v for v in vms if v["status"].upper() == status_filter.upper()]
        return {"total": len(vms), "vms": vms}

    def get_vm(self, vm_id: str) -> Optional[dict]:
        return openstack_client.get_vm(vm_id)

    def create_vm(self, request: VMCreateRequest) -> dict:
        # Validate flavor exists
        flavors = openstack_client.list_flavors()
        flavor_ids = [f["id"] for f in flavors]
        if request.flavor_id not in flavor_ids:
            raise ValueError(f"Flavor '{request.flavor_id}' not found. Available: {flavor_ids}")

        # Validate image exists
        images = openstack_client.list_images()
        image_ids = [i["id"] for i in images]
        if request.image_id not in image_ids:
            raise ValueError(f"Image '{request.image_id}' not found. Available: {image_ids}")

        return openstack_client.create_vm(
            name=request.name,
            flavor_id=request.flavor_id,
            image_id=request.image_id,
            key_name=request.key_name,
            metadata=request.metadata,
        )

    def delete_vm(self, vm_id: str) -> bool:
        return openstack_client.delete_vm(vm_id)

    def start_vm(self, vm_id: str) -> Optional[dict]:
        vm = openstack_client.get_vm(vm_id)
        if not vm:
            return None
        if vm["status"] == "ACTIVE":
            raise ValueError("VM is already running")
        return openstack_client.start_vm(vm_id)

    def stop_vm(self, vm_id: str) -> Optional[dict]:
        vm = openstack_client.get_vm(vm_id)
        if not vm:
            return None
        if vm["status"] == "SHUTOFF":
            raise ValueError("VM is already stopped")
        return openstack_client.stop_vm(vm_id)

    def reboot_vm(self, vm_id: str, reboot_type: str = "SOFT") -> Optional[dict]:
        vm = openstack_client.get_vm(vm_id)
        if not vm:
            return None
        return openstack_client.reboot_vm(vm_id, reboot_type)

    def resize_vm(self, vm_id: str, flavor_id: str) -> Optional[dict]:
        vm = openstack_client.get_vm(vm_id)
        if not vm:
            return None
        flavors = openstack_client.list_flavors()
        flavor_ids = [f["id"] for f in flavors]
        if flavor_id not in flavor_ids:
            raise ValueError(f"Flavor '{flavor_id}' not found")
        if vm["flavor_id"] == flavor_id:
            raise ValueError("VM already uses this flavor")
        return openstack_client.resize_vm(vm_id, flavor_id)


vm_service = VMService()
