"""
Google ADK agent — define the agent, run it. That's it.
"""

import logging
import os
import re

from google.adk import Agent
from google.adk.runners import InMemoryRunner
from google.genai import types

from .tools import analyze_request, recommend_resources, get_available_apps
from .prompts import SYSTEM_INSTRUCTION

log = logging.getLogger("agent")
APP_NAME = "deploy-agent"
USER_ID = "default"
MODEL_NAME = (os.environ.get("GOOGLE_MODEL", "") or "gemini-2.5-flash").strip()

# ---------- Agent ----------
deployment_agent = Agent(
    name="deployment_agent",
    model=MODEL_NAME,
    instruction=SYSTEM_INSTRUCTION,
    description="DeployBot — a practical deployment assistant that helps users choose and launch the right app template.",
    tools=[analyze_request, recommend_resources, get_available_apps],
)

root_agent = deployment_agent  # ADK CLI needs this name


def _parse_deploy_directive(text: str) -> dict | None:
    match = re.search(r"DEPLOY:app_type=([a-zA-Z0-9-]+),template=(\w+)", text)
    if match:
        return {"app_type": match.group(1), "template_size": match.group(2)}
    return None


async def run_agent(user_message: str, conversation_id: str) -> tuple[str, dict | None]:
    """Run the agent. Fresh runner per call. Simple."""

    # --- Check API key ---
    api_key = os.environ.get("GOOGLE_API_KEY", "")
    if not api_key:
        log.error("GOOGLE_API_KEY is empty or missing from os.environ")
        log.error("os.environ keys containing 'GOOGLE': %s",
                  [k for k in os.environ if "GOOGLE" in k.upper()])
        raise RuntimeError("GOOGLE_API_KEY not set in environment")

    if api_key.startswith("your-") or api_key == "":
        log.error("GOOGLE_API_KEY looks like a placeholder: '%s...'", api_key[:20])
        raise RuntimeError(f"GOOGLE_API_KEY is a placeholder, not a real key: '{api_key[:20]}...'")

    log.info("API key loaded: '%s...%s' (%d chars)", api_key[:4], api_key[-4:], len(api_key))
    log.info("Using Gemini model: %s", MODEL_NAME)
    log.info("Running agent for conversation %s", conversation_id)
    log.info("User message: %s", user_message[:100])

    # --- Create runner and run ---
    runner = InMemoryRunner(agent=deployment_agent, app_name=APP_NAME)
    await runner.session_service.create_session(
        app_name=APP_NAME,
        user_id=USER_ID,
        session_id=conversation_id,
    )

    try:
        final_text = ""
        async for event in runner.run_async(
            user_id=USER_ID,
            session_id=conversation_id,
            new_message=types.UserContent(parts=[types.Part(text=user_message)]),
        ):
            if event.is_final_response() and event.content and event.content.parts:
                for part in event.content.parts:
                    if part.text:
                        final_text += part.text

    except Exception as e:
        error_msg = str(e)
        log.error("ADK agent call FAILED: %s", error_msg)

        if "API_KEY_INVALID" in error_msg or "API key not valid" in error_msg:
            log.error(">>> Your GOOGLE_API_KEY is invalid. Get a new one at https://aistudio.google.com/apikey")
            raise RuntimeError("GOOGLE_API_KEY is invalid — get a new key at https://aistudio.google.com/apikey") from e

        if "PERMISSION_DENIED" in error_msg:
            log.error(">>> API key doesn't have permission for Gemini. Enable the Generative Language API.")
            raise RuntimeError("API key lacks Gemini permissions — enable Generative Language API in Google Cloud Console") from e

        if "RESOURCE_EXHAUSTED" in error_msg or "quota" in error_msg.lower():
            log.error(">>> API quota exhausted. Wait or upgrade your plan.")
            raise RuntimeError("Gemini API quota exhausted — wait a bit or check your usage") from e

        if "NOT_FOUND" in error_msg and "no longer available" in error_msg.lower():
            raise RuntimeError(
                f"Gemini model '{MODEL_NAME}' is unavailable. Set GOOGLE_MODEL in backend/.env to a currently supported model."
            ) from e

        # Re-raise anything else with context
        raise RuntimeError(f"Gemini API error: {error_msg}") from e

    if not final_text:
        log.error("Agent returned empty response — no text in final event")
        raise RuntimeError("Agent returned empty response")

    log.info("Agent responded (%d chars): %s...", len(final_text), final_text[:80])

    deployment_info = _parse_deploy_directive(final_text)
    if deployment_info:
        log.info("Deploy directive found: %s", deployment_info)

    clean_text = re.sub(r"\n*DEPLOY:app_type=[a-zA-Z0-9-]+,template=\w+\n*", "", final_text).strip()
    return clean_text, deployment_info
