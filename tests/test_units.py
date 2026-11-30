"""문제은행·출제·닉네임·랭킹 단위 테스트."""

from __future__ import annotations

import time

import pytest

from quiz_app import ranking
from quiz_app.config import (
    BONUS_COUNT,
    KIND_BONUS,
    KIND_BOSS,
    KIND_LIGHTNING,
    KIND_TRAP,
    LIGHTNING_COUNT,
    MODES,
    POOL_SIZE,
    QUIZ_SIZE,
    TRAP_COUNT,
)
from quiz_app.game import assign_kinds, pick_questions, prepare_question
from quiz_app.models import ScoreEntry
from quiz_app.questions import ALL_QUESTIONS, POOLS
from quiz_app.questions._helpers import strip_label


def test_pools_have_50_distinct_questions_per_mode():
    seen: set[int] = set()
    for mode in MODES:
        ids = {q["id"] for stage in POOLS[mode] for q in stage}
        assert len(ids) == POOL_SIZE
        assert not ids & seen
        seen |= ids
    assert len(seen) == len(ALL_QUESTIONS) == POOL_SIZE * len(MODES)


@pytest.mark.parametrize("mode", list(MODES))
def test_pick_questions_random_and_sorted_by_stage(mode):
    questions, stages = pick_questions(mode)
    assert len(questions) == len(stages) == QUIZ_SIZE
    assert len({q["id"] for q in questions}) == QUIZ_SIZE
    assert stages == sorted(stages)
    pool_ids = {q["id"] for stage in POOLS[mode] for q in stage}
    assert {q["id"] for q in questions} <= pool_ids
    # 여러 번 뽑으면 다른 조합이 나와야 한다
    draws = {tuple(sorted(q["id"] for q in pick_questions(mode)[0])) for _ in range(5)}
    assert len(draws) > 1


def test_prepare_question_keeps_answer_and_relabels():
    for item in ALL_QUESTIONS:
        prepared = prepare_question(item)
        assert strip_label(prepared["options"][prepared["answer_idx"]]) == strip_label(
            item["options"][item["answer_idx"]]
        )
        assert [o[0] for o in prepared["options"]] == list("①②③④")


def test_answer_positions_are_balanced():
    counts = [0, 0, 0, 0]
    for _ in range(40):
        for item in ALL_QUESTIONS:
            counts[prepare_question(item)["answer_idx"]] += 1
    assert min(counts) > 0.2 * sum(counts)


@pytest.mark.parametrize("has_timer", [True, False])
def test_assign_kinds_counts(has_timer):
    kinds = assign_kinds(has_timer)
    assert len(kinds) == QUIZ_SIZE
    assert kinds[9] == kinds[19] == KIND_BOSS
    assert kinds.count(KIND_BONUS) == BONUS_COUNT
    assert kinds.count(KIND_TRAP) == TRAP_COUNT
    assert kinds.count(KIND_LIGHTNING) == (LIGHTNING_COUNT if has_timer else 0)
    assert kinds[0] == "normal"


@pytest.mark.parametrize("nick", ["과적합킬러", "MLmaster99", "경사하강왕", "ab"])
def test_valid_nicknames(nick):
    assert ranking.nickname_format_error(nick) is None


@pytest.mark.parametrize(
    "nick",
    [
        "",
        "a",
        "가나다라마바사아자차카타파",
        "ㅋㅋㅋㅋ",
        "hello world",
        "nick!",
        "12345",
        "admin",
        "운영자",
        "씨발놈",
        "FuckYou",
    ],
)
def test_invalid_nicknames(nick):
    assert ranking.nickname_format_error(nick) is not None


