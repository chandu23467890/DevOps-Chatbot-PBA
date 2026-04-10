import logging
from typing import Dict, List, Optional
import json
import asyncio
from slack_sdk import AsyncWebClient
from slack_sdk.web.async_client import AsyncWebClient as SlackAsyncWebClient

from app.core.config import settings
from app.services.ai_service import AIService
from app.models.conversation import ChatRequest

logger = logging.getLogger(__name__)


class SlackService:
    def __init__(self):
        self.client: Optional[SlackAsyncWebClient] = None
        self.ai_service: Optional[AIService] = None
    
    async def initialize(self):
        """Initialize Slack service"""
        if settings.SLACK_BOT_TOKEN:
            self.client = SlackAsyncWebClient(token=settings.SLACK_BOT_TOKEN)
            logger.info("Slack client initialized")
        else:
            logger.warning("Slack bot token not configured")
    
    async def set_ai_service(self, ai_service: AIService):
        """Set AI service reference"""
        self.ai_service = ai_service
    
    async def handle_slack_event(self, event_data: Dict) -> Dict:
        """Handle incoming Slack events"""
        try:
            event_type = event_data.get("type")
            
            if event_type == "message":
                return await self.handle_message_event(event_data)
            elif event_type == "app_mention":
                return await self.handle_mention_event(event_data)
            elif event_type == "interactive_message":
                return await self.handle_interactive_message(event_data)
            else:
                logger.warning(f"Unhandled Slack event type: {event_type}")
                return {"status": "ignored"}
                
        except Exception as e:
            logger.error(f"Error handling Slack event: {e}")
            return {"status": "error", "message": str(e)}
    
    async def handle_message_event(self, event: Dict) -> Dict:
        """Handle direct message events"""
        try:
            # Skip bot messages
            if event.get("bot_id") or event.get("subtype") == "bot_message":
                return {"status": "ignored"}
            
            # Get message details
            user_id = event.get("user")
            channel_id = event.get("channel")
            message_text = event.get("text", "")
            
            if not message_text or not user_id:
                return {"status": "ignored"}
            
            # Process message with AI
            if self.ai_service:
                chat_request = ChatRequest(
                    conversation_id=f"slack_{user_id}_{channel_id}",
                    message=message_text,
                    context={"source": "slack", "user_id": user_id, "channel_id": channel_id}
                )
                
                response = await self.ai_service.process_message(chat_request)
                
                # Send response back to Slack
                await self.send_slack_message(
                    channel_id,
                    response.message.content,
                    thread_ts=event.get("thread_ts") or event.get("ts"),
                    suggestions=response.message.suggestions
                )
                
                return {"status": "success", "response_sent": True}
            
            return {"status": "no_ai_service"}
            
        except Exception as e:
            logger.error(f"Error handling message event: {e}")
            return {"status": "error", "message": str(e)}
    
    async def handle_mention_event(self, event: Dict) -> Dict:
        """Handle app mention events"""
        try:
            # Extract mention and clean message
            message_text = event.get("text", "")
            bot_user_id = f"<@{self.client.bot_user_id}>"
            
            # Remove bot mention from message
            clean_message = message_text.replace(bot_user_id, "").strip()
            
            if not clean_message:
                return {"status": "ignored"}
            
            # Process as regular message
            modified_event = event.copy()
            modified_event["text"] = clean_message
            
            return await self.handle_message_event(modified_event)
            
        except Exception as e:
            logger.error(f"Error handling mention event: {e}")
            return {"status": "error", "message": str(e)}
    
    async def handle_interactive_message(self, event: Dict) -> Dict:
        """Handle interactive message responses"""
        try:
            action = event.get("action", {})
            action_type = action.get("type")
            
            if action_type == "button":
                button_value = action.get("value")
                user_id = event.get("user", {}).get("id")
                channel_id = event.get("channel", {}).get("id")
                
                # Handle button clicks
                if button_value.startswith("suggestion_"):
                    suggestion = button_value.replace("suggestion_", "")
                    await self.handle_suggestion_click(channel_id, user_id, suggestion)
                
                return {"status": "success"}
            
            return {"status": "ignored"}
            
        except Exception as e:
            logger.error(f"Error handling interactive message: {e}")
            return {"status": "error", "message": str(e)}
    
    async def send_slack_message(
        self, 
        channel: str, 
        message: str, 
        thread_ts: Optional[str] = None,
        suggestions: Optional[List[str]] = None
    ):
        """Send message to Slack channel"""
        try:
            if not self.client:
                return
            
            # Format message for Slack
            slack_message = {
                "channel": channel,
                "text": message,
                "thread_ts": thread_ts
            }
            
            # Add suggestions as buttons if provided
            if suggestions:
                blocks = [
                    {
                        "type": "section",
                        "text": {
                            "type": "mrkdwn",
                            "text": f"*DevOps Assistant:* {message}"
                        }
                    }
                ]
                
                # Add suggestion buttons
                if suggestions:
                    actions = []
                    for i, suggestion in enumerate(suggestions[:5]):  # Limit to 5 buttons
                        actions.append({
                            "type": "button",
                            "text": {
                                "type": "plain_text",
                                "text": suggestion[:20] + "..." if len(suggestion) > 20 else suggestion
                            },
                            "value": f"suggestion_{suggestion}",
                            "action_id": f"suggestion_{i}"
                        })
                    
                    if actions:
                        blocks.append({
                            "type": "actions",
                            "elements": actions
                        })
                
                slack_message["blocks"] = blocks
            
            await self.client.chat_postMessage(**slack_message)
            
        except Exception as e:
            logger.error(f"Error sending Slack message: {e}")
    
    async def handle_suggestion_click(self, channel: str, user_id: str, suggestion: str):
        """Handle when user clicks a suggestion button"""
        try:
            if self.ai_service:
                chat_request = ChatRequest(
                    conversation_id=f"slack_{user_id}_{channel}",
                    message=suggestion,
                    context={"source": "slack", "user_id": user_id, "channel_id": channel}
                )
                
                response = await self.ai_service.process_message(chat_request)
                
                await self.send_slack_message(
                    channel,
                    response.message.content,
                    suggestions=response.message.suggestions
                )
                
        except Exception as e:
            logger.error(f"Error handling suggestion click: {e}")
    
    async def send_log_analysis_alert(self, channel: str, analysis_result: Dict):
        """Send log analysis alert to Slack"""
        try:
            if not self.client:
                return
            
            severity_emoji = {
                "low": ":green_circle:",
                "medium": ":yellow_circle:",
                "high": ":orange_circle:",
                "critical": ":red_circle:"
            }
            
            severity = analysis_result.get("severity", "medium")
            emoji = severity_emoji.get(severity, ":white_circle:")
            
            message = f"{emoji} *Log Analysis Alert*\n"
            message += f"*Severity:* {severity.upper()}\n"
            message += f"*Summary:* {analysis_result.get('summary', 'No summary available')}\n"
            
            if analysis_result.get("error_type"):
                message += f"*Error Type:* {analysis_result['error_type']}\n"
            
            if analysis_result.get("suggested_commands"):
                message += "\n*Suggested Commands:*\n"
                for cmd in analysis_result["suggested_commands"][:3]:
                    message += f"```{cmd}```\n"
            
            if analysis_result.get("troubleshooting_steps"):
                message += "\n*Troubleshooting Steps:*\n"
                for step in analysis_result["troubleshooting_steps"][:3]:
                    message += f"_{step}_\n"
            
            await self.send_slack_message(channel, message)
            
        except Exception as e:
            logger.error(f"Error sending log analysis alert: {e}")
    
    async def create_devops_channel(self, channel_name: str) -> Dict:
        """Create a new Slack channel for DevOps discussions"""
        try:
            if not self.client:
                return {"status": "no_client"}
            
            response = await self.client.conversations_create(
                name=channel_name,
                is_private=False
            )
            
            channel_id = response["channel"]["id"]
            
            # Invite bot to channel
            await self.client.conversations_invite(
                channel=channel_id,
                users=[self.client.bot_user_id]
            )
            
            # Post welcome message
            welcome_message = (
                "Welcome to the DevOps Support channel! :robot_face:\n\n"
                "I'm here to help with DevOps issues, troubleshooting, and best practices. "
                "Feel free to ask me questions about:\n"
                " Docker containers and images\n"
                " Kubernetes deployments\n"
                " CI/CD pipelines\n"
                " Git workflows\n"
                " System monitoring\n"
                " And much more!\n\n"
                "Just mention me with @DevOps Assistant or send a direct message."
            )
            
            await self.send_slack_message(channel_id, welcome_message)
            
            return {
                "status": "success",
                "channel_id": channel_id,
                "channel_name": channel_name
            }
            
        except Exception as e:
            logger.error(f"Error creating Slack channel: {e}")
            return {"status": "error", "message": str(e)}
    
    async def get_user_info(self, user_id: str) -> Dict:
        """Get user information from Slack"""
        try:
            if not self.client:
                return {"status": "no_client"}
            
            response = await self.client.users_info(user=user_id)
            user = response["user"]
            
            return {
                "id": user["id"],
                "name": user["name"],
                "real_name": user.get("real_name", ""),
                "email": user["profile"].get("email", ""),
                "status": "success"
            }
            
        except Exception as e:
            logger.error(f"Error getting user info: {e}")
            return {"status": "error", "message": str(e)}
    
    async def send_daily_digest(self, channel: str, stats: Dict):
        """Send daily DevOps digest to Slack"""
        try:
            if not self.client:
                return
            
            message = ":bar_chart: *Daily DevOps Digest*\n\n"
            
            # Add statistics
            if stats.get("total_conversations"):
                message += f"*Total Conversations:* {stats['total_conversations']}\n"
            
            if stats.get("common_issues"):
                message += "\n*Common Issues Today:*\n"
                for issue in stats["common_issues"][:5]:
                    message += f"_{issue}_\n"
            
            if stats.get("resolved_issues"):
                message += f"\n*Issues Resolved:* {stats['resolved_issues']}\n"
            
            if stats.get("satisfaction_score"):
                message += f"*User Satisfaction:* {stats['satisfaction_score']}%\n"
            
            message += "\nHave a great day! :rocket:"
            
            await self.send_slack_message(channel, message)
            
        except Exception as e:
            logger.error(f"Error sending daily digest: {e}")
