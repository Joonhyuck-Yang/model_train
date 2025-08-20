from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
# import torch
# from transformers import AutoTokenizer, AutoModelForSequenceClassification, pipeline, Trainer, TrainingArguments
import json
import os
from typing import List, Dict, Any
import logging
from datetime import datetime
# import pandas as pd
# from sklearn.model_selection import train_test_split
from config import get_model_paths, get_best_model_path, is_model_available

# 로깅 설정
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="AI Text Classification Service", version="1.0.0")

# CORS 설정
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:3001"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 요청/응답 모델
class TextRequest(BaseModel):
    text: str

class ClassificationResponse(BaseModel):
    text: str
    predicted_label: str
    confidence: float
    all_predictions: List[Dict[str, Any]]

class FeedbackRequest(BaseModel):
    text: str
    predicted_label: str
    actual_label: str
    is_correct: bool
    confidence: float
    feedback_note: str = ""

# 전역 변수로 모델과 토크나이저 저장
model = None
tokenizer = None
classifier = None
label_mapping = {}  # 정확한 매칭을 위한 데이터
reverse_label_mapping = {}  # 학습된 모델의 라벨 매핑
feedback_data = []  # 피드백 데이터 저장
feedback_file = "feedback_data.jsonl"  # 피드백 데이터 파일

def load_exact_matches(file_path: str) -> Dict[str, str]:
    """JSONL 파일에서 정확한 매칭을 위한 데이터를 로드합니다."""
    label_mapping = {}
    
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            for line_num, line in enumerate(f, 1):
                try:
                    data = json.loads(line.strip())
                    if 'Label' in data:
                        label = data['Label']
                        # input_text 1부터 10까지의 모든 텍스트를 수집
                        for i in range(1, 11):
                            key = f'input_text {i}'
                            if key in data and data[key].strip():  # 빈 문자열이 아닌 경우만
                                input_text = data[key].strip()
                                label_mapping[input_text] = label
                        
                except json.JSONDecodeError as e:
                    logger.warning(f"Line {line_num}: JSON 파싱 오류 - {e}")
                    continue
                    
    except FileNotFoundError:
        logger.error(f"파일을 찾을 수 없습니다: {file_path}")
        return {}
    except Exception as e:
        logger.error(f"파일 로드 중 오류 발생: {e}")
        return {}
    
    logger.info(f"정확한 매칭을 위한 {len(label_mapping)}개의 입력-라벨 쌍을 로드했습니다.")
    
    return label_mapping

def load_feedback_data():
    """피드백 데이터를 로드합니다."""
    global feedback_data
    if os.path.exists(feedback_file):
        try:
            with open(feedback_file, 'r', encoding='utf-8') as f:
                feedback_data = [json.loads(line.strip()) for line in f if line.strip()]
            logger.info(f"피드백 데이터 {len(feedback_data)}개를 로드했습니다.")
        except Exception as e:
            logger.error(f"피드백 데이터 로드 중 오류: {e}")
            feedback_data = []
    else:
        feedback_data = []

def save_feedback_data():
    """피드백 데이터를 저장합니다."""
    try:
        with open(feedback_file, 'w', encoding='utf-8') as f:
            for feedback in feedback_data:
                f.write(json.dumps(feedback, ensure_ascii=False) + '\n')
        logger.info(f"피드백 데이터 {len(feedback_data)}개를 저장했습니다.")
    except Exception as e:
        logger.error(f"피드백 데이터 저장 중 오류: {e}")

def add_feedback(feedback: FeedbackRequest):
    """새로운 피드백을 추가하고 실시간 학습을 고려합니다."""
    global feedback_data
    
    feedback_entry = {
        "timestamp": datetime.now().isoformat(),
        "text": feedback.text,
        "predicted_label": feedback.predicted_label,
        "actual_label": feedback.actual_label,
        "is_correct": feedback.is_correct,
        "confidence": feedback.confidence,
        "feedback_note": feedback.feedback_note
    }
    
    feedback_data.append(feedback_entry)
    save_feedback_data()
    
    # 실시간 학습 조건 확인
    if should_trigger_realtime_learning():
        logger.info("실시간 학습 조건이 충족되었습니다. 모델을 자동으로 재학습합니다...")
        try:
            # 백그라운드에서 모델 재학습 실행
            import threading
            learning_thread = threading.Thread(target=realtime_model_learning)
            learning_thread.daemon = True
            learning_thread.start()
            logger.info("실시간 학습이 백그라운드에서 시작되었습니다.")
        except Exception as e:
            logger.error(f"실시간 학습 시작 중 오류: {e}")
    
    return feedback_entry

