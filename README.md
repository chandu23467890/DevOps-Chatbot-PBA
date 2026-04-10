# DevOps Support Chatbot - AI Assistant for DevOps Teams

A comprehensive full-stack web application that provides AI-powered DevOps support and troubleshooting assistance.

## Features

### Frontend (React + Tailwind CSS)
- Modern chat interface similar to ChatGPT
- Real-time messaging with typing indicators
- Sidebar for conversation history
- Quick suggestion buttons
- Dark/light mode toggle
- Responsive design

### Backend (FastAPI + Python)
- AI chatbot with NLP capabilities
- Intent detection and context-aware responses
- Integration with OpenAI API/HuggingFace
- RESTful API endpoints
- WebSocket support for real-time chat

### AI & NLP Features
- Natural language query understanding
- Multi-turn conversation context
- Retrieval-Augmented Generation (RAG)
- Confidence scoring
- Continuous learning system

### DevOps Integration
- Slack API integration
- CI/CD webhook support
- Log analysis capabilities
- Command suggestions (kubectl, docker)
- Knowledge base management

### Database
- MongoDB for chat history and user sessions
- Vector database for RAG (FAISS/Pinecone)
- FAQ and knowledge base storage

## Tech Stack

**Frontend:**
- React 18
- Tailwind CSS
- Axios for API calls
- Socket.io-client for real-time communication

**Backend:**
- FastAPI
- Python 3.9+
- OpenAI API / HuggingFace Transformers
- MongoDB
- Redis for caching
- Celery for background tasks

**DevOps:**
- Docker & Docker Compose
- GitHub Actions CI/CD
- AWS/Azure deployment

## Quick Start

1. Clone the repository
2. Run `docker-compose up` to start all services
3. Access the application at `http://localhost:3000`

## Development

### Frontend
```bash
cd frontend
npm install
npm start
```

### Backend
```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --reload
```

## Environment Variables

Create a `.env` file in both frontend and backend directories with the required variables.

## License

MIT License
