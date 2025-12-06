from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from sqlalchemy import String


class Base(DeclarativeBase):
    pass


class Agent(Base):
    __tablename__ = "agents"

    # Keyed by name → single record per agent name
    agent_name: Mapped[str] = mapped_column(String(100), primary_key=True, unique=True)

    # Azure Foundry Agent ID
    foundry_agent_id: Mapped[str] = mapped_column(String(200), nullable=False)
