"""실제 앱 스크립트를 헤드리스로 돌려 화면 흐름과 게임 규칙을 검증한다."""

from __future__ import annotations

import time
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from quiz_app import ranking
from quiz_app.config import (
    KIND_BONUS,
    KIND_BOSS,
    KIND_NORMAL,
    KIND_TRAP,
    MODES,
    QUIZ_SIZE,
)
from quiz_app.models import ScoreEntry

APP = str(Path(__file__).resolve().parent.parent / "quiz.py")


def click(at: AppTest, label: str) -> AppTest:
    for button in at.button:
        if button.label == label:
            button.click().run()
            assert not at.exception, at.exception
            return at
    raise AssertionError(f"'{label}' 버튼이 없습니다: {[b.label for b in at.button]}")


def start(mode: str, nick: str = "테스터", untimed: bool = False) -> AppTest:
    at = AppTest.from_file(APP, default_timeout=30).run()
    assert not at.exception, at.exception
    click(at, "눌러서 시작하기")
    at.text_input(key="nickname_input").input(nick).run()
    at.segmented_control(key="mode_choice").set_value(mode).run()
    if untimed:
        at.toggle(key="untimed_choice").set_value(True).run()
    click(at, "게임 시작")
    assert at.session_state.phase == "play"
    return at


def force_kinds(at: AppTest, kinds: dict[int, str] | None = None) -> None:
    """특수 문제 배치를 고정한다. (보스는 10·20번 고정)"""
    fixed = [KIND_BOSS if (i + 1) % 10 == 0 else KIND_NORMAL for i in range(QUIZ_SIZE)]
    for idx, kind in (kinds or {}).items():
        fixed[idx] = kind
    at.session_state.kinds = fixed


def answer(at: AppTest, how: str) -> None:
    ss = at.session_state
    q = ss.quiz_questions[ss.current_idx]
    if how == "timeout":
        ss.question_started_at = ss.question_started_at - 1000
        at.run()  # 타이머 조각이 스스로 시간 초과 채점
    else:
        idx = q["answer_idx"] if how == "right" else (q["answer_idx"] + 1) % 4
        at.radio[0].set_value(q["options"][idx]).run()
        click(at, "답안 제출")
    assert not at.exception, at.exception
    assert at.session_state.submitted


def next_question(at: AppTest) -> None:
    for label in ("다음 문제", "최종 성적표 확인하기", "결과와 랭킹 보기"):
        if any(b.label == label for b in at.button):
            click(at, label)
            return
    raise AssertionError([b.label for b in at.button])


def test_cover_lobby_and_ranking_pages_render():
    at = AppTest.from_file(APP, default_timeout=30).run()
    assert not at.exception
    assert any("머신러닝 용어 대탈출" in m.value for m in at.markdown)
    click(at, "명예의 전당")
    assert at.session_state.phase == "ranking"
    click(at, "게임하러 가기")
    assert at.session_state.phase == "lobby"
    start_button = next(b for b in at.button if b.label == "게임 시작")
    assert start_button.disabled  # 닉네임 없으면 시작 불가


def test_ranking_preview_opens_in_place_on_cover_and_lobby():
    entry: ScoreEntry = {
        "nick": "미리보기왕", "mode": "일반 모드", "score": 777, "correct": 20, "total": 20,
        "max_streak": 20, "cleared": True, "untimed": False, "ts": 1.0,
    }  # fmt: skip
    ranking.record_score(entry)
    at = AppTest.from_file(APP, default_timeout=30).run()
    assert not at.exception, at.exception
    assert not at.dataframe  # 접혀 있을 때는 랭킹표를 그리지 않는다
    at.session_state["ranking_peek_cover"] = True  # 사용자가 expander를 펼친 상태
    at.run()
    assert not at.exception, at.exception
    assert at.session_state.phase == "cover"  # 페이지를 옮기지 않고 그 자리에서 펼쳐진다
    assert any("미리보기왕" in str(df.value) for df in at.dataframe)
    assert len(at.tabs) == len(MODES)
    click(at, "눌러서 시작하기")
    assert at.session_state.phase == "lobby"
    assert not at.dataframe  # 로비의 expander는 아직 접혀 있다
    at.session_state["ranking_peek_lobby"] = True
    at.run()
    assert not at.exception, at.exception
    assert any("미리보기왕" in str(df.value) for df in at.dataframe)


