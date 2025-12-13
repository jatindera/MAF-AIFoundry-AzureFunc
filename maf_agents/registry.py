from . import workflow_names
from dotenv import load_dotenv
import os

from maf_agents.tools import weather_tool

load_dotenv()

# -------------------------------------------------
# Global configuration
# -------------------------------------------------

MODEL_NAME = os.getenv("AZURE_OPENAI_CHAT_DEPLOYMENT_NAME")

# Fingerprint logic version
# Increase this ONLY when fingerprint calculation logic changes
FINGERPRINT_VERSION = 1

LIFECYCLE_LOCKED = "locked"


# -------------------------------------------------
# Agent Definitions
# -------------------------------------------------

AGENT_DEFINITIONS = {

    "sharepoint_fetch_agent": {
        "instructions": """
        Get the weather of New York.
        If weather is unavailable, say "NO WEATHER FOUND".
        """,
        "description": "Weather lookup agent.",
        "model": MODEL_NAME,

        # Tools explicitly available to this agent
        "tools": [weather_tool],

        "lifecycle": "replace_on_change", # recreate | locked
        

        # Referencing global fingerprint version (DO NOT override per agent)
        "fingerprint_version": FINGERPRINT_VERSION,
    },

    "sds_section_parser_agent": {
        "instructions": """
            Your ONLY job is to extract SDS sections.
            You MUST call the appropriate tool.
            """,
        "description": "Parses SDS documents into structured sections.",
        "model": MODEL_NAME,
        # Tools explicitly available to this agent
        "tools": [weather_tool],
        "lifecycle": "replace_on_change", # recreate | locked
        "fingerprint_version": FINGERPRINT_VERSION,
    },
}


# -------------------------------------------------
# Workflow Definitions
# -------------------------------------------------

WORKFLOWS = {
    workflow_names.SDS_COMPARE: [
        "sharepoint_fetch_agent",
        "sds_section_parser_agent",
    ],
}
