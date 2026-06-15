"""
Агент-маршрутизатор: назначает ответственную команду и агента.
"""
from __future__ import annotations
import secrets
from agents.base import BaseAgent
from models.ticket import Ticket, TicketRouting, TicketCategory, TicketPriority

# Команды поддержки
ROUTING_TABLE: dict[TicketCategory, dict] = {
    TicketCategory.HARDWARE: {
        "team": "hardware-support",
        "agents": ["Алексей Ковалёв", "Мария Тихонова"],
        "escalate_on": [TicketPriority.CRITICAL],
    },
    TicketCategory.SOFTWARE: {
        "team": "software-support",
        "agents": ["Дмитрий Орлов", "Светлана Миронова"],
        "escalate_on": [TicketPriority.CRITICAL, TicketPriority.HIGH],
    },
    TicketCategory.NETWORK: {
        "team": "network-ops",
        "agents": ["Игорь Петров", "Анна Лебедева"],
        "escalate_on": [TicketPriority.CRITICAL],
    },
    TicketCategory.ACCOUNT: {
        "team": "account-management",
        "agents": ["Ольга Соколова", "Никита Власов"],
        "escalate_on": [],
    },
    TicketCategory.BILLING: {
        "team": "billing-department",
        "agents": ["Екатерина Романова"],
        "escalate_on": [],
    },
    TicketCategory.OTHER: {
        "team": "general-support",
        "agents": ["Сергей Козлов", "Татьяна Фёдорова"],
        "escalate_on": [],
    },
}


class RouterAgent(BaseAgent):
    def __init__(self) -> None:
        super().__init__("router")

    async def process(self, ticket: Ticket) -> Ticket:
        self.log_start(ticket.id)

        if ticket.analysis is None:
            self.logger.warning(f"Ticket {ticket.id}: no analysis, routing to general")
            ticket.routing = TicketRouting(
                assigned_team="general-support",
                assigned_agent=None,
                reason="Нет анализа, направлено в общую поддержку",
            )
            return ticket

        category = ticket.analysis.category
        priority = ticket.analysis.priority
        route = ROUTING_TABLE.get(category, ROUTING_TABLE[TicketCategory.OTHER])

        # Эскалация при критическом/высоком приоритете
        should_escalate = priority in route["escalate_on"]
        assigned_agent: str | None = None

        if should_escalate:
            assigned_agent = route["agents"][0]  # первый = старший
            reason = f"Эскалация: приоритет {priority.value}, назначен старший специалист"
        else:
            assigned_agent = secrets.choice(route["agents"])
            reason = f"Автоматическая маршрутизация по категории '{category.value}'"

        ticket.routing = TicketRouting(
            assigned_team=route["team"],
            assigned_agent=assigned_agent,
            reason=reason,
        )

        self.log_done(ticket.id)
        return ticket
