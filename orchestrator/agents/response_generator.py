"""
Агент генерации ответов.
Mock-режим: шаблонный ответ на основе категории и KB.
LLM-режим: Google Gemini через LangChain (бесплатный API, USE_LLM=true).
"""
from __future__ import annotations
import os
from agents.base import BaseAgent
from models.ticket import Ticket, TicketResponse

USE_LLM = os.getenv("USE_LLM", "false").lower() == "true"

if USE_LLM:
    from langchain_google_genai import ChatGoogleGenerativeAI
    from langchain_core.prompts import ChatPromptTemplate
    from langchain_core.output_parsers import StrOutputParser

RESPONSE_TEMPLATES: dict[str, str] = {
    "hardware": (
        "Здравствуйте! Спасибо за обращение в службу технической поддержки.\n\n"
        "По вашему запросу, касающемуся аппаратного обеспечения, рекомендуем:\n"
        "{suggestions}\n\n"
        "Если проблема не решится, наш специалист свяжется с вами в течение {time}."
    ),
    "software": (
        "Здравствуйте! Ваш запрос по программному обеспечению принят.\n\n"
        "Попробуйте следующие шаги:\n"
        "{suggestions}\n\n"
        "Ответ поступит в течение {time}."
    ),
    "network": (
        "Здравствуйте! Мы получили ваш запрос по сетевым проблемам.\n\n"
        "Рекомендуемые действия:\n"
        "{suggestions}\n\n"
        "Технический специалист ответит в течение {time}."
    ),
    "account": (
        "Здравствуйте! Ваш запрос по управлению аккаунтом зарегистрирован.\n\n"
        "Пожалуйста, попробуйте:\n"
        "{suggestions}\n\n"
        "В целях безопасности специалист свяжется с вами в течение {time}."
    ),
    "billing": (
        "Здравствуйте! Ваш запрос по биллингу принят.\n\n"
        "Рекомендации:\n"
        "{suggestions}\n\n"
        "Наш биллинговый отдел ответит в течение {time}."
    ),
    "other": (
        "Здравствуйте! Ваш запрос принят и будет рассмотрен.\n\n"
        "{suggestions}\n\n"
        "Специалист ответит в течение {time}."
    ),
}

PROMPT_TEMPLATE = ChatPromptTemplate.from_template(
    "Ты — вежливый агент технической поддержки. "
    "Напиши профессиональный ответ на русском языке на обращение пользователя.\n\n"
    "Тикет:\n"
    "  Заголовок: {title}\n"
    "  Описание: {description}\n"
    "  Категория: {category}\n"
    "  Приоритет: {priority}\n"
    "  Ожидаемое время решения: {time}\n\n"
    "Рекомендации из базы знаний:\n{kb}\n\n"
    "Требования к ответу:\n"
    "- Начни с приветствия\n"
    "- Кратко подтверди получение обращения\n"
    "- Предложи конкретные шаги из базы знаний\n"
    "- Укажи срок ответа специалиста\n"
    "- Будь вежлив и профессионален\n"
    "- Только сам ответ, без лишних комментариев"
) if USE_LLM else None


class ResponseGeneratorAgent(BaseAgent):
    def __init__(self) -> None:
        super().__init__("response_generator")
        if USE_LLM:
            api_key = os.getenv("GOOGLE_API_KEY")
            if not api_key:
                raise RuntimeError("Не задана переменная GOOGLE_API_KEY")
            self._chain = (
                PROMPT_TEMPLATE
                | ChatGoogleGenerativeAI(
                    model="gemini-2.5-flash",
                    google_api_key=api_key,
                    temperature=0.4,
                )
                | StrOutputParser()
            )
            self.logger.info("LLM-режим: Google Gemini 2.5 Flash")
        else:
            self.logger.info("Mock-режим: шаблонные ответы")

    async def process(self, ticket: Ticket) -> Ticket:
        self.log_start(ticket.id)

        if USE_LLM:
            answer = await self._generate_llm(ticket)
            confidence = 0.92
        else:
            answer, confidence = self._generate_mock(ticket)

        kb = ticket.__dict__.get("_kb_suggestions", [])
        ticket.response = TicketResponse(
            suggested_answer=answer,
            confidence=confidence,
            references=[
                f"KB-{ticket.analysis.category.value}-{i+1}"
                for i in range(len(kb))
            ] if ticket.analysis else [],
        )

        self.log_done(ticket.id)
        return ticket

    def _generate_mock(self, ticket: Ticket) -> tuple[str, float]:
        category = ticket.analysis.category.value if ticket.analysis else "other"
        priority = ticket.analysis.priority.value if ticket.analysis else "medium"
        time = ticket.analysis.estimated_resolution_time if ticket.analysis else "1 день"
        kb = ticket.__dict__.get("_kb_suggestions", ["Обратитесь к специалисту"])

        template = RESPONSE_TEMPLATES.get(category, RESPONSE_TEMPLATES["other"])
        answer = template.format(
            suggestions="\n".join(f"• {s}" for s in kb),
            time=time,
        )
        confidence = {"critical": 0.95, "high": 0.85, "medium": 0.75, "low": 0.65}.get(priority, 0.75)
        return answer, confidence

    async def _generate_llm(self, ticket: Ticket) -> str:
        kb = ticket.__dict__.get("_kb_suggestions", ["Обратитесь к специалисту"])
        return await self._chain.ainvoke({
            "title": ticket.title,
            "description": ticket.description,
            "category": ticket.analysis.category.value if ticket.analysis else "other",
            "priority": ticket.analysis.priority.value if ticket.analysis else "medium",
            "time": ticket.analysis.estimated_resolution_time if ticket.analysis else "1 день",
            "kb": "\n".join(f"- {s}" for s in kb),
        })
