"""화면: 표지 → 로비(닉네임·모드) → 플레이 → 결과 → 명예의 전당.

상태 변경은 game.py의 콜백이 담당하고, 이 모듈은 그리기만 한다.
"""

from __future__ import annotations

import math
import random
import re
from datetime import datetime

import pandas as pd
import streamlit as st

from quiz_app import admin, game, ranking
from quiz_app.config import (
    BONUS_COUNT,
    BOSS_EVERY,
    BOSS_MULTIPLIER,
    CLUTCH_BONUS,
    CLUTCH_SEC,
    COMBO_BONUS,
    DROP_CHANCE,
    HOURGLASS_SEC,
    LIFE_CLEAR_BONUS,
    LIGHTNING_COUNT,
    LIGHTNING_MULTIPLIER,
    MAX_SHIELDS,
    MODE_ACTION,
    MODES,
    POOL_SIZE,
    QUIZ_SIZE,
    SHIELD_CLEAR_BONUS,
    STAGE_NAMES,
    STAGE_POINTS,
    TIME_BONUS_PER_SEC,
    TRAP_BONUS,
    TRAP_COUNT,
)
from quiz_app.models import AnswerRecord, QuestionItem
from quiz_app.questions import POOLS
from quiz_app.reactions import (
    GAME_OVER_LINES,
    KIND_BADGES,
    TROPHIES,
    BadgeColor,
    combo_title,
    get_rank_info,
    get_score_comment,
)

RANKING_SIZE = 10
STAGE_COLORS: tuple[BadgeColor, ...] = ("blue", "red")

_MD_SPECIAL = re.compile(r"([\\`*_~$])")


def md_safe(text: str) -> str:
    """마크다운 특수문자 이스케이프. ('10~50평'처럼 ~ 두 개가 취소선이 되는 문제 방지)"""
    return _MD_SPECIAL.sub(r"\\\1", text)


# --- 공용 조각 -------------------------------------------------------------------
def rules_markdown() -> str:
    stage_points = " → ".join(f"{name} {p}점" for name, p in zip(STAGE_NAMES, STAGE_POINTS, strict=True))
    mode_lines = "\n".join(
        f"| {m.icon} {m.name} | {m.short} | {f'{m.time_limit}초' if m.time_limit else '없음'} | {m.lives}개 "
        f"| -{m.wrong_penalty} | +{m.hard_bonus:,} | +{m.clear_bonus:,} |"
        for m in MODES.values()
    )
    return f"""
#### 모드
| 모드 | 난이도 | 제한 시간 | 라이프 | 오답 | 고난도 보너스 | 완주 보너스 |
|---|---|---|---|---|---|---|
{mode_lines}

모드마다 **전용 문제 {POOL_SIZE}개** 중 **{QUIZ_SIZE}개가 랜덤**으로 나오고, 보기 순서도 매번 섞입니다.
로비에서 **시간 제한 없음**을 켜면 어떤 모드든 타이머가 꺼집니다. (속도 보너스·번개 문제 없음)
같은 난이도 안에서는 쉬운 단계부터 어려운 단계 순으로 출제됩니다.

#### 점수 (상한 없음)
- **기본 점수**: {stage_points} (모든 모드 공통, 같은 난이도 안에서 어려운 단계일수록 높음)
- **최고 난도 보너스**: 각 모드의 가장 어려운 단계 문제를 맞힐 때마다 추가 점수 (지옥 모드가 가장 큼)
- **콤보**: 연속 정답 1단계마다 +{COMBO_BONUS}점, 끝없이 쌓입니다.
- **속도**: 남은 1초당 +{TIME_BONUS_PER_SEC}점,
  {CLUTCH_SEC}초 이하로 남기고 맞히면 **아슬아슬 +{CLUTCH_BONUS}점**.
- **완주 정산**: 모드별 완주 보너스, 남은 라이프 1개당 +{LIFE_CLEAR_BONUS}점,
  남은 쉴드 1개당 +{SHIELD_CLEAR_BONUS}점을 더합니다.
  전 문제를 맞히면 **퍼펙트 보너스**(완주 보너스와 같은 점수)가 한 번 더!

#### 특수 문제
- 👹 **보스전** ({BOSS_EVERY}번째 문제마다): 점수·감점 x{BOSS_MULTIPLIER}, 틀리면 라이프 -2.
  격파하면 아이템 확정.
- 🎁 **보너스 문제** (랜덤 {BONUS_COUNT}개): 맞히면 라이프 +1, 가득 차 있으면 🛡️ 쉴드. 틀려도 라이프는 안전.
- 💣 **함정 문제** (랜덤 {TRAP_COUNT}개): 쉴드 무시, 감점 x2. 맞히면 +{TRAP_BONUS}점.
- ⚡ **번개 문제** (랜덤 {LIGHTNING_COUNT}개, 타이머 모드만): 제한 시간 절반, 점수 x{LIGHTNING_MULTIPLIER}.

#### 아이템 (정답 시 {int(DROP_CHANCE * 100)}% 확률, 5연속 정답마다 확정)
- 💊 회복약: 라이프 +1, 가득 차 있으면 쉴드로 전환
- 🛡️ 쉴드 (최대 {MAX_SHIELDS}개): 오답·시간 초과를 막아 **감점, 라이프 손실, 콤보 끊김을 모두 방어**
- ⭐ 더블 스타: 다음 정답 점수 x2 · ⏳ 모래시계: 다음 문제 +{HOURGLASS_SEC}초
- ✂️ 50:50 찬스: 한 판에 1회, 오답 보기 2개 삭제 (그 문제 기본 점수 절반)
"""


