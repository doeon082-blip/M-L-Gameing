"""모드(난이도)별 전용 문제은행. 임포트 시 한 번만 검증하고 풀을 구성한다."""

from __future__ import annotations

from quiz_app.config import CIRCLED, MODES, POOL_SIZE, QUIZ_SIZE
from quiz_app.models import QuestionItem
from quiz_app.questions import action, hell, normal
from quiz_app.questions._helpers import strip_label

ALL_QUESTIONS: list[QuestionItem] = [*normal.QUESTIONS, *action.QUESTIONS, *hell.QUESTIONS]
QUESTIONS_BY_ID: dict[int, QuestionItem] = {q["id"]: q for q in ALL_QUESTIONS}


def validate_questions(questions: list[QuestionItem]) -> None:
    """id 중복, 보기 개수, 정답 인덱스 범위, 중복 보기, 빈 문구를 잡아낸다."""
    ids = [q["id"] for q in questions]
    if len(set(ids)) != len(ids):
        raise ValueError("문제 id가 중복되었습니다.")
    for q in questions:
        qid = q["id"]
        if len(q["options"]) != len(CIRCLED):
            raise ValueError(f"Q{qid}: 보기는 {len(CIRCLED)}개여야 합니다.")
        if not 0 <= q["answer_idx"] < len(q["options"]):
            raise ValueError(f"Q{qid}: answer_idx가 범위를 벗어났습니다.")
        if len({strip_label(o) for o in q["options"]}) != len(q["options"]):
            raise ValueError(f"Q{qid}: 보기가 중복되었습니다.")
        if not all(t.strip() for t in (q["category"], q["term"], q["question"], q["explanation"])):
            raise ValueError(f"Q{qid}: 비어 있는 문구가 있습니다.")


def build_pools() -> dict[str, list[list[QuestionItem]]]:
    """모드마다 '단계별 문제 목록'을 만든다. 모드끼리 문제가 겹치지 않고 모두 POOL_SIZE개인지 확인한다."""
    pools: dict[str, list[list[QuestionItem]]] = {}
    used: set[int] = set()
    for mode in MODES.values():
        stages: list[list[QuestionItem]] = []
        for ranges in mode.stages:
            ids = [i for lo, hi in ranges for i in range(lo, hi + 1)]
            missing = [i for i in ids if i not in QUESTIONS_BY_ID]
            if missing:
                raise ValueError(f"{mode.name}: 없는 문제 id {missing}")
            stages.append([QUESTIONS_BY_ID[i] for i in ids])
        pool_ids = {q["id"] for stage in stages for q in stage}
        if len(pool_ids) != POOL_SIZE:
            raise ValueError(f"{mode.name}: 전용 문제가 {len(pool_ids)}개입니다. ({POOL_SIZE}개 필요)")
        if pool_ids & used:
            raise ValueError(f"{mode.name}: 다른 모드와 겹치는 문제 {sorted(pool_ids & used)}")
        if POOL_SIZE < QUIZ_SIZE:
            raise ValueError("문제 풀이 출제 수보다 작습니다.")
        used |= pool_ids
        pools[mode.name] = stages
    unused = set(QUESTIONS_BY_ID) - used
    if unused:
        raise ValueError(f"어느 모드에도 속하지 않은 문제 {sorted(unused)}")
    return pools


validate_questions(ALL_QUESTIONS)
POOLS: dict[str, list[list[QuestionItem]]] = build_pools()
