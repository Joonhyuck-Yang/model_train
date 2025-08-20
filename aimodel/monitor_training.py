#!/usr/bin/env python3
"""
모델 학습 진행 상황을 모니터링하는 스크립트
"""

import os
import json
import time
from datetime import datetime

def check_training_progress():
    """학습 진행 상황을 확인합니다."""
    
    trained_model_path = "./service/trained_model"
    
    print("🔍 모델 학습 진행 상황 확인 중...")
    print("=" * 50)
    
    # 학습된 모델 폴더 확인
    if os.path.exists(trained_model_path):
        print(f"✅ 학습 모델 폴더 존재: {trained_model_path}")
        
        # 모델 파일들 확인
        model_files = [
            "pytorch_model.bin",
            "config.json", 
            "tokenizer.json",
            "label_mapping.json"
        ]
        
        for file_name in model_files:
            file_path = os.path.join(trained_model_path, file_name)
            if os.path.exists(file_path):
                file_size = os.path.getsize(file_path)
                file_size_mb = file_size / (1024 * 1024)
                print(f"✅ {file_name}: {file_size_mb:.1f} MB")
            else:
                print(f"❌ {file_name}: 없음")
        
        # 로그 파일 확인
        logs_path = os.path.join(trained_model_path, "logs")
        if os.path.exists(logs_path):
            log_files = [f for f in os.listdir(logs_path) if f.endswith('.json')]
            if log_files:
                print(f"📊 학습 로그 파일: {len(log_files)}개")
                
                # 최신 로그 파일 확인
                latest_log = max(log_files, key=lambda x: os.path.getctime(os.path.join(logs_path, x)))
                latest_log_path = os.path.join(logs_path, latest_log)
                
                try:
                    with open(latest_log_path, 'r') as f:
                        log_data = json.load(f)
                    
                    if 'eval_loss' in log_data:
                        print(f"📈 최신 검증 손실: {log_data['eval_loss']:.4f}")
                    if 'eval_accuracy' in log_data:
                        print(f"🎯 최신 정확도: {log_data['eval_accuracy']:.4f}")
                        
                except Exception as e:
                    print(f"⚠️ 로그 파일 읽기 오류: {e}")
            else:
                print("📊 학습 로그 파일: 없음")
        else:
            print("📊 학습 로그 폴더: 없음")
            
    else:
        print(f"❌ 학습 모델 폴더가 없습니다: {trained_model_path}")
        print("💡 모델 학습을 먼저 실행해주세요!")
        return False
    
    # 라벨 매핑 정보 확인
    label_mapping_file = os.path.join(trained_model_path, "label_mapping.json")
    if os.path.exists(label_mapping_file):
        try:
            with open(label_mapping_file, 'r', encoding='utf-8') as f:
                label_data = json.load(f)
            
            print(f"\n🏷️ 학습된 라벨 정보:")
            print(f"   총 라벨 수: {len(label_data['id2label'])}")
            print(f"   라벨들: {list(label_data['id2label'].values())}")
            
        except Exception as e:
            print(f"⚠️ 라벨 매핑 파일 읽기 오류: {e}")
    
    print("\n" + "=" * 50)
    return True

def check_training_data():
    """학습 데이터 파일을 확인합니다."""
    
    training_data_path = r"C:\Users\bitcamp\OneDrive\바탕 화면\LCA proj\AI service\학습용 데이터\tableConvert.com_6aomyt.jsonl"
    
    print("📁 학습 데이터 파일 확인 중...")
    print("=" * 30)
    
    if os.path.exists(training_data_path):
        file_size = os.path.getsize(training_data_path)
        file_size_mb = file_size / (1024 * 1024)
        
        print(f"✅ 학습 데이터 파일 존재: {training_data_path}")
        print(f"📏 파일 크기: {file_size_mb:.1f} MB")
        
        # 파일 내용 샘플 확인
        try:
            with open(training_data_path, 'r', encoding='utf-8') as f:
                lines = f.readlines()
                
            print(f"📊 총 라인 수: {len(lines)}")
            
            # 처음 몇 줄 확인
            print("\n📝 파일 내용 샘플:")
            for i, line in enumerate(lines[:3]):
                try:
                    data = json.loads(line.strip())
                    print(f"   라인 {i+1}: {data}")
                except:
                    print(f"   라인 {i+1}: JSON 파싱 오류")
                    
        except Exception as e:
            print(f"⚠️ 파일 읽기 오류: {e}")
            
    else:
        print(f"❌ 학습 데이터 파일을 찾을 수 없습니다: {training_data_path}")
        return False
    
    print("=" * 30)
    return True

def main():
    """메인 함수"""
    print("🚀 AI Text Classification Model Training Monitor")
    print("=" * 60)
    
    # 학습 데이터 확인
    if not check_training_data():
        print("\n❌ 학습 데이터 파일이 없습니다. 먼저 데이터 파일을 준비해주세요.")
        return
    
    print()
    
    # 학습 진행 상황 확인
    if check_training_progress():
        print("\n🎉 모델 학습이 완료되었습니다!")
        print("💡 이제 start_backend.bat을 실행하여 학습된 모델을 사용할 수 있습니다.")
    else:
        print("\n⏳ 모델 학습이 아직 완료되지 않았습니다.")
        print("💡 train_model.bat을 실행하여 모델을 학습시켜주세요.")

if __name__ == "__main__":
    main()
