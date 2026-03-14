"""
Pydantic schemas — request/response validation models.
In TS terms: these are like Zod schemas or TypeScript interfaces
that also validate at runtime.
"""

from datetime import datetime
from pydantic import BaseModel


# ---------- Chat ----------

class ChatRequest(BaseModel):
    """What the frontend sends when user types a message."""
    message: str
    conversation_id: str | None = None  # None = start a new conversation


class DeploymentInfo(BaseModel):
    """Deployment details returned alongside a chat response."""
    id: str
    app_type: str          # "node-express-api" or "flask-api"
    template_size: str     # "small", "medium", "large"
    container_name: str
    port: int
    status: str            # "pending", "running", "stopped", "failed"
    reasoning: str | None = None


class ChatResponse(BaseModel):
    """What the frontend receives after sending a message."""
    conversation_id: str
    reply: str                              # The agent's text response
    deployment: DeploymentInfo | None = None # Non-null if a deployment was triggered


# ---------- Conversations ----------

class ConversationSummary(BaseModel):
    """Short version for listing conversations in the sidebar."""
    id: str
    title: str
    created_at: datetime
    updated_at: datetime


class MessageItem(BaseModel):
    """A single message in a conversation."""
    role: str       # "user" or "assistant"
    content: str
    timestamp: str


class ConversationDetail(BaseModel):
    """Full conversation with all messages."""
    id: str
    title: str
    messages: list[MessageItem]
    created_at: datetime
    deployments: list[DeploymentInfo] = []


# ---------- Deployments ----------

class DeploymentDetail(BaseModel):
    """Full deployment record."""
    id: str
    conversation_id: str | None
    app_type: str
    template_size: str
    container_name: str
    port: int
    status: str
    reasoning: str | None
    created_at: datetime
    stopped_at: datetime | None
