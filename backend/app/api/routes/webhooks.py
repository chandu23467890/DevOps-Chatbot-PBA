from fastapi import APIRouter, HTTPException, Request, Depends
from fastapi.responses import JSONResponse
import logging
import hashlib
import hmac
from typing import Dict, Any

from app.services.slack_service import SlackService
from app.core.config import settings

router = APIRouter()
logger = logging.getLogger(__name__)

slack_service = SlackService()


@router.post("/slack")
async def slack_webhook(request: Request):
    """Handle Slack webhooks and events"""
    try:
        # Verify Slack request signature
        if not verify_slack_signature(request):
            raise HTTPException(status_code=401, detail="Invalid signature")
        
        # Parse request body
        body = await request.json()
        
        # Handle URL verification (Slack challenge)
        if body.get("type") == "url_verification":
            return {"challenge": body.get("challenge")}
        
        # Handle events
        if body.get("type") == "event_callback":
            event = body.get("event", {})
            response = await slack_service.handle_slack_event(event)
            return response
        
        # Handle interactive components
        if body.get("type") == "interactive_message":
            response = await slack_service.handle_slack_event(body)
            return response
        
        return {"status": "ignored"}
        
    except Exception as e:
        logger.error(f"Error in Slack webhook: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.post("/github")
async def github_webhook(request: Request):
    """Handle GitHub webhooks for CI/CD events"""
    try:
        # Verify GitHub signature
        if not verify_github_signature(request):
            raise HTTPException(status_code=401, detail="Invalid signature")
        
        body = await request.json()
        event_type = request.headers.get("X-GitHub-Event")
        
        # Handle different GitHub events
        if event_type == "push":
            await handle_push_event(body)
        elif event_type == "pull_request":
            await handle_pull_request_event(body)
        elif event_type == "deployment_status":
            await handle_deployment_status_event(body)
        
        return {"status": "received"}
        
    except Exception as e:
        logger.error(f"Error in GitHub webhook: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.post("/jenkins")
async def jenkins_webhook(request: Request):
    """Handle Jenkins webhooks for build events"""
    try:
        body = await request.json()
        
        # Extract build information
        build_info = {
            "project": body.get("name"),
            "build_number": body.get("build", {}).get("number"),
            "status": body.get("build", {}).get("status"),
            "url": body.get("build", {}).get("full_url"),
            "timestamp": body.get("build", {}).get("timestamp")
        }
        
        # Process build event
        await handle_build_event(build_info, "jenkins")
        
        return {"status": "received"}
        
    except Exception as e:
        logger.error(f"Error in Jenkins webhook: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.post("/gitlab")
async def gitlab_webhook(request: Request):
    """Handle GitLab webhooks for pipeline events"""
    try:
        body = await request.json()
        event_type = request.headers.get("X-Gitlab-Event")
        
        if event_type == "Pipeline Hook":
            pipeline_info = {
                "project": body.get("project", {}).get("name"),
                "pipeline_id": body.get("object_attributes", {}).get("id"),
                "status": body.get("object_attributes", {}).get("status"),
                "url": body.get("object_attributes", {}).get("web_url"),
                "timestamp": body.get("object_attributes", {}).get("created_at")
            }
            
            await handle_pipeline_event(pipeline_info, "gitlab")
        
        return {"status": "received"}
        
    except Exception as e:
        logger.error(f"Error in GitLab webhook: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")


def verify_slack_signature(request: Request) -> bool:
    """Verify Slack request signature"""
    try:
        if not settings.SLACK_SIGNING_SECRET:
            return True  # Skip verification in development
        
        timestamp = request.headers.get("X-Slack-Request-Timestamp")
        signature = request.headers.get("X-Slack-Signature")
        
        if not timestamp or not signature:
            return False
        
        # Get raw body
        body = request.body
        
        # Create expected signature
        base_string = f"v0:{timestamp}:{body.decode('utf-8')}"
        expected_signature = "v0=" + hmac.new(
            settings.SLACK_SIGNING_SECRET.encode(),
            base_string.encode(),
            hashlib.sha256
        ).hexdigest()
        
        return hmac.compare_digest(expected_signature, signature)
        
    except Exception as e:
        logger.error(f"Error verifying Slack signature: {e}")
        return False


def verify_github_signature(request: Request) -> bool:
    """Verify GitHub webhook signature"""
    try:
        signature = request.headers.get("X-Hub-Signature-256")
        if not signature:
            return False
        
        # Get raw body
        body = request.body
        
        # Create expected signature
        secret = settings.GITHUB_WEBHOOK_SECRET.encode()
        expected_signature = "sha256=" + hmac.new(
            secret,
            body,
            hashlib.sha256
        ).hexdigest()
        
        return hmac.compare_digest(expected_signature, signature)
        
    except Exception as e:
        logger.error(f"Error verifying GitHub signature: {e}")
        return False


async def handle_push_event(body: Dict):
    """Handle GitHub push events"""
    try:
        repo_name = body.get("repository", {}).get("full_name")
        branch = body.get("ref", "").replace("refs/heads/", "")
        commits = body.get("commits", [])
        
        if commits:
            # Send notification about push
            message = f"GitHub Push: {len(commits)} commit(s) pushed to {repo_name}:{branch}"
            
            # Send to Slack if configured
            if slack_service.client:
                await slack_service.send_slack_message(
                    settings.SLACK_DEVOPS_CHANNEL,
                    message
                )
        
        logger.info(f"Handled push event for {repo_name}")
        
    except Exception as e:
        logger.error(f"Error handling push event: {e}")


async def handle_pull_request_event(body: Dict):
    """Handle GitHub pull request events"""
    try:
        action = body.get("action")
        pr = body.get("pull_request", {})
        repo_name = body.get("repository", {}).get("full_name")
        
        message = f"GitHub PR #{pr.get('number')} {action}: {pr.get('title')}"
        message += f"\nRepository: {repo_name}"
        message += f"\nAuthor: {pr.get('user', {}).get('login')}"
        
        if action in ["opened", "closed", "reopened"]:
            # Send notification to Slack
            if slack_service.client:
                await slack_service.send_slack_message(
                    settings.SLACK_DEVOPS_CHANNEL,
                    message
                )
        
        logger.info(f"Handled pull request event for {repo_name}")
        
    except Exception as e:
        logger.error(f"Error handling pull request event: {e}")


async def handle_deployment_status_event(body: Dict):
    """Handle GitHub deployment status events"""
    try:
        deployment = body.get("deployment", {})
        status = body.get("deployment_status", {})
        
        repo_name = body.get("repository", {}).get("full_name")
        environment = deployment.get("environment", "unknown")
        state = status.get("state", "unknown")
        
        message = f"Deployment Status: {repo_name}"
        message += f"\nEnvironment: {environment}"
        message += f"\nStatus: {state.upper()}"
        
        if state in ["failure", "error"]:
            # Send alert for failed deployments
            if slack_service.client:
                await slack_service.send_slack_message(
                    settings.SLACK_ALERTS_CHANNEL,
                    f":warning: {message}"
                )
        else:
            if slack_service.client:
                await slack_service.send_slack_message(
                    settings.SLACK_DEVOPS_CHANNEL,
                    message
                )
        
        logger.info(f"Handled deployment status event for {repo_name}")
        
    except Exception as e:
        logger.error(f"Error handling deployment status event: {e}")


async def handle_build_event(build_info: Dict, platform: str):
    """Handle build events from CI/CD platforms"""
    try:
        status = build_info.get("status", "unknown").lower()
        project = build_info.get("project", "unknown")
        build_number = build_info.get("build_number", "unknown")
        
        message = f"{platform.title()} Build: {project} #{build_number}"
        message += f"\nStatus: {status.upper()}"
        
        if build_info.get("url"):
            message += f"\nURL: {build_info['url']}"
        
        # Send notification based on status
        if status in ["failure", "error", "unstable"]:
            if slack_service.client:
                await slack_service.send_slack_message(
                    settings.SLACK_ALERTS_CHANNEL,
                    f":x: {message}"
                )
        elif status in ["success", "stable"]:
            if slack_service.client:
                await slack_service.send_slack_message(
                    settings.SLACK_DEVOPS_CHANNEL,
                    f":white_check_mark: {message}"
                )
        
        logger.info(f"Handled build event for {platform}")
        
    except Exception as e:
        logger.error(f"Error handling build event: {e}")


async def handle_pipeline_event(pipeline_info: Dict, platform: str):
    """Handle pipeline events from CI/CD platforms"""
    try:
        status = pipeline_info.get("status", "unknown").lower()
        project = pipeline_info.get("project", "unknown")
        pipeline_id = pipeline_info.get("pipeline_id", "unknown")
        
        message = f"{platform.title()} Pipeline: {project} #{pipeline_id}"
        message += f"\nStatus: {status.upper()}"
        
        if pipeline_info.get("url"):
            message += f"\nURL: {pipeline_info['url']}"
        
        # Send notification based on status
        if status in ["failed", "canceled"]:
            if slack_service.client:
                await slack_service.send_slack_message(
                    settings.SLACK_ALERTS_CHANNEL,
                    f":x: {message}"
                )
        elif status in ["success", "passed"]:
            if slack_service.client:
                await slack_service.send_slack_message(
                    settings.SLACK_DEVOPS_CHANNEL,
                    f":white_check_mark: {message}"
                )
        
        logger.info(f"Handled pipeline event for {platform}")
        
    except Exception as e:
        logger.error(f"Error handling pipeline event: {e}")


@router.get("/test")
async def test_webhook():
    """Test webhook endpoint"""
    return {
        "status": "healthy",
        "message": "Webhook service is running",
        "supported_platforms": ["slack", "github", "jenkins", "gitlab"]
    }
