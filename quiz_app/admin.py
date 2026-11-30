"""관리자 인증. 비밀번호는 코드에 두지 않고 Streamlit secrets 또는 환경 변수에서만 읽는다.

우선순위: 환경 변수 QUIZ_ADMIN_PASSWORD → st.secrets["admin_password"]
둘 다 없으면 관리자 기능은 잠긴 채로 남는다. (설정이 빠졌을 때 누구나 열리는 일이 없도록 닫힘이 기본)
"""

from __future__ import annotations

import hmac
import os

import streamlit as st

ENV_NAME = "QUIZ_ADMIN_PASSWORD"
SECRET_NAME = "admin_password"
MAX_ATTEMPTS = 5  # 한 세션에서 틀릴 수 있는 횟수


def configured_password() -> str | None:
    """설정된 관리자 비밀번호. 없으면 None."""
    env = os.environ.get(ENV_NAME)
    if env:
        return env
    try:
        value = st.secrets.get(SECRET_NAME)
    except Exception:  # secrets.toml이 없거나 읽을 수 없을 때 (StreamlitSecretNotFoundError 등)
        return None
    return str(value) if value else None


def is_configured() -> bool:
    return configured_password() is not None


def verify(candidate: str) -> bool:
    """입력값이 관리자 비밀번호와 같은지 상수 시간으로 비교한다."""
    expected = configured_password()
    if expected is None or not candidate:
        return False
    return hmac.compare_digest(candidate.encode("utf-8"), expected.encode("utf-8"))
