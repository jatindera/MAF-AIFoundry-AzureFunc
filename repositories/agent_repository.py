import logging
from typing import Optional
from sqlalchemy.orm import Session
from models.orm.agent import Agent

logger = logging.getLogger(__name__)


class AgentRepository:

    def get_by_name(self, db: Session, agent_name: str) -> Optional[Agent]:
        """
        Returns an agent record by name if found else None.
        """
        return (
            db.query(Agent)
            .filter(Agent.agent_name == agent_name)
            .first()
        )

    def save_or_update(self, db: Session, agent_name: str, foundry_agent_id: str) -> Agent:
        """
        Creates new mapping OR updates existing one.
        Ensures local DB and Azure Foundry stay in sync.
        """
        record = self.get_by_name(db, agent_name)

        if record:
            if record.foundry_agent_id != foundry_agent_id:
                record.foundry_agent_id = foundry_agent_id
                db.commit()
                db.refresh(record)
                logger.info(f"[DB UPDATED] {agent_name}: FoundryID → {foundry_agent_id}")
            else:
                logger.info(f"[DB NO CHANGE] {agent_name} already up-to-date")
            return record

        new_record = Agent(
            agent_name=agent_name,
            foundry_agent_id=foundry_agent_id
        )
        db.add(new_record)
        db.commit()
        db.refresh(new_record)

        logger.info(f"[DB INSERT] New agent saved: {agent_name} → {foundry_agent_id}")
        return new_record
