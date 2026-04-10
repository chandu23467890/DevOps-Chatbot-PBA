from fastapi import APIRouter, HTTPException
from typing import List
import logging

router = APIRouter()
logger = logging.getLogger(__name__)


@router.get("/", response_model=List[str])
async def get_quick_suggestions():
    """Get quick suggestion buttons for the chat interface"""
    try:
        suggestions = [
            "Fix deployment error",
            "Docker issue troubleshooting",
            "CI/CD pipeline help",
            "Kubernetes debugging",
            "Configuration problem",
            "Performance optimization",
            "Git workflow issues",
            "Network connectivity problems",
            "Security best practices",
            "Log analysis help"
        ]
        
        return suggestions
        
    except Exception as e:
        logger.error(f"Error getting suggestions: {e}")
        raise HTTPException(status_code=500, detail="Failed to get suggestions")


@router.get("/category/{category}", response_model=List[str])
async def get_suggestions_by_category(category: str):
    """Get suggestions for a specific category"""
    try:
        category_suggestions = {
            "docker": [
                "Docker container won't start",
                "How to optimize Docker images",
                "Docker networking issues",
                "Docker compose troubleshooting",
                "Container resource limits"
            ],
            "kubernetes": [
                "Pod stuck in pending state",
                "Kubernetes service not working",
                "Helm chart deployment issues",
                "Kubernetes scaling problems",
                "RBAC permissions troubleshooting"
            ],
            "cicd": [
                "Pipeline keeps failing",
                "Deployment rollback strategies",
                "CI/CD best practices",
                "Automated testing setup",
                "Environment management"
            ],
            "git": [
                "Merge conflict resolution",
                "Git workflow optimization",
                "Branch management strategies",
                "Git hooks setup",
                "Repository organization"
            ],
            "monitoring": [
                "Set up application monitoring",
                "Performance bottleneck analysis",
                "Log aggregation setup",
                "Alert configuration",
                "Metrics collection"
            ]
        }
        
        suggestions = category_suggestions.get(category.lower(), [])
        
        if not suggestions:
            raise HTTPException(status_code=404, detail="Category not found")
        
        return suggestions
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting category suggestions: {e}")
        raise HTTPException(status_code=500, detail="Failed to get suggestions")
