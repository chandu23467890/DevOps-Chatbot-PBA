from fastapi import APIRouter, HTTPException, Query
from typing import List, Optional
import logging

from app.models.knowledge import CommandSuggestion

router = APIRouter()
logger = logging.getLogger(__name__)


# Command database
COMMANDS_DB = {
    "docker": [
        CommandSuggestion(
            command="docker ps",
            description="List running containers",
            category="container_management",
            platform="docker",
            usage_example="docker ps -a  # Show all containers including stopped",
            tags=["containers", "listing"],
            difficulty="beginner"
        ),
        CommandSuggestion(
            command="docker logs <container>",
            description="View container logs",
            category="troubleshooting",
            platform="docker",
            usage_example="docker logs -f my_container  # Follow logs in real-time",
            tags=["logs", "debugging"],
            difficulty="beginner"
        ),
        CommandSuggestion(
            command="docker run -d --name <name> <image>",
            description="Run a container in detached mode",
            category="container_management",
            platform="docker",
            usage_example="docker run -d --name web nginx:latest",
            tags=["containers", "deployment"],
            difficulty="beginner"
        ),
        CommandSuggestion(
            command="docker build -t <tag> <path>",
            description="Build a Docker image",
            category="image_management",
            platform="docker",
            usage_example="docker build -t myapp:1.0 ./app",
            tags=["images", "build"],
            difficulty="intermediate"
        ),
        CommandSuggestion(
            command="docker-compose up -d",
            description="Start services in detached mode",
            category="orchestration",
            platform="docker",
            usage_example="docker-compose up -d --build  # Rebuild and start",
            tags=["compose", "services"],
            difficulty="intermediate"
        )
    ],
    "kubectl": [
        CommandSuggestion(
            command="kubectl get pods",
            description="List all pods",
            category="resource_management",
            platform="kubectl",
            usage_example="kubectl get pods -n kube-system  # List in specific namespace",
            tags=["pods", "listing"],
            difficulty="beginner"
        ),
        CommandSuggestion(
            command="kubectl describe pod <pod>",
            description="Get detailed pod information",
            category="troubleshooting",
            platform="kubectl",
            usage_example="kubectl describe pod my-pod-xyz",
            tags=["pods", "debugging"],
            difficulty="beginner"
        ),
        CommandSuggestion(
            command="kubectl logs <pod>",
            description="View pod logs",
            category="troubleshooting",
            platform="kubectl",
            usage_example="kubectl logs -f my-pod-xyz  # Follow logs",
            tags=["logs", "debugging"],
            difficulty="beginner"
        ),
        CommandSuggestion(
            command="kubectl apply -f <file>",
            description="Apply configuration from file",
            category="deployment",
            platform="kubectl",
            usage_example="kubectl apply -f deployment.yaml",
            tags=["deployment", "yaml"],
            difficulty="intermediate"
        ),
        CommandSuggestion(
            command="kubectl scale deployment <name> --replicas=<count>",
            description="Scale a deployment",
            category="scaling",
            platform="kubectl",
            usage_example="kubectl scale deployment web --replicas=3",
            tags=["scaling", "deployment"],
            difficulty="intermediate"
        )
    ],
    "git": [
        CommandSuggestion(
            command="git status",
            description="Show repository status",
            category="status",
            platform="git",
            usage_example="git status -s  # Short format",
            tags=["status", "repository"],
            difficulty="beginner"
        ),
        CommandSuggestion(
            command="git add .",
            description="Stage all changes",
            category="staging",
            platform="git",
            usage_example="git add file.txt  # Stage specific file",
            tags=["staging", "changes"],
            difficulty="beginner"
        ),
        CommandSuggestion(
            command="git commit -m \"message\"",
            description="Commit staged changes",
            category="commit",
            platform="git",
            usage_example="git commit -am \"Fix bug in authentication\"",
            tags=["commit", "changes"],
            difficulty="beginner"
        ),
        CommandSuggestion(
            command="git pull origin <branch>",
            description="Pull changes from remote",
            category="synchronization",
            platform="git",
            usage_example="git pull origin main",
            tags=["pull", "remote"],
            difficulty="beginner"
        ),
        CommandSuggestion(
            command="git merge <branch>",
            description="Merge another branch",
            category="branching",
            platform="git",
            usage_example="git merge feature-branch --no-ff",
            tags=["merge", "branching"],
            difficulty="intermediate"
        )
    ],
    "linux": [
        CommandSuggestion(
            command="top",
            description="Monitor system processes",
            category="monitoring",
            platform="linux",
            usage_example="top -p 1234  # Monitor specific process",
            tags=["processes", "monitoring"],
            difficulty="beginner"
        ),
        CommandSuggestion(
            command="df -h",
            description="Check disk usage",
            category="storage",
            platform="linux",
            usage_example="df -h /var/log  # Check specific directory",
            tags=["disk", "storage"],
            difficulty="beginner"
        ),
        CommandSuggestion(
            command="free -h",
            description="Check memory usage",
            category="memory",
            platform="linux",
            usage_example="free -h -s 5  # Update every 5 seconds",
            tags=["memory", "monitoring"],
            difficulty="beginner"
        ),
        CommandSuggestion(
            command="ps aux",
            description="List running processes",
            category="processes",
            platform="linux",
            usage_example="ps aux | grep nginx  # Filter processes",
            tags=["processes", "listing"],
            difficulty="beginner"
        ),
        CommandSuggestion(
            command="netstat -tulpn",
            description="Show network connections",
            category="networking",
            platform="linux",
            usage_example="netstat -tulpn | grep :80",
            tags=["network", "connections"],
            difficulty="intermediate"
        )
    ]
}


