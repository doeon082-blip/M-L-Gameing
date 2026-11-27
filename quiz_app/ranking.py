"""닉네임 검증·등록과 모드별 랭킹 저장소 (로컬 JSON 파일).

- 저장 위치: 환경 변수 QUIZ_RANKING_FILE, 없으면 <프로젝트>/data/ranking.json
- 여러 사용자가 동시에 써도 깨지지 않도록 프로세스 잠금 + 임시 파일 교체(원자적 쓰기)를 쓴다.
- 닉네임은 '처음 등록한 세션'만 쓸 수 있다. (세션 토큰으로 소유자를 구분)
"""

from __future__ import annotations

import json
import os
import re
import threading
import time
from pathlib import Path
from typing import Any

import streamlit as st

from quiz_app.models import ScoreEntry

DEFAULT_FILE = Path(__file__).resolve().parent.parent / "data" / "ranking.json"

NICK_MIN = 2
NICK_MAX = 12
NICK_PLACEHOLDER = "예: 과적합킬러, MLmaster99, 경사하강왕"
NICK_RULE = f"한글(완성형)·영문·숫자로 {NICK_MIN}자 이상 {NICK_MAX}자 이하"
# 브라우저에서 즉시 검사하는 정규식 (서버에서도 같은 규칙으로 다시 검사한다)
NICK_JS_PATTERN = rf"^[가-힣A-Za-z0-9]{{{NICK_MIN},{NICK_MAX}}}$"
_NICK_RE = re.compile(rf"[가-힣A-Za-z0-9]{{{NICK_MIN},{NICK_MAX}}}")

# 포함되면 거절하는 단어 (소문자 비교)
BANNED_WORDS: tuple[str, ...] = (
    "시발",
    "씨발",
    "씨빨",
    "시빨",
    "쓰발",
    "씨바",
    "시바",
    "ㅅㅂ",
    "병신",
    "븅신",
    "빙신",
    "개새",
    "개색",
    "새끼",
    "섀끼",
    "좆",
    "존나",
    "졸라",
    "지랄",
    "니미",
    "느금",
    "애미",
    "애비",
    "엠창",
    "염병",
    "닥쳐",
    "꺼져",
    "미친놈",
    "미친년",
    "썅",
    "창녀",
    "보지",
    "자지",
    "섹스",
    "fuck",
    "fuk",
    "shit",
    "bitch",
    "dick",
    "pussy",
    "porn",
    "sex",
    "nigg",
    "cunt",
    "asshole",
)
# 사칭이나 혼동을 막기 위한 예약어 (완전히 같으면 거절)
RESERVED_NAMES: tuple[str, ...] = (
    "admin",
    "administrator",
    "root",
    "system",
    "운영자",
    "관리자",
    "개발자",
    "gm",
    "null",
    "none",
    "guest",
    "익명",
    "unknown",
)

MAX_SCORES_PER_MODE = 500  # 모드별 보관하는 최대 기록 수 (점수 높은 순)

_LOCK = threading.Lock()


def ranking_file() -> Path:
    return Path(os.environ.get("QUIZ_RANKING_FILE", str(DEFAULT_FILE)))


def _empty() -> dict[str, Any]:
    return {"players": {}, "scores": []}


def _read() -> dict[str, Any]:
    """저장 파일을 읽는다. 없거나 손상되었으면 빈 저장소를 돌려준다."""
    path = ranking_file()
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return _empty()
    except (json.JSONDecodeError, UnicodeDecodeError):
        # 손상된 파일은 덮어쓰기 전에 보관해 둔다.
        path.replace(path.with_suffix(f".broken-{int(time.time())}.json"))
        return _empty()
    if not isinstance(data, dict):
        return _empty()
    data.setdefault("players", {})
    data.setdefault("scores", [])
    return data


def _write(data: dict[str, Any]) -> None:
    path = ranking_file()
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    os.replace(tmp, path)


@st.cache_data(ttl=10, show_spinner=False)
def load_ranking() -> dict[str, Any]:
    """화면 표시용 캐시. 쓰기가 일어나면 즉시 비운다."""
    return _read()


def nick_key(nick: str) -> str:
    return nick.strip().casefold()


