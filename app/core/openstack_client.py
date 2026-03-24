"""
OpenStack Client - Abstraction layer for OpenStack Nova/Compute API.
Supports both real OpenStack connections and mock mode for demos/testing.
"""

import uuid
import random
from datetime import datetime, timedelta
from typing import Optional
from app.core.config import settings


# --------------------------------------------------------------------------- #
#  Mock Data Store (simulates an OpenStack cluster in memory)
# --------------------------------------------------------------------------- #

MOCK_FLAVORS = [
    {"id": "1", "name": "m1.tiny",   "vcpus": 1,  "ram": 512,   "disk": 1},
    {"id": "2", "name": "m1.small",  "vcpus": 1,  "ram": 2048,  "disk": 20},
    {"id": "3", "name": "m1.medium", "vcpus": 2,  "ram": 4096,  "disk": 40},
    {"id": "4", "name": "m1.large",  "vcpus": 4,  "ram": 8192,  "disk": 80},
    {"id": "5", "name": "m1.xlarge", "vcpus": 8,  "ram": 16384, "disk": 160},
]

MOCK_IMAGES = [
    {"id": "img-001", "name": "Ubuntu 22.04 LTS",    "status": "active", "size": 2361393152},
    {"id": "img-002", "name": "CentOS Stream 9",     "status": "active", "size": 1887436800},
    {"id": "img-003", "name": "Debian 12 Bookworm",  "status": "active", "size": 1073741824},
    {"id": "img-004", "name": "Rocky Linux 9",       "status": "active", "size": 1500000000},
    {"id": "img-005", "name": "Fedora 39",            "status": "active", "size": 2000000000},
]

# In-memory VM store
MOCK_VMS: dict = {
    "vm-aaa-111": {
        "id": "vm-aaa-111",
        "name": "web-server-01",
        "status": "ACTIVE",
        "flavor_id": "2",
        "image_id": "img-001",
        "ip_address": "192.168.1.10",
        "created_at": (datetime.utcnow() - timedelta(days=5)).isoformat(),
        "updated_at": datetime.utcnow().isoformat(),
        "key_name": "my-keypair",
        "metadata": {"env": "production", "team": "backend"},
    },
    "vm-bbb-222": {
        "id": "vm-bbb-222",
        "name": "db-server-01",
        "status": "SHUTOFF",
        "flavor_id": "4",
        "image_id": "img-002",
        "ip_address": "192.168.1.11",
        "created_at": (datetime.utcnow() - timedelta(days=2)).isoformat(),
        "updated_at": datetime.utcnow().isoformat(),
        "key_name": "my-keypair",
        "metadata": {"env": "production", "team": "data"},
    },
}


# --------------------------------------------------------------------------- #
#  OpenStack Client Class
# --------------------------------------------------------------------------- #

