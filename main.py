"""
Multi-Agent Swarm на LangGraph + LangChain.
Проект: Исследователь + Писатель + Редактор.

Установка зависимостей:
    pip install langgraph langchain langchain_openai langchain_community duckduckgo-search python-dotenv

Запуск:
    python main.py "Искусственный интеллект"

LLM:
    Используется Groq API через OpenAI-compatible интерфейс.
    Нужна переменная окружения GROQ_API_KEY.
"""

import os
import sys
from functools import partial
from typing import Any, Dict, Literal

from dotenv import load_dotenv
from langchain_community.tools import DuckDuckGoSearchRun
from langchain_openai import ChatOpenAI
from langgraph.graph import END, START, StateGraph

from agents.editor import editor_node, editor_tool
from agents.researcher import researcher_node
from agents.writer import writer_node
from state import SwarmState
from utils.docx_export import export_article_to_docx
from utils.logging import log_system, log_warning


MAX_REVISIONS = 10


def create_agents() -> Dict[str, Any]:
    """
    Инициализация LLM и инструментов.

    Возвращает словарь инструментов:
    - researcher_tool: DuckDuckGoSearchRun
    - writer_tool: ChatOpenAI через Groq или None, если нет GROQ_API_KEY
    - editor_tool: функция проверки статьи
    """
    load_dotenv()

    api_key = os.getenv("GROQ_API_KEY")
    model_name = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")

    researcher_tool = DuckDuckGoSearchRun()

    if not api_key:
        log_warning(
            "GROQ_API_KEY не найден. Писатель будет использовать мок-данные, "
            "чтобы проект можно было протестировать без API."
        )
        writer_tool = None
    else:
        writer_tool = ChatOpenAI(
            api_key=api_key,
            model=model_name,
            base_url="https://api.groq.com/openai/v1",
            temperature=0.4,
        )

    return {
        "researcher_tool": researcher_tool,
        "writer_tool": writer_tool,
        "editor_tool": editor_tool,
    }


def should_continue(state: SwarmState) -> Literal["writer", "end"]:
    """
    Условный переход после редактора.

    approved -> END
    rework и revision_count < 3 -> writer
    revision_count >= 3 -> END, даже если есть замечания
    """
    if state.get("approved", False):
        return "end"

    if state.get("revision_count", 0) >= MAX_REVISIONS:
        return "end"

    return "writer"


def build_graph(agents: Dict[str, Any]):
    """Построение LangGraph-графа."""
    graph = StateGraph(SwarmState)

    graph.add_node("researcher", partial(researcher_node, agents=agents))
    graph.add_node("writer", partial(writer_node, agents=agents))
    graph.add_node("editor", partial(editor_node, agents=agents))

    graph.add_edge(START, "researcher")
    graph.add_edge("researcher", "writer")
    graph.add_edge("writer", "editor")

    graph.add_conditional_edges(
        "editor",
        should_continue,
        {
            "writer": "writer",
            "end": END,
        },
    )

    return graph.compile()


def run_swarm(topic: str) -> SwarmState:
    """Запуск процесса по заданной теме."""
    agents = create_agents()
    app = build_graph(agents)

    initial_state: SwarmState = {
        "topic": topic,
        "messages": [f"User: подготовить статью по теме '{topic}'."],
        "research_notes": "",
        "draft": "",
        "review_feedback": "",
        "revision_count": 0,
        "approved": False,
    }

    log_system(f"\n🚀 Запуск Multi-Agent Swarm по теме: {topic}\n")
    final_state = app.invoke(initial_state)

    log_system("\n✅ Работа графа завершена")
    status = 'APPROVED' if final_state['approved'] else 'FINISHED_WITH_LIMIT'
    log_system(f"Статус: {status}")
    log_system(f"Количество ревизий: {final_state['revision_count']} / {MAX_REVISIONS}")

    docx_path = export_article_to_docx(
        article_markdown=final_state["draft"],
        topic=topic,
        status=status,
        revision_count=final_state["revision_count"],
    )
    log_system(f"📄 Word-файл сохранён: {docx_path}")

    print("\n" + "=" * 80)
    print("ФИНАЛЬНАЯ СТАТЬЯ")
    print("=" * 80 + "\n")
    print(final_state["draft"])

    print("\n" + "=" * 80)
    print("ЛОГ СООБЩЕНИЙ МЕЖДУ АГЕНТАМИ")
    print("=" * 80)
    for message in final_state["messages"]:
        print(f"- {message}")

    return final_state


if __name__ == "__main__":
    topic_arg = " ".join(sys.argv[1:]).strip() or "Искусственный интеллект"
    run_swarm(topic_arg)