@st.dialog("게임 방법", icon="📖", width="large")
def rules_dialog() -> None:
    st.markdown(rules_markdown())


# 주의: 다이얼로그는 프래그먼트로 동작해서, 안의 버튼을 누르면 다이얼로그만 다시 실행된다.
# 화면을 전환하는 버튼은 상태 변경을 on_click 콜백에 두고(항상 먼저 실행됨),
# 클릭된 뒤 st.rerun()으로 앱 전체를 다시 그려야 다이얼로그가 닫히고 다음 화면으로 넘어간다.
@st.dialog("정말 포기할까요?", icon="🏳️")
def give_up_dialog() -> None:
    st.write("지금까지 얻은 점수로 랭킹에 기록됩니다. 완주 보너스는 받을 수 없어요.")
    keep, quit_ = st.columns(2)
    if keep.button("계속 도전", icon=":material/sports_esports:", width="stretch"):
        st.rerun()
    if quit_.button(
        "포기하고 결과 보기", type="primary", icon=":material/flag:", on_click=game.give_up, width="stretch"
    ):
        st.rerun()


@st.dialog("GAME OVER", icon="💀", dismissible=False)
def game_over_dialog() -> None:
    ss = st.session_state
    st.markdown("## 💀 GAME OVER")
    st.write(ss.game_over_line)
    left, right = st.columns(2)
    left.metric("쓰러진 위치", f"Q{ss.current_idx + 1}", border=True)
    right.metric("현재 점수", f"{ss.xp:,}", border=True)
    if st.button(
        "결과와 랭킹 보기",
        type="primary",
        icon=":material/emoji_events:",
        on_click=game.finish_quiz,
        width="stretch",
    ):
        st.rerun()