@router.get("/suggest", response_model=List[CommandSuggestion])
async def suggest_commands(
    q: str = Query(..., description="Query to search for commands"),
    platform: Optional[str] = Query(None, description="Filter by platform"),
    category: Optional[str] = Query(None, description="Filter by category"),
    difficulty: Optional[str] = Query(None, description="Filter by difficulty")
):
    """Suggest commands based on query and filters"""
    try:
        query_lower = q.lower()
        suggestions = []
        
        # Search through all platforms
        platforms_to_search = [platform] if platform else COMMANDS_DB.keys()
        
        for plat in platforms_to_search:
            if plat not in COMMANDS_DB:
                continue
                
            for command in COMMANDS_DB[plat]:
                # Apply filters
                if category and command.category != category:
                    continue
                if difficulty and command.difficulty != difficulty:
                    continue
                
                # Check if query matches
                if (query_lower in command.command.lower() or
                    query_lower in command.description.lower() or
                    any(query_lower in tag.lower() for tag in command.tags)):
                    suggestions.append(command)
        
        # Sort by relevance (exact matches first)
        suggestions.sort(key=lambda x: (
            query_lower in x.command.lower(),
            query_lower in x.description.lower()
        ), reverse=True)
        
        return suggestions[:10]  # Limit to 10 results
        
    except Exception as e:
        logger.error(f"Error suggesting commands: {e}")
        raise HTTPException(status_code=500, detail="Failed to suggest commands")


@router.get("/platforms", response_model=List[str])
async def get_platforms():
    """Get available command platforms"""
    try:
        return list(COMMANDS_DB.keys())
    except Exception as e:
        logger.error(f"Error getting platforms: {e}")
        raise HTTPException(status_code=500, detail="Failed to get platforms")


@router.get("/categories", response_model=List[str])
async def get_categories(platform: Optional[str] = Query(None)):
    """Get available categories for a platform"""
    try:
        categories = set()
        
        platforms_to_search = [platform] if platform else COMMANDS_DB.keys()
        
        for plat in platforms_to_search:
            if plat in COMMANDS_DB:
                for command in COMMANDS_DB[plat]:
                    categories.add(command.category)
        
        return sorted(list(categories))
        
    except Exception as e:
        logger.error(f"Error getting categories: {e}")
        raise HTTPException(status_code=500, detail="Failed to get categories")


@router.get("/popular", response_model=List[CommandSuggestion])
async def get_popular_commands(platform: Optional[str] = Query(None)):
    """Get popular commands for a platform"""
    try:
        popular_commands = []
        
        platforms_to_search = [platform] if platform else COMMANDS_DB.keys()
        
        for plat in platforms_to_search:
            if plat not in COMMANDS_DB:
                continue
            
            # Return first 3 commands from each platform (considered popular)
            popular_commands.extend(COMMANDS_DB[plat][:3])
        
        return popular_commands[:10]  # Limit to 10 results
        
    except Exception as e:
        logger.error(f"Error getting popular commands: {e}")
        raise HTTPException(status_code=500, detail="Failed to get popular commands")
