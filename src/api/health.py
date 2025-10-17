"""
Health check API for deployment monitoring
"""
import os
import psutil
from datetime import datetime
from typing import Dict, Any

class HealthChecker:
    """Health check utilities for the bot"""
    
    def __init__(self):
        self.start_time = datetime.now()
    
    def get_health_status(self) -> Dict[str, Any]:
        """Get comprehensive health status"""
        try:
            # Basic system info
            cpu_percent = psutil.cpu_percent(interval=1)
            memory = psutil.virtual_memory()
            disk = psutil.disk_usage('/')
            
            # Process info
            process = psutil.Process()
            process_memory = process.memory_info()
            
            # Uptime
            uptime = datetime.now() - self.start_time
            
            return {
                "status": "healthy",
                "timestamp": datetime.now().isoformat(),
                "uptime_seconds": int(uptime.total_seconds()),
                "system": {
                    "cpu_percent": cpu_percent,
                    "memory_total": memory.total,
                    "memory_available": memory.available,
                    "memory_percent": memory.percent,
                    "disk_total": disk.total,
                    "disk_free": disk.free,
                    "disk_percent": (disk.used / disk.total) * 100
                },
                "process": {
                    "pid": process.pid,
                    "memory_rss": process_memory.rss,
                    "memory_vms": process_memory.vms,
                    "cpu_percent": process.cpu_percent()
                },
                "environment": {
                    "python_version": os.sys.version,
                    "deployment_env": os.getenv("DEPLOYMENT_ENV", "development")
                }
            }
        except Exception as e:
            return {
                "status": "unhealthy",
                "timestamp": datetime.now().isoformat(),
                "error": str(e)
            }
    
    def is_healthy(self) -> bool:
        """Simple health check"""
        try:
            status = self.get_health_status()
            return status["status"] == "healthy"
        except:
            return False

# Global health checker instance
health_checker = HealthChecker()