@st.dialog("랭킹 초기화", icon="🧹")
def reset_ranking_dialog(mode_name: str) -> None:
    ss = st.session_state
    # on_click 콜백은 이 함수 본문보다 먼저 실행된다. 성공했다면 앱 전체를 다시 그려 팝업을 닫는다.
    if ss.get("reset_result") == "ok":
        ss.pop("reset_result")
        st.rerun()

    st.segmented_control(
        "초기화 범위",
        [mode_name, game.RESET_ALL],
        default=mode_name,
        key="reset_scope",
        format_func=lambda s: "🌐 전체 (모든 모드)" if s == game.RESET_ALL else f"{MODES[s].icon} {s}만",
    )
    if st.session_state.get("reset_scope") == game.RESET_ALL:
        st.warning("모든 모드의 기록과 등록된 닉네임이 전부 지워집니다.", icon=":material/warning:")
    else:
        st.warning(
            f"{mode_name}의 기록이 지워집니다. 다른 모드에 기록이 없는 닉네임은 다시 쓸 수 있게 풀립니다.",
            icon=":material/warning:",
        )
    st.caption("지운 기록은 되돌릴 수 없어요.")

    if not admin.is_configured():
        st.error(
            "관리자 비밀번호가 설정되지 않아 초기화할 수 없습니다. "
            "Secrets에 admin_password를 추가하거나 환경 변수 QUIZ_ADMIN_PASSWORD를 설정하세요.",
            icon=":material/lock:",
        )
    locked = ss.get("reset_fails", 0) >= admin.MAX_ATTEMPTS
    st.text_input(
        "관리자 비밀번호",
        type="password",
        key="reset_password",
        icon=":material/key:",
        disabled=locked or not admin.is_configured(),
    )
    result = ss.get("reset_result")
    if result == "denied":
        left = admin.MAX_ATTEMPTS - ss.get("reset_fails", 0)
        st.error(f"비밀번호가 맞지 않습니다. (남은 시도 {left}번)", icon=":material/block:")
    elif result == "locked" or locked:
        st.error(
            "시도 횟수를 넘어 잠겼습니다. 페이지를 새로고침한 뒤 다시 시도하세요.", icon=":material/lock:"
        )

    cancel, confirm = st.columns(2)
    if cancel.button("취소", width="stretch"):
        st.rerun()
    confirm.button(
        "초기화하기",
        type="primary",
        icon=":material/delete_forever:",
        on_click=game.reset_ranking,
        args=(mode_name,),
        disabled=locked or not admin.is_configured(),
        width="stretch",
    )


def render_leaderboard(mode_name: str, highlight: str = "") -> None:
    """시상대(1~3위)와 순위표."""
    board = ranking.leaderboard(mode_name, limit=RANKING_SIZE)
    if not board:
        st.info("아직 기록이 없습니다. 첫 번째 챔피언이 되어 보세요!", icon=":material/emoji_events:")
        return

    # 시상대: 2위 · 1위 · 3위 순으로 배치
    podium = st.columns(3, vertical_alignment="bottom")
    for col, place in zip(podium, (1, 0, 2), strict=True):
        with col:
            if place < len(board):
                entry = board[place]
                st.metric(
                    f"{TROPHIES[place]} {place + 1}위 · {entry['nick']}",
                    f"{entry['score']:,}점",
                    border=True,
                    height="stretch",
                )
            else:
                st.metric(f"{TROPHIES[place]} {place + 1}위", "비어 있음", border=True, height="stretch")

    key = ranking.nick_key(highlight)
    rows = [
        {
            "순위": f"{TROPHIES[i - 1]} {i}" if i <= len(TROPHIES) else str(i),
            "닉네임": ("👤 " if key and ranking.nick_key(e["nick"]) == key else "") + e["nick"],
            "점수": e["score"],
            "정답": f"{e['correct']}/{e['total']}",
            "최대 콤보": e["max_streak"],
            "결과": "🏁 완주" if e["cleared"] else "💀 탈락",
            "시간 제한": "♾️ 없음" if e.get("untimed", False) else "⏱️ 있음",
            "기록 시각": datetime.fromtimestamp(e["ts"]).strftime("%m-%d %H:%M"),
        }
        for i, e in enumerate(board, start=1)
    ]
    st.dataframe(
        pd.DataFrame(rows),
        hide_index=True,
        column_config={"점수": st.column_config.NumberColumn(format="localized")},
        alt=f"{mode_name} 상위 {RANKING_SIZE}명 랭킹표",
    )


def render_ranking_preview(key: str) -> None:
    """페이지를 옮기지 않고 그 자리에서 눌러서 모드별 랭킹표를 펼쳐 본다. (표지·로비 공용)"""
    ss = st.session_state
    with st.expander(
        "🏆 랭킹표 보기", icon=":material/emoji_events:", on_change="rerun", key=f"ranking_peek_{key}"
    ) as peek:
        if peek.open:  # 접혀 있을 때는 랭킹표를 만들지 않는다
            tabs = st.tabs([f"{m.icon} {m.name}" for m in MODES.values()])
            for tab, mode in zip(tabs, MODES.values(), strict=True):
                with tab:
                    render_leaderboard(mode.name, highlight=ss.player_nick)


