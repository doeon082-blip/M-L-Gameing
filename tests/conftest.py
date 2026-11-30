"""공용 픽스처: 테스트마다 임시 랭킹 파일을 쓰고 캐시를 비운다."""

from __future__ import annotations

import random

import pytest
import streamlit as st


@pytest.fixture(autouse=True)
def isolated_ranking(tmp_path, monkeypatch):
    monkeypatch.setenv("QUIZ_RANKING_FILE", str(tmp_path / "ranking.json"))
    st.cache_data.clear()
    yield tmp_path / "ranking.json"
    st.cache_data.clear()


ADMIN_PASSWORD = "test-admin-pw"


@pytest.fixture(autouse=True)
def admin_password(monkeypatch):
    """테스트에서는 환경 변수로 관리자 비밀번호를 지정한다. (실제 secrets.toml 값과 무관하게 동작)"""
    monkeypatch.setenv("QUIZ_ADMIN_PASSWORD", ADMIN_PASSWORD)
    return ADMIN_PASSWORD


@pytest.fixture
def no_drops(monkeypatch):
    """아이템 랜덤 드랍을 끈다. (확정 드랍은 그대로)"""
    monkeypatch.setattr(random, "random", lambda: 0.999)
