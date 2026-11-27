"""일반 모드(보통) 전용 문제 50개.

1단계: 기초 20개(11~30) + 개념 확장 10개(91~100)
2단계: 심화 20개(31~50)
"""

from __future__ import annotations

from quiz_app.models import QuestionItem
from quiz_app.questions._helpers import make_item

CAT_ADV_1 = "심화 · 학습 원리 & 최적화"
CAT_ADV_2 = "심화 · 실전 함정 & 평가"
CAT_NORMAL_X = "보통 · 핵심 개념 확장"

# 기초 · 중급 20개 (11~30)
BASIC_TERMS: list[QuestionItem] = [
    # -------------------------------------------------------------------------
    # 2. 기초 · 데이터 전처리 & 주요 알고리즘 (11~20)
    # -------------------------------------------------------------------------
    {
        "id": 11,
        "category": "기초 · 전처리 & 알고리즘",
        "term": "결측치(Missing Value) 처리",
        "question": (
            "설문조사 엑셀 표를 열었더니 나이 칸에 빈칸(NaN)이 숭숭 뚫려 있어 모델이 '나 계산 못 해!'라며 "
            "에러를 뿜습니다. 빈칸을 평균값이나 중앙값으로 메워주는 심폐소생술 작업은?"
        ),
        "options": [
            "① 이상치 증폭(Outlier Amplification)",
            "② 결측치(Missing Value) 처리",
            "③ 차원 확장(Feature Expansion)",
            "④ 가지치기(Pruning)",
        ],
        "answer_idx": 1,
        "explanation": (
            "비어 있는 값(Null, NaN)을 제거하거나 대표값(평균·중앙값·최빈값 등)으로 채워 넣는(Imputation) "
            "전처리 과정이 결측치 처리입니다."
        ),
    },
    {
        "id": 12,
        "category": "기초 · 전처리 & 알고리즘",
        "term": "이상치(Outlier)",
        "question": (
            "동네 직장인 평균 연봉을 계산하려는데, 하필 그 동네에 자산 10조 원대 재벌 총수 한 명이 이사 와서 "
            "동네 평균 연봉이 500억 원으로 찍혔습니다. 이 재벌 총수 데이터 포인트를 뭐라고 부를까요?"
        ),
        "options": [
            "① 이상치(Outlier)",
            "② 결측치(Missing Value)",
            "③ 주성분(Principal Component)",
            "④ 서포트 벡터(Support Vector)",
        ],
        "answer_idx": 0,
        "explanation": (
            "정상적인 데이터 분포 범위에서 동떨어진 극단적인 관측값을 이상치(Outlier)라고 합니다. "
            "평균 기반 모델이나 회귀선을 크게 왜곡할 수 있습니다."
        ),
    },
    {
        "id": 13,
        "category": "기초 · 전처리 & 알고리즘",
        "term": "피처 스케일링(Feature Scaling)",
        "question": (
            "'집 크기(10~50평)'와 '매매가(500,000,000~2,000,000,000원)'를 그대로 넣었더니 "
            "숫자 덩치 큰 매매가 피처 혼자 깡패 노릇을 합니다. 두 피처의 체급(범위)을 공평하게 맞추는 작업은?"
        ),
        "options": [
            "① 레이블 인코딩(Label Encoding)",
            "② 부트스트래핑(Bootstrapping)",
            "③ 피처 스케일링(Feature Scaling)",
            "④ 배깅(Bagging)",
        ],
        "answer_idx": 2,
        "explanation": (
            "피처마다 단위와 숫자 크기가 달라 거리 기반 모델이나 경사 하강법이 왜곡되는 것을 막기 위해 "
            "표준화(StandardScaler)나 정규화(MinMaxScaler)로 범위를 맞추는 과정이 피처 스케일링입니다."
        ),
    },
    {
        "id": 14,
        "category": "기초 · 전처리 & 알고리즘",
        "term": "원-핫 인코딩(One-Hot Encoding)",
        "question": (
            "'치킨=1, 피자=2, 족발=3'으로 바꿨더니 모델이 '오! 치킨 + 피자 = 족발이네?'라고 헛소리합니다. "
            "이를 막기 위해 [1,0,0], [0,1,0], [0,0,1]처럼 자기 자리만 1로 켜주는 인코딩 기법은?"
        ),
        "options": [
            "① 민-맥스 스케일링(Min-Max Scaling)",
            "② 로그 변환(Log Transform)",
            "③ 시그모이드 변환(Sigmoid Transform)",
            "④ 원-핫 인코딩(One-Hot Encoding)",
        ],
        "answer_idx": 3,
        "explanation": (
            "크기 순서가 없는 범주형 변수에 1, 2, 3 같은 숫자를 부여하면 모델이 서열 관계로 오해합니다. "
            "원-핫 인코딩은 각 범주를 독립된 이진 벡터로 변환해 이 문제를 해결합니다."
        ),
    },
    {
        "id": 15,
        "category": "기초 · 전처리 & 알고리즘",
        "term": "선형 회귀(Linear Regression)",
        "question": (
            "치킨 주문량과 야구 경기 시청률 점들 사이를 가장 오차 적게 관통하는 "
            "'가장 반듯한 직선(y = Wx + b)' 하나를 쫙 그어서 미래 값을 예측하는 클래식 알고리즘은?"
        ),
        "options": [
            "① 선형 회귀(Linear Regression)",
            "② K-평균 군집화(K-Means)",
            "③ 나이브 베이즈(Naive Bayes)",
            "④ 랜덤 포레스트(Random Forest)",
        ],
        "answer_idx": 0,
        "explanation": (
            "입력 피처와 타깃 사이의 선형 관계를 가정하고, 잔차 제곱합을 최소화하는 직선(초평면)을 찾는 "
            "가장 기본적인 회귀 알고리즘이 선형 회귀(Linear Regression)입니다."
        ),
    },
    {
        "id": 16,
        "category": "기초 · 전처리 & 알고리즘",
        "term": "로지스틱 회귀(Logistic Regression)",
        "question": (
            "이름에는 '회귀'라는 탈을 쓰고 있지만, 실제로는 시그모이드(S자) 함수로 0~1 사이 확률을 뽑아서 "
            "'오늘 야근할 확률 87% → 야근 확정(1)'처럼 분류를 수행하는 이중스파이 알고리즘은?"
        ),
        "options": [
            "① 릿지 회귀(Ridge Regression)",
            "② 로지스틱 회귀(Logistic Regression)",
            "③ 다항 회귀(Polynomial Regression)",
            "④ 라쏘 회귀(Lasso Regression)",
        ],
        "answer_idx": 1,
        "explanation": (
            "로지스틱 회귀(Logistic Regression)는 선형 결합 값을 시그모이드 함수에 통과시켜 확률로 바꾼 뒤 "
            "클래스를 판별하는 대표적인 이진 분류 알고리즘입니다."
        ),
    },
    {
        "id": 17,
        "category": "기초 · 전처리 & 알고리즘",
        "term": "의사결정나무(Decision Tree)",
        "question": (
            "'지금 배가 고픈가? → Yes → 지갑에 2만 원이 있는가? → Yes → 치킨 주문!'처럼 "
            "스무고개 질문을 나무가지 치듯 내려가며 예측하고 이유 설명도 깔끔한 모델은?"
        ),
        "options": [
            "① 서포트 벡터 머신(SVM)",
            "② 주성분 분석(PCA)",
            "③ 의사결정나무(Decision Tree)",
            "④ K-최근접 이웃(KNN)",
        ],
        "answer_idx": 2,
        "explanation": (
            "특정 조건(불순도 감소 기준)에 따라 데이터를 반복 분기하여 예측하는 트리 구조 모델이 "
            "의사결정나무(Decision Tree)입니다. 화이트박스 모델이라 해석력이 뛰어납니다."
        ),
    },
    {
        "id": 18,
        "category": "기초 · 전처리 & 알고리즘",
        "term": "랜덤 포레스트(Random Forest)",
        "question": (
            "의사결정나무 한 그루만 키우면 고집불통(과적합)이 되기 쉬워서, 조금씩 다르게 생긴 나무 수백 그루를 "
            "숲(Forest)처럼 심어놓고 다수결 투표로 결론을 내리는 앙상블 모델은?"
        ),
        "options": [
            "① 선형 회귀(Linear Regression)",
            "② K-평균(K-Means)",
            "③ 나이브 베이즈(Naive Bayes)",
            "④ 랜덤 포레스트(Random Forest)",
        ],
        "answer_idx": 3,
        "explanation": (
            "데이터 샘플과 피처를 무작위로 뽑아 여러 개의 의사결정나무를 독립 학습시킨 뒤 결과를 종합(투표/평균)하는 "
            "배깅 기반 대표 모델이 랜덤 포레스트(Random Forest)입니다."
        ),
    },
    {
        "id": 19,
        "category": "기초 · 전처리 & 알고리즘",
        "term": "KNN(K-최근접 이웃)",
        "question": (
            "전학 온 학생의 성격을 파악하려고 따로 시험은 안 보고, 교실에서 가장 가까이 앉은 짝꿍 K명에게 "
            "'야, 쟤 무슨 과야?' 물어보고 다수결로 정하는 유유상종 알고리즘은?"
        ),
        "options": [
            "① KNN(K-최근접 이웃)",
            "② 경사 하강법(Gradient Descent)",
            "③ 릿지 회귀(Ridge Regression)",
            "④ 주성분 분석(PCA)",
        ],
        "answer_idx": 0,
        "explanation": (
            "KNN(K-Nearest Neighbors)은 별도의 사전 학습 없이 예측 시점에 거리(유클리드 거리 등)가 가장 가까운 "
            "K개 이웃의 레이블 다수결로 분류하는 게으른 학습(Lazy Learning) 알고리즘입니다."
        ),
    },
    {
        "id": 20,
        "category": "기초 · 전처리 & 알고리즘",
        "term": "SVM(서포트 벡터 머신)",
        "question": (
            "강아지 구역과 고양이 구역 사이에 안전 펜스를 칠 때, 양쪽 최전방 눈치싸움 선수들(서포트 벡터)로부터 "
            "복도 폭(마진)이 가장 넓어지도록 황금 경계선을 긋는 알고리즘은?"
        ),
        "options": [
            "① K-평균 군집화(K-Means)",
            "② SVM(서포트 벡터 머신)",
            "③ 다중 선형 회귀(Multiple Linear Regression)",
            "④ 원-핫 인코딩(One-Hot Encoding)",
        ],
        "answer_idx": 1,
        "explanation": (
            "결정 경계와 가장 가까운 데이터 포인트(서포트 벡터) 사이의 여백(Margin)을 최대화하여 "
            "일반화 성능을 극대화하는 알고리즘이 SVM(Support Vector Machine)입니다."
        ),
    },
    # -------------------------------------------------------------------------
    # 3. 중급 · 성능 고도화 & 평가 지표 (21~30)
    # -------------------------------------------------------------------------
    {
        "id": 21,
        "category": "중급 · 성능 고도화 & 지표",
        "term": "K-평균 군집화(K-Means Clustering)",
        "question": (
            "운동장에 모인 학생들을 K개 조로 나누려고, 깃발(중심점) K개를 꽂은 뒤 '가장 가까운 깃발로 모여!'와 "
            "'모인 애들 한가운데로 깃발 옮기기!'를 더 이상 안 움직일 때까지 반복하는 알고리즘은?"
        ),
        "options": [
            "① 로지스틱 회귀(Logistic Regression)",
            "② 서포트 벡터 머신(SVM)",
            "③ K-평균 군집화(K-Means)",
            "④ 그래디언트 부스팅(Gradient Boosting)",
        ],
        "answer_idx": 2,
        "explanation": (
            "사전에 지정한 K개의 중심점(Centroid)을 기준으로 가까운 데이터를 할당하고 중심점을 재계산하는 과정을 "
            "반복하는 대표적 비지도 군집화 알고리즘이 K-평균(K-Means)입니다."
        ),
    },
    {
        "id": 22,
        "category": "중급 · 성능 고도화 & 지표",
        "term": "차원 축소 / PCA(주성분 분석)",
        "question": (
            "캐리어에 짐(피처)을 100개나 구겨 넣었더니 무거워서 비행기를 못 탑니다. "
            "핵심 알짜배기 정보(분산)는 최대한 살리면서 짐을 2~3개 압축 팩으로 줄여주는 기술은?"
        ),
        "options": [
            "① 오버샘플링(Oversampling)",
            "② 하이퍼파라미터 튜닝(Hyperparameter Tuning)",
            "③ 부트스트래핑(Bootstrapping)",
            "④ 차원 축소 / PCA(주성분 분석)",
        ],
        "answer_idx": 3,
        "explanation": (
            "고차원 데이터의 분산을 가장 잘 설명하는 새로운 직교 축(주성분)을 찾아 피처 수를 줄이는 기법이 "
            "차원 축소 및 주성분 분석(PCA)입니다."
        ),
    },
    {
        "id": 23,
        "category": "중급 · 성능 고도화 & 지표",
        "term": "배깅(Bagging)",
        "question": (
            "데이터를 복원 추출(부트스트랩)로 조금씩 다르게 복사해 여러 모델을 '동시에 병렬로' 학습시킨 뒤 "
            "결과를 평균 내거나 투표해서 분산을 쫙 줄이는 앙상블 기법은?"
        ),
        "options": [
            "① 배깅(Bagging)",
            "② 부스팅(Boosting)",
            "③ 조기 종료(Early Stopping)",
            "④ 경사 소실(Vanishing Gradient)",
        ],
        "answer_idx": 0,
        "explanation": (
            "Bootstrap Aggregating의 줄임말인 배깅(Bagging)은 여러 독립 모델을 병렬 학습해 집계함으로써 "
            "과적합(분산)을 줄이는 기법입니다. 랜덤 포레스트가 대표 사례입니다."
        ),
    },
    {
        "id": 24,
        "category": "중급 · 성능 고도화 & 지표",
        "term": "부스팅(Boosting)",
        "question": (
            "1번 타자가 삼진당한 공을 2번 타자가 분석해서 때리고, 2번이 놓친 공을 3번 타자가 노려 치듯 "
            "앞 모델이 틀린 오답에 가중치를 주며 '순차적으로' 약점을 보완하는 앙상블 기법(XGBoost 등)은?"
        ),
        "options": [
            "① 배깅(Bagging)",
            "② 부스팅(Boosting)",
            "③ 차원 축소(PCA)",
            "④ 군집화(Clustering)",
        ],
        "answer_idx": 1,
        "explanation": (
            "약한 학습기(Weak Learner)를 순차적으로 연결해 이전 단계의 잔차(오답)를 다음 모델이 집중 보완하도록 "
            "만드는 강력한 앙상블 기법이 부스팅(Boosting)입니다."
        ),
    },
    {
        "id": 25,
        "category": "중급 · 성능 고도화 & 지표",
        "term": "교차 검증(Cross-Validation)",
        "question": (
            "모의고사를 딱 한 회분만 풀면 그날 컨디션 빨로 점수가 튈 수 있어서, 문제집을 K개 파트로 나눈 뒤 "
            "돌아가며 모든 파트를 한 번씩 실전 시험지로 써서 평균 점수를 내는 검증법은?"
        ),
        "options": [
            "① 홀드아웃(Hold-out) 검증",
            "② 원-핫 인코딩(One-Hot Encoding)",
            "③ 교차 검증(Cross-Validation)",
            "④ 레이블 스무딩(Label Smoothing)",
        ],
        "answer_idx": 2,
        "explanation": (
            "K-Fold 교차 검증(Cross-Validation)은 데이터를 K개 폴드로 나누어 K번 학습과 검증을 반복한 평균으로 "
            "데이터 분할 운빨을 없애고 일반화 성능을 안정적으로 측정합니다."
        ),
    },
    {
        "id": 26,
        "category": "중급 · 성능 고도화 & 지표",
        "term": "하이퍼파라미터(Hyperparameter)",
        "question": (
            "모델이 공부하면서 스스로 깨우치는 가중치(W)가 아니라, '학습률은 0.01로 해라', '나무 깊이는 5층까지만!'처럼 "
            "개발자가 학습 시작 전에 직접 세팅해 주는 조종 다이얼 값은?"
        ),
        "options": [
            "① 모델 파라미터(Model Parameter)",
            "② 잔차(Residual)",
            "③ 결정 계수(R²)",
            "④ 하이퍼파라미터(Hyperparameter)",
        ],
        "answer_idx": 3,
        "explanation": (
            "학습 전에 사람이 직접 지정하고 그리드 서치·랜덤 서치 등으로 최적화하는 외부 설정값을 "
            "하이퍼파라미터(Hyperparameter)라고 합니다."
        ),
    },
    {
        "id": 27,
        "category": "중급 · 성능 고도화 & 지표",
        "term": "규제(Regularization)",
        "question": (
            "모델이 특정 피처 가중치를 9999처럼 극단적으로 키워서 암기(과적합)하려고 할 때마다 "
            "'가중치 너무 크면 손실 점수에 벌점 매긴다!'라며 L1·L2 족쇄를 채우는 기법은?"
        ),
        "options": [
            "① 규제(Regularization)",
            "② 증강(Augmentation)",
            "③ 표준화(Standardization)",
            "④ 군집화(Clustering)",
        ],
        "answer_idx": 0,
        "explanation": (
            "손실 함수에 가중치 크기 패널티 항(L1 라쏘, L2 릿지)을 추가해 모델 복잡도를 억제하고 "
            "과적합을 방지하는 기법이 규제(Regularization)입니다."
        ),
    },
    {
        "id": 28,
        "category": "중급 · 성능 고도화 & 지표",
        "term": "혼동 행렬(Confusion Matrix)",
        "question": (
            "분류 모델 성적표를 '진짜 맞힌 양성(TP), 진짜 걸러낸 음성(TN), 헛발질 경보(FP), 놓친 범인(FN)' "
            "네 칸짜리 표로 쪼개서 모델이 어디서 바보짓을 했는지 한눈에 보여주는 표는?"
        ),
        "options": [
            "① 상관관계 행렬(Correlation Matrix)",
            "② 혼동 행렬(Confusion Matrix)",
            "③ 전치 행렬(Transpose Matrix)",
            "④ 단위 행렬(Identity Matrix)",
        ],
        "answer_idx": 1,
        "explanation": (
            "실제 클래스와 예측 클래스의 교차 빈도를 TP, TN, FP, FN으로 정리하여 정밀도·재현율 등 "
            "세부 평가 지표 계산의 바탕이 되는 표가 혼동 행렬(Confusion Matrix)입니다."
        ),
    },
    {
        "id": 29,
        "category": "중급 · 성능 고도화 & 지표",
        "term": "정밀도 & 재현율(Precision & Recall)",
        "question": (
            "공항 보안 검색대 AI라면 가방에 든 진짜 위험물(실제 양성)을 단 하나도 놓치지 않고(FN 최소화) "
            "다 잡아내는 능력이 생명입니다. 실제 양성 중 모델이 양성으로 찾아낸 비율을 뜻하는 지표는?"
        ),
        "options": [
            "① 정밀도(Precision)",
            "② 평균 절대 오차(MAE)",
            "③ 재현율(Recall)",
            "④ 결정 계수(R²)",
        ],
        "answer_idx": 2,
        "explanation": (
            "실제 양성(TP + FN) 중 모델이 양성으로 맞힌(TP) 비율이 재현율(Recall)입니다. "
            "반대로 모델이 양성이라고 외친 것 중 진짜 양성 비율은 정밀도(Precision)입니다."
        ),
    },
    {
        "id": 30,
        "category": "중급 · 성능 고도화 & 지표",
        "term": "평균 제곱 오차(MSE) & 결정계수(R²)",
        "question": (
            "회귀 모델이 집값을 예측할 때 실제 가격과 예측 가격의 차이(오차)를 제곱해서 평균 낸 값으로, "
            "숫자가 크게 틀릴수록 제곱 뻥튀기로 따끔하게 혼내는 대표 회귀 손실/평가 지표는?"
        ),
        "options": [
            "① F1-점수(F1-Score)",
            "② 정확도(Accuracy)",
            "③ 재현율(Recall)",
            "④ 평균 제곱 오차(MSE)",
        ],
        "answer_idx": 3,
        "explanation": (
            "실제값과 예측값 차이의 제곱 평균이 평균 제곱 오차(MSE)이며, 큰 오차에 민감하게 페널티를 줍니다. "
            "함께 쓰이는 결정계수(R²)는 모델이 데이터 분산을 얼마나 잘 설명하는지(1에 가까울수록 우수) 나타냅니다."
        ),
    },
]

