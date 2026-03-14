"""
Chat routes — the main brain of the app.
Handles: receiving messages, running the agent (or fallback), triggering deploys, persisting to DB.

In Express terms: this is your chatRouter with POST /chat and GET /conversations.
"""

import uuid
from datetime import datetime, timezone

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from database import get_db
from models import Conversation, Deployment
from schemas import (
    ChatRequest,
    ChatResponse,
    ConversationDetail,
    ConversationSummary,
    DeploymentInfo,
    MessageItem,
)
from agent.fallback import fallback_decision_tree
from deployer.docker_deployer import deploy_app

router = APIRouter(prefix="/api")


def _generate_container_name(app_type: str) -> str:
    """Generate a unique container name like 'deploy-node-express-api-a1b2c3'."""
    short_id = uuid.uuid4().hex[:6]
    return f"deploy-{app_type}-{short_id}"


async def _get_used_ports(db: AsyncSession) -> list[int]:
    """Get all ports currently used by running deployments."""
    result = await db.execute(
        select(Deployment.port).where(Deployment.status == "running")
    )
    return [row[0] for row in result.fetchall()]


import logging
log = logging.getLogger("chat")


async def _run_agent_or_fallback(message: str, conversation_id: str) -> tuple[str, dict | None]:
    """
    Try the ADK agent first, fall back to decision tree.
    Returns (reply_text, deployment_info_or_none).
    """
    try:
        from agent.agent import run_agent
        log.info(">>> Calling ADK agent (Gemini LLM)...")
        result = await run_agent(message, conversation_id)
        log.info(">>> ADK agent responded successfully")
        return result
    except Exception as e:
        log.warning(">>> ADK agent FAILED: %s", e)
        log.warning(">>> Falling back to decision tree (no LLM)")
        return fallback_decision_tree(message)


@router.post("/chat")
async def chat(request: ChatRequest, db: AsyncSession = Depends(get_db)) -> ChatResponse:
    """
    Main endpoint. Receives user message, runs AI agent (or fallback),
    optionally triggers a deployment, and persists everything to Postgres.
    """
    now = datetime.now(timezone.utc).isoformat()

    # --- 1. Load or create conversation ---
    if request.conversation_id:
        result = await db.execute(
            select(Conversation).where(Conversation.id == request.conversation_id)
        )
        conversation = result.scalar_one_or_none()
        if not conversation:
            # Conversation ID provided but not found — create new
            conversation = None
    else:
        conversation = None

    if conversation is None:
        # Create new conversation, title = first 50 chars of first message
        title = request.message[:50] + ("..." if len(request.message) > 50 else "")
        conversation = Conversation(title=title, messages=[])
        db.add(conversation)
        await db.flush()  # Assigns the ID without committing

    # --- 2. Append user message ---
    messages = list(conversation.messages)  # Copy the JSONB list
    messages.append({"role": "user", "content": request.message, "timestamp": now})

    # --- 3. Run agent or fallback ---
    reply_text, deployment_info_dict = await _run_agent_or_fallback(
        request.message, str(conversation.id)
    )

    # --- 4. If agent decided to deploy, actually deploy via Docker ---
    deployment_response = None
    if deployment_info_dict:
        app_type = deployment_info_dict["app_type"]
        template_size = deployment_info_dict["template_size"]
        container_name = _generate_container_name(app_type)
        used_ports = await _get_used_ports(db)

        # Actually run docker compose up
        deploy_result = deploy_app(app_type, template_size, container_name, used_ports)

        # Save deployment record to DB
        deployment = Deployment(
            conversation_id=conversation.id,
            app_type=app_type,
            template_size=template_size,
            container_name=container_name,
            port=deploy_result["port"],
            status=deploy_result["status"],
            reasoning=reply_text,
        )
        db.add(deployment)
        await db.flush()

        # Build response object
        deployment_response = DeploymentInfo(
            id=str(deployment.id),
            app_type=app_type,
            template_size=template_size,
            container_name=container_name,
            port=deploy_result["port"],
            status=deploy_result["status"],
            reasoning=reply_text,
        )

        # Append deploy status to reply
        if deploy_result["status"] == "running":
            reply_text += f"\n\n**Deployed successfully!** Your app is running at `http://localhost:{deploy_result['port']}`"
        else:
            reply_text += f"\n\n**Deployment failed:** {deploy_result.get('error', 'Unknown error')}"

    # --- 5. Append assistant reply and save ---
    messages.append({"role": "assistant", "content": reply_text, "timestamp": datetime.now(timezone.utc).isoformat()})
    conversation.messages = messages
    conversation.updated_at = datetime.now(timezone.utc)

    # commit happens automatically via get_db dependency

    return ChatResponse(
        conversation_id=str(conversation.id),
        reply=reply_text,
        deployment=deployment_response,
    )


@router.get("/conversations")
async def list_conversations(db: AsyncSession = Depends(get_db)) -> list[ConversationSummary]:
    """List all conversations, most recent first."""
    result = await db.execute(
        select(Conversation).order_by(Conversation.updated_at.desc())
    )
    conversations = result.scalars().all()
    return [
        ConversationSummary(
            id=str(c.id),
            title=c.title,
            created_at=c.created_at,
            updated_at=c.updated_at,
        )
        for c in conversations
    ]


@router.get("/conversations/{conversation_id}")
async def get_conversation(conversation_id: str, db: AsyncSession = Depends(get_db)) -> ConversationDetail:
    """Get a single conversation with all its messages and deployments."""
    result = await db.execute(
        select(Conversation).where(Conversation.id == conversation_id)
    )
    conv = result.scalar_one_or_none()
    if not conv:
        # Return empty conversation rather than 404 for simplicity
        return ConversationDetail(
            id=conversation_id, title="", messages=[], created_at=datetime.now(timezone.utc)
        )

    # Get associated deployments
    dep_result = await db.execute(
        select(Deployment).where(Deployment.conversation_id == conversation_id)
    )
    deps = dep_result.scalars().all()

    return ConversationDetail(
        id=str(conv.id),
        title=conv.title,
        messages=[MessageItem(**m) for m in conv.messages],
        created_at=conv.created_at,
        deployments=[
            DeploymentInfo(
                id=str(d.id),
                app_type=d.app_type,
                template_size=d.template_size,
                container_name=d.container_name,
                port=d.port,
                status=d.status,
                reasoning=d.reasoning,
            )
            for d in deps
        ],
    )