def should_trigger_realtime_learning():
    """실시간 학습을 트리거할지 결정합니다."""
    # 오답이 하나라도 있으면 즉시 학습 트리거
    if len(feedback_data) > 0:
        # 가장 최근 피드백이 오답이면 즉시 학습
        latest_feedback = feedback_data[-1]
        if not latest_feedback["is_correct"]:
            return True
    
    return False

def realtime_model_learning():
    """실시간으로 모델을 재학습합니다."""
    logger.info("실시간 학습 기능은 현재 비활성화되어 있습니다.")
    # ML 관련 코드는 주석 처리됨
    pass

def save_realtime_learning_status(success: bool, feedback_count: int):
    """실시간 학습 상태를 저장합니다."""
    status = {
        "timestamp": datetime.now().isoformat(),
        "success": success,
        "feedback_count": feedback_count,
        "model_path": None
    }
    
    try:
        with open("realtime_learning_status.json", 'w', encoding='utf-8') as f:
            json.dump(status, f, ensure_ascii=False, indent=2)
    except Exception as e:
        logger.error(f"학습 상태 저장 중 오류: {e}")

def get_realtime_learning_status():
    """실시간 학습 상태를 반환합니다."""
    try:
        if os.path.exists("realtime_learning_status.json"):
            with open("realtime_learning_status.json", 'r', encoding='utf-8') as f:
                return json.load(f)
    except Exception as e:
        logger.error(f"학습 상태 로드 중 오류: {e}")
    
    return None

def retrain_model_with_feedback():
    """피드백 데이터를 사용하여 모델을 재학습합니다."""
    logger.info("모델 재학습 기능은 현재 비활성화되어 있습니다.")
    return False

def initialize_model():
    """학습된 모델 또는 기본 XLM-RoBERTa-base 모델을 초기화합니다."""
    global model, tokenizer, classifier
    
    try:
        logger.info("ML 모델 초기화는 현재 비활성화되어 있습니다.")
        logger.info("기본 텍스트 분류 서비스만 사용 가능합니다.")
        
        # 설정 파일에서 모델 경로 확인
        available_paths = get_model_paths()
        best_path = get_best_model_path()
        
        if available_paths:
            logger.info(f"사용 가능한 모델 경로들: {available_paths}")
            logger.info(f"우선순위가 높은 모델 경로: {best_path}")
            
            # 여기에 실제 모델 로딩 코드 추가 가능
            # 예: transformers 모델 로딩
        else:
            logger.info("사용 가능한 외부 모델이 없습니다.")
        
    except Exception as e:
        logger.error(f"모델 초기화 중 오류 발생: {e}")
        raise

@app.on_event("startup")
async def startup_event():
    """서버 시작 시 학습된 모델과 정확한 매칭 데이터를 로드합니다."""
    global label_mapping, reverse_label_mapping
    
    # 정확한 매칭을 위한 데이터 파일 경로
    exact_match_path = r"C:\Users\bitcamp\OneDrive\바탕 화면\LCA proj\AI service\학습용 데이터\tableConvert.com_6aomyt.jsonl"
    
    # 정확한 매칭 데이터 로드
    label_mapping = load_exact_matches(exact_match_path)
    
    # 피드백 데이터 로드
    load_feedback_data()
    
    # 학습된 모델 초기화 (학습은 train_model.py에서만 수행)
    initialize_model()

@app.get("/")
async def root():
    """루트 엔드포인트"""
    return {
        "message": "AI Text Classification Service",
        "status": "running",
        "exact_match_count": len(label_mapping),
        "unique_labels": len(set(label_mapping.values())),
        "model_status": "기본 서비스 모드 (ML 기능 비활성화)",
        "feedback_count": len(feedback_data)
    }

