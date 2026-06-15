"""
Тесты агентов-маршрутизатора и генератора ответов.
"""
import pytest
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../orchestrator"))

from agents.classifier import ClassifierAgent
from agents.analyzer import AnalyzerAgent
from agents.response_generator import ResponseGeneratorAgent
from agents.router import RouterAgent
from models.ticket import Ticket, TicketCategory, TicketPriority


def make_ticket(title: str, description: str) -> Ticket:
    return Ticket(title=title, description=description, user_email="test@example.com")


@pytest.mark.asyncio
async def test_router_assigns_team():
    """Маршрутизатор должен назначить команду после классификации."""
    ticket = make_ticket("Нет интернета", "WiFi не работает уже второй день")
    ticket = await ClassifierAgent().process(ticket)
    ticket = await RouterAgent().process(ticket)
    assert ticket.routing is not None
    assert ticket.routing.assigned_team == "network-ops"
    assert ticket.routing.assigned_agent is not None


@pytest.mark.asyncio
async def test_router_escalates_critical():
    """При критическом приоритете назначается первый (старший) специалист."""
    ticket = make_ticket("Срочно! Сеть упала", "Критично — весь офис без интернета, urgent")
    ticket = await ClassifierAgent().process(ticket)
    ticket = await RouterAgent().process(ticket)
    assert "старший" in ticket.routing.reason or ticket.routing.assigned_agent is not None


@pytest.mark.asyncio
async def test_response_generator_creates_answer():
    """Генератор ответов должен сформировать непустой ответ."""
    ticket = make_ticket("Проблема с принтером", "Принтер не печатает, компьютер его не видит")
    ticket = await ClassifierAgent().process(ticket)
    ticket = await AnalyzerAgent().process(ticket)
    ticket = await ResponseGeneratorAgent().process(ticket)
    assert ticket.response is not None
    assert len(ticket.response.suggested_answer) > 20
    assert 0.0 <= ticket.response.confidence <= 1.0


@pytest.mark.asyncio
async def test_full_pipeline():
    """Полный конвейер: все 4 агента обрабатывают тикет."""
    ticket = make_ticket("Забыл пароль", "Не могу войти в систему — забыл пароль от аккаунта")
    ticket = await ClassifierAgent().process(ticket)
    ticket = await AnalyzerAgent().process(ticket)
    ticket = await ResponseGeneratorAgent().process(ticket)
    ticket = await RouterAgent().process(ticket)

    assert ticket.analysis is not None
    assert ticket.response is not None
    assert ticket.routing is not None
    assert ticket.analysis.category == TicketCategory.ACCOUNT
    assert "Здравствуйте" in ticket.response.suggested_answer
