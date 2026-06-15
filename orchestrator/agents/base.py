"""
Базовый класс агента. Все агенты системы наследуются от него.
"""
from __future__ import annotations
from abc import ABC, abstractmethod
from models.ticket import Ticket
import logging


class BaseAgent(ABC):
    """Базовый агент системы техподдержки."""

    def __init__(self, name: str) -> None:
        self.name = name
        self.logger = logging.getLogger(f"agent.{name}")

    @abstractmethod
    async def process(self, ticket: Ticket) -> Ticket:
        """Обработать тикет и вернуть обновлённую версию."""
        ...

    def log_start(self, ticket_id: str) -> None:
        self.logger.info(f"[{self.name}] Processing ticket {ticket_id}")

    def log_done(self, ticket_id: str) -> None:
        self.logger.info(f"[{self.name}] Done with ticket {ticket_id}")
