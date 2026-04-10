# DevOps Support Chatbot API Documentation

## Overview

The DevOps Support Chatbot API provides AI-powered DevOps assistance through RESTful endpoints. It supports natural language processing, intent detection, and context-aware responses.

## Base URL

```
http://localhost:8000
```

## Authentication

Currently, the API does not require authentication for development. In production, JWT-based authentication will be implemented.

## Endpoints

### Chat Endpoints

#### POST /api/chat/
Process a chat message and get AI response.

**Request Body:**
```json
{
  "conversation_id": "optional-conversation-id",
  "message": "How do I fix a Docker container that won't start?",
  "context": {}
}
```

**Response:**
```json
{
  "conversation": {
    "id": "conversation-id",
    "title": "Docker Container Issues",
    "created_at": "2024-01-01T00:00:00Z"
  },
  "message": {
    "id": "message-id",
    "content": "To fix a Docker container that won't start...",
    "sender": "bot",
    "confidence": 0.85,
    "suggestions": ["Check container logs", "Verify image exists"]
  },
  "suggestions": ["Show me Docker best practices", "How to optimize Docker images"],
  "confidence": 0.85
}
```

#### POST /api/chat/analyze-log
Analyze log content and provide troubleshooting insights.

**Request Body:**
```json
{
  "log": "ERROR: Failed to start container: port already in use"
}
```

**Response:**
```json
{
  "summary": "Found port conflict error in the log",
  "error_type": "port_conflict",
  "severity": "high",
  "suggested_commands": ["docker ps", "netstat -tulpn"],
  "troubleshooting_steps": ["Check what's using the port", "Stop conflicting service"],
  "confidence": 0.9,
  "related_docs": []
}
```

#### POST /api/chat/feedback
Submit feedback for a message.

**Request Body:**
```json
{
  "message_id": "message-id",
  "conversation_id": "conversation-id",
  "feedback_type": "positive",
  "rating": 5,
  "comment": "Very helpful response!"
}
```

### Conversation Endpoints

#### GET /api/conversations/
Get all conversations for a user.

**Query Parameters:**
- `user_id` (optional): Filter by user ID
- `limit` (optional): Maximum number of conversations (default: 50)

**Response:**
```json
[
  {
    "id": "conversation-id",
    "title": "Docker Issues",
    "created_at": "2024-01-01T00:00:00Z",
    "updated_at": "2024-01-01T01:00:00Z",
    "last_message_at": "2024-01-01T01:00:00Z"
  }
]
```

#### POST /api/conversations/
Create a new conversation.

**Request Body:**
```json
{
  "title": "New Conversation",
  "user_id": "user-123"
}
```

#### GET /api/conversations/{conversation_id}
Get a specific conversation.

#### PUT /api/conversations/{conversation_id}
Update a conversation.

#### DELETE /api/conversations/{conversation_id}
Delete a conversation.

#### GET /api/conversations/{conversation_id}/messages
Get messages for a conversation.

#### GET /api/conversations/{conversation_id}/stats
Get statistics for a conversation.

### Suggestions Endpoints

#### GET /api/suggestions/
Get quick suggestion buttons.

**Response:**
```json
[
  "Fix deployment error",
  "Docker issue troubleshooting",
  "CI/CD pipeline help"
]
```

#### GET /api/suggestions/category/{category}
Get suggestions for a specific category.

### Commands Endpoints

#### GET /api/commands/suggest
Suggest commands based on query.

**Query Parameters:**
- `q`: Search query
- `platform` (optional): Filter by platform (docker, kubectl, git, linux)
- `category` (optional): Filter by category
- `difficulty` (optional): Filter by difficulty (beginner, intermediate, advanced)

**Response:**
```json
[
  {
    "command": "docker ps",
    "description": "List running containers",
    "category": "container_management",
    "platform": "docker",
    "usage_example": "docker ps -a",
    "tags": ["containers", "listing"],
    "difficulty": "beginner"
  }
]
```

#### GET /api/commands/platforms
Get available command platforms.

#### GET /api/commands/categories
Get available categories.

#### GET /api/commands/popular
Get popular commands.

### Health Endpoints

#### GET /api/health/
Comprehensive health check.

**Response:**
```json
{
  "status": "healthy",
  "timestamp": "2024-01-01T00:00:00Z",
  "version": "1.0.0",
  "services": {
    "database": {"status": "healthy", "type": "mongodb"},
    "redis": {"status": "healthy", "type": "redis"},
    "ai_service": {"status": "healthy", "type": "ai_service"}
  }
}
```

#### GET /api/health/simple
Simple health check for load balancers.

#### GET /api/health/ready
Readiness check for Kubernetes.

#### GET /api/health/live
Liveness check for Kubernetes.

#### GET /api/health/metrics
Basic metrics endpoint.

## Error Handling

The API returns standard HTTP status codes:

- `200` - Success
- `400` - Bad Request
- `401` - Unauthorized
- `404` - Not Found
- `500` - Internal Server Error
- `503` - Service Unavailable

Error responses follow this format:
```json
{
  "detail": "Error message description"
}
```

## Rate Limiting

- API endpoints: 10 requests per second
- Chat endpoints: 5 requests per second

## WebSocket Support

WebSocket connections are supported for real-time chat at `/ws`.

## SDKs and Libraries

### JavaScript/Node.js
```bash
npm install axios
```

```javascript
import axios from 'axios';

const api = axios.create({
  baseURL: 'http://localhost:8000/api'
});

const response = await api.post('/chat/', {
  message: 'Help me with Docker issues'
});
```

### Python
```bash
pip install httpx
```

```python
import httpx

async def chat_with_bot(message):
    async with httpx.AsyncClient() as client:
        response = await client.post(
            'http://localhost:8000/api/chat/',
            json={'message': message}
        )
        return response.json()
```

## Development

### Running Locally

```bash
# Using Docker Compose
docker-compose up

# Or run services separately
cd backend && uvicorn app.main:app --reload
cd frontend && npm start
```

### Testing

```bash
# Backend tests
cd backend && pytest

# Frontend tests
cd frontend && npm test
```

## Production Deployment

### Docker
```bash
docker build -t devops-chatbot-backend ./backend
docker build -t devops-chatbot-frontend ./frontend
```

### Kubernetes
```bash
kubectl apply -f k8s/production/
```

## Support

For API support and questions, please open an issue on the GitHub repository.
