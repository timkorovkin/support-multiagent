"""
Тесты агента-классификатора.
Проверяем: правильную категорию, приоритет, сентимент.
"""
import pytest
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../orchestrator"))

from agents.classifier import ClassifierAgent
from models.ticket import Ticket, TicketCategory, TicketPriority


@pytest.fixture
def agent():
    return ClassifierAgent()


def make_ticket(title: str, description: str) -> Ticket:
    return Ticket(title=title, description=description, user_email="test@example.com")


@pytest.mark.asyncio
async def test_hardware_category(agent):
    ticket = make_ticket("Сломался принтер", "Принтер не печатает, горит красный индикатор")
    result = await agent.process(ticket)
    assert result.analysis is not None
    assert result.analysis.category == TicketCategory.HARDWARE


@pytest.mark.asyncio
async def test_network_category(agent):
    ticket = make_ticket("Нет интернета", "WiFi подключён, но страницы не открываются")
    result = await agent.process(ticket)
    assert result.analysis.category == TicketCategory.NETWORK


@pytest.mark.asyncio
async def test_critical_priority(agent):
    ticket = make_ticket("Срочно! Сервер не работает", "Критично — все сотрудники не могут работать")
    result = await agent.process(ticket)
    assert result.analysis.priority == TicketPriority.CRITICAL


@pytest.mark.asyncio
async def test_negative_sentiment(agent):
    ticket = make_ticket("Ошибка в приложении", "Всё сломано, ничего не работает, ошибка везде")
    result = await agent.process(ticket)
    assert result.analysis.sentiment == "negative"


@pytest.mark.asyncio
async def test_keywords_extracted(agent):
    ticket = make_ticket("Проблема с паролем", "Забыл пароль от аккаунта, не могу войти в систему")
    result = await agent.process(ticket)
    assert len(result.analysis.keywords) > 0


@pytest.mark.asyncio
async def test_analysis_always_set(agent):
    ticket = make_ticket("Непонятная проблема", "Что-то случилось, не знаю что именно произошло")
    result = await agent.process(ticket)
    assert result.analysis is not None
    assert result.analysis.estimated_resolution_time != ""
