from fastapi import APIRouter, HTTPException, Depends
from fastapi.responses import JSONResponse
import logging

from app.models.conversation import ChatRequest, ChatResponse
from app.models.knowledge import LogAnalysisResult
from app.core.database import get_db
from app.services.conversation_service import ConversationService

logger = logging.getLogger(__name__)

router = APIRouter()
conversation_service = ConversationService()


@router.post("/", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """Process chat message and return AI response"""
    try:
        # Get AI service from app state
        from app.main import app
        ai_service = app.state.ai_service
        
        if not ai_service:
            raise HTTPException(status_code=503, detail="AI service not available")
        
        # Process the message
        response = await ai_service.process_message(request)
        
        # Save conversation to database
        await conversation_service.save_message(
            conversation_id=request.conversation_id,
            message=request.message,
            sender="user"
        )
        
        await conversation_service.save_message(
            conversation_id=response.message.conversation_id,
            message=response.message.content,
            sender="bot",
            confidence=response.message.confidence,
            suggestions=response.message.suggestions
        )
        
        return response
        
    except Exception as e:
        logger.error(f"Error in chat endpoint: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.post("/analyze-log", response_model=LogAnalysisResult)
async def analyze_log(log_data: dict):
    """Analyze log content and provide insights"""
    try:
        if "log" not in log_data:
            raise HTTPException(status_code=400, detail="Log content is required")
        
        log_content = log_data["log"]
        
        # Get AI service
        from app.main import app
        ai_service = app.state.ai_service
        
        if not ai_service:
            raise HTTPException(status_code=503, detail="AI service not available")
        
        # Analyze the log
        result = await ai_service.analyze_log(log_content)
        
        return result
        
    except Exception as e:
        logger.error(f"Error analyzing log: {e}")
        raise HTTPException(status_code=500, detail="Failed to analyze log")


@router.post("/feedback")
async def submit_feedback(feedback_data: dict):
    """Submit feedback for a message"""
    try:
        required_fields = ["message_id", "feedback_type"]
        for field in required_fields:
            if field not in feedback_data:
                raise HTTPException(status_code=400, detail=f"Missing field: {field}")
        
        # Save feedback to database
        from app.models.knowledge import FeedbackModel
        from datetime import datetime
        
        feedback = FeedbackModel(
            message_id=feedback_data["message_id"],
            conversation_id=feedback_data.get("conversation_id", ""),
            feedback_type=feedback_data["feedback_type"],
            rating=feedback_data.get("rating"),
            comment=feedback_data.get("comment"),
            timestamp=datetime.utcnow()
        )
        
        db = await get_db()
        await db.feedback.insert_one(feedback.dict(by_alias=True))
        
        return {"status": "success", "message": "Feedback submitted successfully"}
        
    except Exception as e:
        logger.error(f"Error submitting feedback: {e}")
        raise HTTPException(status_code=500, detail="Failed to submit feedback")
