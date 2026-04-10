from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import uvicorn
from typing import Dict, Any

app = FastAPI(
    title="DevOps Support Chatbot API",
    description="AI-powered DevOps support and troubleshooting assistant",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Simple knowledge base responses
DEVOPS_RESPONSES = {
    "docker": {
        "response": "To fix Docker container issues:\n\n1. Check container logs: `docker logs <container_name>`\n2. Verify image exists: `docker images`\n3. Check resource usage: `docker stats`\n4. Restart container: `docker restart <container_name>`\n5. Check port conflicts: `docker ps` and `netstat -tulpn`\n\nCommon fixes:\n- Remove old containers: `docker system prune`\n- Check Docker daemon status\n- Verify Dockerfile syntax",
        "suggestions": ["Show me Docker best practices", "How to optimize Docker images", "Docker networking issues"]
    },
    "kubernetes": {
        "response": "For Kubernetes pod issues:\n\n1. Check pod status: `kubectl get pods`\n2. Describe pod: `kubectl describe pod <pod_name>`\n3. View logs: `kubectl logs <pod_name>`\n4. Check events: `kubectl get events`\n5. Verify resources: `kubectl top nodes` and `kubectl top pods`\n\nCommon solutions:\n- ImagePullBackOff: Check image name and registry access\n- CrashLoopBackOff: Check container logs and resource limits\n- Pending: Check resource requests and node availability",
        "suggestions": ["Kubernetes scaling strategies", "Helm chart troubleshooting", "Service mesh configuration"]
    },
    "cicd": {
        "response": "For CI/CD pipeline failures:\n\n1. Check pipeline logs for specific errors\n2. Verify build dependencies and versions\n3. Check environment variables and secrets\n4. Test build locally\n5. Verify deployment targets are accessible\n\nCommon issues:\n- Test failures: Run tests locally first\n- Build errors: Check package.json/requirements.txt\n- Deployment failures: Verify permissions and connectivity",
        "suggestions": ["CI/CD best practices", "Pipeline optimization", "Rollback strategies"]
    },
    "git": {
        "response": "For Git workflow issues:\n\n1. Check status: `git status`\n2. Pull latest changes: `git pull origin main`\n3. Resolve merge conflicts manually\n4. Commit changes: `git add . && git commit -m 'message'`\n5. Push changes: `git push origin branch`\n\nCommon solutions:\n- Merge conflicts: Use VSCode merge tool or `git mergetool`\n- Detached HEAD: Checkout correct branch\n- Push rejected: Pull changes first",
        "suggestions": ["Git workflow best practices", "Branch management strategies", "Conflict resolution"]
    }
}

@app.get("/")
async def root():
    return {
        "message": "DevOps Support Chatbot API",
        "version": "1.0.0",
        "status": "running"
    }

@app.post("/api/chat/")
async def chat_endpoint(request: Dict[str, Any]):
    try:
        message = request.get("message", "").lower()
        conversation_id = request.get("conversation_id", "new")
        
        # Determine response based on keywords
        response = "I'm here to help with DevOps issues! Could you provide more details about your problem?"
        suggestions = ["Fix deployment error", "Docker issue troubleshooting", "CI/CD pipeline help"]
        confidence = 0.5
        
        for key, data in DEVOPS_RESPONSES.items():
            if key in message:
                response = data["response"]
                suggestions = data["suggestions"]
                confidence = 0.8
                break
        
        return {
            "conversation": {
                "id": conversation_id,
                "title": "DevOps Support",
                "created_at": "2024-01-01T00:00:00Z"
            },
            "message": {
                "id": "123",
                "content": response,
                "sender": "bot",
                "timestamp": "2024-01-01T12:00:00Z",
                "confidence": confidence,
                "suggestions": suggestions
            },
            "suggestions": suggestions,
            "confidence": confidence
        }
        
    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={"detail": f"Error processing message: {str(e)}"}
        )

@app.get("/api/conversations/")
async def get_conversations():
    return []

@app.post("/api/conversations/")
async def create_conversation():
    return {
        "id": "new-conversation",
        "title": "New Conversation",
        "created_at": "2024-01-01T00:00:00Z"
    }

@app.get("/api/suggestions/")
async def get_suggestions():
    return [
        "Fix deployment error",
        "Docker issue troubleshooting", 
        "CI/CD pipeline help",
        "Kubernetes troubleshooting",
        "Configuration problem",
        "Performance optimization"
    ]

@app.get("/api/health/")
async def health_check():
    return {
        "status": "healthy",
        "timestamp": "2024-01-01T12:00:00Z",
        "version": "1.0.0",
        "services": {
            "database": {"status": "disabled"},
            "redis": {"status": "disabled"},
            "ai_service": {"status": "knowledge_base"}
        }
    }

@app.get("/api/health/simple")
async def simple_health():
    return {"status": "healthy"}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
