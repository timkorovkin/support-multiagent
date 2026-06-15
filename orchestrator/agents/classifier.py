"""
Агент-классификатор: определяет категорию и приоритет тикета.
Использует простую эвристику (mock) — легко заменить на LLM-вызов.
"""
from __future__ import annotations
import re
from agents.base import BaseAgent
from models.ticket import Ticket, TicketAnalysis, TicketCategory, TicketPriority


# Ключевые слова для определения категории
CATEGORY_KEYWORDS: dict[TicketCategory, list[str]] = {
    TicketCategory.HARDWARE: ["принтер", "монитор", "клавиатура", "мышь", "компьютер", "ноутбук", "printer", "monitor", "keyboard", "mouse", "computer", "laptop", "hardware"],
    TicketCategory.SOFTWARE: ["программа", "приложение", "ошибка", "вылетает", "не запускается", "software", "application", "crash", "error", "bug", "install"],
    TicketCategory.NETWORK: ["интернет", "сеть", "wifi", "vpn", "соединение", "network", "internet", "connection", "dns", "ip"],
    TicketCategory.ACCOUNT: ["пароль", "логин", "аккаунт", "доступ", "войти", "password", "login", "account", "access", "auth"],
    TicketCategory.BILLING: ["оплата", "счёт", "тариф", "billing", "payment", "invoice", "subscription"],
}

PRIORITY_KEYWORDS: dict[TicketPriority, list[str]] = {
    TicketPriority.CRITICAL: ["срочно", "критично", "не работает", "urgent", "critical", "down", "outage", "emergency"],
    TicketPriority.HIGH: ["важно", "быстро", "сломано", "important", "broken", "asap"],
    TicketPriority.LOW: ["когда будет время", "не срочно", "whenever", "low priority"],
}

NEGATIVE_WORDS = ["не работает", "сломано", "ошибка", "error", "broken", "failed", "невозможно"]
POSITIVE_WORDS = ["спасибо", "помогите пожалуйста", "thank", "please"]


class ClassifierAgent(BaseAgent):
    def __init__(self) -> None:
        super().__init__("classifier")

    async def process(self, ticket: Ticket) -> Ticket:
        self.log_start(ticket.id)
        text = f"{ticket.title} {ticket.description}".lower()

        category = self._classify_category(text)
        priority = self._classify_priority(text)
        keywords = self._extract_keywords(text)
        sentiment = self._detect_sentiment(text)

        ticket.analysis = TicketAnalysis(
            category=category,
            priority=priority,
            keywords=keywords,
            sentiment=sentiment,
            estimated_resolution_time=self._estimate_time(priority),
        )

        self.log_done(ticket.id)
        return ticket

    def _classify_category(self, text: str) -> TicketCategory:
        scores: dict[TicketCategory, int] = {cat: 0 for cat in TicketCategory}
        for cat, words in CATEGORY_KEYWORDS.items():
            for word in words:
                if word in text:
                    scores[cat] += 1
        best = max(scores, key=lambda c: scores[c])
        return best if scores[best] > 0 else TicketCategory.OTHER

    def _classify_priority(self, text: str) -> TicketPriority:
        for priority in [TicketPriority.CRITICAL, TicketPriority.HIGH, TicketPriority.LOW]:
            for word in PRIORITY_KEYWORDS[priority]:
                if word in text:
                    return priority
        return TicketPriority.MEDIUM

    def _extract_keywords(self, text: str) -> list[str]:
        words = re.findall(r"\b[a-zа-яё]{4,}\b", text)
        stop = {"что", "это", "как", "для", "при", "there", "that", "with", "from", "this"}
        seen: set[str] = set()
        result: list[str] = []
        for w in words:
            if w not in stop and w not in seen:
                seen.add(w)
                result.append(w)
                if len(result) == 5:
                    break
        return result

    def _detect_sentiment(self, text: str) -> str:
        neg = sum(1 for w in NEGATIVE_WORDS if w in text)
        pos = sum(1 for w in POSITIVE_WORDS if w in text)
        if neg > pos:
            return "negative"
        if pos > neg:
            return "positive"
        return "neutral"

    def _estimate_time(self, priority: TicketPriority) -> str:
        return {
            TicketPriority.CRITICAL: "1 час",
            TicketPriority.HIGH: "4 часа",
            TicketPriority.MEDIUM: "1 день",
            TicketPriority.LOW: "3 дня",
        }[priority]
