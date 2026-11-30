"""게임 상태와 규칙: 출제, 채점, 콤보·라이프·쉴드·아이템, 최종 점수 정산.

화면을 그리지 않는다. (토스트 알림만 예외) 화면은 ui.py가 담당한다.
"""

from __future__ import annotations

import random
import time
import uuid

import streamlit as st

from quiz_app import admin, ranking
from quiz_app.config import (
    BONUS_COUNT,
    BOSS_EVERY,
    BOSS_MULTIPLIER,
    CIRCLED,
    CLUTCH_BONUS,
    CLUTCH_SEC,
    COMBO_BONUS,
    DROP_CHANCE,
    HOURGLASS_SEC,
    KIND_BONUS,
    KIND_BOSS,
    KIND_LIGHTNING,
    KIND_NORMAL,
    KIND_TRAP,
    LIFE_CLEAR_BONUS,
    LIGHTNING_COUNT,
    LIGHTNING_MIN_SEC,
    LIGHTNING_MULTIPLIER,
    MAX_SHIELDS,
    MODE_ACTION,
    MODES,
    QUIZ_SIZE,
    SHIELD_CLEAR_BONUS,
    SHIELD_OVERFLOW_POINTS,
    STAGE_POINTS,
    TIME_BONUS_PER_SEC,
    TRAP_BONUS,
    TRAP_COUNT,
    ModeConfig,
)
from quiz_app.models import AnswerRecord, QuestionItem
from quiz_app.questions import POOLS
from quiz_app.questions._helpers import strip_label
from quiz_app.reactions import (
    CORRECT_REACTIONS,
    KIND_BADGES,
    KIND_LOSE_REACTIONS,
    KIND_WIN_REACTIONS,
    LAST_LIFE_REACTIONS,
    SHIELD_REACTIONS,
    STREAK_REACTIONS,
    TIMEOUT_REACTIONS,
    WRONG_REACTIONS,
    combo_title,
)


# --- 출제 -----------------------------------------------------------------------
def prepare_question(item: QuestionItem) -> QuestionItem:
    """보기 순서를 섞고 ①~④ 번호를 다시 붙인 복사본을 만든다. (정답 위치 편향 제거)"""
    texts = [strip_label(o) for o in item["options"]]
    correct_text = texts[item["answer_idx"]]
    random.shuffle(texts)
    return {
        **item,
        "options": [f"{CIRCLED[i]} {t}" for i, t in enumerate(texts)],
        "answer_idx": texts.index(correct_text),
    }


def pick_questions(mode: str) -> tuple[list[QuestionItem], list[int]]:
    """모드 전용 50문제 중 20문제를 랜덤으로 뽑아 쉬운 단계부터 정렬한다. (문제, 단계) 목록을 돌려준다."""
    pool = [(stage, q) for stage, questions in enumerate(POOLS[mode]) for q in questions]
    picked = random.sample(pool, QUIZ_SIZE)
    picked.sort(key=lambda pair: pair[0])  # 안정 정렬: 같은 단계 안에서는 랜덤 순서 유지
    return [prepare_question(q) for _, q in picked], [stage for stage, _ in picked]


def assign_kinds(has_timer: bool) -> list[str]:
    """문제 번호별 종류. 보스는 고정 위치, 보너스·함정·번개는 판마다 랜덤 배치."""
    kinds = [KIND_BOSS if (i + 1) % BOSS_EVERY == 0 else KIND_NORMAL for i in range(QUIZ_SIZE)]
    free = [i for i in range(1, QUIZ_SIZE) if kinds[i] == KIND_NORMAL]  # 첫 문제는 평범하게
    wanted = [(KIND_BONUS, BONUS_COUNT), (KIND_TRAP, TRAP_COUNT)]
    if has_timer:
        wanted.append((KIND_LIGHTNING, LIGHTNING_COUNT))
    picks = random.sample(free, sum(n for _, n in wanted))
    for kind, n in wanted:
        for _ in range(n):
            kinds[picks.pop()] = kind
    return kinds


# --- 상태 접근 -------------------------------------------------------------------
def init_session_state() -> None:
    """판이 바뀌어도 유지되는 세션 값."""
    ss = st.session_state
    ss.setdefault("phase", "cover")  # cover | lobby | play | result | ranking
    ss.setdefault("round_num", 0)
    ss.setdefault("player_token", uuid.uuid4().hex)  # 닉네임 소유자 식별용
    ss.setdefault("player_nick", "")


