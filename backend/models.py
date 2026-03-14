"""
Database models (ORM) — defines the shape of our Postgres tables.
In TS terms: these are like Prisma models or TypeORM @Entity classes.
Each class = one database table.
"""

import uuid
from datetime import datetime, timezone

from sqlalchemy import Column, String, Integer, Text, DateTime, ForeignKey
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import DeclarativeBase, relationship


class Base(DeclarativeBase):
    """Base class all models inherit from (like a base entity in TypeORM)."""
    pass


class Conversation(Base):
    """
    A chat conversation. Messages are stored as a JSONB array
    instead of a separate table — keeps things simple.

    Each message in the JSONB array looks like:
    {"role": "user" | "assistant", "content": "...", "timestamp": "ISO8601"}
    """
    __tablename__ = "conversations"

    # UUID primary key (auto-generated, like crypto.randomUUID() in TS)
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)

    # Title — auto-generated from the first user message
    title = Column(String(255), nullable=False)

    # All messages as a JSON array (avoids needing a separate messages table)
    messages = Column(JSONB, nullable=False, default=list)

    created_at = Column(DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

    # Relationship: one conversation can trigger many deployments
    deployments = relationship("Deployment", back_populates="conversation")


class Deployment(Base):
    """
    A record of a deployed app — tracks what was deployed, where, and its status.
    """
    __tablename__ = "deployments"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)

    # Which conversation triggered this deploy (nullable for manual deploys)
    conversation_id = Column(UUID(as_uuid=True), ForeignKey("conversations.id"), nullable=True)

    # "node-express-api" or "flask-api"
    app_type = Column(String(50), nullable=False)

    # "small", "medium", or "large"
    template_size = Column(String(20), nullable=False)

    # Docker compose project name — unique per deployment
    container_name = Column(String(100), nullable=False)

    # Host port the app is exposed on (e.g., 3001)
    port = Column(Integer, nullable=False)

    # "pending", "running", "stopped", "failed"
    status = Column(String(20), nullable=False, default="pending")

    # Agent's explanation of why it chose this config
    reasoning = Column(Text, nullable=True)

    created_at = Column(DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc))
    stopped_at = Column(DateTime(timezone=True), nullable=True)

    # Back-reference to conversation
    conversation = relationship("Conversation", back_populates="deployments")