def _ranking_page_with_one_record() -> AppTest:
    entry: ScoreEntry = {
        "nick": "선점자", "mode": "액션 모드", "score": 999, "correct": 20, "total": 20,
        "max_streak": 20, "cleared": True, "untimed": False, "ts": 1.0,
    }  # fmt: skip
    assert ranking.claim_nickname("선점자", "other-session") is None
    ranking.record_score(entry)
    at = AppTest.from_file(APP, default_timeout=30).run()
    click(at, "명예의 전당")
    at.segmented_control(key="ranking_mode").set_value("액션 모드").run()
    assert any("선점자" in str(df.value) for df in at.dataframe)
    click(at, "랭킹 초기화")  # 확인 팝업
    return at


def test_ranking_reset_with_correct_password_clears_and_frees_nickname(admin_password):
    at = _ranking_page_with_one_record()
    at.session_state["reset_password"] = admin_password  # 팝업의 비밀번호 칸에 입력한 상태
    click(at, "초기화하기")
    assert ranking.leaderboard("액션 모드") == []
    assert ranking.check_nickname("선점자", "my-session") is None  # 중복 막힘 해제
    assert any("아직 기록이 없습니다" in i.value for i in at.info)


def test_ranking_reset_with_wrong_password_deletes_nothing():
    at = _ranking_page_with_one_record()
    # 주의: AppTest는 팝업(프래그먼트)이 열린 채 남는 동작을 재현하지 못하고 전체를 다시 실행한다.
    # 팝업이 유지되는지는 실서버 확인으로, 비밀번호 판정 로직은 아래 콜백 단위 테스트로 검증한다.
    at.session_state["reset_password"] = "틀린비밀번호"
    click(at, "초기화하기")
    assert [r["nick"] for r in ranking.leaderboard("액션 모드")] == ["선점자"]


class _FakeState(dict):
    """st.session_state 대용. 딕셔너리처럼도, 속성처럼도 접근된다."""

    def __getattr__(self, name):
        try:
            return self[name]
        except KeyError as exc:
            raise AttributeError(name) from exc

    def __setattr__(self, name, value):
        self[name] = value

    def pop(self, name, *default):
        return super().pop(name, *default)


@pytest.fixture
def fake_state(monkeypatch):
    import streamlit as st

    state = _FakeState()
    monkeypatch.setattr(st, "session_state", state)
    return state


def _seed_ranking() -> None:
    entry: ScoreEntry = {
        "nick": "선점자", "mode": "액션 모드", "score": 5, "correct": 1, "total": 20,
        "max_streak": 1, "cleared": False, "untimed": False, "ts": 1.0,
    }  # fmt: skip
    ranking.claim_nickname("선점자", "t")
    ranking.record_score(entry)


def test_reset_callback_denies_wrong_password_and_counts_failures(fake_state):
    from quiz_app import admin, game

    _seed_ranking()
    for attempt in range(1, admin.MAX_ATTEMPTS):
        fake_state.reset_password = "틀림"
        game.reset_ranking("액션 모드")
        assert fake_state.reset_result == "denied" and fake_state.reset_fails == attempt
        assert fake_state.reset_password == ""  # 입력값은 판정 즉시 지워진다
    assert [r["nick"] for r in ranking.leaderboard("액션 모드")] == ["선점자"]


def test_reset_callback_locks_after_max_attempts_even_with_correct_password(fake_state, admin_password):
    from quiz_app import admin, game

    _seed_ranking()
    for _ in range(admin.MAX_ATTEMPTS):
        fake_state.reset_password = "틀림"
        game.reset_ranking("액션 모드")
    assert fake_state.reset_result == "locked"
    fake_state.reset_password = admin_password
    game.reset_ranking("액션 모드")
    assert fake_state.reset_result == "locked"
    assert [r["nick"] for r in ranking.leaderboard("액션 모드")] == ["선점자"]


def test_reset_callback_success_resets_failure_counter_and_scope(fake_state, admin_password):
    from quiz_app import game

    _seed_ranking()
    fake_state.reset_fails = 3
    fake_state.reset_password = admin_password
    fake_state.reset_scope = game.RESET_ALL
    game.reset_ranking("액션 모드")
    assert fake_state.reset_result == "ok" and fake_state.reset_fails == 0
    assert "전체 랭킹" in fake_state.flash[0]
    assert ranking.leaderboard("액션 모드") == []


def test_reset_callback_refuses_when_password_not_configured(fake_state, monkeypatch):
    from quiz_app import admin, game

    monkeypatch.delenv("QUIZ_ADMIN_PASSWORD")
    monkeypatch.setattr(admin, "configured_password", lambda: None)
    _seed_ranking()
    for typed in ("", "아무거나", "None"):
        fake_state.reset_password = typed
        game.reset_ranking("액션 모드")
        assert fake_state.reset_result == "unconfigured"
    assert [r["nick"] for r in ranking.leaderboard("액션 모드")] == ["선점자"]


