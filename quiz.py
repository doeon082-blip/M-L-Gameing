"""머신러닝 용어 대탈출: Streamlit 진입 파일.

로컬 실행:  uv run streamlit run quiz.py
배포:       Streamlit Community Cloud에서 Main file path를 quiz.py로 지정
"""

import streamlit as st

st.set_page_config(
    page_title="머신러닝 용어 대탈출",
    page_icon="🧠",
    layout="centered",
    initial_sidebar_state="auto",
)

# set_page_config가 가장 먼저 실행되도록 앱 모듈은 그 다음에 임포트한다.
from quiz_app import ui

ui.main()
