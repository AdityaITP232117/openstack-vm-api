"""
Tests for the OpenStack VM Lifecycle API.
Run with: pytest tests/ -v
"""

import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


# --------------------------------------------------------------------------- #
#  Health
# --------------------------------------------------------------------------- #

def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert "version" in data
    assert "mode" in data


def test_root():
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert "name" in data
    assert "docs" in data


# --------------------------------------------------------------------------- #
#  Flavors
# --------------------------------------------------------------------------- #

def test_list_flavors():
    response = client.get("/api/v1/flavors")
    assert response.status_code == 200
    data = response.json()
    assert "flavors" in data
    assert data["total"] > 0
    flavor = data["flavors"][0]
    assert "id" in flavor
    assert "vcpus" in flavor
    assert "ram" in flavor


# --------------------------------------------------------------------------- #
#  Images
# --------------------------------------------------------------------------- #

def test_list_images():
    response = client.get("/api/v1/images")
    assert response.status_code == 200
    data = response.json()
    assert "images" in data
    assert data["total"] > 0


# --------------------------------------------------------------------------- #
#  VM CRUD
# --------------------------------------------------------------------------- #

def test_list_vms():
    response = client.get("/api/v1/vms")
    assert response.status_code == 200
    data = response.json()
    assert "vms" in data
    assert "total" in data


def test_get_vm_not_found():
    response = client.get("/api/v1/vms/nonexistent-id")
    assert response.status_code == 404


def test_get_existing_vm():
    response = client.get("/api/v1/vms/vm-aaa-111")
    assert response.status_code == 200
    vm = response.json()
    assert vm["id"] == "vm-aaa-111"
    assert vm["name"] == "web-server-01"


def test_create_vm():
    payload = {
        "name": "test-vm-01",
        "flavor_id": "2",
        "image_id": "img-001",
        "key_name": "test-key",
        "metadata": {"env": "test"},
    }
    response = client.post("/api/v1/vms", json=payload)
    assert response.status_code == 201
    vm = response.json()
    assert vm["name"] == "test-vm-01"
    assert vm["status"] == "BUILD"
    assert "id" in vm
    return vm["id"]


def test_create_vm_invalid_flavor():
    payload = {
        "name": "bad-vm",
        "flavor_id": "invalid-flavor",
        "image_id": "img-001",
    }
    response = client.post("/api/v1/vms", json=payload)
    assert response.status_code == 400


def test_create_vm_invalid_image():
    payload = {
        "name": "bad-vm",
        "flavor_id": "2",
        "image_id": "invalid-image",
    }
    response = client.post("/api/v1/vms", json=payload)
    assert response.status_code == 400


def test_delete_vm():
    # First create a VM
    payload = {"name": "delete-me", "flavor_id": "1", "image_id": "img-001"}
    create_response = client.post("/api/v1/vms", json=payload)
    vm_id = create_response.json()["id"]

    # Then delete it
    response = client.delete(f"/api/v1/vms/{vm_id}")
    assert response.status_code == 200
    assert response.json()["success"] is True

    # Confirm it's gone
    get_response = client.get(f"/api/v1/vms/{vm_id}")
    assert get_response.status_code == 404


def test_delete_nonexistent_vm():
    response = client.delete("/api/v1/vms/does-not-exist")
    assert response.status_code == 404


# --------------------------------------------------------------------------- #
#  VM Actions
# --------------------------------------------------------------------------- #

def test_stop_active_vm():
    response = client.post("/api/v1/vms/vm-aaa-111/stop")
    assert response.status_code == 200
    data = response.json()
    assert data["action"] == "stop"


def test_start_stopped_vm():
    response = client.post("/api/v1/vms/vm-bbb-222/start")
    assert response.status_code == 200
    data = response.json()
    assert data["action"] == "start"


def test_reboot_vm():
    response = client.post("/api/v1/vms/vm-aaa-111/reboot", json={"reboot_type": "SOFT"})
    assert response.status_code == 200
    data = response.json()
    assert "reboot" in data["action"]


def test_resize_vm():
    response = client.post("/api/v1/vms/vm-aaa-111/resize", json={"flavor_id": "3"})
    assert response.status_code == 200
    data = response.json()
    assert data["action"] == "resize"


def test_filter_vms_by_status():
    response = client.get("/api/v1/vms?status=ACTIVE")
    assert response.status_code == 200
    data = response.json()
    for vm in data["vms"]:
        assert vm["status"] == "ACTIVE"
