"""
AI 모델 서비스 설정 파일
"""

import os
from typing import List

# 외부 모델 경로 설정
EXTERNAL_MODEL_PATHS = [
    "./trained_model",  # 기본 학습 모델
    "./realtime_model",  # 실시간 학습 모델  
    "./retrained_model", # 재학습 모델
    r"C:\Users\bitcamp\OneDrive\바탕 화면\LCA proj\AI service\학습된 모델",  # 예시 외부 경로
]

# 환경변수에서 추가 경로 읽기
if os.getenv("EXTERNAL_MODEL_PATH"):
    EXTERNAL_MODEL_PATHS.append(os.getenv("EXTERNAL_MODEL_PATH"))

# 모델 우선순위 (높은 우선순위가 먼저 로드됨)
MODEL_PRIORITY = [
    "trained_model",      # 1순위: 기본 학습 모델
    "realtime_model",     # 2순위: 실시간 학습 모델
    "retrained_model",    # 3순위: 재학습 모델
    "external"            # 4순위: 외부 모델
]

# 덮어쓰기 설정
OVERWRITE_MODELS = True

# 모델 파일 확장자
MODEL_EXTENSIONS = [
    "pytorch_model.bin",
    "model.safetensors",
    "config.json"
]

def get_model_paths() -> List[str]:
    """사용 가능한 모델 경로들을 우선순위 순으로 반환합니다."""
    available_paths = []
    
    for path in EXTERNAL_MODEL_PATHS:
        if path and os.path.exists(path):
            # 모델 파일 존재 여부 확인
            has_model_files = any(
                os.path.exists(os.path.join(path, ext)) 
                for ext in MODEL_EXTENSIONS
            )
            if has_model_files:
                available_paths.append(path)
    
    return available_paths

def get_best_model_path() -> str:
    """가장 우선순위가 높은 모델 경로를 반환합니다."""
    available_paths = get_model_paths()
    if available_paths:
        return available_paths[0]
    return ""

def is_model_available(path: str) -> bool:
    """지정된 경로에 모델이 있는지 확인합니다."""
    if not path or not os.path.exists(path):
        return False
    
    return any(
        os.path.exists(os.path.join(path, ext)) 
        for ext in MODEL_EXTENSIONS
    )
