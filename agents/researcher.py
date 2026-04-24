"""Researcher agent: собирает заметки по теме через DuckDuckGo."""

from typing import Any, Dict

from langchain_community.tools import DuckDuckGoSearchRun

from state import SwarmState
from utils.logging import log_researcher, log_warning


MOCK_RESEARCH_NOTES = """
Мок-заметки исследователя:
- Искусственный интеллект — область информатики, связанная с созданием систем, способных выполнять задачи, требующие человеческого интеллекта.
- Ключевые направления: машинное обучение, обработка естественного языка, компьютерное зрение, экспертные системы и генеративные модели.
- Практические применения: медицина, образование, финансы, промышленность, клиентская поддержка, анализ данных и автоматизация рутинных процессов.
- Важные риски: приватность данных, предвзятость моделей, ошибки автоматических решений, безопасность и влияние на рынок труда.
""".strip()


def researcher_node(state: SwarmState, agents: Dict[str, Any]) -> Dict[str, Any]:
    """Узел графа: ищет информацию и кладёт её в research_notes."""
    topic = state["topic"]
    search_tool: DuckDuckGoSearchRun | None = agents.get("researcher_tool")

    log_researcher(f"ищу информацию по теме: {topic}")

    try:
        if search_tool is None:
            raise RuntimeError("researcher_tool не инициализирован")

        query = f"{topic} facts overview applications risks"
        result = search_tool.run(query)

        if not result or not result.strip():
            raise RuntimeError("поиск вернул пустой результат")

        notes = result.strip()
        log_researcher("заметки собраны через DuckDuckGo")

    except Exception as exc:
        log_warning(f"поиск не сработал, использую мок-заметки. Причина: {exc}")
        notes = MOCK_RESEARCH_NOTES.replace("Искусственный интеллект", topic)

    return {
        "research_notes": notes,
        "messages": state["messages"]
        + [f"Researcher: собраны заметки по теме '{topic}'."],
    }
