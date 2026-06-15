"""
Простое in-memory хранилище тикетов
"""
from __future__ import annotations
from typing import Optional
from models.ticket import Ticket, TicketStatus
import asyncio


class TicketStore:
    def __init__(self) -> None:
        self._tickets: dict[str, Ticket] = {}
        self._queue: asyncio.Queue[str] = asyncio.Queue()

    async def create(self, ticket: Ticket) -> Ticket:
        self._tickets[ticket.id] = ticket
        await self._queue.put(ticket.id)
        return ticket

    def get(self, ticket_id: str) -> Optional[Ticket]:
        return self._tickets.get(ticket_id)

    def list_all(self) -> list[Ticket]:
        return list(self._tickets.values())

    def update(self, ticket: Ticket) -> Ticket:
        ticket.updated_at = __import__("datetime").datetime.utcnow()
        self._tickets[ticket.id] = ticket
        return ticket

    async def next_pending(self) -> Optional[str]:
        """Возвращает ID следующего тикета из очереди (блокирующий вызов)."""
        return await self._queue.get()

    @property
    def queue_size(self) -> int:
        return self._queue.qsize()


# Глобальный синглтон хранилища
ticket_store = TicketStore()