# --- 표지 ---------------------------------------------------------------------
def render_cover() -> None:
    with st.container(border=True, horizontal_alignment="center"):
        st.markdown("# 🧠 머신러닝 용어 대탈출")
        st.markdown("### 과적합의 늪에서 살아남아라!")
        st.write(
            "기초 개념부터 박사급 이론까지. 라이프와 쉴드를 지키며 보스전을 뚫고, "
            "명예의 전당에 닉네임을 새기세요."
        )
        cols = st.columns(3)
        cols[0].metric("문제은행", f"{POOL_SIZE * len(MODES)}개", border=True, height="stretch")
        cols[1].metric("게임 모드", f"{len(MODES)}종", border=True, height="stretch")
        cols[2].metric("난이도", "보통 → 박사급", border=True, height="stretch")
        st.button(
            "눌러서 시작하기",
            type="primary",
            icon=":material/play_circle:",
            on_click=game.go_lobby,
            width="stretch",
            key="cover_start",
        )
        with st.container(horizontal=True, horizontal_alignment="center"):
            st.button("명예의 전당", icon=":material/emoji_events:", on_click=game.go, args=("ranking",))
            if st.button("게임 방법", icon=":material/menu_book:"):
                rules_dialog()

    render_ranking_preview("cover")

    champions = []
    for mode in MODES.values():
        top = ranking.leaderboard(mode.name, limit=1)
        if top:
            champions.append(
                f"{mode.icon} {mode.name} 챔피언 **{md_safe(top[0]['nick'])}** ({top[0]['score']:,}점)"
            )
    if champions:
        st.caption("👑 " + " · ".join(champions))
    else:
        st.caption("👹 보스전 · 🎁 보너스 · 💣 함정 · ⚡ 번개 · 🛡️ 쉴드 · 💊 아이템이 기다리고 있습니다.")


# --- 로비 ---------------------------------------------------------------------
def render_glossary(mode_name: str) -> None:
    with st.expander(f"출제 범위: {mode_name} 전용 {POOL_SIZE}문제의 용어 보기", icon=":material/menu_book:"):
        for name, questions in zip(STAGE_NAMES, POOLS[mode_name], strict=True):
            st.markdown(f"**{name}** ({len(questions)}문제)")
            st.caption(" · ".join(md_safe(q["term"]) for q in questions))


def render_lobby() -> None:
    ss = st.session_state
    st.title("🎮 플레이어 준비")

    with st.container(border=True):
        st.subheader("1. 닉네임")
        nick = st.text_input(
            "닉네임",
            key="nickname_input",
            max_chars=ranking.NICK_MAX,
            placeholder=ranking.NICK_PLACEHOLDER,
            help=(
                f"{ranking.NICK_RULE}. 욕설·사칭·이미 쓰는 닉네임은 쓸 수 없어요. "
                "랭킹에 이 이름으로 올라갑니다."
            ),
            validate=(ranking.NICK_JS_PATTERN, f"{ranking.NICK_RULE}만 입력할 수 있어요."),
            live="400ms",
            icon=":material/person:",
            label_visibility="collapsed",
        )
        nick = (nick or "").strip()
        nick_error = ranking.check_nickname(nick, ss.player_token) if nick else "닉네임을 입력해 주세요."
        if not nick:
            st.caption(f"✏️ {ranking.NICK_RULE} · {ranking.NICK_PLACEHOLDER}")
            if ss.player_nick:
                st.button(
                    f"이전 닉네임 '{ss.player_nick}' 그대로 쓰기",
                    icon=":material/history:",
                    on_click=game.use_previous_nick,
                )
        elif nick_error:
            st.error(nick_error, icon=":material/block:")
        else:
            st.success(f"**{md_safe(nick)}** 사용 가능한 닉네임이에요!", icon=":material/check_circle:")

    with st.container(border=True):
        st.subheader("2. 모드 선택")
        st.segmented_control(  # 초깃값은 game.go_lobby가 세션 상태로 정해 둔다
            "모드 선택",
            list(MODES),
            key="mode_choice",
            label_visibility="collapsed",
        )
        picked = MODES[ss.get("mode_choice") or MODE_ACTION]
        st.markdown(f"**{picked.icon} {picked.name}** — {picked.tagline}")
        untimed = st.toggle(
            "시간 제한 없음",
            key="untimed_choice",
            help="켜면 모드와 상관없이 타이머가 꺼집니다. 대신 속도·아슬아슬 보너스와 번개 문제가 없어요.",
        )
        limit = None if untimed else picked.time_limit
        cols = st.columns(4)
        cols[0].metric("난이도", picked.short, border=True, height="stretch")
        cols[1].metric(
            "제한 시간",
            f"{limit}초" if limit else "♾️ 없음",
            border=True,
            height="stretch",
        )
        cols[2].metric("라이프", f"❤️ {picked.lives}", border=True, height="stretch")
        cols[3].metric("완주 보너스", f"+{picked.clear_bonus:,}", border=True, height="stretch")
        st.caption(
            f"{picked.difficulty} · 오답 -{picked.wrong_penalty}점"
            + (f" · 시간 초과 -{picked.timeout_penalty}점" if limit else " · 타이머 꺼짐")
            + f" · 최고 난도 정답마다 +{picked.hard_bonus:,}점"
        )
        render_glossary(picked.name)

    render_ranking_preview("lobby")

    st.button(
        "게임 시작",
        type="primary",
        icon=":material/play_arrow:",
        on_click=game.start_from_lobby,
        disabled=nick_error is not None,
        width="stretch",
    )
    with st.container(horizontal=True):
        st.button("표지로", icon=":material/arrow_back:", on_click=game.go, args=("cover",))
        st.button("명예의 전당", icon=":material/emoji_events:", on_click=game.go, args=("ranking",))
        if st.button("게임 방법", icon=":material/menu_book:", key="lobby_rules"):
            rules_dialog()


