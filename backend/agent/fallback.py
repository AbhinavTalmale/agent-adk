"""
Hardcoded decision tree — works WITHOUT any LLM/API key.
This is the safety net when Google ADK is unavailable (no key, quota exceeded, network error).

Pure keyword matching: no AI, no external calls, always works.
In TS terms: think of this like a big switch/case statement.
"""


def fallback_decision_tree(user_message: str) -> tuple[str, dict | None]:
    """
    Analyzes user message via keywords and returns a response.

    Returns:
        (reply_text, deployment_info_or_none)
        deployment_info is {"app_type": str, "template_size": str} or None
    """
    msg = user_message.lower()

    # ---- Step 1: Is this a deploy request? ----
    deploy_keywords = ["deploy", "launch", "create", "start", "build", "set up", "spin up", "run", "host"]
    is_deploy_request = any(kw in msg for kw in deploy_keywords)

    if not is_deploy_request:
        return (
            "I can help you deploy applications! I support four types:\n\n"
            "1. **Node.js Express API** — for user management (CRUD endpoints)\n"
            "2. **Flask Python API** — for item management (CRUD endpoints)\n"
            "3. **Dino Game** — the Chrome offline dinosaur runner\n"
            "4. **Mario Game** — Super Mario Level 1-1 clone\n\n"
            "Just say something like:\n"
            "- \"Deploy a Node.js API for user management\"\n"
            "- \"Launch a Flask API for inventory\"\n"
            "- \"Deploy the mario game\"\n\n"
            "I will pick the right app and resource configuration for you.",
            None,
        )

    # ---- Step 2: Which app type? ----
    node_signals = ["node", "express", "javascript", "typescript", "js", "user"]
    flask_signals = ["python", "flask", "django", "item", "inventory", "product"]
    dino_signals = ["dino", "dinosaur", "chrome", "offline", "t-rex"]
    mario_signals = ["mario", "platformer", "level 1", "retro", "mushroom", "goomba", "nintendo"]
    game_generic = ["game", "fun", "play"]

    node_score = sum(1 for s in node_signals if s in msg)
    flask_score = sum(1 for s in flask_signals if s in msg)
    dino_score = sum(1 for s in dino_signals if s in msg)
    mario_score = sum(1 for s in mario_signals if s in msg)

    generic_hits = sum(1 for s in game_generic if s in msg)
    if mario_score > dino_score:
        mario_score += generic_hits
    elif dino_score > mario_score:
        dino_score += generic_hits
    else:
        dino_score += generic_hits
        mario_score += generic_hits

    best_score = max(node_score, flask_score, dino_score, mario_score)

    if best_score == 0:
        if "api" in msg:
            app_type = "node-express-api"
        else:
            return (
                "I'd like to help you deploy! Could you tell me more about what you need?\n\n"
                "I have four apps available:\n"
                "- **Node.js Express API** — great for user management\n"
                "- **Flask Python API** — great for item/inventory management\n"
                "- **Dino Game** — the Chrome offline dinosaur runner\n"
                "- **Mario Game** — Super Mario Level 1-1 clone\n\n"
                "Which one sounds right?",
                None,
            )
    elif mario_score == best_score and mario_score > 0:
        app_type = "mario-game"
    elif dino_score == best_score and dino_score > 0:
        app_type = "dino-game"
    elif flask_score > node_score:
        app_type = "flask-api"
    else:
        app_type = "node-express-api"

    # ---- Step 3: What size? ----
    if any(w in msg for w in ["small", "tiny", "minimal", "lightweight", "basic", "simple", "dev", "test"]):
        template_size = "small"
    elif any(w in msg for w in ["large", "big", "production", "heavy", "scale", "high traffic", "prod"]):
        template_size = "large"
    else:
        template_size = "medium"

    # ---- Step 4: Build the response ----
    app_labels = {
        "node-express-api": "Node.js Express API",
        "flask-api": "Flask Python API",
        "dino-game": "Dino Runner Game",
        "mario-game": "Super Mario Level 1-1",
    }
    app_label = app_labels[app_type]

    app_reasons = {
        "node-express-api": "Your request mentions Node.js/JavaScript/user-related keywords.",
        "flask-api": "Your request mentions Python/Flask/item-related keywords.",
        "dino-game": "Your request mentions dino/game-related keywords.",
        "mario-game": "Your request mentions Mario/platformer-related keywords.",
    }
    app_reason = app_reasons[app_type]

    if template_size == "small":
        size_reason = "You indicated a lightweight/dev setup."
    elif template_size == "large":
        size_reason = "You indicated high traffic or production needs."
    else:
        size_reason = "Using the balanced default configuration."

    reply = (
        f"I'll deploy a **{app_label}** with a **{template_size}** resource configuration.\n\n"
        f"**Why {app_label}?** {app_reason}\n\n"
        f"**Why {template_size}?** {size_reason}\n\n"
        f"Deploying now..."
    )

    deployment_info = {
        "app_type": app_type,
        "template_size": template_size,
    }

    return reply, deployment_info
