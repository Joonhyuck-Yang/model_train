#!/usr/bin/env python3
"""
AI Text Classification Service API 테스트 스크립트
"""

import requests
import json
import time

# API 기본 URL
BASE_URL = "http://localhost:8000"

def test_health():
    """헬스 체크 테스트"""
    print("🔍 헬스 체크 테스트...")
    try:
        response = requests.get(f"{BASE_URL}/health")
        if response.status_code == 200:
            data = response.json()
            print(f"✅ 서비스 상태: {data['status']}")
            print(f"   모델 로드됨: {data['model_loaded']}")
            print(f"   학습 데이터 로드됨: {data['training_data_loaded']}")
        else:
            print(f"❌ 헬스 체크 실패: {response.status_code}")
    except Exception as e:
        print(f"❌ 연결 오류: {e}")

def test_labels():
    """라벨 정보 테스트"""
    print("\n🏷️ 라벨 정보 테스트...")
    try:
        response = requests.get(f"{BASE_URL}/labels")
        if response.status_code == 200:
            data = response.json()
            print(f"✅ 총 라벨 수: {data['total_labels']}")
            print(f"   고유 라벨: {data['unique_labels']}")
            print(f"   라벨별 개수: {data['label_counts']}")
        else:
            print(f"❌ 라벨 정보 조회 실패: {response.status_code}")
    except Exception as e:
        print(f"❌ 연결 오류: {e}")

def test_classification(text):
    """텍스트 분류 테스트"""
    print(f"\n📝 텍스트 분류 테스트: '{text}'")
    try:
        response = requests.post(
            f"{BASE_URL}/classify",
            json={"text": text},
            headers={"Content-Type": "application/json"}
        )
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ 예측 라벨: {data['predicted_label']}")
            print(f"   신뢰도: {data['confidence']:.2%}")
            print(f"   입력 텍스트: {data['text']}")
            
            print("   전체 예측 결과:")
            for i, pred in enumerate(data['all_predictions']):
                marker = "🥇" if i == 0 else "  "
                print(f"     {marker} {pred['label']}: {pred['score']:.2%}")
        else:
            print(f"❌ 분류 실패: {response.status_code}")
            print(f"   오류: {response.text}")
    except Exception as e:
        print(f"❌ 연결 오류: {e}")

def main():
    """메인 테스트 함수"""
    print("🚀 AI Text Classification Service API 테스트 시작")
    print("=" * 50)
    
    # 서버가 실행 중인지 확인
    print("서버 연결 확인 중...")
    try:
        response = requests.get(f"{BASE_URL}/", timeout=5)
        if response.status_code == 200:
            print("✅ 서버에 연결되었습니다!")
        else:
            print(f"❌ 서버 응답 오류: {response.status_code}")
            return
    except Exception as e:
        print(f"❌ 서버에 연결할 수 없습니다: {e}")
        print("백엔드 서버가 실행 중인지 확인해주세요.")
        return
    
    # 테스트 실행
    test_health()
    test_labels()
    
    # 다양한 텍스트로 분류 테스트
    test_texts = [
        "안녕하세요",
        "환경 보호에 대한 내용입니다",
        "기술 개발 관련 정보",
        "경제 성장과 지속가능성"
    ]
    
    for text in test_texts:
        test_classification(text)
        time.sleep(1)  # API 호출 간격
    
    print("\n" + "=" * 50)
    print("🎉 테스트 완료!")

if __name__ == "__main__":
    main()