# --- 플레이 -------------------------------------------------------------------
def render_sidebar() -> None:
    ss = st.session_state
    mode = game.cfg()
    with st.sidebar:
        st.markdown(f"### 👤 {md_safe(ss.player_nick)}")
        limit = game.mode_time_limit()
        st.caption(
            f"{mode.icon} {mode.name} · 난이도 {mode.short} · "
            + (f"⏱️ 문제당 {limit}초" if limit else "♾️ 시간 제한 없음")
        )
        st.progress(ss.lives / mode.lives, text=f"❤️ 라이프 {ss.lives}/{mode.lives}")
        st.progress(ss.shields / MAX_SHIELDS, text=f"🛡️ 쉴드 {ss.shields}/{MAX_SHIELDS}")
        buffs = []
        if ss.double_next:
            buffs.append("⭐ 더블 스타 대기")
        if ss.pending_time:
            buffs.append(f"⏳ 다음 문제 +{ss.pending_time}초")
        if ss.lifeline_available:
            buffs.append("✂️ 50:50 찬스 1회")
        st.caption("보유 효과: " + (" · ".join(buffs) if buffs else "없음"))

        st.divider()
        st.markdown("**🗺️ 이번 판 지도**")
        cells = []
        for i, kind in enumerate(ss.kinds):
            if i < len(ss.records):
                rec = ss.records[i]
                cells.append("🟢" if rec["is_correct"] else ("🛡️" if rec["shielded"] else "🔴"))
            elif i == ss.current_idx:
                cells.append("📍")
            else:
                cells.append(KIND_BADGES[kind][0] if kind in KIND_BADGES else "⬜")
        st.markdown(" ".join(cells[:10]) + "\n\n" + " ".join(cells[10:]))
        st.caption("🟢 정답 · 🔴 오답 · 📍 현재 · 👹🎁💣⚡ 특수 문제")

        st.divider()
        if st.button("게임 방법", icon=":material/menu_book:", width="stretch", key="side_rules"):
            rules_dialog()
        if st.button(
            "포기하기", icon=":material/flag:", width="stretch", disabled=ss.submitted and ss.game_over
        ):
            give_up_dialog()


def render_status_bar() -> None:
    ss = st.session_state
    last_gain = f"{ss.records[-1]['gain']:+d}" if ss.records else None
    cols = st.columns(4)
    cols[0].metric("문제", f"{ss.current_idx + 1}/{len(ss.quiz_questions)}", border=True, height="stretch")
    cols[1].metric("점수", f"{ss.xp:,}", delta=last_gain, border=True, height="stretch")
    cols[2].metric("콤보", f"{ss.streak}연속", border=True, height="stretch")
    cols[3].metric("라이프·쉴드", f"❤️{ss.lives} 🛡️{ss.shields}", border=True, height="stretch")