# 심화 20개 (31~50)
ADVANCED_TERMS: list[QuestionItem] = [
    make_item(
        31,
        CAT_ADV_1,
        "경사 하강법(Gradient Descent)",
        "안개 자욱한 산 정상에서 눈을 가린 채, 발밑 경사가 가장 가파르게 내려가는 방향으로 "
        "한 걸음씩 내려가 '손실'이라는 골짜기 바닥을 찾아가는 최적화 알고리즘은?",
        "경사 하강법(Gradient Descent)",
        ["그리드 서치(Grid Search)", "배깅(Bagging)", "원-핫 인코딩(One-Hot Encoding)"],
        "손실 함수의 기울기(gradient) 반대 방향으로 가중치를 조금씩 반복 갱신해 손실을 최소화하는 "
        "최적화 방법이 경사 하강법입니다.",
    ),
    make_item(
        32,
        CAT_ADV_1,
        "학습률(Learning Rate)",
        "경사 하강법에서 '한 걸음의 보폭'을 정하는 다이얼입니다. 너무 크면 골짜기를 훌쩍 건너뛰며 발산하고, "
        "너무 작으면 하세월이 걸립니다. 이 값은?",
        "학습률(Learning Rate)",
        ["결정 계수(R²)", "정밀도(Precision)", "분산(Variance)"],
        "가중치를 한 번 갱신할 때 기울기 방향으로 얼마나 이동할지 정하는 하이퍼파라미터가 학습률입니다. "
        "너무 크면 발산하고 너무 작으면 수렴이 느립니다.",
    ),
    make_item(
        33,
        CAT_ADV_1,
        "편향-분산 트레이드오프(Bias-Variance Tradeoff)",
        "모델을 너무 단순하게 만들면 늘 한쪽으로 빗나가고(편향 증가), 너무 복잡하게 만들면 데이터가 "
        "조금만 바뀌어도 예측이 널뛰는(분산 증가) 줄타기 관계를 뭐라고 부를까요?",
        "편향-분산 트레이드오프(Bias-Variance Tradeoff)",
        [
            "정밀도-재현율 트레이드오프(Precision-Recall Tradeoff)",
            "차원의 저주(Curse of Dimensionality)",
            "데이터 증강(Data Augmentation)",
        ],
        "모델 복잡도를 올리면 편향은 줄지만 분산이 커지고, 낮추면 그 반대가 됩니다. "
        "둘의 합(총 오차)이 가장 작은 지점을 찾는 것이 모델링의 핵심입니다.",
    ),
    make_item(
        34,
        CAT_ADV_1,
        "데이터 누수(Data Leakage)",
        "시험 전날 선생님 책상에서 실제 시험지를 몰래 본 학생이 모의고사에서 99점을 받았습니다. "
        "테스트 데이터의 정보나 정답 힌트가 학습 과정에 새어 들어가 성능이 부풀려지는 사고는?",
        "데이터 누수(Data Leakage)",
        ["과소적합(Underfitting)", "노이즈(Noise)", "조기 종료(Early Stopping)"],
        "분할 전에 전체 데이터로 스케일러를 학습하거나, 미래 정보를 피처로 쓰면 평가 점수가 실제보다 "
        "높게 나옵니다. 반드시 훈련 데이터로만 전처리를 학습하세요.",
    ),
    make_item(
        35,
        CAT_ADV_1,
        "그리드 서치(Grid Search)",
        "치킨집 사장이 '튀김 온도 160/170/180도 × 시간 10/12/14분'의 모든 조합을 하나도 빼놓지 않고 "
        "다 튀겨 보고 최고의 레시피를 고르듯, 하이퍼파라미터 후보를 격자로 전부 시도하는 탐색법은?",
        "그리드 서치(Grid Search)",
        ["엘보 방법(Elbow Method)", "데이터 증강(Data Augmentation)", "가지치기(Pruning)"],
        "후보 값의 모든 조합을 교차 검증으로 평가해 최적 조합을 찾는 방법이 그리드 서치입니다. "
        "조합이 많아지면 느려서 랜덤 서치를 대안으로 씁니다.",
    ),
    make_item(
        36,
        CAT_ADV_1,
        "클래스 불균형 & 오버샘플링",
        "카드 사기 거래가 전체의 0.1%뿐이라 '전부 정상이야!'만 외쳐도 정확도 99.9%가 나옵니다. "
        "수가 적은 소수 클래스를 복제하거나 합성(SMOTE 등)해서 비율을 맞추는 대표 처방은?",
        "오버샘플링(Oversampling)",
        ["피처 스케일링(Feature Scaling)", "차원 축소(PCA)", "규제(Regularization)"],
        "클래스 비율이 심하게 치우치면 정확도가 착시를 만듭니다. 소수 클래스를 늘리는 오버샘플링이나 "
        "다수 클래스를 줄이는 언더샘플링으로 균형을 맞추고, 평가는 재현율·F1 등으로 합니다.",
    ),
    make_item(
        37,
        CAT_ADV_1,
        "F1-점수(F1-Score)",
        "정밀도(헛경보 줄이기)와 재현율(범인 안 놓치기) 중 한쪽만 높고 한쪽은 바닥인 모델에게 속지 않도록, "
        "두 값의 조화평균으로 균형 잡힌 성적을 한 숫자로 주는 지표는?",
        "F1-점수(F1-Score)",
        ["평균 제곱 오차(MSE)", "결정 계수(R²)", "혼동 행렬(Confusion Matrix)"],
        "F1 = 2 × (정밀도 × 재현율) / (정밀도 + 재현율)입니다. 조화평균이라 둘 중 하나라도 낮으면 "
        "점수가 크게 떨어져 불균형 데이터 평가에 자주 쓰입니다.",
    ),
    make_item(
        38,
        CAT_ADV_1,
        "ROC 곡선 & AUC",
        "분류 기준점(임계값)을 0에서 1까지 쭉 움직이며 '진짜 양성 비율(TPR)'과 '가짜 경보 비율(FPR)'을 "
        "곡선으로 그렸을 때, 곡선 아래 면적이 1에 가까울수록 우수하고 0.5면 동전 던지기 수준인 지표는?",
        "ROC 곡선 & AUC",
        ["엘보 곡선(Elbow Curve)", "시그모이드 함수(Sigmoid)", "평균 절대 오차(MAE)"],
        "AUC는 임계값에 상관없이 양성과 음성을 얼마나 잘 구분하는지 보는 지표입니다. "
        "1.0이면 완벽, 0.5면 무작위 추측과 같습니다.",
    ),
    make_item(
        39,
        CAT_ADV_1,
        "나이브 베이즈(Naive Bayes)",
        "스팸 메일에 '무료', '당첨', '클릭'이 들어갈 확률을 각각 곱해 '이 메일이 스팸일 확률'을 계산합니다. "
        "단어끼리 서로 독립이라는 순진한(Naive) 가정 아래 베이즈 정리로 분류하는 알고리즘은?",
        "나이브 베이즈(Naive Bayes)",
        ["K-평균(K-Means)", "릿지 회귀(Ridge Regression)", "서포트 벡터 머신(SVM)"],
        "피처가 서로 독립이라는 가정으로 베이즈 정리를 단순화한 확률 분류기입니다. "
        "가정은 순진하지만 계산이 빨라 텍스트 분류(스팸 필터 등)에서 강합니다.",
    ),
    make_item(
        40,
        CAT_ADV_1,
        "피처 엔지니어링(Feature Engineering)",
        "'가입일' 컬럼만 덩그러니 있으면 모델이 쓸 수가 없어서, 거기서 '가입 후 경과 일수', "
        "'주말 가입 여부'를 새로 뽑아 모델이 쓰기 좋은 단서로 가공하는 작업은?",
        "피처 엔지니어링(Feature Engineering)",
        ["가지치기(Pruning)", "교차 검증(Cross-Validation)", "혼동 행렬(Confusion Matrix)"],
        "원본 데이터에서 예측에 도움이 되는 새 피처를 만들거나 변환하는 과정입니다. "
        "전통 머신러닝에서는 모델 선택보다 성능에 더 큰 영향을 주기도 합니다.",
    ),
    make_item(
        41,
        CAT_ADV_2,
        "라쏘 회귀(Lasso, L1 규제)",
        "옷장 정리의 달인 같은 규제입니다. 별 도움 안 되는 피처의 가중치를 아예 0으로 만들어 쫓아내서, "
        "자동으로 피처 선택 효과까지 주는 L1 규제 회귀는?",
        "라쏘 회귀(Lasso, L1 규제)",
        [
            "릿지 회귀(Ridge, L2 규제)",
            "다항 회귀(Polynomial Regression)",
            "로지스틱 회귀(Logistic Regression)",
        ],
        "L1 규제는 가중치 절댓값 합에 벌점을 주어 일부 가중치를 정확히 0으로 만듭니다. "
        "L2(릿지)는 가중치를 0에 가깝게 줄일 뿐 0으로 만들지는 않습니다.",
    ),
    make_item(
        42,
        CAT_ADV_2,
        "엘보 방법(Elbow Method)",
        "K-평균에서 몇 조(K)로 나눌지 모르겠을 때, K를 1, 2, 3으로 늘려가며 군집 내 오차를 그래프로 그리면 "
        "팔꿈치처럼 꺾이는 지점이 생깁니다. 그 꺾임에서 적절한 K를 고르는 방법은?",
        "엘보 방법(Elbow Method)",
        ["가지치기(Pruning)", "홀드아웃 검증(Hold-out)", "배깅(Bagging)"],
        "K가 커질수록 군집 내 오차는 줄지만 어느 지점부터 개선 폭이 급격히 줄어듭니다. "
        "그 팔꿈치 지점을 최적 K 후보로 삼는 것이 엘보 방법입니다.",
    ),
    make_item(
        43,
        CAT_ADV_2,
        "스태킹(Stacking)",
        "랜덤 포레스트, SVM, 로지스틱 회귀 선수 3명의 예측값을 모아서, 그 값을 입력으로 받아 "
        "최종 결론을 내려주는 '감독 모델(메타 모델)' 한 명을 더 두는 앙상블 기법은?",
        "스태킹(Stacking)",
        ["배깅(Bagging)", "원-핫 인코딩(One-Hot Encoding)", "차원 축소(Dimensionality Reduction)"],
        "여러 기본 모델의 예측을 새로운 피처로 삼아 메타 모델이 최종 예측을 학습하는 앙상블이 "
        "스태킹입니다. 서로 다른 종류의 모델을 섞을 때 효과가 큽니다.",
    ),
    make_item(
        44,
        CAT_ADV_2,
        "조기 종료(Early Stopping)",
        "공부할수록 훈련 점수는 오르는데 검증 점수는 떨어지기 시작하는 순간, '여기까지! 공부 그만!' 하고 "
        "학습을 멈춰서 과적합을 막는 기법은?",
        "조기 종료(Early Stopping)",
        ["부트스트래핑(Bootstrapping)", "데이터 증강(Data Augmentation)", "결측치 처리(Imputation)"],
        "검증 성능이 더 이상 좋아지지 않거나 나빠지기 시작하면 학습을 중단해 과적합을 막는 "
        "간단하고 강력한 규제 방법입니다.",
    ),
    make_item(
        45,
        CAT_ADV_2,
        "손실 함수(Loss Function)",
        "모델의 예측이 정답과 얼마나 멀리 빗나갔는지를 하나의 숫자 '벌점'으로 채점해서, "
        "학습이 이 벌점을 줄이는 방향으로 가중치를 고치게 만드는 채점 기준은?",
        "손실 함수(Loss Function)",
        [
            "활성화 함수(Activation Function)",
            "하이퍼파라미터(Hyperparameter)",
            "데이터 증강(Data Augmentation)",
        ],
        "예측과 정답의 차이를 수치로 나타내는 함수입니다. 회귀에서는 MSE, 분류에서는 "
        "교차 엔트로피 등을 쓰며, 학습은 이 값을 최소화하는 과정입니다.",
    ),
    make_item(
        46,
        CAT_ADV_2,
        "불순도(Impurity)",
        "의사결정나무가 질문으로 칸을 나눌 때, 한 칸 안에 고양이와 강아지가 뒤섞여 있으면 '지저분함' 점수가 "
        "높고 한 종류만 있으면 0이 됩니다. 이 뒤섞임 정도(지니 계수·엔트로피)를 뭐라고 부를까요?",
        "불순도(Impurity)",
        ["결정 계수(R²)", "마진(Margin)", "분산 설명 비율(Explained Variance)"],
        "트리는 분할 후 불순도가 가장 많이 줄어드는 질문을 선택합니다. "
        "대표적인 척도가 지니 불순도와 엔트로피입니다.",
    ),
    make_item(
        47,
        CAT_ADV_2,
        "가지치기(Pruning)",
        "의사결정나무가 잔가지까지 무성하게 자라 훈련 데이터를 달달 외우는 과적합 상태가 되자, "
        "정원사가 불필요한 가지를 쳐서 일반화 성능을 되찾아주는 처방은?",
        "가지치기(Pruning)",
        ["오버샘플링(Oversampling)", "K-평균 군집화(K-Means)", "경사 하강법(Gradient Descent)"],
        "트리의 최대 깊이나 잎 노드 최소 샘플 수를 제한하거나, 성장 후 불필요한 가지를 잘라 "
        "모델 복잡도를 낮추는 기법이 가지치기입니다.",
    ),
    make_item(
        48,
        CAT_ADV_2,
        "표준화(Standardization)",
        "점수 분포를 평균 0, 표준편차 1로 맞춰서(Z-점수) 서로 다른 시험의 점수도 같은 잣대로 "
        "비교할 수 있게 만드는 스케일링 기법은?",
        "표준화(Standardization)",
        ["원-핫 인코딩(One-Hot Encoding)", "차원 축소(PCA)", "이상치 탐지(Outlier Detection)"],
        "(값 - 평균) / 표준편차로 변환하는 방법입니다. 0에서 1 사이로 맞추는 정규화(Min-Max)와 "
        "달리 범위가 고정되지 않아 이상치에 상대적으로 덜 민감합니다.",
    ),
    make_item(
        49,
        CAT_ADV_2,
        "다중공선성(Multicollinearity)",
        "집 크기(평)와 집 크기(제곱미터)를 둘 다 피처로 넣었더니, 거의 똑같은 정보라 선형 회귀 계수가 "
        "널뛰며 해석이 불안정해졌습니다. 피처끼리 강하게 연관된 이 현상은?",
        "다중공선성(Multicollinearity)",
        ["데이터 누수(Data Leakage)", "결측치(Missing Value)", "일반화(Generalization)"],
        "독립 변수끼리 상관이 매우 높으면 개별 계수를 안정적으로 추정할 수 없습니다. "
        "VIF로 진단하고 피처 제거나 규제로 완화합니다.",
    ),
    make_item(
        50,
        CAT_ADV_2,
        "DBSCAN(밀도 기반 군집화)",
        "K를 미리 정하지 않아도, 사람이 북적이는 번화가(밀집 지역)를 기준으로 군집을 넓혀 가고 "
        "외딴곳에 혼자 있는 점은 '노이즈'로 따로 빼는 군집화 알고리즘은?",
        "DBSCAN(밀도 기반 군집화)",
        ["K-평균 군집화(K-Means)", "주성분 분석(PCA)", "나이브 베이즈(Naive Bayes)"],
        "DBSCAN은 일정 반경 안에 이웃이 충분한 점들을 이어 군집을 만들고, 어디에도 속하지 못한 점은 "
        "노이즈(이상치)로 분류합니다. 비구형 군집도 찾을 수 있습니다.",
    ),
]

