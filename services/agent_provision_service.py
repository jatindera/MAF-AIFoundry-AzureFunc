import os
import logging
from typing import List
from repositories.agent_repository import AgentRepository
from db.session import SessionLocal

from agent_framework.azure import AzureAIAgentClient
from azure.identity.aio import AzureCliCredential
from azure.ai.agents.aio import AgentsClient

from maf_agents.registry import AGENT_DEFINITIONS
from azure.ai.agents.models import FunctionTool, ToolSet
from agent_framework import ToolMode

# 🔑 NEW
from utils.fingerprint import compute_agent_fingerprint

logger = logging.getLogger(__name__)


class AgentProvisionService:
    def __init__(self, *, dry_run: bool = False):
        self.repo = AgentRepository()

        self.project_endpoint = os.getenv("AZURE_AI_PROJECT_ENDPOINT")
        self.default_model = os.getenv("AZURE_AI_MODEL_DEPLOYMENT_NAME")
        self.credential = AzureCliCredential()

        # 🔑 NEW
        self.dry_run = dry_run

        self._active_chat_clients: list[AzureAIAgentClient] = []

    # -----------------------------------------
    # CLIENT BUILDERS
    # -----------------------------------------

    def _build_agents_client(self) -> AgentsClient:
        return AgentsClient(
            endpoint=self.project_endpoint,
            credential=self.credential,
        )

    def _build_chat_client_for_agent(self, foundry_id: str) -> AzureAIAgentClient:
        return AzureAIAgentClient(
            async_credential=self.credential,
            project_endpoint=self.project_endpoint,
            agent_id=foundry_id,
            should_cleanup_agent=True,
        )

    # -----------------------------------------
    # MAIN PROVISIONING FUNCTION
    # -----------------------------------------

    async def ensure_agent(self, name: str):
        if name not in AGENT_DEFINITIONS:
            raise ValueError(f"Agent '{name}' is not defined in AGENT_DEFINITIONS.")

        config = AGENT_DEFINITIONS[name]
        lifecycle = config.get("lifecycle", "locked")  # locked | replace_on_change
        fingerprint_version = config.get("fingerprint_version", 1)

        desired_fingerprint = compute_agent_fingerprint(name, config)

        agents_client = self._build_agents_client()

        # -----------------------------------------
        # SEARCH EXISTING AGENT
        # -----------------------------------------
        async for agent in agents_client.list_agents():
            if agent.name.lower() != name.lower():
                continue

            foundry_id = agent.id
            existing_fp = (agent.metadata or {}).get("fingerprint")

            # ✅ Fingerprint matches → reuse safely
            if existing_fp == desired_fingerprint:
                logger.info(f"[UNCHANGED] {name} → fingerprint match")
                return await self._create_maf_agent(name, config, foundry_id)

            # ❌ Fingerprint mismatch
            logger.warning(
                f"[CHANGED] {name} fingerprint mismatch | "
                f"lifecycle={lifecycle} | version={fingerprint_version}"
            )

            # 🔒 LOCKED → fail fast
            if lifecycle == "locked":
                raise RuntimeError(
                    f"Agent '{name}' is LOCKED but configuration has changed. Aborting."
                )

            # 🔁 replace_on_change → delete and recreate
            if lifecycle == "replace_on_change":
                logger.warning(f"[replace_on_change] Agent will be deleted and recreated: {name}")

                if self.dry_run:
                    logger.warning(f"[DRY-RUN] Would delete agent: {name}")
                    return None

                await agents_client.delete_agent(foundry_id)
                break  # Exit loop → proceed to creation

        # -----------------------------------------
        # CREATE NEW AGENT
        # -----------------------------------------
        logger.info(f"[CREATE] Creating new Foundry agent: {name}")

        if self.dry_run:
            logger.warning(f"[DRY-RUN] Would create agent: {name}")
            return None

        tools = config.get("tools", [])

        created = await agents_client.create_agent(
            name=name,
            model=config.get("model") or self.default_model,
            instructions=config.get("instructions"),
            description=config.get("description"),
            tools=[
                tool.to_json_schema_spec()
                for tool in tools
                if hasattr(tool, "to_json_schema_spec")
            ],
            metadata={
                "agent_name": name,
                "fingerprint": desired_fingerprint,
                "fingerprint_version": str(fingerprint_version),
            },
        )

        logger.info(f"[CREATED] {name} → FoundryID={created.id}")

        return await self._create_maf_agent(name, config, created.id)


    # -----------------------------------------
    # PROVISION MULTIPLE AGENTS
    # -----------------------------------------

    async def ensure_many(self, names: List[str]):
        agents = []
        for name in names:
            agents.append(await self.ensure_agent(name))
        return agents

    # -----------------------------------------
    # CREATE MAF AGENT + TOOLSET
    # -----------------------------------------

    async def _create_maf_agent(self, name: str, config: dict, foundry_id: str):
        chat_client = self._build_chat_client_for_agent(foundry_id)
        self._active_chat_clients.append(chat_client)

        tools = config.get("tools") or []
        # required_tool = config.get("required_tool")

        # tool_choice = None
        # if required_tool:
        #     tool_choice = ToolMode.REQUIRED(required_tool)

        maf_agent = chat_client.create_agent(
            id=foundry_id,
            name=name,
            instructions=config.get("instructions"),
            description=config.get("description"),
            model_id=config.get("model"),  # 🔑 FIXED
            middleware=config.get("middleware"),
            response_format=config.get("response_format"),
            tools=tools or [],
        )

        return maf_agent

    # -----------------------------------------
    # CLEANUP
    # -----------------------------------------

    async def cleanup(self):
        for client in self._active_chat_clients:
            try:
                await client.close()
            except Exception:
                pass

        self._active_chat_clients.clear()
