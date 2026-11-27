"""화면에 나오는 문구 모음: 리액션, 특수 문제 배지, 콤보 칭호, 등급, 게임 오버 대사."""

from __future__ import annotations

from typing import Literal

from quiz_app.config import (
    BOSS_MULTIPLIER,
    KIND_BONUS,
    KIND_BOSS,
    KIND_LIGHTNING,
    KIND_TRAP,
    LIGHTNING_MULTIPLIER,
    TRAP_BONUS,
)

CORRECT_REACTIONS = [
    "모델 가중치가 아주 매끄럽게 수렴했습니다!",
    "이 정도면 사이킷런(scikit-learn)이 당신을 먼저 import 하겠는데요?",
    "과적합 없이 일반화 성능이 짱짱하시네요.",
    "강사님이 보셨으면 바로 박수 치셨을 완벽한 풀이입니다.",
    "GPU가 필요 없는 두뇌... 아니, 이미 풀가동 중이군요!",
]

STREAK_REACTIONS = [
    "손실 함수가 울고 있습니다. 당신의 정확도 때문에!",
    "이 기세면 캐글 그랜드마스터도 긴장합니다!",
    "멈출 수 없는 폭주 기관차! 학습률이 최적입니다!",
    "혹시 정답지를 학습하셨나요? (데이터 누수 의심)",
]

WRONG_REACTIONS = [
    "경사 하강법이 방향을 잘못 잡고 절벽으로 굴러떨어졌습니다.",
    "모델이 엉뚱한 피처에 꽂혀 헛소리를 출력했습니다.",
    "아쉽게 빗나갔습니다. 아래 해설로 가중치를 재학습하세요!",
    "괜찮습니다, 원래 오답 노트가 쌓여야 일반화 성능이 오르는 법입니다.",
    "방금 그 선택은 과적합된 직감이었네요. 테스트셋이 냉정합니다.",
]

LAST_LIFE_REACTIONS = [
    "라이프 1개 남음! 심장이 쫄깃해지는 구간입니다.",
    "벼랑 끝입니다. 한 번만 더 틀리면 GAME OVER!",
]

TIMEOUT_REACTIONS = [
    "추론(inference) 속도가 너무 느렸습니다. 타임아웃!",
    "고민하다 학습 에포크가 끝나버렸습니다.",
    "제한 시간 안에 수렴하지 못했습니다.",
]

SHIELD_REACTIONS = [
    "쉴드 발동! 오답 공격이 정규화 레이어에 막혔습니다.",
    "방어 성공! 드롭아웃이 이번 타격을 흡수했습니다.",
    "위험했지만 쉴드가 대신 맞았습니다. 콤보도 무사합니다!",
]

KIND_WIN_REACTIONS: dict[str, list[str]] = {
    KIND_BOSS: ["보스 격파! 과적합 마왕이 쓰러졌습니다!", "보스전 클리어! 점수가 두 배로 터집니다!"],
    KIND_BONUS: [
        "보너스 획득! 상자에서 회복 아이템이 튀어나왔습니다.",
        "럭키! 공짜 점심은 없어도 공짜 회복은 있습니다.",
    ],
    KIND_TRAP: [
        "함정 해제 성공! 지뢰 제거반이 박수를 보냅니다.",
        "함정을 눈치채고 사뿐히 밟고 지나갔습니다!",
    ],
    KIND_LIGHTNING: [
        "번개처럼 빠른 판단! 점수가 1.5배로 번쩍입니다.",
        "섬광 같은 정답! 추론 속도가 GPU급입니다.",
    ],
}

KIND_LOSE_REACTIONS: dict[str, list[str]] = {
    KIND_BOSS: [
        "보스의 일격! 점수와 라이프가 한꺼번에 날아갔습니다.",
        "보스는 호락호락하지 않았네요. 해설을 읽고 복수하세요!",
    ],
    KIND_TRAP: [
        "펑! 함정을 밟았습니다. 쉴드도 소용없는 지뢰였어요.",
        "함정 문제는 쉴드를 무시합니다. 아프게 배우셨네요!",
    ],
    KIND_BONUS: ["보너스는 놓쳤지만 라이프는 안전합니다. 다음 기회에!"],
}

