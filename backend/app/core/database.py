from motor.motor_asyncio import AsyncIOMotorClient
from pymongo.errors import ConnectionFailure
import redis.asyncio as redis
import logging
from typing import Optional

from app.core.config import settings

logger = logging.getLogger(__name__)

# MongoDB client
mongodb_client: Optional[AsyncIOMotorClient] = None
database = None

# Redis client
redis_client: Optional[redis.Redis] = None


async def init_db():
    """Initialize database connections"""
    global mongodb_client, database, redis_client
    
    try:
        # Initialize MongoDB
        mongodb_client = AsyncIOMotorClient(settings.DATABASE_URL)
        database = mongodb_client.devops_chatbot
        
        # Test MongoDB connection
        await database.command('ping')
        logger.info("Connected to MongoDB successfully")
        
        # Create indexes
        await create_indexes()
        
    except ConnectionFailure as e:
        logger.error(f"Failed to connect to MongoDB: {e}")
        raise
    
    try:
        # Initialize Redis
        redis_client = redis.from_url(settings.REDIS_URL, decode_responses=True)
        
        # Test Redis connection
        await redis_client.ping()
        logger.info("Connected to Redis successfully")
        
    except Exception as e:
        logger.error(f"Failed to connect to Redis: {e}")
        raise


async def create_indexes():
    """Create database indexes"""
    try:
        # Conversations collection indexes
        await database.conversations.create_index("user_id")
        await database.conversations.create_index("created_at")
        await database.conversations.create_index("last_message_at")
        
        # Messages collection indexes
        await database.messages.create_index("conversation_id")
        await database.messages.create_index("timestamp")
        await database.messages.create_index([("conversation_id", 1), ("timestamp", 1)])
        
        # Knowledge base indexes
        await database.knowledge_base.create_index("category")
        await database.knowledge_base.create_index("tags")
        await database.knowledge_base.create_index([("title", "text"), ("content", "text")])
        
        # Feedback collection indexes
        await database.feedback.create_index("message_id")
        await database.feedback.create_index("timestamp")
        
        logger.info("Database indexes created successfully")
        
    except Exception as e:
        logger.error(f"Failed to create indexes: {e}")
        raise


async def get_db():
    """Get database instance"""
    if database is None:
        raise RuntimeError("Database not initialized")
    return database


async def get_redis():
    """Get Redis client"""
    if redis_client is None:
        raise RuntimeError("Redis not initialized")
    return redis_client


async def close_db():
    """Close database connections"""
    global mongodb_client, redis_client
    
    if mongodb_client:
        mongodb_client.close()
        logger.info("MongoDB connection closed")
    
    if redis_client:
        await redis_client.close()
        logger.info("Redis connection closed")
