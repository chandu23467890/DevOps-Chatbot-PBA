from fastapi import APIRouter, HTTPException, Depends, Query
from typing import List, Optional
import logging

from app.models.conversation import (
    ConversationModel, 
    ConversationCreate, 
    ConversationUpdate,
    MessageModel
)
from app.services.conversation_service import ConversationService

logger = logging.getLogger(__name__)

router = APIRouter()
conversation_service = ConversationService()


@router.post("/", response_model=ConversationModel)
async def create_conversation(data: ConversationCreate):
    """Create a new conversation"""
    try:
        conversation = await conversation_service.create_conversation(data)
        return conversation
    except Exception as e:
        logger.error(f"Error creating conversation: {e}")
        raise HTTPException(status_code=500, detail="Failed to create conversation")


@router.get("/", response_model=List[ConversationModel])
async def get_conversations(
    user_id: Optional[str] = Query(None),
    limit: int = Query(50, le=100)
):
    """Get conversations for a user"""
    try:
        conversations = await conversation_service.get_conversations(user_id, limit)
        return conversations
    except Exception as e:
        logger.error(f"Error getting conversations: {e}")
        raise HTTPException(status_code=500, detail="Failed to get conversations")


@router.get("/{conversation_id}", response_model=ConversationModel)
async def get_conversation(conversation_id: str):
    """Get a specific conversation"""
    try:
        conversation = await conversation_service.get_conversation(conversation_id)
        if not conversation:
            raise HTTPException(status_code=404, detail="Conversation not found")
        return conversation
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting conversation: {e}")
        raise HTTPException(status_code=500, detail="Failed to get conversation")


@router.put("/{conversation_id}", response_model=ConversationModel)
async def update_conversation(conversation_id: str, data: ConversationUpdate):
    """Update a conversation"""
    try:
        # Check if conversation exists
        conversation = await conversation_service.get_conversation(conversation_id)
        if not conversation:
            raise HTTPException(status_code=404, detail="Conversation not found")
        
        # Update conversation
        success = await conversation_service.update_conversation(conversation_id, data)
        if not success:
            raise HTTPException(status_code=500, detail="Failed to update conversation")
        
        # Return updated conversation
        updated_conversation = await conversation_service.get_conversation(conversation_id)
        return updated_conversation
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating conversation: {e}")
        raise HTTPException(status_code=500, detail="Failed to update conversation")


@router.delete("/{conversation_id}")
async def delete_conversation(conversation_id: str):
    """Delete a conversation"""
    try:
        success = await conversation_service.delete_conversation(conversation_id)
        if not success:
            raise HTTPException(status_code=404, detail="Conversation not found")
        
        return {"status": "success", "message": "Conversation deleted successfully"}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting conversation: {e}")
        raise HTTPException(status_code=500, detail="Failed to delete conversation")


@router.get("/{conversation_id}/messages", response_model=List[MessageModel])
async def get_messages(
    conversation_id: str,
    limit: int = Query(100, le=1000)
):
    """Get messages for a conversation"""
    try:
        # Check if conversation exists
        conversation = await conversation_service.get_conversation(conversation_id)
        if not conversation:
            raise HTTPException(status_code=404, detail="Conversation not found")
        
        messages = await conversation_service.get_messages(conversation_id, limit)
        return messages
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting messages: {e}")
        raise HTTPException(status_code=500, detail="Failed to get messages")


@router.get("/{conversation_id}/stats")
async def get_conversation_stats(conversation_id: str):
    """Get statistics for a conversation"""
    try:
        # Check if conversation exists
        conversation = await conversation_service.get_conversation(conversation_id)
        if not conversation:
            raise HTTPException(status_code=404, detail="Conversation not found")
        
        stats = await conversation_service.get_conversation_stats(conversation_id)
        return stats
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting conversation stats: {e}")
        raise HTTPException(status_code=500, detail="Failed to get conversation stats")