def test_duplicate_nickname_blocked_for_other_session():
    assert ranking.claim_nickname("과적합킬러", "token-a") is None
    assert ranking.claim_nickname("과적합킬러", "token-a") is None  # 같은 세션은 재사용 가능
    assert ranking.claim_nickname("과적합킬러", "token-b") is not None
    assert ranking.claim_nickname("MLMASTER", "token-a") is None
    assert ranking.check_nickname("mlmaster", "token-b") is not None  # 대소문자 무시 중복


def _entry(nick: str, mode: str, score: int) -> ScoreEntry:
    return {
        "nick": nick,
        "mode": mode,
        "score": score,
        "correct": 10,
        "total": 20,
        "max_streak": 3,
        "cleared": True,
        "untimed": False,
        "ts": time.time(),
    }


def test_leaderboard_keeps_best_per_nickname_and_ranks():
    mode = "액션 모드"
    assert ranking.record_score(_entry("A", mode, 100)) == 1
    assert ranking.record_score(_entry("B", mode, 300)) == 1
    assert ranking.record_score(_entry("A", mode, 500)) == 1
    assert ranking.record_score(_entry("C", mode, 200)) == 3
    assert ranking.record_score(_entry("A", "지옥 모드", 50)) == 1  # 모드별로 따로
    board = ranking.leaderboard(mode)
    assert [(e["nick"], e["score"]) for e in board] == [("A", 500), ("B", 300), ("C", 200)]


def test_admin_password_verification(monkeypatch, admin_password):
    from quiz_app import admin

    assert admin.is_configured()
    assert admin.verify(admin_password)
    for wrong in ("", " ", "wrong", admin_password + "x", admin_password.upper()):
        assert not admin.verify(wrong)


def test_admin_locked_when_not_configured(monkeypatch):
    from quiz_app import admin

    monkeypatch.delenv("QUIZ_ADMIN_PASSWORD")
    monkeypatch.setattr(admin, "configured_password", lambda: None)
    assert not admin.is_configured()
    assert not admin.verify("anything")  # 설정이 없으면 어떤 값도 통과하지 못한다
    assert not admin.verify("")


def test_reset_one_mode_keeps_others_and_frees_orphan_nicknames():
    assert ranking.claim_nickname("액션러", "t1") is None
    assert ranking.claim_nickname("양다리", "t2") is None
    assert ranking.claim_nickname("기록없음", "t3") is None  # 등록만 하고 기록이 없는 닉네임
    ranking.record_score(_entry("액션러", "액션 모드", 100))
    ranking.record_score(_entry("양다리", "액션 모드", 200))
    ranking.record_score(_entry("양다리", "지옥 모드", 300))

    removed = ranking.reset_ranking("액션 모드")
    assert removed == (2, 2)  # 액션 기록 2개 삭제, '액션러'·'기록없음' 해제
    assert ranking.leaderboard("액션 모드") == []
    assert [e["nick"] for e in ranking.leaderboard("지옥 모드")] == ["양다리"]
    # 풀린 닉네임은 다른 사람이 쓸 수 있고, 다른 모드에 기록이 남은 닉네임은 계속 막힌다
    assert ranking.check_nickname("액션러", "someone") is None
    assert ranking.check_nickname("기록없음", "someone") is None
    assert ranking.check_nickname("양다리", "someone") is not None


def test_reset_all_clears_everything():
    assert ranking.claim_nickname("전부삭제", "t1") is None
    ranking.record_score(_entry("전부삭제", "일반 모드", 10))
    ranking.record_score(_entry("전부삭제", "지옥 모드", 20))
    assert ranking.reset_ranking() == (2, 1)
    assert all(ranking.leaderboard(m) == [] for m in MODES)
    assert ranking.check_nickname("전부삭제", "someone") is None


def test_corrupted_ranking_file_is_recovered(isolated_ranking):
    isolated_ranking.write_text("{broken", encoding="utf-8")
    assert ranking.leaderboard("액션 모드") == []
    assert ranking.claim_nickname("복구테스트", "t") is None
    assert list(isolated_ranking.parent.glob("ranking.broken-*.json"))
