"""
REST-эндпоинты для работы с тикетами.
"""
from fastapi import APIRouter, HTTPException
from models.ticket import Ticket, TicketCreate
from models.store import ticket_store

router = APIRouter()


@router.post("/", response_model=Ticket, status_code=201)
async def create_ticket(body: TicketCreate):
    """Создать новый тикет и поставить в очередь обработки."""
    ticket = Ticket(
        title=body.title,
        description=body.description,
        user_email=body.user_email,
    )
    return await ticket_store.create(ticket)


@router.get("/", response_model=list[Ticket])
async def list_tickets():
    """Список всех тикетов."""
    return ticket_store.list_all()


@router.get("/{ticket_id}", response_model=Ticket)
async def get_ticket(ticket_id: str):
    """Получить тикет по ID."""
    ticket = ticket_store.get(ticket_id)
    if ticket is None:
        raise HTTPException(status_code=404, detail="Ticket not found")
    return ticket