# 개념 확장 10개 (91~100)
NORMAL_EXTRA: list[QuestionItem] = [
    make_item(
        91,
        CAT_NORMAL_X,
        "검증 세트(Validation Set)",
        "데이터를 훈련·검증·테스트 세 갈래로 나눴습니다. 하이퍼파라미터를 고르고 모델을 서로 비교하는 데 쓰는 세트는?",
        "검증(Validation) 세트",
        ["훈련(Train) 세트", "테스트(Test) 세트를 여러 번 반복해서 사용", "세 세트 모두 똑같이 사용"],
        "테스트 세트는 마지막에 딱 한 번만 열어 보는 최종 시험지입니다. 모델 선택과 튜닝은 검증 세트로 합니다.",
    ),
    make_item(
        92,
        CAT_NORMAL_X,
        "Min-Max 정규화",
        "피처의 최솟값을 0, 최댓값을 1로 맞추도록 선형 변환하는 스케일링 기법은?",
        "Min-Max 정규화",
        ["표준화(Z-score)", "로그 변환(Log Transform)", "원-핫 인코딩(One-Hot Encoding)"],
        "(x - 최솟값) / (최댓값 - 최솟값)으로 변환합니다. 표준화는 평균 0, 표준편차 1로 맞추는 방식입니다.",
    ),
    make_item(
        93,
        CAT_NORMAL_X,
        "순서형 인코딩(Ordinal Encoding)",
        "학점 D, C, B, A처럼 크기 순서가 있는 범주를 1, 2, 3, 4로 바꿔도 자연스러운 인코딩 방식은?",
        "순서형(Ordinal) 인코딩",
        ["원-핫 인코딩(One-Hot Encoding)", "해싱 트릭(Hashing Trick)", "타깃 인코딩(Target Encoding)"],
        "순서에 의미가 있는 변수는 정수로 바꿔도 정보가 유지됩니다. 순서가 없는 범주에 쓰면 모델이 서열로 오해합니다.",
    ),
    make_item(
        94,
        CAT_NORMAL_X,
        "다항 회귀(Polynomial Regression)",
        "곡선 모양의 관계를 선형 회귀 틀 안에서 x, x의 제곱, x의 세제곱 같은 피처를 추가해 맞추는 기법은?",
        "다항 회귀(Polynomial Regression)",
        ["로지스틱 회귀(Logistic Regression)", "릿지 회귀(Ridge Regression)", "K-최근접 이웃(KNN)"],
        "피처를 다항식으로 확장하면 계수에 대해서는 여전히 선형이라 선형 회귀로 풀 수 있습니다. 차수가 높으면 과적합합니다.",
    ),
    make_item(
        95,
        CAT_NORMAL_X,
        "소프트 보팅(Soft Voting)",
        "여러 분류기의 예측 클래스를 다수결로 세지 않고, 클래스별 예측 확률을 평균 내서 가장 높은 클래스를 고르는 앙상블 투표 방식은?",
        "소프트 보팅(Soft Voting)",
        ["하드 보팅(Hard Voting)", "배깅(Bagging)", "부스팅(Boosting)"],
        "확률을 평균하면 확신 정도까지 반영되므로 보통 하드 보팅보다 성능이 좋습니다. 단, 모델이 확률을 출력할 수 있어야 합니다.",
    ),
    make_item(
        96,
        CAT_NORMAL_X,
        "MAE와 이상치",
        "평균 절대 오차(MAE)가 평균 제곱 오차(MSE)보다 이상치에 덜 민감한 이유는?",
        "오차를 제곱하지 않고 절댓값으로 더하기 때문",
        ["오차를 로그로 바꾸기 때문", "이상치를 자동으로 제거하기 때문", "오차를 표준편차로 나누기 때문"],
        "MSE는 큰 오차를 제곱해 크게 키우지만 MAE는 오차에 비례해서만 늘어납니다.",
    ),
    make_item(
        97,
        CAT_NORMAL_X,
        "정밀도(Precision)",
        "스팸 필터가 스팸이라고 걸러낸 메일 중 진짜 스팸의 비율, 곧 정상 메일을 잘못 걸러내지 않는 능력을 나타내는 지표는?",
        "정밀도(Precision)",
        ["재현율(Recall)", "특이도(Specificity)", "정확도(Accuracy)"],
        "정밀도 = TP / (TP + FP)입니다. 헛경보(FP)가 치명적일 때 중요하게 봅니다.",
    ),
    make_item(
        98,
        CAT_NORMAL_X,
        "계층적 군집화(Hierarchical Clustering)",
        "가까운 것끼리 차례로 합쳐 나가는 과정을 나무 그림(덴드로그램)으로 보여 주고, 자르는 높이로 군집 수를 정하는 군집화는?",
        "계층적 군집화(Hierarchical Clustering)",
        ["K-평균(K-Means)", "DBSCAN", "주성분 분석(PCA)"],
        "덴드로그램을 어느 높이에서 자르느냐에 따라 군집 수가 달라집니다. K를 미리 정하지 않아도 됩니다.",
    ),
    make_item(
        99,
        CAT_NORMAL_X,
        "랜덤 서치(Random Search)",
        "하이퍼파라미터 조합이 너무 많아서 전체를 다 해 보는 대신, 일부 조합만 무작위로 뽑아 시험하는 탐색법은?",
        "랜덤 서치(Random Search)",
        ["그리드 서치(Grid Search)", "경사 하강법(Gradient Descent)", "조기 종료(Early Stopping)"],
        "중요한 하이퍼파라미터가 일부일 때 그리드 서치보다 적은 시도로 좋은 조합을 찾기 쉽습니다.",
    ),
    make_item(
        100,
        CAT_NORMAL_X,
        "차원의 저주(Curse of Dimensionality)",
        "피처 수가 늘수록 공간이 급격히 희박해져, 거리 기반 모델이 가까운 이웃을 제대로 찾지 못하는 현상은?",
        "차원의 저주(Curse of Dimensionality)",
        ["다중공선성(Multicollinearity)", "과소적합(Underfitting)", "데이터 누수(Data Leakage)"],
        "차원이 커지면 데이터가 텅 빈 공간에 흩어져 모든 점이 비슷하게 멀어집니다. 차원 축소나 피처 선택으로 완화합니다.",
    ),
]

QUESTIONS: list[QuestionItem] = [*BASIC_TERMS, *NORMAL_EXTRA, *ADVANCED_TERMS]