def test_bad_or_duplicate_nickname_blocks_start():
    assert ranking.claim_nickname("선점닉네임", "someone-else") is None
    at = AppTest.from_file(APP, default_timeout=30).run()
    click(at, "눌러서 시작하기")
    for nick in ("선점닉네임", "admin", "ㅋㅋㅋ"):
        at.text_input(key="nickname_input").input(nick).run()
        assert next(b for b in at.button if b.label == "게임 시작").disabled, nick
        assert at.error, nick


@pytest.mark.parametrize("mode", list(MODES))
def test_perfect_run_clears_and_records_ranking(mode, no_drops):
    at = start(mode, nick="퍼펙트")
    force_kinds(at)
    for _ in range(QUIZ_SIZE):
        answer(at, "right")
        next_question(at)
    ss = at.session_state
    assert ss.phase == "result" and ss.cleared and not ss.game_over
    assert ss.max_streak == QUIZ_SIZE
    labels = [label for label, _ in ss.final_bonus]
    assert any("완주" in label for label in labels) and any("퍼펙트" in label for label in labels)
    assert ss.final_score == ss.xp + sum(p for _, p in ss.final_bonus)
    assert ss.my_rank == 1
    board = ranking.leaderboard(mode)
    assert board[0]["nick"] == "퍼펙트" and board[0]["score"] == ss.final_score


def test_harder_stage_gives_more_points(no_drops):
    at = start("일반 모드", untimed=True)  # 속도 보너스를 없애 기본 점수만 비교
    force_kinds(at)
    gains: dict[int, int] = {}
    for _ in range(QUIZ_SIZE):
        ss = at.session_state
        stage = ss.stages[ss.current_idx]
        ss.double_next = False  # 보스 격파 확정 드랍의 더블 스타 영향을 없앤다
        answer(at, "right")
        rec = at.session_state.records[-1]
        if rec["kind"] == KIND_NORMAL:
            gains.setdefault(stage, rec["gain"])
        at.session_state.streak = 0  # 콤보 보너스 영향을 없앤다
        next_question(at)
    hard_bonus = MODES["일반 모드"].hard_bonus
    # 기본 1단계 100점, 고난도 2단계 200점 + 최고 난도 보너스
    assert gains == {0: 100, 1: 200 + hard_bonus}


def test_normal_mode_has_default_timer():
    at = start("일반 모드")
    assert at.session_state.q_time_limit == MODES["일반 모드"].time_limit == 30
    assert any("남은 시간" in p.text for p in at.get("progress") if hasattr(p, "text"))


@pytest.mark.parametrize("mode", list(MODES))
def test_untimed_toggle_disables_timer_everywhere(mode, no_drops):
    at = start(mode, nick="무제한러", untimed=True)
    ss = at.session_state
    assert ss.untimed and ss.q_time_limit is None
    assert "lightning" not in ss.kinds  # 번개 문제는 타이머가 있을 때만
    force_kinds(at)
    ss.question_started_at = ss.question_started_at - 1000  # 시간이 아무리 지나도
    at.run()
    assert not at.session_state.submitted  # 시간 초과로 채점되지 않는다
    answer(at, "right")
    assert not any("속도 보너스" in n or "아슬아슬" in n for n in at.session_state.notes)
    next_question(at)
    assert at.session_state.q_time_limit is None
    # 다시 도전해도 무제한 설정이 유지된다
    for _ in range(QUIZ_SIZE - 1):
        answer(at, "right")
        next_question(at)
    click(at, "다시 도전")
    assert at.toggle(key="untimed_choice").value is True  # 로비에 설정이 그대로 골라져 있다
    at.text_input(key="nickname_input").input("무제한러").run()
    click(at, "게임 시작")
    assert at.session_state.untimed and at.session_state.q_time_limit is None
    entry = ranking.leaderboard(mode)[0]
    assert entry["nick"] == "무제한러" and entry["untimed"] is True


def test_game_over_dialog_and_result_in_hell(no_drops):
    at = start("지옥 모드", nick="지옥탈락")
    force_kinds(at)
    answer(at, "wrong")
    assert at.session_state.lives == 1
    next_question(at)
    answer(at, "wrong")
    ss = at.session_state
    assert ss.game_over and ss.lives == 0
    assert [r["gain"] for r in ss.records] == [-150, -150]
    assert ss.game_over_shown
    next_question(at)  # "결과와 랭킹 보기"
    ss = at.session_state
    assert ss.phase == "result" and not ss.cleared and ss.final_bonus == []
    assert ranking.leaderboard("지옥 모드")[0]["nick"] == "지옥탈락"