@st.fragment(run_every=1)
def render_timer() -> None:
    """1초마다 이 조각만 다시 실행해 카운트다운하고, 0초가 되면 시간 초과로 채점한다."""
    remaining = game.remaining_seconds()
    if remaining <= 0:
        game.grade_current(None)
        st.rerun()  # 앱 전체를 다시 그려 해설 화면으로 전환
    seconds = math.ceil(remaining)
    if seconds <= 5:
        text = f":material/warning: **{seconds}초!** 지금 안 고르면 감점입니다!"
    else:
        text = f":material/timer: 남은 시간 **{seconds}초**"
    st.progress(max(0.0, remaining / st.session_state.q_time_limit), text=text)


def render_question_card(q: QuestionItem) -> None:
    ss = st.session_state
    kind = game.current_kind()
    stage = game.current_stage()
    with st.container(border=True):
        with st.container(horizontal=True):
            if kind in KIND_BADGES:
                icon, label, color, desc = KIND_BADGES[kind]
                st.badge(label, icon=icon, color=color, help=desc)
            st.badge(
                f"{game.cfg().short} · {STAGE_NAMES[stage]} · {STAGE_POINTS[stage]}점",
                icon=":material/signal_cellular_alt:",
                color=STAGE_COLORS[min(stage, len(STAGE_COLORS) - 1)],
            )
            st.badge(q["category"], color="gray")
            if ss.streak >= 2:
                st.badge(
                    f"{ss.streak}연속 · {combo_title(ss.streak)}",
                    icon=":material/local_fire_department:",
                    color="orange",
                )
            if ss.double_next:
                st.badge("더블 스타", icon="⭐", color="yellow", help="이번 정답 점수가 2배가 됩니다.")
            if ss.eliminated:
                st.badge("50:50 사용", icon=":material/call_split:", color="gray")
        if kind in KIND_BADGES:
            st.caption(KIND_BADGES[kind][3])
        st.markdown(f"#### Q{ss.current_idx + 1}. {md_safe(q['question'])}")


def render_feedback(q: QuestionItem) -> None:
    ss = st.session_state
    rec: AnswerRecord = ss.records[-1]
    reaction = md_safe(ss.last_reaction)
    label = "시간 초과" if rec["timed_out"] else "오답"
    if rec["is_correct"]:
        st.success(reaction, title=f"정답! {rec['gain']:+,}점", icon=":material/check_circle:")
    elif rec["shielded"]:
        st.warning(reaction, title=f"{label}! 하지만 쉴드가 막았습니다", icon=":material/shield:")
    else:
        st.error(reaction, title=f"{label}! {rec['gain']:+,}점", icon=":material/cancel:")
    for note in ss.notes:
        st.caption(note)

    explanation = md_safe(q["explanation"])
    if rec["is_correct"]:
        st.info(f"**해설** {explanation}", icon=":material/lightbulb:")
    else:
        correct_text = md_safe(q["options"][q["answer_idx"]])
        st.warning(f"**정답:** {correct_text}\n\n**해설** {explanation}", icon=":material/lightbulb:")

    if ss.fx == "balloons":
        st.balloons()
        ss.fx = None


def render_play() -> None:
    ss = st.session_state
    q = game.current_question()
    idx: int = ss.current_idx
    total = len(ss.quiz_questions)

    render_sidebar()
    render_status_bar()
    st.progress((idx + (1 if ss.submitted else 0)) / total)
    if ss.q_time_limit and not ss.submitted:
        render_timer()
    render_question_card(q)

    st.radio(
        "정답 보기를 선택하세요",
        [o for o in q["options"] if o not in ss.eliminated],
        index=None,
        key=game.radio_key(),
        disabled=ss.submitted,
    )

    if not ss.submitted:
        submit_col, chance_col = st.columns([3, 1])
        submit_col.button(
            "답안 제출", type="primary", icon=":material/check:", on_click=game.submit_answer, width="stretch"
        )
        chance_col.button(
            "50:50 찬스" if ss.lifeline_available else "50:50 사용함",
            icon=":material/call_split:",
            on_click=game.use_fifty_fifty,
            disabled=not ss.lifeline_available,
            width="stretch",
        )
        return

    render_feedback(q)

    if ss.game_over:
        st.error(
            "라이프를 모두 잃었습니다. 결과 화면에서 최종 점수와 랭킹을 확인하세요.",
            title="GAME OVER",
            icon="💀",
        )
        if not ss.game_over_shown:
            ss.game_over_shown = True
            ss.game_over_line = random.choice(GAME_OVER_LINES)
            st.snow()
            game_over_dialog()
        next_label, next_icon = "결과와 랭킹 보기", ":material/emoji_events:"
    elif idx + 1 >= total:
        next_label, next_icon = "최종 성적표 확인하기", ":material/emoji_events:"
    else:
        next_label, next_icon = "다음 문제", ":material/arrow_forward:"
    st.button(next_label, type="primary", icon=next_icon, on_click=game.go_next, width="stretch")


