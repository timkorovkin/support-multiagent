"""
Агент-анализатор: извлекает структурированные данные из тикета.
"""
from __future__ import annotations
import re
from agents.base import BaseAgent
from models.ticket import Ticket


# Шаблон для имитации LangChain-агента с инструментами
MOCK_KNOWLEDGE_BASE = {
    "hardware": [
        "Проверьте подключение кабелей",
        "Перезагрузите устройство",
        "Обновите драйверы на официальном сайте производителя",
    ],
    "software": [
        "Переустановите приложение",
        "Очистите кэш и временные файлы",
        "Проверьте системные требования",
    ],
    "network": [
        "Перезагрузите роутер/модем",
        "Проверьте настройки DNS",
        "Обратитесь к интернет-провайдеру",
    ],
    "account": [
        "Воспользуйтесь функцией восстановления пароля",
        "Проверьте правильность введённых данных",
        "Обратитесь к администратору системы",
    ],
    "billing": [
        "Проверьте историю платежей в личном кабинете",
        "Убедитесь в актуальности платёжных данных",
        "Свяжитесь с отделом биллинга",
    ],
    "other": [
        "Опишите проблему подробнее",
        "Обратитесь в общую службу поддержки",
    ],
}


class AnalyzerAgent(BaseAgent):
    """
    Имитирует LangChain ReAct-агента с инструментами:
    - search_kb: поиск по базе знаний
    - extract_entities: извлечение сущностей из текста
    """

    def __init__(self) -> None:
        super().__init__("analyzer")

    async def process(self, ticket: Ticket) -> Ticket:
        self.log_start(ticket.id)

        if ticket.analysis is None:
            self.logger.warning(f"Ticket {ticket.id} has no analysis yet, skipping deep analysis")
            return ticket

        category_key = ticket.analysis.category.value
        kb_results = self._search_kb(category_key)
        entities = self._extract_entities(ticket.description)

        # Сохраняем результаты в ключевые слова (расширяем найденными сущностями)
        ticket.analysis.keywords = list(
            dict.fromkeys(ticket.analysis.keywords + entities)
        )[:10]

        # Прикрепляем ссылки на базу знаний прямо в keywords (упрощённо)
        self.logger.info(
            f"KB suggestions for {category_key}: {kb_results}"
        )
        # Сохраняем для генератора ответов через атрибут (временное решение)
        ticket.__dict__["_kb_suggestions"] = kb_results

        self.log_done(ticket.id)
        return ticket

    # ── Имитация инструментов LangChain ─────────────────────────────────────

    def _search_kb(self, category: str) -> list[str]:
        """Tool: search_kb — поиск по базе знаний."""
        return MOCK_KNOWLEDGE_BASE.get(category, MOCK_KNOWLEDGE_BASE["other"])

    def _extract_entities(self, text: str) -> list[str]:
        """Tool: extract_entities — простое извлечение имён, версий, кодов ошибок."""
        entities: list[str] = []

        # Коды ошибок (0x..., ERROR_XXX, числа с дефисом)
        error_codes = re.findall(r"0x[0-9a-fA-F]+|ERROR_\w+|\b\d{3,5}\b", text)
        entities.extend(error_codes[:3])

        # Версии (v1.2.3, 10.0.19041)
        versions = re.findall(r"\bv?\d+\.\d+(?:\.\d+)?\b", text)
        entities.extend(versions[:2])

        return entities