def test_timeout_shield_bonus_and_trap(no_drops):
    at = start("액션 모드")
    force_kinds(at, {1: KIND_BONUS, 2: KIND_TRAP})
    # Q1: 라이프가 가득 찬 상태에서 시간 초과 → 라이프 -1
    answer(at, "timeout")
    ss = at.session_state
    assert ss.records[0]["timed_out"] and ss.records[0]["gain"] == -80 and ss.lives == 2
    next_question(at)
    # Q2: 보너스 문제 정답 → 라이프 회복
    answer(at, "right")
    assert at.session_state.lives == 3
    next_question(at)
    # Q3: 함정 문제는 쉴드를 무시한다
    at.session_state.shields = 2
    answer(at, "wrong")
    ss = at.session_state
    assert ss.shields == 2 and ss.lives == 2 and ss.records[-1]["gain"] == -100
    next_question(at)
    # Q4: 일반 문제 오답은 쉴드가 막는다 (감점·라이프 손실·콤보 끊김 없음)
    ss.streak = 4
    answer(at, "wrong")
    ss = at.session_state
    assert ss.records[-1]["shielded"] and ss.records[-1]["gain"] == 0
    assert ss.shields == 1 and ss.lives == 2 and ss.streak == 4


def test_bonus_heal_turns_into_shield_when_lives_full(no_drops):
    at = start("일반 모드")
    force_kinds(at, {0: KIND_BONUS})
    answer(at, "right")
    ss = at.session_state
    assert ss.lives == MODES["일반 모드"].lives and ss.shields == 1


def test_boss_wrong_costs_two_lives(no_drops):
    at = start("일반 모드")
    force_kinds(at)
    for _ in range(9):
        answer(at, "right")
        next_question(at)
    at.session_state.shields = 0  # 5연속 정답 확정 드랍으로 생긴 쉴드 제거
    at.session_state.lives = MODES["일반 모드"].lives
    answer(at, "wrong")
    ss = at.session_state
    assert ss.records[-1]["kind"] == KIND_BOSS
    assert ss.lives == MODES["일반 모드"].lives - 2 and ss.records[-1]["gain"] == -40


def test_fifty_fifty_and_empty_submit():
    at = start("일반 모드")
    assert len(at.radio[0].options) == 4
    click(at, "50:50 찬스")
    assert len(at.radio[0].options) == 2
    ss = at.session_state
    q = ss.quiz_questions[ss.current_idx]
    assert q["options"][q["answer_idx"]] in at.radio[0].options
    click(at, "답안 제출")
    assert not at.session_state.submitted


def test_clutch_bonus(no_drops):
    at = start("액션 모드")
    force_kinds(at)
    ss = at.session_state
    ss.question_started_at = time.monotonic() - 18
    answer(at, "right")
    assert any("아슬아슬" in note for note in at.session_state.notes)


def test_give_up_records_without_clear_bonus(no_drops):
    at = start("일반 모드", nick="포기왕")
    force_kinds(at)
    answer(at, "right")
    next_question(at)
    click(at, "포기하기")  # 사이드바 → 확인 팝업
    click(at, "포기하고 결과 보기")
    ss = at.session_state
    assert ss.phase == "result" and ss.gave_up and not ss.cleared
    assert ss.final_bonus == [] and ss.final_score == ss.xp
    assert ranking.leaderboard("일반 모드")[0]["nick"] == "포기왕"


def test_restart_and_navigation(no_drops):
    at = start("일반 모드")
    force_kinds(at)
    for _ in range(QUIZ_SIZE):
        answer(at, "wrong" if _ < 4 else "right")
        next_question(at)
    assert at.session_state.phase == "result"
    round_before = at.session_state.round_num
    click(at, "다시 도전")
    # 로비로 돌아가 닉네임 칸이 비어 있고, 모드는 직전 판 그대로 골라져 있다
    assert at.session_state.phase == "lobby"
    assert at.text_input(key="nickname_input").value == ""
    assert at.segmented_control(key="mode_choice").value == "일반 모드"
    assert next(b for b in at.button if b.label == "게임 시작").disabled
    # 이전 닉네임 바로 채우기 버튼
    click(at, "이전 닉네임 '테스터' 그대로 쓰기")
    assert at.text_input(key="nickname_input").value == "테스터"
    # 새 닉네임으로 바꿔서 시작
    at.text_input(key="nickname_input").input("새이름").run()
    click(at, "게임 시작")
    ss = at.session_state
    assert ss.phase == "play" and ss.round_num == round_before + 1 and ss.player_nick == "새이름"
    assert ss.current_idx == 0 and ss.records == []
