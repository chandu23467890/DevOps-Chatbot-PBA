import logging
from typing import List, Optional
from motor.motor_asyncio import AsyncIOMotorDatabase
import numpy as np

from app.core.database import get_db
from app.models.knowledge import KnowledgeBaseModel

logger = logging.getLogger(__name__)


class KnowledgeService:
    def __init__(self):
        self.db: Optional[AsyncIOMotorDatabase] = None
    
    async def initialize(self):
        """Initialize the service"""
        self.db = await get_db()
    
    async def create_knowledge_item(self, item: KnowledgeBaseModel) -> str:
        """Create a new knowledge base item"""
        try:
            result = await self.db.knowledge_base.insert_one(item.dict(by_alias=True))
            return str(result.inserted_id)
        except Exception as e:
            logger.error(f"Error creating knowledge item: {e}")
            raise
    
    async def get_knowledge_by_id(self, item_id: str) -> Optional[KnowledgeBaseModel]:
        """Get knowledge item by ID"""
        try:
            from bson import ObjectId
            document = await self.db.knowledge_base.find_one({"_id": ObjectId(item_id)})
            if document:
                return KnowledgeBaseModel(**document)
            return None
        except Exception as e:
            logger.error(f"Error getting knowledge item: {e}")
            return None
    
    async def get_by_category(self, category: str) -> List[KnowledgeBaseModel]:
        """Get knowledge items by category"""
        try:
            cursor = self.db.knowledge_base.find({"category": category, "is_active": True})
            documents = await cursor.to_list(length=100)
            return [KnowledgeBaseModel(**doc) for doc in documents]
        except Exception as e:
            logger.error(f"Error getting knowledge by category: {e}")
            return []
    
    async def get_by_indices(self, indices: List[int]) -> List[KnowledgeBaseModel]:
        """Get knowledge items by FAISS indices"""
        try:
            # This is a simplified implementation
            # In practice, you'd map FAISS indices to document IDs
            cursor = self.db.knowledge_base.find({"is_active": True}).limit(len(indices))
            documents = await cursor.to_list(length=len(indices))
            return [KnowledgeBaseModel(**doc) for doc in documents]
        except Exception as e:
            logger.error(f"Error getting knowledge by indices: {e}")
            return []
    
    async def search_knowledge(self, query: str, limit: int = 10) -> List[KnowledgeBaseModel]:
        """Search knowledge base"""
        try:
            # Text search using MongoDB
            cursor = self.db.knowledge_base.find(
                {
                    "$text": {"$search": query},
                    "is_active": True
                },
                {"score": {"$meta": "textScore"}}
            ).sort([("score", {"$meta": "textScore"})]).limit(limit)
            
            documents = await cursor.to_list(length=limit)
            return [KnowledgeBaseModel(**doc) for doc in documents]
        except Exception as e:
            logger.error(f"Error searching knowledge: {e}")
            return []
    
    async def update_knowledge_item(self, item_id: str, update_data: dict) -> bool:
        """Update knowledge item"""
        try:
            from bson import ObjectId
            result = await self.db.knowledge_base.update_one(
                {"_id": ObjectId(item_id)},
                {"$set": update_data}
            )
            return result.modified_count > 0
        except Exception as e:
            logger.error(f"Error updating knowledge item: {e}")
            return False
    
    async def delete_knowledge_item(self, item_id: str) -> bool:
        """Delete knowledge item (soft delete)"""
        try:
            from bson import ObjectId
            result = await self.db.knowledge_base.update_one(
                {"_id": ObjectId(item_id)},
                {"$set": {"is_active": False}}
            )
            return result.modified_count > 0
        except Exception as e:
            logger.error(f"Error deleting knowledge item: {e}")
            return False
    
    async def get_all_categories(self) -> List[str]:
        """Get all unique categories"""
        try:
            categories = await self.db.knowledge_base.distinct("category", {"is_active": True})
            return categories
        except Exception as e:
            logger.error(f"Error getting categories: {e}")
            return []
    
    async def seed_knowledge_base(self):
        """Seed the knowledge base with initial data"""
        try:
            initial_data = [
                {
                    "title": "Docker Container Troubleshooting",
                    "content": "When Docker containers fail to start, check: 1) Image availability with 'docker images', 2) Container logs with 'docker logs <container>', 3) Resource usage with 'docker stats', 4) Network connectivity with 'docker network ls'. Common issues include port conflicts, insufficient resources, and incorrect configurations.",
                    "category": "docker",
                    "tags": ["docker", "troubleshooting", "containers"],
                    "keywords": ["docker", "container", "error", "troubleshoot"]
                },
                {
                    "title": "Kubernetes Pod Issues",
                    "content": "For Kubernetes pod problems: 1) Check pod status with 'kubectl get pods', 2) Describe pod for details with 'kubectl describe pod <pod>', 3) View logs with 'kubectl logs <pod>', 4) Check events with 'kubectl get events'. Common issues include ImagePullBackOff, CrashLoopBackOff, and pending states.",
                    "category": "kubernetes",
                    "tags": ["kubernetes", "pods", "troubleshooting"],
                    "keywords": ["kubernetes", "pod", "kubectl", "error"]
                },
                {
                    "title": "CI/CD Pipeline Failures",
                    "content": "CI/CD pipeline failures often occur due to: 1) Test failures - check test logs and fix failing tests, 2) Build errors - verify dependencies and build configuration, 3) Deployment issues - check target environment and permissions, 4) Resource limits - ensure sufficient resources are available. Use pipeline logs to identify the specific failure point.",
                    "category": "cicd",
                    "tags": ["cicd", "pipeline", "deployment", "jenkins"],
                    "keywords": ["cicd", "pipeline", "deploy", "fail"]
                },
                {
                    "title": "Git Workflow Best Practices",
                    "content": "Git workflow best practices: 1) Use feature branches for new work, 2) Commit frequently with clear messages, 3) Pull before pushing to avoid conflicts, 4) Use pull requests for code review, 5) Keep main branch stable, 6) Use .gitignore for unnecessary files. Common commands: 'git status', 'git add', 'git commit', 'git push', 'git pull'.",
                    "category": "git",
                    "tags": ["git", "version-control", "workflow"],
                    "keywords": ["git", "commit", "branch", "merge"]
                },
                {
                    "title": "Linux System Monitoring",
                    "content": "Linux system monitoring commands: 1) 'top' or 'htop' for process monitoring, 2) 'df -h' for disk usage, 3) 'free -h' for memory usage, 4) 'ps aux' for running processes, 5) 'netstat -tulpn' for network connections, 6) 'journalctl -f' for system logs. Monitor CPU, memory, disk I/O, and network usage regularly.",
                    "category": "linux",
                    "tags": ["linux", "monitoring", "system"],
                    "keywords": ["linux", "monitor", "system", "performance"]
                }
            ]
            
            for item_data in initial_data:
                knowledge_item = KnowledgeBaseModel(**item_data)
                await self.create_knowledge_item(knowledge_item)
            
            logger.info("Knowledge base seeded successfully")
            
        except Exception as e:
            logger.error(f"Error seeding knowledge base: {e}")
            raise