# --- 결과 ---------------------------------------------------------------------
def render_score_charts(records: list[AnswerRecord]) -> None:
    ss = st.session_state
    left, right = st.columns(2)
    with left:
        st.markdown("**점수 추이**")
        cumulative, total = [], 0
        for rec in records:
            total += rec["gain"]
            cumulative.append(total)
        st.area_chart(
            pd.DataFrame({"누적 점수": cumulative}, index=pd.Index(range(1, len(records) + 1), name="문제")),
            alt="문제별 누적 점수 추이",
        )
    with right:
        st.markdown("**분야별 정답률**")
        stats: dict[str, list[int]] = {}
        for q in ss.quiz_questions:
            stats.setdefault(q["category"], [0, 0])[1] += 1
        for rec in records:
            if rec["is_correct"]:
                stats[rec["question"]["category"]][0] += 1
        rates = pd.DataFrame({"정답률(%)": {cat: round(100 * c / n) for cat, (c, n) in stats.items()}})
        st.bar_chart(rates, horizontal=True, alt="분야별 정답률 막대그래프")


def render_wrong_notes(records: list[AnswerRecord]) -> None:
    wrong = [(i + 1, r) for i, r in enumerate(records) if not r["is_correct"]]
    if not wrong:
        st.success("틀린 문제가 0개입니다! 완벽한 일반화 성능을 달성하셨습니다!", icon=":material/verified:")
        return
    with st.expander(f"오답 노트 ({len(wrong)}문제)", icon=":material/edit_note:"):
        for q_num, rec in wrong:
            q = rec["question"]
            mine = (
                ":red[시간 초과]"
                if rec["selected_idx"] is None
                else f":red[{md_safe(q['options'][rec['selected_idx']])}]"
            )
            result = "쉴드로 방어" if rec["shielded"] else f"{rec['gain']:+,}점"
            with st.container(border=True):
                with st.container(horizontal=True):
                    if rec["kind"] in KIND_BADGES:
                        icon, label, color, _ = KIND_BADGES[rec["kind"]]
                        st.badge(label, icon=icon, color=color)
                    st.badge(STAGE_NAMES[rec["stage"]], color=STAGE_COLORS[min(rec["stage"], 1)])
                    st.badge(f"{q['category']} · {q['term']}", color="gray")
                st.markdown(f"**[Q{q_num}]** {md_safe(q['question'])}")
                st.markdown(f"내 답: {mine}  ({result})")
                st.markdown(f"정답: :green[{md_safe(q['options'][q['answer_idx']])}]")
                st.markdown(f"**해설** {md_safe(q['explanation'])}")