def cfg() -> ModeConfig:
    return MODES[st.session_state.mode]


def current_question() -> QuestionItem:
    ss = st.session_state
    return ss.quiz_questions[ss.current_idx]


def current_kind() -> str:
    ss = st.session_state
    return ss.kinds[ss.current_idx]


def current_stage() -> int:
    ss = st.session_state
    return ss.stages[ss.current_idx]


def is_top_stage(stage: int) -> bool:
    return stage == len(cfg().stages) - 1


def mode_time_limit() -> int | None:
    """이번 판의 기본 제한 시간. '시간 제한 없음'을 켜고 시작했으면 None."""
    ss = st.session_state
    return None if ss.untimed else cfg().time_limit


def remaining_seconds() -> float:
    """현재 문제의 남은 시간(초). 타이머가 있는 문제에서만 호출한다."""
    ss = st.session_state
    return ss.q_time_limit - (time.monotonic() - ss.question_started_at)


def radio_key() -> str:
    """판·문제·50:50 상태마다 다른 키 → 이전 선택이 다음 문제로 넘어가지 않는다."""
    ss = st.session_state
    return f"radio_r{ss.round_num}_q{ss.current_idx}_e{len(ss.eliminated)}"


# --- 화면 전환 콜백 ---------------------------------------------------------------
def go(phase: str) -> None:
    st.session_state.phase = phase


def go_lobby() -> None:
    """로비로 이동한다. 닉네임 칸은 비우고, 모드와 시간 제한 설정은 직전 판 그대로 미리 골라 둔다."""
    ss = st.session_state
    ss.nickname_input = ""
    ss.mode_choice = ss.get("mode", MODE_ACTION)
    ss.untimed_choice = bool(ss.get("untimed", False))
    ss.phase = "lobby"


RESET_ALL = "전체"


def reset_ranking(mode_name: str) -> None:
    """명예의 전당 '초기화하기' 콜백. 관리자 비밀번호를 서버에서 다시 확인한 뒤에만 지운다.

    결과는 ss.reset_result에 남긴다: "ok" | "denied" | "locked" | "unconfigured"
    범위는 다이얼로그의 reset_scope 선택값을 따른다.
    """
    ss = st.session_state
    typed = ss.get("reset_password") or ""
    ss.reset_password = ""  # 입력값은 확인 즉시 지운다
    if not admin.is_configured():
        ss.reset_result = "unconfigured"
        return
    if ss.get("reset_fails", 0) >= admin.MAX_ATTEMPTS:
        ss.reset_result = "locked"
        return
    if not admin.verify(typed):
        ss.reset_fails = ss.get("reset_fails", 0) + 1
        ss.reset_result = "locked" if ss.reset_fails >= admin.MAX_ATTEMPTS else "denied"
        return

    ss.reset_fails = 0
    target = None if ss.get("reset_scope") == RESET_ALL else mode_name
    scores, nicks = ranking.reset_ranking(target)
    where = "전체 랭킹" if target is None else f"{mode_name} 랭킹"
    # 다이얼로그(프래그먼트) 안의 콜백에서는 요소를 그리면 안 되므로, 알림은 다음 전체 렌더링에서 띄운다.
    ss.flash = (f"{where}을 초기화했습니다. 기록 {scores}개 삭제, 닉네임 {nicks}개 해제", "🧹")
    ss.reset_result = "ok"


def use_previous_nick() -> None:
    """로비의 '이전 닉네임 그대로' 콜백."""
    ss = st.session_state
    ss.nickname_input = ss.player_nick