def nickname_format_error(nick: str) -> str | None:
    """형식·금칙어 위반이면 안내 문구를, 괜찮으면 None을 돌려준다."""
    nick = nick.strip()
    if not nick:
        return "닉네임을 입력해 주세요."
    if not _NICK_RE.fullmatch(nick):
        return f"닉네임은 {NICK_RULE}만 쓸 수 있어요. (공백, 특수문자, 자음·모음만 입력 불가)"
    if nick.isdigit():
        return "숫자로만 된 닉네임은 쓸 수 없어요."
    key = nick_key(nick)
    if key in RESERVED_NAMES:
        return "운영자 사칭이나 혼동을 줄 수 있는 닉네임은 쓸 수 없어요."
    if any(word in key for word in BANNED_WORDS):
        return "부적절한 단어가 포함된 닉네임은 쓸 수 없어요."
    return None


def _owner_conflict(data: dict[str, Any], nick: str, token: str) -> bool:
    owner = data["players"].get(nick_key(nick))
    return bool(owner) and owner.get("token") != token


def check_nickname(nick: str, token: str) -> str | None:
    """입력 중 안내용 검사 (캐시된 데이터 사용). 등록 시에는 claim_nickname이 다시 검사한다."""
    error = nickname_format_error(nick)
    if error:
        return error
    if _owner_conflict(load_ranking(), nick, token):
        return "이미 다른 플레이어가 쓰고 있는 닉네임이에요. 다른 닉네임을 골라 주세요."
    return None


def claim_nickname(nick: str, token: str) -> str | None:
    """닉네임을 이 세션 소유로 등록한다. 실패하면 이유를, 성공하면 None을 돌려준다."""
    error = nickname_format_error(nick)
    if error:
        return error
    nick = nick.strip()
    with _LOCK:
        data = _read()  # 캐시가 아닌 최신 파일로 중복 검사
        if _owner_conflict(data, nick, token):
            return "방금 다른 플레이어가 이 닉네임을 등록했어요. 다른 닉네임을 골라 주세요."
        data["players"].setdefault(nick_key(nick), {"nick": nick, "token": token, "since": time.time()})
        _write(data)
    load_ranking.clear()
    return None


def _sort_key(entry: ScoreEntry) -> tuple[int, float]:
    return (-entry["score"], entry["ts"])


def record_score(entry: ScoreEntry) -> int:
    """기록을 저장하고, 해당 모드에서 이 닉네임 최고 기록 기준 순위(1부터)를 돌려준다."""
    with _LOCK:
        data = _read()
        scores: list[ScoreEntry] = data["scores"]
        scores.append(entry)
        same_mode = sorted((s for s in scores if s["mode"] == entry["mode"]), key=_sort_key)
        others = [s for s in scores if s["mode"] != entry["mode"]]
        data["scores"] = others + same_mode[:MAX_SCORES_PER_MODE]
        _write(data)
    load_ranking.clear()
    board = leaderboard(entry["mode"], limit=None)
    key = nick_key(entry["nick"])
    return next((i for i, row in enumerate(board, start=1) if nick_key(row["nick"]) == key), len(board))


def reset_ranking(mode: str | None = None) -> tuple[int, int]:
    """랭킹을 초기화한다. (지운 기록 수, 해제한 닉네임 수)를 돌려준다.

    - mode=None: 모든 모드의 기록과 등록된 닉네임을 전부 지운다.
    - mode 지정: 그 모드의 기록만 지우고, 남은 기록이 하나도 없는 닉네임은 등록을 해제한다.
      (다른 모드에 기록이 남은 닉네임은 계속 그 주인만 쓸 수 있다)
    """
    with _LOCK:
        data = _read()
        before = len(data["scores"])
        if mode is None:
            data["scores"] = []
        else:
            data["scores"] = [s for s in data["scores"] if s["mode"] != mode]
        still_ranked = {nick_key(s["nick"]) for s in data["scores"]}
        players_before = len(data["players"])
        data["players"] = {k: v for k, v in data["players"].items() if k in still_ranked}
        removed = (before - len(data["scores"]), players_before - len(data["players"]))
        _write(data)
    load_ranking.clear()
    return removed


def leaderboard(mode: str, limit: int | None = 10) -> list[ScoreEntry]:
    """모드별 랭킹. 닉네임마다 최고 기록 하나만 남긴다."""
    best: dict[str, ScoreEntry] = {}
    for entry in load_ranking()["scores"]:
        if entry["mode"] != mode:
            continue
        key = nick_key(entry["nick"])
        if key not in best or _sort_key(entry) < _sort_key(best[key]):
            best[key] = entry
    board = sorted(best.values(), key=_sort_key)
    return board if limit is None else board[:limit]
