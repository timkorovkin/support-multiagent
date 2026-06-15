"""
Оркестратор очереди — управляет конвейером агентов.
Последовательность: Classifier → Analyzer → ResponseGenerator → Router
"""
from __future__ import annotations
import asyncio
import logging
from models.store import ticket_store
from models.ticket import TicketStatus
from agents.classifier import ClassifierAgent
from agents.analyzer import AnalyzerAgent
from agents.response_generator import ResponseGeneratorAgent
from agents.router import RouterAgent

logger = logging.getLogger("queue_worker")


class QueueWorker:
    def __init__(self) -> None:
        self.pipeline = [
            ClassifierAgent(),
            AnalyzerAgent(),
            ResponseGeneratorAgent(),
            RouterAgent(),
        ]
        logger.info(f"Конвейер агентов: {[a.name for a in self.pipeline]}")

    async def run(self) -> None:
        """Бесконечный цикл обработки тикетов из очереди."""
        logger.info("Воркер очереди запущен")
        while True:
            ticket_id = await ticket_store.next_pending()
            asyncio.create_task(self._process(ticket_id))

    async def _process(self, ticket_id: str) -> None:
        ticket = ticket_store.get(ticket_id)
        if ticket is None:
            logger.error(f"Тикет {ticket.id} не найден в хранилище")
            return

        logger.info(f"▶ Обработка тикета {ticket_id[:8]}...")
        ticket.status = TicketStatus.PROCESSING
        ticket_store.update(ticket)

        try:
            for agent in self.pipeline:
                ticket = await agent.process(ticket)
                ticket_store.update(ticket)
        except Exception as exc:
            logger.exception(f"Ошибка конвейера для тикета {ticket_id}: {exc}")
            ticket.status = TicketStatus.NEW  # вернуть в очередь при ошибке
            await ticket_store.create(ticket)
            return

        ticket.status = TicketStatus.ROUTED
        ticket_store.update(ticket)
        logger.info(
            f"✓ Тикет {ticket_id[:8]} done | "
            f"category={ticket.analysis.category.value if ticket.analysis else 'N/A'} | "
            f"team={ticket.routing.assigned_team if ticket.routing else 'N/A'}"
        )
