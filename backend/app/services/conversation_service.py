import logging
from typing import List, Optional
from datetime import datetime
from bson import ObjectId

from app.core.database import get_db
from app.models.conversation import ConversationModel, MessageModel, ConversationCreate, ConversationUpdate

logger = logging.getLogger(__name__)


class ConversationService:
    def __init__(self):
        self.db = None
    
    async def initialize(self):
        """Initialize the service"""
        self.db = await get_db()
    
    async def create_conversation(self, data: ConversationCreate) -> ConversationModel:
        """Create a new conversation"""
        try:
            conversation = ConversationModel(
                title=data.title or "New Conversation",
                user_id=data.user_id,
                created_at=datetime.utcnow(),
                updated_at=datetime.utcnow()
            )
            
            result = await self.db.conversations.insert_one(conversation.dict(by_alias=True))
            conversation.id = result.inserted_id
            
            logger.info(f"Created conversation: {conversation.id}")
            return conversation
            
        except Exception as e:
            logger.error(f"Error creating conversation: {e}")
            raise
    
    async def get_conversation(self, conversation_id: str) -> Optional[ConversationModel]:
        """Get conversation by ID"""
        try:
            document = await self.db.conversations.find_one({"_id": ObjectId(conversation_id)})
            if document:
                return ConversationModel(**document)
            return None
            
        except Exception as e:
            logger.error(f"Error getting conversation: {e}")
            return None
    
    async def get_conversations(self, user_id: Optional[str] = None, limit: int = 50) -> List[ConversationModel]:
        """Get conversations for a user"""
        try:
            query = {}
            if user_id:
                query["user_id"] = user_id
            
            cursor = self.db.conversations.find(query).sort("last_message_at", -1).limit(limit)
            documents = await cursor.to_list(length=limit)
            
            return [ConversationModel(**doc) for doc in documents]
            
        except Exception as e:
            logger.error(f"Error getting conversations: {e}")
            return []
    
    async def update_conversation(self, conversation_id: str, data: ConversationUpdate) -> bool:
        """Update conversation"""
        try:
            update_data = data.dict(exclude_unset=True)
            update_data["updated_at"] = datetime.utcnow()
            
            result = await self.db.conversations.update_one(
                {"_id": ObjectId(conversation_id)},
                {"$set": update_data}
            )
            
            return result.modified_count > 0
            
        except Exception as e:
            logger.error(f"Error updating conversation: {e}")
            return False
    
    async def delete_conversation(self, conversation_id: str) -> bool:
        """Delete conversation and its messages"""
        try:
            # Delete messages first
            await self.db.messages.delete_many({"conversation_id": ObjectId(conversation_id)})
            
            # Delete conversation
            result = await self.db.conversations.delete_one({"_id": ObjectId(conversation_id)})
            
            return result.deleted_count > 0
            
        except Exception as e:
            logger.error(f"Error deleting conversation: {e}")
            return False
    
    async def save_message(
        self, 
        conversation_id: str, 
        message: str, 
        sender: str,
        confidence: Optional[float] = None,
        suggestions: Optional[List[str]] = None,
        metadata: Optional[dict] = None
    ) -> MessageModel:
        """Save a message to the conversation"""
        try:
            # Create message
            message_obj = MessageModel(
                conversation_id=ObjectId(conversation_id),
                content=message,
                sender=sender,
                confidence=confidence,
                suggestions=suggestions or [],
                metadata=metadata or {}
            )
            
            # Save message
            await self.db.messages.insert_one(message_obj.dict(by_alias=True))
            
            # Update conversation
            await self.db.conversations.update_one(
                {"_id": ObjectId(conversation_id)},
                {
                    "$set": {
                        "updated_at": datetime.utcnow(),
                        "last_message_at": datetime.utcnow()
                    }
                }
            )
            
            # Update title if it's the first user message
            if sender == "user":
                conversation = await self.get_conversation(conversation_id)
                if conversation and conversation.title == "New Conversation":
                    # Generate title from first message (first 50 chars)
                    title = message[:50] + ("..." if len(message) > 50 else "")
                    await self.update_conversation(conversation_id, ConversationUpdate(title=title))
            
            return message_obj
            
        except Exception as e:
            logger.error(f"Error saving message: {e}")
            raise
    
    async def get_messages(self, conversation_id: str, limit: int = 100) -> List[MessageModel]:
        """Get messages for a conversation"""
        try:
            cursor = self.db.messages.find(
                {"conversation_id": ObjectId(conversation_id)}
            ).sort("timestamp", 1).limit(limit)
            
            documents = await cursor.to_list(length=limit)
            return [MessageModel(**doc) for doc in documents]
            
        except Exception as e:
            logger.error(f"Error getting messages: {e}")
            return []
    
    async def get_conversation_stats(self, conversation_id: str) -> dict:
        """Get statistics for a conversation"""
        try:
            pipeline = [
                {"$match": {"conversation_id": ObjectId(conversation_id)}},
                {
                    "$group": {
                        "_id": "$sender",
                        "count": {"$sum": 1},
                        "avg_confidence": {"$avg": "$confidence"}
                    }
                }
            ]
            
            results = await self.db.messages.aggregate(pipeline).to_list(length=10)
            
            stats = {}
            for result in results:
                stats[result["_id"]] = {
                    "count": result["count"],
                    "avg_confidence": result["avg_confidence"] or 0
                }
            
            return stats
            
        except Exception as e:
            logger.error(f"Error getting conversation stats: {e}")
            return {}
