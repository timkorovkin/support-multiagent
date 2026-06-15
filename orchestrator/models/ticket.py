"""
Модели данных (Pydantic V2) для тикетов техподдержки.
"""
from __future__ import annotations
from enum import Enum
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field
import uuid


class TicketCategory(str, Enum):
    HARDWARE = "hardware"
    SOFTWARE = "software"
    NETWORK = "network"
    ACCOUNT = "account"
    BILLING = "billing"
    OTHER = "other"


class TicketPriority(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class TicketStatus(str, Enum):
    NEW = "new"
    PROCESSING = "processing"
    ANSWERED = "answered"
    ROUTED = "routed"
    CLOSED = "closed"


class TicketCreate(BaseModel):
    title: str = Field(..., min_length=3, max_length=200)
    description: str = Field(..., min_length=10)
    user_email: str = Field(..., pattern=r"^[^@]+@[^@]+\.[^@]+$")


class TicketAnalysis(BaseModel):
    category: TicketCategory
    priority: TicketPriority
    keywords: list[str]
    sentiment: str  # "positive" | "neutral" | "negative"
    estimated_resolution_time: str


class TicketResponse(BaseModel):
    suggested_answer: str
    confidence: float = Field(..., ge=0.0, le=1.0)
    references: list[str] = Field(default_factory=list)


class TicketRouting(BaseModel):
    assigned_team: str
    assigned_agent: Optional[str] = None
    reason: str


class Ticket(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    title: str
    description: str
    user_email: str
    status: TicketStatus = TicketStatus.NEW
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    analysis: Optional[TicketAnalysis] = None
    response: Optional[TicketResponse] = None
    routing: Optional[TicketRouting] = None

    def model_post_init(self, __context: object) -> None:
        pass
