🖥️ OpenStack VM Lifecycle Management API
A production-ready REST API for managing OpenStack virtual machine lifecycle operations, built with FastAPI and Python 3.12.
> ⚡ **Mock Mode included** — runs fully without a real OpenStack cluster. Perfect for demos and development.
![Python](https://img.shields.io/badge/Python-3.12-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115-green)
![License](https://img.shields.io/badge/License-MIT-yellow)
---
📋 Table of Contents
Overview
Architecture
API Endpoints
Quick Start
Running Tests
Docker
Connecting to Real OpenStack
Design Decisions
Roadmap
---
Overview
This API manages the full VM lifecycle on an OpenStack cloud:
Operation	Description
Create	Provision a new VM from an OS image and hardware flavor
List / Get	View all VMs or a specific VM with full details
Start	Power on a stopped VM
Stop	Gracefully power off a running VM
Reboot	Soft (graceful) or Hard (force) restart
Resize	Change hardware profile (CPU/RAM/disk)
Delete	Permanently destroy a VM
What is OpenStack?
OpenStack is an open-source cloud platform (self-hosted AWS). Its Nova service manages virtual machines. This API wraps Nova's operations behind a clean, versioned REST interface.
What is FastAPI?
FastAPI is a modern Python web framework that auto-generates interactive documentation, validates all request/response data via Pydantic, and is among the fastest Python frameworks available.
---
Architecture
```
┌──────────────────────────────────────────────────────────┐
│                     HTTP Client                           │
│              (Browser / curl / Postman)                   │
└────────────────────────┬─────────────────────────────────┘
                         │ HTTP Request
┌────────────────────────▼─────────────────────────────────┐
│                  FastAPI Application                      │
│  ┌─────────────────────────────────────────────────────┐ │
│  │              Routers  (HTTP Layer)                  │ │
│  │   vms.py │ flavors.py │ images.py │ health.py       │ │
│  │   Parse requests, validate schemas, return JSON     │ │
│  └─────────────────────┬───────────────────────────────┘ │
│                        │                                  │
│  ┌─────────────────────▼───────────────────────────────┐ │
│  │            Services  (Business Logic)               │ │
│  │              vm_service.py                          │ │
│  │   Validation, orchestration, error handling         │ │
│  └─────────────────────┬───────────────────────────────┘ │
│                        │                                  │
│  ┌─────────────────────▼───────────────────────────────┐ │
│  │         OpenStack Client  (Data Layer)              │ │
│  │           openstack_client.py                       │ │
│  │   Abstracts real OpenStack SDK ↔ Mock mode          │ │
│  └─────────────────────┬───────────────────────────────┘ │
└────────────────────────┼─────────────────────────────────┘
                         │
         ┌───────────────┴────────────────┐
         │                                │
┌────────▼────────┐             ┌─────────▼──────────┐
│  Real OpenStack │             │    Mock In-Memory  │
│  Nova API       │             │    Data Store      │
│  (production)   │             │    (demo/dev)      │
└─────────────────┘             └────────────────────┘
```
Layer Responsibilities
Layer	File(s)	Responsibility
Router	`routers/*.py`	HTTP: parse requests, validate input, return responses
Service	`services/vm_service.py`	Business rules, cross-resource validation
Client	`core/openstack_client.py`	OpenStack API abstraction + mock
Models	`models/schemas.py`	Pydantic schemas for request/response
Config	`core/config.py`	Environment-driven configuration
---
API Endpoints
Base URL: `http://localhost:8000/api/v1`
Virtual Machines
Method	Endpoint	Description	Status Code
`GET`	`/vms`	List all VMs (optional `?status=ACTIVE` filter)	200
`GET`	`/vms/{vm_id}`	Get a specific VM's details	200 / 404
`POST`	`/vms`	Create (provision) a new VM	201
`DELETE`	`/vms/{vm_id}`	Delete a VM permanently	200 / 404
`POST`	`/vms/{vm_id}/start`	Start a stopped VM	200 / 404 / 409
`POST`	`/vms/{vm_id}/stop`	Stop a running VM	200 / 404 / 409
`POST`	`/vms/{vm_id}/reboot`	Reboot a VM (SOFT or HARD)	200 / 404
`POST`	`/vms/{vm_id}/resize`	Resize VM to a new flavor	200 / 400 / 404
Supporting Resources
Method	Endpoint	Description
`GET`	`/api/v1/flavors`	List hardware profiles (CPU/RAM/disk)
`GET`	`/api/v1/images`	List available OS images
`GET`	`/health`	API health check
Create VM — Request Body
```json
{
  "name": "web-server-01",
  "flavor_id": "2",
  "image_id": "img-001",
  "key_name": "my-keypair",
  "metadata": {
    "env": "production",
    "team": "backend"
  }
}
```
VM Response Example
```json
{
  "id": "vm-abc12345",
  "name": "web-server-01",
  "status": "ACTIVE",
  "flavor_id": "2",
  "image_id": "img-001",
  "ip_address": "192.168.1.42",
  "created_at": "2024-01-15T10:30:00",
  "updated_at": "2024-01-15T10:35:00",
  "key_name": "my-keypair",
  "metadata": {"env": "production"}
}
```
VM Status Values
Status	Meaning
`BUILD`	VM is being provisioned
`ACTIVE`	VM is running
`SHUTOFF`	VM is stopped
`REBOOT`	VM is rebooting
`VERIFY_RESIZE`	Resize pending confirmation
`ERROR`	VM is in an error state
---
Quick Start
Prerequisites
Python 3.10+ installed
Git installed
1. Clone the Repository
```bash
git clone https://github.com/YOUR_USERNAME/openstack-vm-api.git
cd openstack-vm-api
```
2. Create Virtual Environment
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Mac/Linux
python3 -m venv venv
source venv/bin/activate
```
3. Install Dependencies
```bash
pip install -r requirements.txt
```
4. Configure Environment (Optional)
```bash
copy .env.example .env
# Edit .env if needed — default mock mode works out of the box
```
5. Run the API
```bash
uvicorn app.main:app --reload
```
6. Open the Interactive Docs
URL	Description
http://localhost:8000/docs	Swagger UI — interactive, try every endpoint
http://localhost:8000/redoc	ReDoc — cleaner read-only documentation
http://localhost:8000/health	Health check
---
Running Tests
```bash
pytest tests/ -v
```
Expected output:
```
tests/test_vms.py::test_health_check          PASSED
tests/test_vms.py::test_root                  PASSED
tests/test_vms.py::test_list_flavors          PASSED
tests/test_vms.py::test_list_images           PASSED
tests/test_vms.py::test_list_vms              PASSED
tests/test_vms.py::test_get_vm_not_found      PASSED
tests/test_vms.py::test_get_existing_vm       PASSED
tests/test_vms.py::test_create_vm             PASSED
tests/test_vms.py::test_create_vm_invalid_flavor  PASSED
tests/test_vms.py::test_create_vm_invalid_image   PASSED
tests/test_vms.py::test_delete_vm             PASSED
tests/test_vms.py::test_delete_nonexistent_vm PASSED
tests/test_vms.py::test_stop_active_vm        PASSED
tests/test_vms.py::test_start_stopped_vm      PASSED
tests/test_vms.py::test_reboot_vm             PASSED
tests/test_vms.py::test_resize_vm             PASSED
tests/test_vms.py::test_filter_vms_by_status  PASSED

17 passed in 0.XX seconds
```
---
Docker
Build and Run
```bash
# Build image
docker build -t openstack-vm-api .

# Run container
docker run -p 8000:8000 openstack-vm-api
```
Docker Compose
```bash
docker-compose up
```
---
Connecting to Real OpenStack
By default the API runs in mock mode (no real OpenStack needed).
To connect to a real cluster, edit `.env`:
```env
MOCK_MODE=false
OS_AUTH_URL=https://your-openstack.example.com:5000/v3
OS_USERNAME=admin
OS_PASSWORD=your-password
OS_PROJECT_NAME=myproject
OS_USER_DOMAIN_NAME=Default
OS_PROJECT_DOMAIN_NAME=Default
```
Then install the OpenStack SDK:
```bash
pip install openstacksdk
```
The `OpenStackClient` class automatically detects real vs mock mode — no code changes needed.
---
Design Decisions
1. Mock Mode by Default
Problem: A real OpenStack cluster is expensive and complex to set up for a proof-of-concept.  
Decision: Built an in-memory mock that mirrors the real OpenStack API exactly. The `OpenStackClient` class provides identical interfaces for both modes — switching between them is a single env var change.
2. Clean 3-Layer Architecture
Decision: Router → Service → Client separation.  
Why: Each layer has one responsibility. You can swap FastAPI for Flask, OpenStack for AWS, without touching other layers. This is standard in production Python services.
3. Pydantic for Validation
Decision: All request/response data is validated via Pydantic models.  
Why: Automatic validation, serialization, and documentation generation. Invalid requests are rejected before reaching business logic.
4. API Versioning (`/api/v1/`)
Decision: All endpoints are prefixed with `/api/v1/`.  
Why: Allows introducing `/api/v2/` with breaking changes without affecting existing clients. Industry standard.
5. Consistent HTTP Status Codes
`200` — Success
`201` — Resource created
`400` — Bad request (invalid input)
`404` — Resource not found
`409` — Conflict (e.g., stopping an already-stopped VM)
6. Action Endpoints as Sub-Resources
Used `POST /vms/{id}/start` instead of `PATCH /vms/{id}` with `{"status": "ACTIVE"}`.  
Why: Actions that trigger side effects (start/stop/reboot) are clearer as named sub-resources. This is consistent with OpenStack's own API design.
---
Roadmap / Backlog
Phase 2 — Security & Persistence
[ ] JWT authentication middleware
[ ] Role-based access control (admin vs read-only)
[ ] PostgreSQL database with SQLAlchemy (replace in-memory store)
[ ] Alembic database migrations
Phase 3 — Async Operations
[ ] Celery + Redis for long-running tasks (VM creation can take minutes)
[ ] WebSocket endpoint for real-time VM status updates
[ ] Async polling endpoint: `GET /api/v1/operations/{op_id}`
Phase 4 — Observability
[ ] Prometheus metrics endpoint (`/metrics`)
[ ] Structured JSON logging with correlation IDs
[ ] OpenTelemetry distributed tracing
[ ] Grafana dashboard
Phase 5 — DevOps
[ ] GitHub Actions CI/CD pipeline (lint → test → build → deploy)
[ ] Kubernetes Helm chart
[ ] Multi-region support
[ ] Rate limiting per API token
Phase 6 — Extended Features
[ ] VM snapshots and backups
[ ] Volume (disk) management
[ ] Network/security group management
[ ] SSH key management
[ ] VM console access
---
Project Structure
```
openstack-vm-api/
├── app/
│   ├── main.py                  # FastAPI app, middleware, router registration
│   ├── core/
│   │   ├── config.py            # Pydantic Settings (env var driven)
│   │   └── openstack_client.py  # OpenStack SDK abstraction + mock
│   ├── models/
│   │   └── schemas.py           # Pydantic request/response models
│   ├── routers/
│   │   ├── vms.py               # VM lifecycle endpoints
│   │   ├── flavors.py           # Flavor listing
│   │   ├── images.py            # Image listing
│   │   └── health.py            # Health check
│   └── services/
│       └── vm_service.py        # Business logic layer
├── tests/
│   └── test_vms.py              # 17 pytest tests
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── .env.example
└── README.md
```
---
License
MIT License — see LICENSE for details.