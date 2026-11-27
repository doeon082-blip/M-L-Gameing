"""게임 모드·점수·특수 문제·아이템 설정값. 밸런스 조정은 이 파일만 고치면 됩니다."""

from __future__ import annotations

from dataclasses import dataclass

IdRange = tuple[int, int]


@dataclass(frozen=True)
class ModeConfig:
    """게임 모드(난이도)별 규칙."""

    name: str
    icon: str
    tagline: str
    short: str  # 난이도 한 단어 (보통 / 중간 / 박사급)
    difficulty: str  # 난이도 설명
    time_limit: int | None  # 문제당 제한 시간(초), None이면 무제한
    lives: int  # 시작 라이프이자 최대 라이프
    wrong_penalty: int  # 오답 감점
    timeout_penalty: int  # 시간 초과 감점
    stages: tuple[tuple[IdRange, ...], ...]  # 난이도 단계별 문제 id 범위 (쉬운 단계부터)
    hard_bonus: int  # 가장 어려운 단계 문제를 맞힐 때마다 주는 추가 점수
    clear_bonus: int  # 20문제 완주 보너스


MODE_NORMAL = "일반 모드"
MODE_ACTION = "액션 모드"
MODE_HELL = "지옥 모드"

MODES: dict[str, ModeConfig] = {
    MODE_NORMAL: ModeConfig(
        name=MODE_NORMAL,
        icon="🙂",
        tagline="시간 제한 없이 여유롭게. 라이프 5개, 틀려도 살짝만 아픕니다.",
        short="보통",
        difficulty="보통 · 기초 개념과 핵심 알고리즘",
        time_limit=None,
        lives=5,
        wrong_penalty=20,
        timeout_penalty=20,
        stages=(((11, 30), (91, 100)), ((31, 50),)),
        hard_bonus=50,
        clear_bonus=500,
    ),
    MODE_ACTION: ModeConfig(
        name=MODE_ACTION,
        icon="⚡",
        tagline="타이머가 돌아가는 정통 액션. 라이프 3개, 오답은 따끔합니다.",
        short="중간",
        difficulty="중간 · 실무자가 헷갈리는 개념",
        time_limit=20,
        lives=3,
        wrong_penalty=50,
        timeout_penalty=80,
        stages=(((101, 130),), ((51, 70),)),
        hard_bonus=150,
        clear_bonus=2000,
    ),
    MODE_HELL: ModeConfig(
        name=MODE_HELL,
        icon="💀",
        tagline="10초, 라이프 2개, 오답 -150점. 한 번의 실수가 치명적입니다.",
        short="박사급",
        difficulty="박사 · 논문 수준의 이론과 수식",
        time_limit=10,
        lives=2,
        wrong_penalty=150,
        timeout_penalty=200,
        stages=(((71, 90),), ((131, 160),)),
        hard_bonus=500,
        clear_bonus=10000,
    ),
}

# --- 출제 -----------------------------------------------------------------------
QUIZ_SIZE = 20  # 한 판에 출제되는 문제 수
POOL_SIZE = 50  # 모드(난이도)마다 준비된 전용 문제 수
CIRCLED = "①②③④"

# --- 점수 -----------------------------------------------------------------------
# 모든 모드에서 같은 기준: 같은 난이도 안에서 어려운 단계일수록 기본 점수가 높다.
STAGE_POINTS: tuple[int, ...] = (100, 200)
STAGE_NAMES: tuple[str, ...] = ("1단계", "2단계 · 고난도")
COMBO_BONUS = 20  # 연속 정답 1단계당 추가 점수 (상한 없음)
TIME_BONUS_PER_SEC = 5  # 남은 1초당 보너스 (타이머가 있는 모드)
CLUTCH_SEC = 3  # 남은 시간이 이 이하일 때 정답이면 '아슬아슬' 보너스
CLUTCH_BONUS = 50
LIFE_CLEAR_BONUS = 300  # 완주 시 남은 라이프 1개당 보너스
SHIELD_CLEAR_BONUS = 100  # 완주 시 남은 쉴드 1개당 보너스

# --- 특수 문제 ------------------------------------------------------------------
KIND_NORMAL = "normal"
KIND_BOSS = "boss"
KIND_BONUS = "bonus"
KIND_TRAP = "trap"
KIND_LIGHTNING = "lightning"

BOSS_EVERY = 10  # N번째 문제마다 보스전
BOSS_MULTIPLIER = 2  # 보스전 점수·감점 배수
BONUS_COUNT = 2  # 판마다 랜덤 배치되는 보너스 문제 수
TRAP_COUNT = 2  # 판마다 랜덤 배치되는 함정 문제 수
LIGHTNING_COUNT = 2  # 판마다 랜덤 배치되는 번개 문제 수 (타이머가 있는 모드만)
TRAP_BONUS = 150  # 함정 해제(정답) 보너스
LIGHTNING_MULTIPLIER = 1.5
LIGHTNING_MIN_SEC = 5

# --- 아이템 ---------------------------------------------------------------------
MAX_SHIELDS = 3
SHIELD_OVERFLOW_POINTS = 50  # 쉴드가 가득 찼을 때 대신 받는 점수
DROP_CHANCE = 0.25  # 정답 시 아이템 드랍 확률 (5연속 정답·보스는 확정)
HOURGLASS_SEC = 10  # 모래시계 아이템이 다음 문제에 더해 주는 시간
