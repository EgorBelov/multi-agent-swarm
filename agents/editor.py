"""Editor agent: проверяет статью и решает approved/rework."""

import re
from typing import Any, Dict, List, Set

from state import SwarmState
from utils.logging import log_editor


STOP_WORDS: Set[str] = {
    "это", "как", "что", "или", "для", "при", "над", "под", "без", "его", "её", "она", "они",
    "оно", "есть", "так", "уже", "был", "была", "были", "быть", "также", "который", "может",
    "the", "and", "with", "from", "that", "this", "are", "was", "were", "into", "about",
}


def _extract_keywords(text: str, limit: int = 12) -> List[str]:
    words = re.findall(r"[A-Za-zА-Яа-яЁё]{5,}", text.lower())
    keywords: List[str] = []

    for word in words:
        if word in STOP_WORDS:
            continue
        if word not in keywords:
            keywords.append(word)
        if len(keywords) >= limit:
            break

    return keywords


def _word_count(text: str) -> int:
    return len(re.findall(r"\b[\wА-Яа-яЁё-]+\b", text))


def editor_tool(draft: str, research_notes: str) -> Dict[str, Any]:
    """Функция валидации: длина, факты/ключевые слова, стиль."""
    issues: List[str] = []
    words = _word_count(draft)

    if words < 300:
        issues.append(f"Текст слишком короткий: {words} слов, нужно минимум 300.")

    keywords = _extract_keywords(research_notes)
    matched_keywords = [kw for kw in keywords if kw in draft.lower()]

    if keywords and len(matched_keywords) < max(3, min(5, len(keywords) // 2)):
        issues.append(
            "В статье мало фактов из research_notes: добавь больше ключевых понятий "
            f"из заметок. Найдены: {', '.join(matched_keywords) or 'нет'}."
        )

    required_structure_markers = ["#", "введение", "вывод"]
    draft_lower = draft.lower()
    if not any(marker in draft_lower for marker in required_structure_markers):
        issues.append("Не хватает явной структуры: добавь заголовки, введение и вывод.")

    weak_style_markers = ["я думаю", "короче", "типа", "ну "]
    if any(marker in draft_lower for marker in weak_style_markers):
        issues.append("Стиль слишком разговорный: сделай текст более уверенным и редакционно чистым.")

    return {
        "approved": not issues,
        "feedback": " ".join(issues) if issues else "Статья прошла проверку: длина, факты и стиль в порядке.",
        "word_count": words,
        "matched_keywords": matched_keywords,
    }


def editor_node(state: SwarmState, agents: Dict[str, Any]) -> Dict[str, Any]:
    """Узел графа: проверяет черновик и выставляет approved/rework."""
    log_editor("проверяю статью")

    validator = agents.get("editor_tool", editor_tool)
    result = validator(state.get("draft", ""), state.get("research_notes", ""))

    approved = bool(result["approved"])
    feedback = str(result["feedback"])
    current_revision = state.get("revision_count", 0)
    new_revision_count = current_revision if approved else current_revision + 1

    if approved:
        log_editor(f"одобрено. Слов: {result['word_count']}")
    else:
        log_editor(f"нужна доработка. Слов: {result['word_count']}. {feedback}")

    return {
        "approved": approved,
        "review_feedback": feedback,
        "revision_count": new_revision_count,
        "messages": state["messages"]
        + [f"Editor: {'approved' if approved else 'rework'} — {feedback}"],
    }