GAME_OVER_LINES = [
    "모델이 발산했습니다. 손실 함수가 무한대로 날아갔어요.",
    "학습이 조기 종료되었습니다... 아주 이른 조기 종료요.",
    "과적합 마왕의 승리입니다. 하지만 복수의 기회는 언제나 열려 있습니다.",
    "그래디언트가 폭발했습니다! 잠깐 쉬고 학습률을 낮춰서 다시 오세요.",
]

BadgeColor = Literal["red", "orange", "yellow", "blue", "green", "violet", "gray", "grey", "primary"]

# 특수 문제 배지: (아이콘, 라벨, 색, 설명)
KIND_BADGES: dict[str, tuple[str, str, BadgeColor, str]] = {
    KIND_BOSS: (
        "👹",
        "보스전",
        "red",
        f"점수와 감점이 모두 x{BOSS_MULTIPLIER}, 틀리면 라이프 2개를 잃습니다.",
    ),
    KIND_BONUS: (
        "🎁",
        "보너스 문제",
        "green",
        "맞히면 라이프 회복(가득 차 있으면 쉴드). 틀려도 라이프는 잃지 않습니다.",
    ),
    KIND_TRAP: ("💣", "함정 문제", "violet", f"쉴드가 통하지 않고 감점이 x2. 대신 맞히면 +{TRAP_BONUS}점!"),
    KIND_LIGHTNING: ("⚡", "번개 문제", "yellow", f"제한 시간이 절반. 맞히면 점수 x{LIGHTNING_MULTIPLIER}."),
}

COMBO_TIERS: list[tuple[int, str]] = [
    (15, "전설의 그래디언트"),
    (12, "신의 경지"),
    (8, "AI 각성"),
    (5, "폭주 기관차"),
    (3, "불타는 중"),
    (2, "워밍업"),
]

TROPHIES = ("🏆", "🥈", "🥉")


def combo_title(streak: int) -> str:
    for threshold, title in COMBO_TIERS:
        if streak >= threshold:
            return title
    return ""


def get_rank_info(accuracy: int) -> tuple[str, str]:
    """정답률(0~100)별 등급 칭호와 한줄 평."""
    if accuracy >= 90:
        return (
            "🏆 S등급 · 전설의 ML 아키텍트",
            "데이터 전처리부터 이론까지 완벽 섭렵! 현업 투입 즉시 1인분 가능합니다.",
        )
    if accuracy >= 75:
        return (
            "🥈 A등급 · 하이퍼파라미터 깎는 장인",
            "기본기가 탄탄해서 과적합 늪에 빠질 일이 거의 없는 실력자입니다!",
        )
    if accuracy >= 60:
        return (
            "🥉 B등급 · 사이킷런 견습 마법사",
            "핵심은 잡혔지만 몇몇 개념이 헷갈렸네요. 오답 노트 한 바퀴면 S등급 각!",
        )
    return (
        "🌱 C등급 · 과소적합 상태의 병아리",
        "지금은 학습 에포크가 조금 부족할 뿐! 오답 노트를 읽고 다시 도전하세요!",
    )


def get_score_comment(score: int) -> str:
    if score < 0:
        return "💸 점수가 마이너스입니다. 손실 함수가 당신을 따라 하고 있네요."
    if score >= 10000:
        return "👑 전설 등극! 리더보드가 당신의 이름을 영원히 기억할 겁니다."
    if score >= 4000:
        return "🚀 점수가 폭발했습니다. 랭킹 상위권이 보입니다!"
    if score >= 2000:
        return "🔥 꽤 짭짤한 점수! 콤보만 더 이어가면 고득점권입니다."
    return "🌱 점수는 아직 워밍업. 콤보와 고난도 보너스를 노려 보세요!"
