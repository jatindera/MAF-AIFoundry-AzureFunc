import os
import logging
from typing import List
from repositories.agent_repository import AgentRepository
from db.session import SessionLocal

from agent_framework.azure import AzureAIAgentClient
from azure.identity.aio import AzureCliCredential
from azure.ai.agents.aio import AgentsClient

from maf_agents.registry import AGENT_DEFINITIONS

logger = logging.getLogger(__name__)


class AgentProvisionService:
    def __init__(self):
        self.repo = AgentRepository()

        # Store configuration once
        self.project_endpoint = os.getenv("AZURE_AI_PROJECT_ENDPOINT")
        self.model_deployment_name = os.getenv("AZURE_AI_MODEL_DEPLOYMENT_NAME")
        self.credential = AzureCliCredential()

        # 🔹 NEW: Track all chat clients created for cleanup later
        self._active_chat_clients: list[AzureAIAgentClient] = []

    def _build_agents_client(self) -> AgentsClient:
        """Client for managing assistants (list/create/delete)"""
        return AgentsClient(
            endpoint=self.project_endpoint,
            credential=self.credential,
        )

    def _build_chat_client_for_agent(self, foundry_id: str) -> AzureAIAgentClient:
        """Client for executing chat on an existing agent (no duplicate creation!)"""
        return AzureAIAgentClient(
            async_credential=self.credential,
            project_endpoint=self.project_endpoint,
            agent_id=foundry_id,
            should_cleanup_agent=False
        )

    async def ensure_agent(self, name: str, instructions: str):
        with SessionLocal() as db:
            db_entity = self.repo.get_by_name(db, name)

        if db_entity and db_entity.foundry_agent_id:
            foundry_id = db_entity.foundry_agent_id
            logger.info(f"[DB HIT] {name} -> {foundry_id}")
            return await self._create_maf_agent(name, instructions, foundry_id)

        logger.info(f"[MISS] '{name}' not found in DB → Searching Foundry")

        agents_client = self._build_agents_client()

        async for agent in agents_client.list_agents():
            if agent.name.lower() == name.lower():
                foundry_id = agent.id
                logger.info(f"[FOUND] '{name}' already exists → {foundry_id}")

                with SessionLocal() as db:
                    self.repo.save_or_update(db, name, foundry_id)

                return await self._create_maf_agent(name, instructions, foundry_id)

        logger.info(f"[CREATE] No Foundry match → Creating: {name}")

        created = await agents_client.create_agent(
            name=name,
            model=self.model_deployment_name,
            instructions=instructions
        )
        foundry_id = created.id

        with SessionLocal() as db:
            self.repo.save_or_update(db, name, foundry_id)

        logger.info(f"[SAVED] '{name}' → {foundry_id}")
        return await self._create_maf_agent(name, instructions, foundry_id)

    async def ensure_many(self, names: List[str]):
        agents = []
        for name in names:
            instructions = AGENT_DEFINITIONS.get(name)
            if not instructions:
                raise ValueError(f"Agent definition missing for '{name}'")
            agents.append(await self.ensure_agent(name, instructions))
        return agents

    async def _create_maf_agent(self, name: str, instructions: str, foundry_id: str):
        chat_client = self._build_chat_client_for_agent(foundry_id)

        # 🔹 NEW: Track client for cleanup
        self._active_chat_clients.append(chat_client)

        maf_agent = chat_client.create_agent(
            name=name,
            instructions=instructions,
        )

        logger.info(f"[READY] MAF agent prepared: {name} → {foundry_id}")
        return maf_agent

    # 🔹 NEW: Close all active AIOHTTP sessions
    async def cleanup(self):
        """Close all open chat client sessions (required to avoid warnings)"""
        for client in self._active_chat_clients:
            try:
                await client.close()  # closes underlying aiohttp.ClientSession
            except Exception:
                pass
        self._active_chat_clients.clear()