def render_result() -> None:
    ss = st.session_state
    mode = game.cfg()
    records: list[AnswerRecord] = ss.records
    total_q = len(ss.quiz_questions)
    correct = sum(1 for r in records if r["is_correct"])
    accuracy = round(correct / total_q * 100)
    rank = ss.my_rank

    first_view = not ss.celebrated
    ss.celebrated = True
    if ss.cleared:
        st.success(f"{mode.name} {total_q}문제를 모두 돌파했습니다!", title="🏆 CLEAR!", icon="🎉")
        if first_view:
            st.balloons()
    elif ss.gave_up:
        st.warning("중간에 포기했습니다. 다음엔 끝까지 가 봐요!", title="🏳️ 기권", icon="🏳️")
    else:
        st.error(f"Q{len(records)}에서 라이프가 모두 소진되었습니다.", title="💀 GAME OVER", icon="💀")
        if first_view:
            st.snow()

    if rank is not None and rank <= len(TROPHIES):
        st.success(
            f"{mode.name} 명예의 전당 **{rank}위**에 올랐습니다! 우승컵을 받으세요!",
            title=f"{TROPHIES[rank - 1]} {md_safe(ss.player_nick)}",
        )
        if first_view and not ss.cleared:
            st.balloons()
    elif rank is not None:
        st.info(
            f"{mode.name} 랭킹에서 **{md_safe(ss.player_nick)}** 님의 최고 기록은 **{rank}위**입니다.",
            icon="📈",
        )

    rank_title, rank_comment = get_rank_info(accuracy)
    with st.container(border=True):
        st.badge(f"{mode.name} · {mode.difficulty}", icon=mode.icon, color="violet")
        st.subheader(rank_title)
        st.write(rank_comment)
        st.write(get_score_comment(ss.final_score))
        score_col, detail_col = st.columns([1, 1], vertical_alignment="center")
        score_col.metric("최종 점수", f"{ss.final_score:,}", border=True)
        with detail_col:
            st.markdown(f"- 플레이 점수 **{ss.xp:,}**")
            for label, points in ss.final_bonus:
                st.markdown(f"- {label} **+{points:,}**")
            if not ss.final_bonus:
                st.caption("완주하지 못해 정산 보너스가 없습니다.")

    cols = st.columns(4)
    cols[0].metric("정답률", f"{accuracy}%", border=True, height="stretch")
    cols[1].metric("맞힌 문제", f"{correct}/{total_q}", border=True, height="stretch")
    cols[2].metric("최대 콤보", f"{ss.max_streak}연속", border=True, height="stretch")
    cols[3].metric("쉴드 방어", f"{ss.shield_blocks}회", border=True, height="stretch")
    timeouts = sum(1 for r in records if r["timed_out"])
    penalty = -sum(r["gain"] for r in records if r["gain"] < 0)
    st.caption(
        f"시간 초과 {timeouts}개 · 풀지 못한 문제 {total_q - len(records)}개 · 누적 감점 -{penalty:,}점 · "
        f"아이템 {ss.items_found}개 획득"
    )

    if records:
        render_score_charts(records)
    render_wrong_notes(records)

    st.subheader(f"🏆 {mode.name} 명예의 전당")
    render_leaderboard(mode.name, highlight=ss.player_nick)

    with st.container(horizontal=True):
        st.button(
            "다시 도전",
            type="primary",
            icon=":material/replay:",
            on_click=game.go_lobby,
            help="닉네임을 처음부터 다시 입력합니다. 모드와 시간 제한 설정은 그대로 골라져 있어요.",
        )
        st.button("표지로", icon=":material/home:", on_click=game.go, args=("cover",))


# --- 명예의 전당 ----------------------------------------------------------------
def render_ranking_page() -> None:
    ss = st.session_state
    with st.container(horizontal=True, vertical_alignment="center"):
        st.title("🏆 명예의 전당")
        reset_clicked = st.button("랭킹 초기화", icon=":material/restart_alt:", key="open_reset")
    st.caption("모드별로 닉네임마다 최고 기록 하나가 올라갑니다.")
    choice = st.segmented_control(
        "랭킹 모드",
        list(MODES),
        default=ss.get("mode", MODE_ACTION),
        key="ranking_mode",
        label_visibility="collapsed",
    )
    mode_name = choice or MODE_ACTION
    if reset_clicked:
        ss.pop("reset_result", None)  # 이전에 열었을 때의 결과가 남아 있지 않게 한다
        reset_ranking_dialog(mode_name)
    render_leaderboard(mode_name, highlight=ss.player_nick)
    with st.container(horizontal=True):
        st.button("게임하러 가기", type="primary", icon=":material/play_arrow:", on_click=game.go_lobby)
        st.button("표지로", icon=":material/home:", on_click=game.go, args=("cover",))


PAGES = {
    "cover": render_cover,
    "lobby": render_lobby,
    "play": render_play,
    "result": render_result,
    "ranking": render_ranking_page,
}


def main() -> None:
    game.init_session_state()
    ss = st.session_state
    flash = ss.pop("flash", None)  # 콜백이 남겨 둔 알림
    if flash:
        st.toast(flash[0], icon=flash[1])
    phase = ss.phase
    if phase in ("play", "result") and "quiz_questions" not in ss:
        phase = ss.phase = "lobby"  # 세션이 초기화된 경우 안전하게 로비로
    PAGES.get(phase, render_cover)()
