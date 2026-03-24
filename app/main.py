"""
OpenStack VM Lifecycle Management API
A FastAPI-based REST API for managing OpenStack virtual machine lifecycle operations.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from app.routers import vms, flavors, images, health
from app.core.config import settings


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan handler for startup/shutdown events."""
    print(f"🚀 Starting {settings.APP_NAME} v{settings.APP_VERSION}")
    yield
    print("🛑 Shutting down API server")


app = FastAPI(
    title=settings.APP_NAME,
    description="""
## OpenStack VM Lifecycle Management API

A production-ready REST API for managing OpenStack virtual machines.

### Features
- **VM Lifecycle**: Create, list, get, start, stop, reboot, resize, and delete VMs
- **Flavors**: List available VM hardware configurations
- **Images**: List available OS images
- **Mock Mode**: Works without a real OpenStack cluster (great for demos!)

### Architecture
Built with FastAPI + Python, following clean architecture principles:
- **Routers** → HTTP layer (request/response)
- **Services** → Business logic
- **Models** → Data schemas (Pydantic)
- **Core** → Config, auth, OpenStack client

### Authentication
Use the `X-Auth-Token` header with your OpenStack token.
For demo mode, use token: `demo-token-12345`
    """,
    version=settings.APP_VERSION,
    contact={
        "name": "VM API Team",
        "email": "api@example.com",
    },
    license_info={
        "name": "MIT",
    },
    lifespan=lifespan,
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(health.router, tags=["Health"])
app.include_router(vms.router, prefix="/api/v1", tags=["Virtual Machines"])
app.include_router(flavors.router, prefix="/api/v1", tags=["Flavors"])
app.include_router(images.router, prefix="/api/v1", tags=["Images"])


@app.get("/", tags=["Root"])
async def root():
    """Root endpoint - API information."""
    return {
        "name": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "docs": "/docs",
        "redoc": "/redoc",
        "health": "/health",
        "api_base": "/api/v1",
    }
