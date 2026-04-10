import asyncio
import logging
from typing import List, Dict, Optional, Tuple
import json
import re

import openai
import torch
from sentence_transformers import SentenceTransformer
import faiss
import numpy as np
from transformers import pipeline

from app.core.config import settings
from app.models.conversation import MessageModel, ChatRequest, ChatResponse
from app.models.knowledge import KnowledgeBaseModel, LogAnalysisResult
from app.services.knowledge_service import KnowledgeService
from app.services.intent_service import IntentService

logger = logging.getLogger(__name__)


class AIService:
    def __init__(self):
        self.openai_client = None
        self.sentence_model = None
        self.faiss_index = None
        self.knowledge_service = None
        self.intent_service = None
        self.nlp_pipeline = None
        
    async def initialize(self):
        """Initialize AI models and services"""
        try:
            # Initialize OpenAI client if API key is provided
            if settings.OPENAI_API_KEY:
                self.openai_client = openai.AsyncOpenAI(
                    api_key=settings.OPENAI_API_KEY
                )
                logger.info("OpenAI client initialized")
            
            # Initialize sentence transformer model
            self.sentence_model = SentenceTransformer(settings.SENTENCE_TRANSFORMER_MODEL)
            logger.info("Sentence transformer model loaded")
            
            # Initialize NLP pipeline
            self.nlp_pipeline = pipeline(
                "text-classification",
                model="microsoft/DialoGPT-medium",
                device=0 if torch.cuda.is_available() else -1
            )
            logger.info("NLP pipeline initialized")
            
            # Initialize services
            self.knowledge_service = KnowledgeService()
            self.intent_service = IntentService()
            
            # Load FAISS index
            await self._load_faiss_index()
            
            logger.info("AI Service initialized successfully")
            
        except Exception as e:
            logger.error(f"Failed to initialize AI Service: {e}")
            raise
    
    async def _load_faiss_index(self):
        """Load or create FAISS index for vector search"""
        try:
            import os
            if os.path.exists(settings.FAISS_INDEX_PATH):
                self.faiss_index = faiss.read_index(settings.FAISS_INDEX_PATH)
                logger.info("FAISS index loaded from disk")
            else:
                # Create new index
                self.faiss_index = faiss.IndexFlatL2(384)  # Dimension for MiniLM
                logger.info("New FAISS index created")
        except Exception as e:
            logger.error(f"Failed to load FAISS index: {e}")
            self.faiss_index = faiss.IndexFlatL2(384)
    
    async def process_message(self, request: ChatRequest) -> ChatResponse:
        """Process user message and generate response"""
        try:
            # Detect intent
            intent = await self.intent_service.detect_intent(request.message)
            
            # Get context from conversation history if available
            context = await self._get_conversation_context(request.conversation_id)
            
            # Retrieve relevant knowledge
            relevant_docs = await self._retrieve_relevant_docs(request.message, intent)
            
            # Generate response
            response_content = await self._generate_response(
                message=request.message,
                intent=intent,
                context=context,
                relevant_docs=relevant_docs
            )
            
            # Calculate confidence
            confidence = await self._calculate_confidence(
                request.message, response_content, relevant_docs
            )
            
            # Generate suggestions
            suggestions = await self._generate_suggestions(intent, response_content)
            
            # Create message model
            message = MessageModel(
                conversation_id=request.conversation_id or "new",
                content=response_content,
                sender="bot",
                confidence=confidence,
                suggestions=suggestions,
                metadata={"intent": intent, "sources": [doc.id for doc in relevant_docs]}
            )
            
            return ChatResponse(
                message=message,
                suggestions=suggestions,
                confidence=confidence
            )
            
        except Exception as e:
            logger.error(f"Error processing message: {e}")
            raise
    
    async def _get_conversation_context(self, conversation_id: Optional[str]) -> List[str]:
        """Get conversation context for better responses"""
        if not conversation_id:
            return []
        
        try:
            # This would fetch recent messages from the database
            # For now, return empty context
            return []
        except Exception as e:
            logger.error(f"Error getting conversation context: {e}")
            return []
    
    async def _retrieve_relevant_docs(self, query: str, intent: str) -> List[KnowledgeBaseModel]:
        """Retrieve relevant documents using vector search"""
        try:
            # Generate query embedding
            query_embedding = self.sentence_model.encode([query])
            
            # Search FAISS index
            if self.faiss_index.ntotal == 0:
                return []
            
            distances, indices = self.faiss_index.search(query_embedding, k=5)
            
            # Get relevant documents from knowledge service
            relevant_docs = await self.knowledge_service.get_by_indices(indices[0])
            
            return relevant_docs
            
        except Exception as e:
            logger.error(f"Error retrieving relevant docs: {e}")
            return []
    
    async def _generate_response(
        self, 
        message: str, 
        intent: str, 
        context: List[str], 
        relevant_docs: List[KnowledgeBaseModel]
    ) -> str:
        """Generate AI response"""
        try:
            if self.openai_client:
                return await self._generate_openai_response(
                    message, intent, context, relevant_docs
                )
            else:
                return await self._generate_local_response(
                    message, intent, context, relevant_docs
                )
        except Exception as e:
            logger.error(f"Error generating response: {e}")
            return "I'm sorry, I encountered an error while processing your request. Please try again."
    
    async def _generate_openai_response(
        self, 
        message: str, 
        intent: str, 
        context: List[str], 
        relevant_docs: List[KnowledgeBaseModel]
    ) -> str:
        """Generate response using OpenAI API"""
        
        # Build context from relevant docs
        doc_context = ""
        if relevant_docs:
            doc_context = "\n\nRelevant information:\n" + "\n".join([
                f"- {doc.title}: {doc.content[:200]}..." 
                for doc in relevant_docs[:3]
            ])
        
        # Build conversation context
        conv_context = ""
        if context:
            conv_context = "\n\nRecent conversation:\n" + "\n".join(context[-3:])
        
        system_prompt = f"""You are a DevOps Support Assistant, an AI expert in DevOps, cloud infrastructure, and troubleshooting. 

Your role is to:
- Provide accurate, helpful DevOps guidance
- Explain technical concepts clearly
- Suggest specific commands and solutions
- Help with Docker, Kubernetes, CI/CD, and cloud platforms
- Analyze error logs and provide troubleshooting steps

Intent detected: {intent}
{doc_context}
{conv_context}

Provide a helpful, detailed response with specific examples and commands when relevant."""

        response = await self.openai_client.chat.completions.create(
            model=settings.OPENAI_MODEL,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": message}
            ],
            max_tokens=settings.OPENAI_MAX_TOKENS,
            temperature=settings.OPENAI_TEMPERATURE
        )
        
        return response.choices[0].message.content
    
    async def _generate_local_response(
        self, 
        message: str, 
        intent: str, 
        context: List[str], 
        relevant_docs: List[KnowledgeBaseModel]
    ) -> str:
        """Generate response using local models"""
        
        # Simple rule-based responses for common intents
        responses = {
            "docker_help": "I can help you with Docker issues. Common solutions include: checking container logs with `docker logs <container>`, restarting containers with `docker restart <container>`, and checking resource usage with `docker stats`.",
            "kubernetes_help": "For Kubernetes issues, try: `kubectl get pods` to check pod status, `kubectl describe pod <pod>` for detailed information, and `kubectl logs <pod>` to view logs.",
            "deployment_error": "For deployment errors, check: CI/CD pipeline logs, resource availability, configuration files, and network connectivity. Use `kubectl get events` to see recent cluster events.",
            "log_analysis": "I can help analyze logs. Please paste the log content and I'll identify errors, suggest fixes, and provide troubleshooting steps."
        }
        
        if intent in responses:
            return responses[intent]
        
        # Use relevant docs to build response
        if relevant_docs:
            best_doc = relevant_docs[0]
            return f"Based on my knowledge: {best_doc.content}\n\nThis relates to {best_doc.category}. Would you like more specific details?"
        
        return "I'm here to help with DevOps issues. Could you provide more details about your problem, such as error messages, the technology stack you're using, or specific symptoms you're experiencing?"
    
    async def _calculate_confidence(
        self, 
        query: str, 
        response: str, 
        relevant_docs: List[KnowledgeBaseModel]
    ) -> float:
        """Calculate confidence score for the response"""
        try:
            # Base confidence on relevance of retrieved documents
            if relevant_docs:
                doc_confidence = min(0.8, 0.5 + len(relevant_docs) * 0.1)
            else:
                doc_confidence = 0.3
            
            # Adjust based on response length and specificity
            if len(response) > 100:
                length_confidence = 0.1
            else:
                length_confidence = 0.05
            
            # Check for specific indicators (commands, code blocks, etc.)
            if "```" in response or "`" in response:
                specificity_confidence = 0.1
            else:
                specificity_confidence = 0.05
            
            total_confidence = doc_confidence + length_confidence + specificity_confidence
            return min(0.95, max(0.1, total_confidence))
            
        except Exception as e:
            logger.error(f"Error calculating confidence: {e}")
            return 0.5
    
    async def _generate_suggestions(self, intent: str, response: str) -> List[str]:
        """Generate follow-up suggestions"""
        suggestions = []
        
        intent_suggestions = {
            "docker_help": [
                "Show me Docker best practices",
                "How to optimize Docker images",
                "Docker networking issues"
            ],
            "kubernetes_help": [
                "Kubernetes scaling strategies",
                "Helm chart troubleshooting",
                "Service mesh configuration"
            ],
            "deployment_error": [
                "CI/CD pipeline optimization",
                "Rollback strategies",
                "Monitoring and alerting"
            ],
            "log_analysis": [
                "Set up centralized logging",
                "Log aggregation tools",
                "Monitoring best practices"
            ]
        }
        
        suggestions.extend(intent_suggestions.get(intent, []))
        
        # Add context-based suggestions
        if "error" in response.lower():
            suggestions.append("How to prevent this error in the future")
        
        if len(suggestions) > 3:
            suggestions = suggestions[:3]
        
        return suggestions
    
    async def analyze_log(self, log_content: str) -> LogAnalysisResult:
        """Analyze log content and provide insights"""
        try:
            # Extract error patterns
            error_patterns = [
                r"ERROR\s+(.+)",
                r"FATAL\s+(.+)",
                r"Exception:\s+(.+)",
                r"failed\s+to\s+(.+)",
                r"cannot\s+(.+)"
            ]
            
            errors_found = []
            for pattern in error_patterns:
                matches = re.findall(pattern, log_content, re.IGNORECASE)
                errors_found.extend(matches)
            
            # Determine severity
            severity = "low"
            if any("fatal" in log_content.lower() for _ in errors_found):
                severity = "critical"
            elif any("error" in log_content.lower() for _ in errors_found):
                severity = "high"
            elif any("warning" in log_content.lower() for _ in errors_found):
                severity = "medium"
            
            # Generate summary
            if errors_found:
                summary = f"Found {len(errors_found)} error(s) in the log. Primary issues: {', '.join(errors_found[:3])}"
            else:
                summary = "No critical errors found in the log. The system appears to be running normally."
            
            # Suggest commands
            suggested_commands = []
            if "docker" in log_content.lower():
                suggested_commands.extend([
                    "docker logs <container_name>",
                    "docker inspect <container_name>",
                    "docker stats"
                ])
            if "kubernetes" in log_content.lower() or "kubectl" in log_content.lower():
                suggested_commands.extend([
                    "kubectl get pods --all-namespaces",
                    "kubectl describe pod <pod_name>",
                    "kubectl logs <pod_name>"
                ])
            
            # Generate troubleshooting steps
            troubleshooting_steps = [
                "Check system resources (CPU, memory, disk)",
                "Verify network connectivity",
                "Review recent configuration changes",
                "Check service dependencies"
            ]
            
            if errors_found:
                troubleshooting_steps.insert(0, "Address the specific errors mentioned above")
            
            return LogAnalysisResult(
                summary=summary,
                error_type=errors_found[0] if errors_found else None,
                severity=severity,
                suggested_commands=suggested_commands,
                troubleshooting_steps=troubleshooting_steps,
                confidence=0.8 if errors_found else 0.6,
                related_docs=[]
            )
            
        except Exception as e:
            logger.error(f"Error analyzing log: {e}")
            return LogAnalysisResult(
                summary="Unable to analyze the log content due to an error.",
                severity="low",
                suggested_commands=[],
                troubleshooting_steps=["Please check the log format and try again."],
                confidence=0.1,
                related_docs=[]
            )