class OpenStackClient:
    """
    Abstraction over OpenStack Nova/Compute API.
    
    In mock mode: operates on an in-memory dict.
    In real mode: delegates to the `openstack` Python SDK.
    """

    def __init__(self):
        self.mock = settings.MOCK_MODE or not settings.OS_AUTH_URL
        if not self.mock:
            self._init_real_client()

    def _init_real_client(self):
        """Initialize real OpenStack SDK connection."""
        try:
            import openstack
            self.conn = openstack.connect(
                auth_url=settings.OS_AUTH_URL,
                project_name=settings.OS_PROJECT_NAME,
                username=settings.OS_USERNAME,
                password=settings.OS_PASSWORD,
                user_domain_name=settings.OS_USER_DOMAIN_NAME,
                project_domain_name=settings.OS_PROJECT_DOMAIN_NAME,
            )
        except Exception as e:
            print(f"⚠️  OpenStack connection failed, falling back to mock: {e}")
            self.mock = True

    # ------------------------------------------------------------------ #
    #  VM Operations
    # ------------------------------------------------------------------ #

    def list_vms(self) -> list:
        if self.mock:
            return list(MOCK_VMS.values())
        servers = self.conn.compute.servers()
        return [self._serialize_server(s) for s in servers]

    def get_vm(self, vm_id: str) -> Optional[dict]:
        if self.mock:
            return MOCK_VMS.get(vm_id)
        server = self.conn.compute.find_server(vm_id)
        return self._serialize_server(server) if server else None

    def create_vm(self, name: str, flavor_id: str, image_id: str,
                  key_name: Optional[str] = None, metadata: Optional[dict] = None) -> dict:
        if self.mock:
            vm_id = f"vm-{uuid.uuid4().hex[:8]}"
            vm = {
                "id": vm_id,
                "name": name,
                "status": "BUILD",
                "flavor_id": flavor_id,
                "image_id": image_id,
                "ip_address": f"192.168.1.{random.randint(20, 250)}",
                "created_at": datetime.utcnow().isoformat(),
                "updated_at": datetime.utcnow().isoformat(),
                "key_name": key_name,
                "metadata": metadata or {},
            }
            MOCK_VMS[vm_id] = vm
            return vm
        server = self.conn.compute.create_server(
            name=name,
            flavor_id=flavor_id,
            image_id=image_id,
            key_name=key_name,
            metadata=metadata or {},
        )
        return self._serialize_server(server)

    def delete_vm(self, vm_id: str) -> bool:
        if self.mock:
            if vm_id in MOCK_VMS:
                del MOCK_VMS[vm_id]
                return True
            return False
        server = self.conn.compute.find_server(vm_id)
        if not server:
            return False
        self.conn.compute.delete_server(vm_id)
        return True

    def start_vm(self, vm_id: str) -> Optional[dict]:
        if self.mock:
            return self._mock_action(vm_id, "ACTIVE")
        self.conn.compute.start_server(vm_id)
        return self.get_vm(vm_id)

    def stop_vm(self, vm_id: str) -> Optional[dict]:
        if self.mock:
            return self._mock_action(vm_id, "SHUTOFF")
        self.conn.compute.stop_server(vm_id)
        return self.get_vm(vm_id)

    def reboot_vm(self, vm_id: str, reboot_type: str = "SOFT") -> Optional[dict]:
        if self.mock:
            return self._mock_action(vm_id, "REBOOT")
        self.conn.compute.reboot_server(vm_id, reboot_type=reboot_type)
        return self.get_vm(vm_id)

    def resize_vm(self, vm_id: str, flavor_id: str) -> Optional[dict]:
        if self.mock:
            vm = MOCK_VMS.get(vm_id)
            if vm:
                vm["flavor_id"] = flavor_id
                vm["status"] = "VERIFY_RESIZE"
                vm["updated_at"] = datetime.utcnow().isoformat()
            return vm
        self.conn.compute.resize_server(vm_id, flavor_id)
        return self.get_vm(vm_id)

    # ------------------------------------------------------------------ #
    #  Flavors & Images
    # ------------------------------------------------------------------ #

    def list_flavors(self) -> list:
        if self.mock:
            return MOCK_FLAVORS
        return [self._serialize_flavor(f) for f in self.conn.compute.flavors()]

    def list_images(self) -> list:
        if self.mock:
            return MOCK_IMAGES
        return [self._serialize_image(i) for i in self.conn.image.images()]

    # ------------------------------------------------------------------ #
    #  Helpers
    # ------------------------------------------------------------------ #

    def _mock_action(self, vm_id: str, new_status: str) -> Optional[dict]:
        vm = MOCK_VMS.get(vm_id)
        if vm:
            vm["status"] = new_status
            vm["updated_at"] = datetime.utcnow().isoformat()
        return vm

    def _serialize_server(self, server) -> dict:
        """Convert OpenStack SDK server object to dict."""
        networks = server.addresses or {}
        ip = None
        for net_list in networks.values():
            if net_list:
                ip = net_list[0].get("addr")
                break
        return {
            "id": server.id,
            "name": server.name,
            "status": server.status,
            "flavor_id": server.flavor.get("id") if server.flavor else None,
            "image_id": server.image.get("id") if server.image else None,
            "ip_address": ip,
            "created_at": str(server.created_at),
            "updated_at": str(server.updated_at),
            "key_name": server.key_name,
            "metadata": server.metadata or {},
        }

    def _serialize_flavor(self, f) -> dict:
        return {"id": f.id, "name": f.name, "vcpus": f.vcpus, "ram": f.ram, "disk": f.disk}

    def _serialize_image(self, i) -> dict:
        return {"id": i.id, "name": i.name, "status": i.status, "size": i.size}


# Singleton instance
openstack_client = OpenStackClient()