@app.post("/classify", response_model=ClassificationResponse)
async def classify_text(request: TextRequest):
    """텍스트를 분류합니다."""
    global label_mapping, classifier
    
    if not request.text.strip():
        raise HTTPException(status_code=400, detail="텍스트가 비어있습니다.")
    
    # 1. 정확한 매칭 시도
    if request.text in label_mapping:
        predicted_label = label_mapping[request.text]
        return ClassificationResponse(
            text=request.text,
            predicted_label=predicted_label,
            confidence=1.0,
            all_predictions=[{"label": predicted_label, "score": 1.0}]
        )
    
    # 2. ML 모델이 없는 경우 기본 응답
    return ClassificationResponse(
        text=request.text,
        predicted_label="unknown",
        confidence=0.0,
        all_predictions=[{"label": "unknown", "score": 0.0}]
    )

@app.post("/feedback")
async def submit_feedback(feedback: FeedbackRequest):
    """사용자 피드백을 받아 모델 학습에 활용합니다."""
    try:
        feedback_entry = add_feedback(feedback)
        logger.info(f"새로운 피드백이 추가되었습니다: {feedback.text[:50]}...")
        
        # 실시간 학습 상태 확인
        learning_status = get_realtime_learning_status()
        learning_triggered = should_trigger_realtime_learning()
        
        return {
            "message": "피드백이 성공적으로 제출되었습니다.",
            "feedback_id": len(feedback_data),
            "total_feedback_count": len(feedback_data),
            "realtime_learning": {
                "triggered": learning_triggered,
                "status": learning_status,
                "next_learning_threshold": 0
            }
        }
    except Exception as e:
        logger.error(f"피드백 처리 중 오류 발생: {e}")
        raise HTTPException(status_code=500, detail="피드백 처리 중 오류가 발생했습니다.")

@app.get("/learning/status")
async def get_learning_status():
    """실시간 학습 상태를 반환합니다."""
    try:
        status = get_realtime_learning_status()
        learning_triggered = should_trigger_realtime_learning()
        
        return {
            "realtime_learning_enabled": False,
            "current_status": status,
            "will_trigger_learning": learning_triggered,
            "feedback_count": len(feedback_data),
            "next_learning_threshold": 0,
            "learning_conditions": {
                "min_feedback": 3,
                "accuracy_threshold": 0.7,
                "consecutive_wrong_threshold": 3
            }
        }
    except Exception as e:
        logger.error(f"학습 상태 조회 중 오류 발생: {e}")
        raise HTTPException(status_code=500, detail="학습 상태 조회 중 오류가 발생했습니다.")

def get_next_learning_threshold():
    """다음 학습 트리거까지 필요한 피드백 수를 계산합니다."""
    return 0

@app.post("/retrain")
async def retrain_model():
    """피드백 데이터를 사용하여 모델을 재학습합니다."""
    try:
        return {
            "message": "모델 재학습 기능은 현재 비활성화되어 있습니다.",
            "status": "disabled",
            "feedback_used": len(feedback_data)
        }
    except Exception as e:
        logger.error(f"모델 재학습 중 오류 발생: {e}")
        raise HTTPException(status_code=500, detail="모델 재학습 중 오류가 발생했습니다.")

@app.get("/feedback/stats")
async def get_feedback_stats():
    """피드백 통계를 반환합니다."""
    if not feedback_data:
        return {"message": "아직 피드백 데이터가 없습니다."}
    
    correct_count = sum(1 for f in feedback_data if f["is_correct"])
    incorrect_count = len(feedback_data) - correct_count
    
    return {
        "total_feedback": len(feedback_data),
        "correct_predictions": correct_count,
        "incorrect_predictions": incorrect_count,
        "accuracy": correct_count / len(feedback_data) if feedback_data else 0,
        "recent_feedback": feedback_data[-5:] if len(feedback_data) >= 5 else feedback_data
    }

@app.get("/labels")
async def get_labels():
    """사용 가능한 라벨들을 반환합니다."""
    return {
        "total_labels": len(label_mapping),
        "unique_labels": list(set(label_mapping.values())),
        "label_counts": {label: list(label_mapping.values()).count(label) for label in set(label_mapping.values())}
    }

@app.get("/health")
async def health_check():
    """헬스 체크 엔드포인트"""
    return {
        "status": "healthy",
        "model_loaded": False,
        "exact_match_data_loaded": len(label_mapping) > 0,
        "feedback_data_count": len(feedback_data),
        "service_type": "기본 텍스트 분류 서비스 (ML 기능 비활성화)"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
