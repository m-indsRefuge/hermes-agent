# src/hermes/api/system.py
from fastapi import APIRouter
import psutil
from typing import Dict, Any
from ..config.settings import settings

router = APIRouter(prefix="/sys", tags=["system"])


@router.get("/info", response_model=Dict[str, Any])
async def sys_info():
    """Return lightweight system info (CPU, memory, disk)."""
    cpu = psutil.cpu_percent(interval=0.1)
    vm = psutil.virtual_memory()
    disks = {}
    for part in psutil.disk_partitions(all=False):
        try:
            usage = psutil.disk_usage(part.mountpoint)
            disks[part.device] = {
                "mountpoint": part.mountpoint,
                "fstype": part.fstype,
                "total": usage.total,
                "used": usage.used,
                "free": usage.free,
                "percent": usage.percent,
            }
        except Exception:
            continue
    return {
        "app": settings.APP_NAME,
        "cpu_percent": cpu,
        "memory": {
            "total": vm.total,
            "available": vm.available,
            "used": vm.used,
            "percent": vm.percent,
        },
        "disks": disks,
    }
