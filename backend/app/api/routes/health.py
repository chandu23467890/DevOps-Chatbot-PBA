from fastapi import APIRouter, HTTPException, Depends
from typing import Dict, Any
import logging
import asyncio
from datetime import datetime

from app.core.database import get_db, get_redis
from app.main import app

router = APIRouter()
logger = logging.getLogger(__name__)


@router.get("/", response_model=Dict[str, Any])
async def health_check():
    """Comprehensive health check endpoint"""
    try:
        health_status = {
            "status": "healthy",
            "timestamp": datetime.utcnow().isoformat(),
            "version": "1.0.0",
            "services": {}
        }
        
        # Check database connectivity
        try:
            db = await get_db()
            await db.command('ping')
            health_status["services"]["database"] = {
                "status": "healthy",
                "type": "mongodb"
            }
        except Exception as e:
            logger.error(f"Database health check failed: {e}")
            health_status["services"]["database"] = {
                "status": "unhealthy",
                "error": str(e),
                "type": "mongodb"
            }
            health_status["status"] = "degraded"
        
        # Check Redis connectivity
        try:
            redis_client = await get_redis()
            await redis_client.ping()
            health_status["services"]["redis"] = {
                "status": "healthy",
                "type": "redis"
            }
        except Exception as e:
            logger.error(f"Redis health check failed: {e}")
            health_status["services"]["redis"] = {
                "status": "unhealthy",
                "error": str(e),
                "type": "redis"
            }
            health_status["status"] = "degraded"
        
        # Check AI service
        try:
            ai_service = getattr(app.state, 'ai_service', None)
            if ai_service:
                health_status["services"]["ai_service"] = {
                    "status": "healthy",
                    "type": "ai_service"
                }
            else:
                health_status["services"]["ai_service"] = {
                    "status": "unhealthy",
                    "error": "AI service not initialized",
                    "type": "ai_service"
                }
                health_status["status"] = "degraded"
        except Exception as e:
            logger.error(f"AI service health check failed: {e}")
            health_status["services"]["ai_service"] = {
                "status": "unhealthy",
                "error": str(e),
                "type": "ai_service"
            }
            health_status["status"] = "degraded"
        
        return health_status
        
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        return {
            "status": "unhealthy",
            "timestamp": datetime.utcnow().isoformat(),
            "error": str(e)
        }


@router.get("/simple", response_model=Dict[str, str])
async def simple_health():
    """Simple health check for load balancers"""
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat()
    }


@router.get("/ready", response_model=Dict[str, Any])
async def readiness_check():
    """Readiness check for Kubernetes"""
    try:
        # Check if essential services are ready
        checks = []
        
        # Database check
        try:
            db = await get_db()
            await db.command('ping')
            checks.append({"name": "database", "ready": True})
        except:
            checks.append({"name": "database", "ready": False})
        
        # AI service check
        try:
            ai_service = getattr(app.state, 'ai_service', None)
            checks.append({"name": "ai_service", "ready": ai_service is not None})
        except:
            checks.append({"name": "ai_service", "ready": False})
        
        # Determine overall readiness
        all_ready = all(check["ready"] for check in checks)
        
        return {
            "ready": all_ready,
            "checks": checks,
            "timestamp": datetime.utcnow().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Readiness check failed: {e}")
        return {
            "ready": False,
            "error": str(e),
            "timestamp": datetime.utcnow().isoformat()
        }


@router.get("/live", response_model=Dict[str, str])
async def liveness_check():
    """Liveness check for Kubernetes"""
    return {
        "alive": "true",
        "timestamp": datetime.utcnow().isoformat()
    }


@router.get("/metrics", response_model=Dict[str, Any])
async def metrics():
    """Basic metrics endpoint"""
    try:
        # Get basic metrics
        metrics_data = {
            "timestamp": datetime.utcnow().isoformat(),
            "uptime": "0s",  # Would calculate actual uptime
            "memory_usage": "unknown",
            "cpu_usage": "unknown"
        }
        
        # Try to get database stats
        try:
            db = await get_db()
            stats = await db.command("dbStats")
            metrics_data["database"] = {
                "collections": stats.get("collections", 0),
                "data_size": stats.get("dataSize", 0),
                "index_size": stats.get("indexSize", 0)
            }
        except Exception as e:
            logger.error(f"Failed to get database stats: {e}")
            metrics_data["database"] = {"error": str(e)}
        
        return metrics_data
        
    except Exception as e:
        logger.error(f"Metrics check failed: {e}")
        return {
            "error": str(e),
            "timestamp": datetime.utcnow().isoformat()
        }
