"""
Agent tools — plain Python functions that the ADK agent can call.
Google ADK auto-wraps these as FunctionTools based on type hints + docstrings.

In TS terms: these are like the "functions" array you pass to OpenAI's function calling.
The LLM decides when to call them based on the conversation context.
"""

import sys
from pathlib import Path

# Add backend/ to sys.path so we can import templates regardless of how we're launched
# (FastAPI via uvicorn OR adk CLI)
sys.path.insert(0, str(Path(__file__).parent.parent))

from templates.resource_templates import TEMPLATES


def analyze_request(description: str) -> dict:
    """Analyzes a natural language deployment request and identifies the best matching app type.

    Args:
        description: The user's natural language description of what they want to deploy.

    Returns:
        A dict with app_type, matched features, and confidence level.
    """
    description_lower = description.lower()

    # Keyword lists for each app type
    node_keywords = ["node", "express", "javascript", "typescript", "js", "user management", "user api", "users"]
    flask_keywords = ["python", "flask", "django", "item", "inventory", "product", "items", "catalog"]
    dino_keywords = ["dino", "dinosaur", "chrome", "offline", "t-rex"]
    mario_keywords = ["mario", "platformer", "level 1", "retro", "mushroom", "goomba", "nintendo"]

    # "game", "fun", "play" are shared — boost whichever game-specific keyword also matches
    game_generic = ["game", "fun", "play"]

    # Score each app type by counting keyword matches
    node_score = sum(1 for kw in node_keywords if kw in description_lower)
    flask_score = sum(1 for kw in flask_keywords if kw in description_lower)
    dino_score = sum(1 for kw in dino_keywords if kw in description_lower)
    mario_score = sum(1 for kw in mario_keywords if kw in description_lower)

    # Generic game keywords boost whichever game-specific type already has signal
    generic_game_hits = sum(1 for kw in game_generic if kw in description_lower)
    if mario_score > dino_score:
        mario_score += generic_game_hits
    elif dino_score > mario_score:
        dino_score += generic_game_hits
    else:
        # Both equal — give to both
        dino_score += generic_game_hits
        mario_score += generic_game_hits

    # Pick the winner
    best_score = max(node_score, flask_score, dino_score, mario_score)
    if mario_score == best_score and mario_score > 0:
        app_type = "mario-game"
        matched = [kw for kw in mario_keywords + game_generic if kw in description_lower]
    elif dino_score == best_score and dino_score > 0:
        app_type = "dino-game"
        matched = [kw for kw in dino_keywords + game_generic if kw in description_lower]
    elif flask_score > node_score:
        app_type = "flask-api"
        matched = [kw for kw in flask_keywords if kw in description_lower]
    else:
        app_type = "node-express-api"
        matched = [kw for kw in node_keywords if kw in description_lower]

    confidence = "high" if best_score >= 2 else "low"

    return {
        "app_type": app_type,
        "matched_features": matched,
        "confidence": confidence,
    }


def recommend_resources(app_type: str, expected_load: str = "medium") -> dict:
    """Recommends resource configuration for a given app type and expected load.

    Args:
        app_type: "node-express-api", "flask-api", or "dino-game".
        expected_load: Expected traffic load — "low", "medium", or "high".

    Returns:
        A dict with template_size, resource details, and reasoning.
    """
    # Map load level to template size
    load_to_template = {
        "low": "small",
        "medium": "medium",
        "high": "large",
    }
    template_size = load_to_template.get(expected_load, "medium")
    template = TEMPLATES[template_size]

    return {
        "template_size": template_size,
        "cpu_limit": template["cpu_limit"],
        "memory_limit": template["memory_limit"],
        "replicas": template["replicas"],
        "description": template["description"],
    }


def get_available_apps() -> dict:
    """Returns the list of applications available for deployment.

    Returns:
        A dict with the available app types and their descriptions.
    """
    return {
        "apps": [
            {
                "type": "node-express-api",
                "description": "Node.js Express REST API with user management CRUD endpoints",
                "language": "JavaScript",
                "endpoints": ["GET /users", "POST /users", "PUT /users/:id", "DELETE /users/:id"],
            },
            {
                "type": "flask-api",
                "description": "Python Flask REST API with item management CRUD endpoints",
                "language": "Python",
                "endpoints": ["GET /items", "POST /items", "PUT /items/<id>", "DELETE /items/<id>"],
            },
            {
                "type": "dino-game",
                "description": "Chrome offline dinosaur runner game — fun static HTML/JS game",
                "language": "HTML/JavaScript",
                "endpoints": ["GET / (game page)"],
            },
            {
                "type": "mario-game",
                "description": "Super Mario Level 1-1 clone — full level with enemies, coins, flagpole, and sounds",
                "language": "HTML/JavaScript",
                "endpoints": ["GET / (game page)"],
            },
        ]
    }
