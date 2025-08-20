# AI 텍스트 분류 서비스

XLM-RoBERTa-base 모델을 사용한 지능형 텍스트 분류 시스템입니다.

## 🚀 기능

- **정확한 매칭**: 학습 데이터에 있는 텍스트는 즉시 정확한 라벨 반환
- **ML 기반 분류**: 새로운 텍스트는 XLM-RoBERTa 모델로 유사도 기반 분류
- **실시간 분류**: 입력창에 텍스트 입력 후 Enter 키로 즉시 분류
- **신뢰도 표시**: 각 예측 결과의 신뢰도를 백분율로 표시

## 🏗️ 아키텍처

```
aimodel/
├── service/          # FastAPI 백엔드
│   ├── main.py      # 메인 서버 코드
│   └── requirements.txt
└── frontend/        # Next.js 프론트엔드
    ├── app/         # Next.js 앱 디렉토리
    ├── package.json
    └── ...
```

## 📋 요구사항

- Python 3.8+
- Node.js 18+
- 학습 데이터: JSONL 파일 (input, label 필드 포함)

## 🛠️ 설치 및 실행

### 1. 백엔드 (FastAPI) 실행

```bash
cd aimodel/service

# 가상환경 생성 (선택사항)
python -m venv venv
venv\Scripts\activate  # Windows
# source venv/bin/activate  # macOS/Linux

# 의존성 설치
pip install -r requirements.txt

# 서버 실행
python main.py
```

서버는 `http://localhost:8000`에서 실행됩니다.

### 2. 프론트엔드 (Next.js) 실행

```bash
cd aimodel/frontend

# 의존성 설치
npm install
# 또는
yarn install
# 또는
pnpm install

# 개발 서버 실행
npm run dev
# 또는
yarn dev
# 또는
pnpm dev
```

프론트엔드는 `http://localhost:3000`에서 실행됩니다.

## 📊 API 엔드포인트

### POST `/classify`
텍스트를 분류합니다.

**요청:**
```json
{
  "text": "분류할 텍스트"
}
```

**응답:**
```json
{
  "text": "입력된 텍스트",
  "predicted_label": "예측된 라벨",
  "confidence": 0.95,
  "all_predictions": [
    {"label": "라벨1", "score": 0.95},
    {"label": "라벨2", "score": 0.05}
  ]
}
```

### GET `/labels`
사용 가능한 라벨 정보를 반환합니다.

### GET `/health`
서비스 상태를 확인합니다.

## 🔧 설정

### 학습 데이터 경로 변경

`aimodel/service/main.py` 파일에서 다음 경로를 수정하세요:

```python
training_data_path = r"your\path\to\training\data.jsonl"
```

### CORS 설정

프론트엔드 URL을 변경하려면 `main.py`의 CORS 설정을 수정하세요:

```python
allow_origins=["http://your-domain.com"]
```

## 📁 학습 데이터 형식

JSONL 파일은 다음과 같은 형식이어야 합니다:

```jsonl
{"input": "텍스트1", "label": "라벨1"}
{"input": "텍스트2", "label": "라벨2"}
{"input": "텍스트3", "label": "라벨1"}
```

## 🎯 사용법

1. 프론트엔드 페이지에 접속
2. 텍스트 입력창에 분류할 텍스트 입력
3. Enter 키를 누르거나 "텍스트 분류하기" 버튼 클릭
4. 분류 결과 확인

## 🔍 문제 해결

### 모델 로딩 실패
- 인터넷 연결 확인
- `transformers` 라이브러리 재설치
- GPU 메모리 부족 시 CPU 모드로 실행

### 학습 데이터 로딩 실패
- 파일 경로 확인
- JSONL 파일 형식 검증
- 파일 인코딩 확인 (UTF-8)

### CORS 오류
- 백엔드 CORS 설정 확인
- 프론트엔드 URL이 허용된 origins에 포함되어 있는지 확인

## 📈 성능 최적화

- GPU 사용 시 `torch`를 CUDA 버전으로 설치
- 배치 처리로 여러 텍스트 동시 분류
- 모델 캐싱으로 반복 로딩 방지

## 🤝 기여

버그 리포트나 기능 제안은 이슈로 등록해 주세요.

## 📄 라이선스

이 프로젝트는 MIT 라이선스 하에 배포됩니다.
