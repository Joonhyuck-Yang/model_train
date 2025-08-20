#!/usr/bin/env python3
"""
XLM-RoBERTa 모델을 JSONL 데이터로 Fine-tuning하는 스크립트
"""

import json
import torch
from torch.utils.data import Dataset, DataLoader
from transformers import (
    AutoTokenizer, 
    AutoModelForSequenceClassification,
    TrainingArguments, 
    Trainer,
    EarlyStoppingCallback
)
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, classification_report
import numpy as np
import logging
from typing import List, Dict, Any
import os

# 로깅 설정
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class TextClassificationDataset(Dataset):
    """텍스트 분류를 위한 커스텀 데이터셋"""
    
    def __init__(self, texts: List[str], labels: List[str], tokenizer, max_length: int = 128):
        self.texts = texts
        self.labels = labels
        self.tokenizer = tokenizer
        self.max_length = max_length
        
        # 라벨을 숫자로 인코딩
        self.label2id = {label: idx for idx, label in enumerate(sorted(set(labels)))}
        self.id2label = {idx: label for label, idx in self.label2id.items()}
        
        # 라벨을 숫자로 변환
        self.label_ids = [self.label2id[label] for label in labels]
        
    def __len__(self):
        return len(self.texts)
    
    def __getitem__(self, idx):
        text = str(self.texts[idx])
        label = self.label_ids[idx]
        
        # 토크나이징
        encoding = self.tokenizer(
            text,
            truncation=True,
            padding='max_length',
            max_length=self.max_length,
            return_tensors='pt'
        )
        
        return {
            'input_ids': encoding['input_ids'].flatten(),
            'attention_mask': encoding['attention_mask'].flatten(),
            'labels': torch.tensor(label, dtype=torch.long)
        }

def load_training_data(file_path: str) -> tuple[List[str], List[str]]:
    """JSONL 파일에서 학습 데이터를 로드합니다."""
    texts = []
    labels = []
    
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
                                texts.append(data[key].strip())
                                labels.append(label)
                except json.JSONDecodeError as e:
                    logger.warning(f"Line {line_num}: JSON 파싱 오류 - {e}")
                    continue
                    
    except FileNotFoundError:
        logger.error(f"파일을 찾을 수 없습니다: {file_path}")
        return [], []
    except Exception as e:
        logger.error(f"파일 로드 중 오류 발생: {e}")
        return [], []
    
    logger.info(f"총 {len(texts)}개의 입력-라벨 쌍을 로드했습니다.")
    logger.info(f"고유 라벨: {sorted(set(labels))}")
    
    return texts, labels

def train_model(
    texts: List[str], 
    labels: List[str], 
    model_name: str = "xlm-roberta-base",
    output_dir: str = "./trained_model",
    num_epochs: int = 3,
    batch_size: int = 16,
    learning_rate: float = 2e-5
):
    """모델을 학습시킵니다."""
    
    # GPU 사용 가능 여부 확인
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    logger.info(f"사용 중인 디바이스: {device}")
    
    # 토크나이저와 모델 로드
    logger.info(f"{model_name} 모델을 로딩 중...")
    tokenizer = AutoTokenizer.from_pretrained(model_name)
    
    # 라벨 수 계산
    unique_labels = sorted(set(labels))
    num_labels = len(unique_labels)
    logger.info(f"라벨 수: {num_labels}")
    logger.info(f"라벨들: {unique_labels}")
    
    # 모델 초기화
    model = AutoModelForSequenceClassification.from_pretrained(
        model_name,
        num_labels=num_labels,
        id2label={i: label for i, label in enumerate(unique_labels)},
        label2id={label: i for i, label in enumerate(unique_labels)}
    )
    
    # 데이터셋 분할 (훈련/검증)
    train_texts, val_texts, train_labels, val_labels = train_test_split(
        texts, labels, test_size=0.2, random_state=42, stratify=labels
    )
    
    logger.info(f"훈련 데이터: {len(train_texts)}개")
    logger.info(f"검증 데이터: {len(val_texts)}개")
    
    # 데이터셋 생성
    train_dataset = TextClassificationDataset(train_texts, train_labels, tokenizer)
    val_dataset = TextClassificationDataset(val_texts, val_labels, tokenizer)
    
    # 학습 설정
    training_args = TrainingArguments(
        output_dir=output_dir,
        num_train_epochs=num_epochs,
        per_device_train_batch_size=batch_size,
        per_device_eval_batch_size=batch_size,
        warmup_steps=500,
        weight_decay=0.01,
        logging_dir=f"{output_dir}/logs",
        logging_steps=10,
        eval_strategy="steps",
        eval_steps=100,
        save_steps=100,
        load_best_model_at_end=True,
        metric_for_best_model="eval_loss",
        greater_is_better=False,
        learning_rate=learning_rate,
        save_total_limit=3,
        remove_unused_columns=False,
    )
    
    # Trainer 초기화
    trainer = Trainer(
        model=model,
        args=training_args,
        train_dataset=train_dataset,
        eval_dataset=val_dataset,
        tokenizer=tokenizer,
        callbacks=[EarlyStoppingCallback(early_stopping_patience=3)]
    )
    
    # 모델 학습
    logger.info("모델 학습을 시작합니다...")
    trainer.train()
    
    # 최종 평가
    logger.info("모델 평가 중...")
    eval_results = trainer.evaluate()
    logger.info(f"최종 검증 손실: {eval_results['eval_loss']:.4f}")
    
    # 모델과 토크나이저 저장
    logger.info(f"모델을 {output_dir}에 저장 중...")
    trainer.save_model()
    tokenizer.save_pretrained(output_dir)
    
    # 라벨 매핑 저장
    label_mapping = {
        'label2id': {label: idx for idx, label in enumerate(unique_labels)},
        'id2label': {idx: label for idx, label in enumerate(unique_labels)}
    }
    
    with open(f"{output_dir}/label_mapping.json", 'w', encoding='utf-8') as f:
        json.dump(label_mapping, f, ensure_ascii=False, indent=2)
    
    logger.info("모델 학습이 완료되었습니다!")
    return model, tokenizer, label_mapping

def main():
    """메인 함수"""
    # 학습 데이터 파일 경로
    training_data_path = r"C:\Users\bitcamp\OneDrive\바탕 화면\LCA proj\AI service\학습용 데이터\tableConvert.com_6aomyt.jsonl"
    
    # 출력 디렉토리
    output_dir = "./trained_model"
    
    # 학습 데이터 로드
    logger.info("학습 데이터를 로딩 중...")
    texts, labels = load_training_data(training_data_path)
    
    if not texts:
        logger.error("학습 데이터를 로드할 수 없습니다.")
        return
    
    # 모델 학습
    try:
        model, tokenizer, label_mapping = train_model(
            texts=texts,
            labels=labels,
            num_epochs=3,
            batch_size=16,
            learning_rate=2e-5
        )
        
        logger.info("🎉 모델 학습이 성공적으로 완료되었습니다!")
        logger.info(f"학습된 모델 위치: {output_dir}")
        
    except Exception as e:
        logger.error(f"모델 학습 중 오류 발생: {e}")
        raise

if __name__ == "__main__":
    main()