def begin_question() -> None:
    """문제별 상태와 타이머 초기화."""
    ss = st.session_state
    ss.submitted = False
    ss.eliminated = []
    ss.notes = []
    limit = mode_time_limit()
    if limit:
        if current_kind() == KIND_LIGHTNING:
            limit = max(LIGHTNING_MIN_SEC, limit // 2)
        limit += ss.pending_time  # 모래시계 아이템
    ss.pending_time = 0
    ss.q_time_limit = limit
    ss.question_started_at = time.monotonic()


def start_quiz(mode: str, untimed: bool = False) -> None:
    """새 판 시작. untimed=True면 모드와 상관없이 시간 제한을 끈다. (속도 보너스·번개 문제도 없음)"""
    ss = st.session_state
    ss.mode = mode
    ss.untimed = untimed
    ss.phase = "play"
    ss.round_num += 1
    ss.quiz_questions, ss.stages = pick_questions(mode)
    ss.kinds = assign_kinds(has_timer=mode_time_limit() is not None)
    ss.current_idx = 0
    ss.records = []
    ss.streak = 0
    ss.max_streak = 0
    ss.xp = 0
    ss.lives = MODES[mode].lives
    ss.shields = 0
    ss.double_next = False
    ss.pending_time = 0
    ss.shield_blocks = 0
    ss.items_found = 0
    ss.lifeline_available = True
    ss.game_over = False
    ss.gave_up = False
    ss.game_over_shown = False
    ss.fx = None
    ss.last_reaction = ""
    ss.celebrated = False
    ss.final_bonus = []
    ss.final_score = 0
    ss.my_rank = None
    ss.recorded = False
    begin_question()


def start_from_lobby() -> None:
    """로비의 '게임 시작' 콜백: 닉네임을 등록하고 고른 모드로 시작한다."""
    ss = st.session_state
    nick = (ss.get("nickname_input") or "").strip()
    error = ranking.claim_nickname(nick, ss.player_token)
    if error:
        st.toast(error, icon="🚫")
        return
    ss.player_nick = nick
    start_quiz(ss.get("mode_choice") or MODE_ACTION, untimed=bool(ss.get("untimed_choice")))


# --- 아이템 ---------------------------------------------------------------------
def grant_shield(prefix: str = "") -> str:
    ss = st.session_state
    if ss.shields < MAX_SHIELDS:
        ss.shields += 1
        return f"{prefix}🛡️ 쉴드 +1 (보유 {ss.shields}/{MAX_SHIELDS})"
    ss.xp += SHIELD_OVERFLOW_POINTS
    return f"{prefix}🛡️ 쉴드가 가득 차서 +{SHIELD_OVERFLOW_POINTS}점으로 전환"


def grant_heal() -> str:
    """라이프 +1. 이미 가득 차 있으면 쉴드로 바꿔 준다."""
    ss = st.session_state
    if ss.lives < cfg().lives:
        ss.lives += 1
        return f"💊 라이프 +1 회복 ({ss.lives}/{cfg().lives})"
    return grant_shield("💊 라이프가 가득 차서 쉴드로 전환! ")


def drop_item(guaranteed: bool) -> str | None:
    ss = st.session_state
    if not guaranteed and random.random() > DROP_CHANCE:
        return None
    pool = ["heal", "shield", "star"] + (["hourglass"] if mode_time_limit() else [])
    item = random.choice(pool)
    ss.items_found += 1
    if item == "heal":
        return "🎁 아이템 획득! " + grant_heal()
    if item == "shield":
        return grant_shield("🎁 아이템 획득! ")
    if item == "star":
        ss.double_next = True
        return "🎁 아이템 획득! ⭐ 더블 스타: 다음 정답 점수 x2"
    ss.pending_time += HOURGLASS_SEC
    return f"🎁 아이템 획득! ⏳ 모래시계: 다음 문제 제한 시간 +{HOURGLASS_SEC}초"


# --- 채점 -----------------------------------------------------------------------
def _score_correct(kind: str, stage: int, notes: list[str]) -> int:
    ss = st.session_state
    mode = cfg()
    ss.streak += 1
    ss.max_streak = max(ss.max_streak, ss.streak)

    base = STAGE_POINTS[stage]
    if ss.eliminated:
        base //= 2  # 50:50 사용 시 반감
    combo = (ss.streak - 1) * COMBO_BONUS  # 상한 없음
    speed = clutch = 0
    if ss.q_time_limit:
        remaining = remaining_seconds()
        speed = max(0, int(remaining)) * TIME_BONUS_PER_SEC
        if remaining <= CLUTCH_SEC:
            clutch = CLUTCH_BONUS

    mult = 1.0
    if kind == KIND_BOSS:
        mult *= BOSS_MULTIPLIER
    if kind == KIND_LIGHTNING:
        mult *= LIGHTNING_MULTIPLIER
    star = ss.double_next
    if star:
        mult *= 2
        ss.double_next = False
    gain = int((base + combo + speed + clutch) * mult)

    notes.append(f"📘 {'고난도' if stage else '기본'} 문제 기본 점수 +{base}")
    if combo:
        notes.append(f"🔥 콤보 보너스 +{int(combo * mult)}")
    if speed:
        notes.append(f"⏱️ 속도 보너스 +{int(speed * mult)}")
    if clutch:
        notes.append(f"⚡ 아슬아슬 생존 보너스 +{int(clutch * mult)}")
    if ss.eliminated:
        notes.append("✂️ 50:50 사용으로 기본 점수 절반")
    if kind == KIND_BOSS:
        notes.append(f"👹 보스 격파! 점수 x{BOSS_MULTIPLIER}")
    if kind == KIND_LIGHTNING:
        notes.append(f"⚡ 번개 문제 점수 x{LIGHTNING_MULTIPLIER}")
    if star:
        notes.append("⭐ 더블 스타 발동! 점수 x2")
    if is_top_stage(stage) and mode.hard_bonus:
        gain += mode.hard_bonus
        notes.append(f"💎 최고 난도 정답 보너스 +{mode.hard_bonus}")
    if kind == KIND_TRAP:
        gain += TRAP_BONUS
        notes.append(f"💣 함정 해제 보너스 +{TRAP_BONUS}")
    if kind == KIND_BONUS:
        notes.append(grant_heal())
    drop = drop_item(guaranteed=kind == KIND_BOSS or ss.streak % 5 == 0)
    if drop:
        notes.append(drop)

    pool = KIND_WIN_REACTIONS.get(kind) or (STREAK_REACTIONS if ss.streak >= 5 else CORRECT_REACTIONS)
    ss.last_reaction = random.choice(pool)
    ss.fx = "balloons" if kind == KIND_BOSS or ss.streak % 5 == 0 else None
    if ss.streak >= 2:
        st.toast(f"{ss.streak}연속 정답 · {combo_title(ss.streak)}!", icon="🔥")
    return gain


def _score_wrong(kind: str, timed_out: bool, notes: list[str]) -> tuple[int, bool]:
    """오답·시간 초과 처리. (점수 변화, 쉴드로 막았는지)"""
    ss = st.session_state
    mode = cfg()
    ss.fx = None
    pen_mult = 2 if kind in (KIND_BOSS, KIND_TRAP) else 1
    penalty = (mode.timeout_penalty if timed_out else mode.wrong_penalty) * pen_mult
    gain = 0
    shielded = False

    if kind == KIND_BONUS:  # 보너스 문제: 감점만, 라이프는 안전
        ss.streak = 0
        gain = -penalty
        notes.append(f"💸 감점 -{penalty}")
        notes.append("🎁 보너스 문제라 라이프는 잃지 않았습니다")
    elif ss.shields > 0 and kind != KIND_TRAP:  # 쉴드: 감점·라이프 손실·콤보 끊김을 모두 막음
        ss.shields -= 1
        ss.shield_blocks += 1
        shielded = True
        notes.append(f"🛡️ 쉴드 발동! 감점·라이프 손실 없음, 콤보 유지 (남은 쉴드 {ss.shields})")
        st.toast("쉴드가 공격을 막았습니다!", icon="🛡️")
    else:
        ss.streak = 0
        gain = -penalty
        notes.append(f"💸 감점 -{penalty}" + (f" (x{pen_mult})" if pen_mult > 1 else ""))
        if kind == KIND_TRAP and ss.shields > 0:
            notes.append("💣 함정은 쉴드를 무시합니다!")
        lost = 2 if kind == KIND_BOSS else 1
        ss.lives = max(0, ss.lives - lost)
        ss.game_over = ss.lives <= 0
        notes.append(f"💔 라이프 -{lost}")
        st.toast(f"라이프 -{lost} (남은 라이프 {ss.lives})", icon="💔")

    if shielded:
        pool = SHIELD_REACTIONS
    elif kind in KIND_LOSE_REACTIONS:
        pool = KIND_LOSE_REACTIONS[kind]
    elif timed_out:
        pool = TIMEOUT_REACTIONS
    elif ss.lives == 1:
        pool = LAST_LIFE_REACTIONS
    else:
        pool = WRONG_REACTIONS
    ss.last_reaction = random.choice(pool)
    return gain, shielded


def grade_current(selected_idx: int | None) -> None:
    """현재 문제를 채점한다. selected_idx가 None이면 시간 초과."""
    ss = st.session_state
    if ss.submitted:  # 타이머와 제출 버튼이 동시에 와도 한 번만 채점
        return
    q = current_question()
    kind = current_kind()
    stage = current_stage()
    timed_out = selected_idx is None
    is_correct = not timed_out and selected_idx == q["answer_idx"]
    notes: list[str] = []

    if is_correct:
        gain, shielded = _score_correct(kind, stage, notes), False
    else:
        gain, shielded = _score_wrong(kind, timed_out, notes)

    ss.xp += gain
    ss.notes = notes
    record: AnswerRecord = {
        "question": q,
        "stage": stage,
        "selected_idx": selected_idx,
        "is_correct": is_correct,
        "timed_out": timed_out,
        "gain": gain,
        "kind": kind,
        "shielded": shielded,
    }
    ss.records.append(record)
    ss.submitted = True


def submit_answer() -> None:
    """'답안 제출' 콜백."""
    ss = st.session_state
    if ss.submitted:
        return
    if ss.q_time_limit and remaining_seconds() <= 0:
        grade_current(None)
        return
    choice = ss.get(radio_key())
    if choice is None:
        st.toast("먼저 보기를 하나 골라 주세요!", icon="⚠️")
        return
    grade_current(current_question()["options"].index(choice))


def use_fifty_fifty() -> None:
    """오답 보기 2개를 지운다. (한 판에 1회)"""
    ss = st.session_state
    if ss.submitted or not ss.lifeline_available:
        return
    q = current_question()
    wrong = [o for i, o in enumerate(q["options"]) if i != q["answer_idx"]]
    ss.eliminated = random.sample(wrong, 2)
    ss.lifeline_available = False


def go_next() -> None:
    ss = st.session_state
    if ss.game_over or ss.current_idx + 1 >= len(ss.quiz_questions):
        finish_quiz()
        return
    ss.current_idx += 1
    begin_question()
    kind = current_kind()
    if kind in KIND_BADGES:
        icon, label, _, desc = KIND_BADGES[kind]
        st.toast(f"{label} 등장! {desc}", icon=icon)


def give_up() -> None:
    st.session_state.gave_up = True
    finish_quiz()


# --- 정산 -----------------------------------------------------------------------
def finish_quiz() -> None:
    """최종 보너스를 정산하고 랭킹에 기록한 뒤 결과 화면으로 간다. (한 판에 한 번만 기록)"""
    ss = st.session_state
    if ss.recorded:
        ss.phase = "result"
        return
    mode = cfg()
    correct = sum(1 for r in ss.records if r["is_correct"])
    cleared = not ss.game_over and not ss.gave_up and len(ss.records) == len(ss.quiz_questions)

    bonus: list[tuple[str, int]] = []
    if cleared:
        bonus.append((f"🏁 {mode.name} 완주 보너스", mode.clear_bonus))
        if ss.lives:
            bonus.append((f"❤️ 남은 라이프 {ss.lives}개", ss.lives * LIFE_CLEAR_BONUS))
        if ss.shields:
            bonus.append((f"🛡️ 남은 쉴드 {ss.shields}개", ss.shields * SHIELD_CLEAR_BONUS))
        if correct == len(ss.quiz_questions):
            bonus.append(("🌟 퍼펙트! 전 문제 정답", mode.clear_bonus))
    ss.final_bonus = bonus
    ss.final_score = ss.xp + sum(points for _, points in bonus)
    ss.cleared = cleared
    ss.my_rank = ranking.record_score(
        {
            "nick": ss.player_nick,
            "mode": mode.name,
            "score": ss.final_score,
            "correct": correct,
            "total": len(ss.quiz_questions),
            "max_streak": ss.max_streak,
            "cleared": cleared,
            "untimed": ss.untimed,
            "ts": time.time(),
        }
    )
    ss.recorded = True
    ss.phase = "result"
