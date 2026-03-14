"""
Deployment routes — list, inspect, and stop deployed apps.
In Express terms: this is your deploymentsRouter.
"""

from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from database import get_db
from models import Deployment
from schemas import DeploymentDetail
from deployer.docker_deployer import stop_app

router = APIRouter(prefix="/api")


@router.get("/deployments")
async def list_deployments(db: AsyncSession = Depends(get_db)) -> list[DeploymentDetail]:
    """List all deployments, most recent first."""
    result = await db.execute(
        select(Deployment).order_by(Deployment.created_at.desc())
    )
    deployments = result.scalars().all()
    return [
        DeploymentDetail(
            id=str(d.id),
            conversation_id=str(d.conversation_id) if d.conversation_id else None,
            app_type=d.app_type,
            template_size=d.template_size,
            container_name=d.container_name,
            port=d.port,
            status=d.status,
            reasoning=d.reasoning,
            created_at=d.created_at,
            stopped_at=d.stopped_at,
        )
        for d in deployments
    ]


@router.get("/deployments/{deployment_id}")
async def get_deployment(deployment_id: str, db: AsyncSession = Depends(get_db)) -> DeploymentDetail:
    """Get details of a single deployment."""
    result = await db.execute(
        select(Deployment).where(Deployment.id == deployment_id)
    )
    d = result.scalar_one_or_none()
    if not d:
        raise HTTPException(status_code=404, detail="Deployment not found")

    return DeploymentDetail(
        id=str(d.id),
        conversation_id=str(d.conversation_id) if d.conversation_id else None,
        app_type=d.app_type,
        template_size=d.template_size,
        container_name=d.container_name,
        port=d.port,
        status=d.status,
        reasoning=d.reasoning,
        created_at=d.created_at,
        stopped_at=d.stopped_at,
    )


@router.post("/deployments/{deployment_id}/stop")
async def stop_deployment(deployment_id: str, db: AsyncSession = Depends(get_db)) -> DeploymentDetail:
    """Stop a running deployment."""
    result = await db.execute(
        select(Deployment).where(Deployment.id == deployment_id)
    )
    d = result.scalar_one_or_none()
    if not d:
        raise HTTPException(status_code=404, detail="Deployment not found")

    if d.status != "running":
        raise HTTPException(status_code=400, detail=f"Cannot stop deployment with status: {d.status}")

    # Actually stop the Docker container
    success = stop_app(d.container_name, d.app_type)

    d.status = "stopped" if success else "failed"
    d.stopped_at = datetime.now(timezone.utc)

    return DeploymentDetail(
        id=str(d.id),
        conversation_id=str(d.conversation_id) if d.conversation_id else None,
        app_type=d.app_type,
        template_size=d.template_size,
        container_name=d.container_name,
        port=d.port,
        status=d.status,
        reasoning=d.reasoning,
        created_at=d.created_at,
        stopped_at=d.stopped_at,
    )
