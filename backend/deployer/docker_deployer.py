"""
Docker deployer — actually runs docker compose commands to deploy/stop sample apps.
In TS terms: this is like a child_process.exec() wrapper for Docker.

The backend container has the Docker socket mounted, so it can manage
sibling containers on the host machine.
"""

import os
import random
import subprocess
from pathlib import Path

from config import settings
from templates.resource_templates import TEMPLATES


def _get_sample_apps_dir() -> Path:
    """Returns the path to sample-apps directory."""
    return Path(settings.sample_apps_dir)


def _find_free_port(used_ports: list[int]) -> int:
    """
    Pick a random port in our range that isn't already in use.
    used_ports: list of ports already assigned to running deployments.
    """
    available = [
        p for p in range(settings.deploy_port_start, settings.deploy_port_end + 1)
        if p not in used_ports
    ]
    if not available:
        raise RuntimeError("No free ports available in deployment range")
    return random.choice(available)


def deploy_app(app_type: str, template_size: str, container_name: str, used_ports: list[int]) -> dict:
    """
    Deploys a sample app using docker compose.

    Args:
        app_type: "node-express-api" or "flask-api"
        template_size: "small", "medium", or "large"
        container_name: Unique Docker Compose project name for this deployment
        used_ports: Ports already in use (to avoid collisions)

    Returns:
        {"port": int, "status": "running" | "failed", "error": str | None}
    """
    # Validate inputs
    if app_type not in ("node-express-api", "flask-api", "dino-game", "mario-game"):
        return {"port": 0, "status": "failed", "error": f"Unknown app type: {app_type}"}

    if template_size not in TEMPLATES:
        return {"port": 0, "status": "failed", "error": f"Unknown template: {template_size}"}

    template = TEMPLATES[template_size]
    app_dir = _get_sample_apps_dir() / app_type

    if not app_dir.exists():
        return {"port": 0, "status": "failed", "error": f"App directory not found: {app_dir}"}

    port = _find_free_port(used_ports)

    # Build environment variables for docker-compose
    # These override the ${VAR:-default} placeholders in the sample app's docker-compose.yml
    env = {
        **os.environ,
        "HOST_PORT": str(port),
        "CPU_LIMIT": template["cpu_limit"],
        "MEM_LIMIT": template["memory_limit"],
        "COMPOSE_PROJECT_NAME": container_name,
    }

    try:
        # Run: docker compose up -d --build
        # -d = detached (runs in background)
        # --build = rebuild image if source changed
        result = subprocess.run(
            ["docker", "compose", "up", "-d", "--build"],
            cwd=str(app_dir),
            env=env,
            check=True,
            capture_output=True,
            text=True,
            timeout=120,  # 2 min max for build+start
        )
        print(f"Deploy success: {container_name} on port {port}")
        print(f"stdout: {result.stdout}")
        return {"port": port, "status": "running", "error": None}

    except subprocess.CalledProcessError as e:
        print(f"Deploy failed: {e.stderr}")
        return {"port": port, "status": "failed", "error": e.stderr}

    except subprocess.TimeoutExpired:
        return {"port": port, "status": "failed", "error": "Deployment timed out (120s)"}


def stop_app(container_name: str, app_type: str) -> bool:
    """
    Stops a deployed app by running docker compose down.

    Args:
        container_name: The COMPOSE_PROJECT_NAME used during deploy
        app_type: "node-express-api" or "flask-api" (to find the compose file)

    Returns:
        True if stopped successfully, False otherwise.
    """
    app_dir = _get_sample_apps_dir() / app_type
    env = {**os.environ, "COMPOSE_PROJECT_NAME": container_name}

    try:
        subprocess.run(
            ["docker", "compose", "down"],
            cwd=str(app_dir),
            env=env,
            check=True,
            capture_output=True,
            text=True,
            timeout=60,
        )
        print(f"Stopped: {container_name}")
        return True

    except (subprocess.CalledProcessError, subprocess.TimeoutExpired) as e:
        print(f"Stop failed for {container_name}: {e}")
        return False
