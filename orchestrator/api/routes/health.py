from fastapi import APIRouter
from models.store import ticket_store

router = APIRouter()


@router.get("/health")
async def health_check():
    return {
        "status": "ok",
        "service": "orchestrator",
        "queue_size": ticket_store.queue_size,
        "total_tickets": len(ticket_store.list_all()),
    }
