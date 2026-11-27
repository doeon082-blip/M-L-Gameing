"""문항·답안·랭킹 기록의 데이터 구조."""

from __future__ import annotations

from typing import TypedDict


class QuestionItem(TypedDict):
    """문항 및 용어 데이터."""

    id: int
    category: str
    term: str
    question: str
    options: list[str]
    answer_idx: int
    explanation: str


class AnswerRecord(TypedDict):
    """한 문제의 채점 기록."""

    question: QuestionItem
    stage: int  # 난이도 단계 (0부터)
    selected_idx: int | None  # None이면 시간 초과
    is_correct: bool
    timed_out: bool
    gain: int  # 정답이면 획득 점수(+), 오답·시간 초과면 감점(-), 쉴드로 막으면 0
    kind: str  # 문제 종류 (config.KIND_*)
    shielded: bool  # 쉴드가 오답을 막았는지


class ScoreEntry(TypedDict):
    """랭킹에 저장되는 한 판의 기록."""

    nick: str
    mode: str
    score: int
    correct: int
    total: int
    max_streak: int
    cleared: bool
    untimed: bool  # '시간 제한 없음'으로 플레이했는지 (이전 기록에는 없을 수 있음)
    ts: float
