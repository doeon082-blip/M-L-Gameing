"""문항 데이터 작성용 도우미."""

from __future__ import annotations

from quiz_app.config import CIRCLED
from quiz_app.models import QuestionItem


def make_item(
    item_id: int,
    category: str,
    term: str,
    question: str,
    answer: str,
    wrong: list[str],
    explanation: str,
) -> QuestionItem:
    """정답을 첫 보기로 두고 문항을 만든다. 보기 순서는 출제할 때마다 섞인다."""
    return {
        "id": item_id,
        "category": category,
        "term": term,
        "question": question,
        "options": [answer, *wrong],
        "answer_idx": 0,
        "explanation": explanation,
    }


def strip_label(option: str) -> str:
    """보기 앞의 ①~④ 번호표를 제거한다."""
    if option[:1] in CIRCLED:
        return option[1:].lstrip()
    return option
