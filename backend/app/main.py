from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
import uvicorn

from app.core.config import settings
from app.core.database import init_db
from app.api.routes import chat, conversations, health, suggestions, commands, webhooks
from app.services.ai_service import AIService
from app.core.logging import setup_logging


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    setup_logging()
    await init_db()
    
    # Initialize AI service
    ai_service = AIService()
    await ai_service.initialize()
    app.state.ai_service = ai_service
    
    yield
    
    # Shutdown
    cleanup_resources()


def cleanup_resources():
    """Clean up resources on shutdown"""
    pass


app = FastAPI(
    title="DevOps Support Chatbot API",
    description="AI-powered DevOps support and troubleshooting assistant",
    version="1.0.0",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Exception handlers
@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error"}
    )


# Include routers
app.include_router(
    chat.router,
    prefix="/api/chat",
    tags=["chat"]
)

app.include_router(
    conversations.router,
    prefix="/api/conversations",
    tags=["conversations"]
)

app.include_router(
    suggestions.router,
    prefix="/api/suggestions",
    tags=["suggestions"]
)

app.include_router(
    commands.router,
    prefix="/api/commands",
    tags=["commands"]
)

app.include_router(
    health.router,
    prefix="/api/health",
    tags=["health"]
)

app.include_router(
    webhooks.router,
    prefix="/api/webhooks",
    tags=["webhooks"]
)


@app.get("/")
async def root():
    return {
        "message": "DevOps Support Chatbot API",
        "version": "1.0.0",
        "status": "running"
    }


if __name__ == "__main__":
    uvicorn.run(
        "app.main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG,
        log_level="info"
    )
