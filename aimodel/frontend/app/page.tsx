'use client';

import { useState, useEffect } from 'react';
import axios from 'axios';

interface ClassificationResult {
  text: string;
  predicted_label: string;
  confidence: number;
  all_predictions: Array<{
    label: string;
    score: number;
  }>;
}

interface FeedbackData {
  text: string;
  predicted_label: string;
  actual_label: string;
  is_correct: boolean;
  confidence: number;
  feedback_note?: string;
}

export default function Home() {
  const [inputText, setInputText] = useState('');
  const [results, setResults] = useState<ClassificationResult | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [showFeedback, setShowFeedback] = useState(false);
  const [feedbackData, setFeedbackData] = useState<FeedbackData | null>(null);
  const [actualLabel, setActualLabel] = useState('');
  const [feedbackNote, setFeedbackNote] = useState('');
  const [feedbackSubmitted, setFeedbackSubmitted] = useState(false);
  const [learningStatus, setLearningStatus] = useState<any>(null);
  const [showLearningInfo, setShowLearningInfo] = useState(false);

  const handleSubmit = async () => {
    if (!inputText.trim()) return;

    setLoading(true);
    setError('');
    setResults(null);
    setShowFeedback(false);
    setFeedbackSubmitted(false);
    setLearningStatus(null);

    try {
      const response = await axios.post('http://localhost:8000/classify', {
        text: inputText
      });
      setResults(response.data);
      setShowFeedback(true);
      
      // 피드백 데이터 초기화
      setFeedbackData({
        text: inputText,
        predicted_label: response.data.predicted_label,
        actual_label: '',
        is_correct: false,
        confidence: response.data.confidence
      });
    } catch (err: any) {
      setError(err.response?.data?.detail || '분류 중 오류가 발생했습니다.');
    } finally {
      setLoading(false);
    }
  };

  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter') {
      handleSubmit();
    }
  };

  const handleFeedback = async (isCorrect: boolean) => {
    // 정답인 경우에는 실제 라벨 입력이 필요 없음
    if (!isCorrect && !actualLabel.trim()) {
      alert('오답인 경우 실제 라벨을 입력해주세요.');
      return;
    }

    if (!feedbackData) {
      alert('피드백 데이터가 없습니다.');
      return;
    }

    const feedbackPayload: FeedbackData = {
      text: feedbackData.text,
      predicted_label: feedbackData.predicted_label,
      actual_label: isCorrect ? feedbackData.predicted_label : actualLabel,
      is_correct: isCorrect,
      confidence: feedbackData.confidence,
      feedback_note: feedbackNote
    };

    try {
      const response = await axios.post('http://localhost:8000/feedback', feedbackPayload);
      setFeedbackSubmitted(true);
      setFeedbackData(feedbackPayload);
      setLearningStatus(response.data.realtime_learning);
      
      // 실시간 학습이 트리거되면 정보 표시
      if (response.data.realtime_learning.triggered) {
        setShowLearningInfo(true);
      }
    } catch (err: any) {
      alert('피드백 제출 중 오류가 발생했습니다.');
    }
  };

  const handleNewInput = () => {
    setInputText('');
    setResults(null);
    setShowFeedback(false);
    setFeedbackData(null);
    setActualLabel('');
    setFeedbackNote('');
    setFeedbackSubmitted(false);
  };

  const checkLearningStatus = async () => {
    try {
      const response = await axios.get('http://localhost:8000/learning/status');
      setLearningStatus(response.data);
    } catch (err: any) {
      console.error('학습 상태 조회 실패:', err);
    }
  };

  useEffect(() => {
    // 컴포넌트 마운트 시 학습 상태 확인
    checkLearningStatus();
  }, []);

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100 p-8">
      <div className="max-w-4xl mx-auto">
        <h1 className="text-4xl font-bold text-center text-gray-800 mb-8">
          AI 텍스트 분류 시스템
        </h1>
        
        {/* 실시간 학습 안내 */}
        <div className="text-center mb-6">
          <div className="inline-flex items-center px-4 py-2 bg-green-100 text-green-800 text-sm font-medium rounded-lg">
            🚀 실시간 학습 시스템: 오답 시 즉시 자동 학습!
          </div>
        </div>

        <div className="bg-white rounded-lg shadow-lg p-8 mb-8">
          <h2 className="text-2xl font-semibold mb-4 text-gray-700">텍스트 입력</h2>
          <div className="flex gap-4">
            <input
              type="text"
              value={inputText}
              onChange={(e) => setInputText(e.target.value)}
              onKeyPress={handleKeyPress}
              placeholder="분류할 텍스트를 입력하세요..."
              className="flex-1 px-4 py-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
            />
            <button
              onClick={handleSubmit}
              disabled={loading || !inputText.trim()}
              className="px-6 py-3 bg-blue-600 text-white rounded-lg hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
            >
              {loading ? '분류 중...' : '분류하기'}
            </button>
          </div>
        </div>

        {error && (
          <div className="bg-red-100 border border-red-400 text-red-700 px-4 py-3 rounded-lg mb-8">
            {error}
          </div>
        )}

        {results && (
          <div className="bg-white rounded-lg shadow-lg p-8 mb-8">
            <h2 className="text-2xl font-semibold mb-4 text-gray-700">분류 결과</h2>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              <div>
                <h3 className="text-lg font-medium text-gray-600 mb-2">입력 텍스트</h3>
                <p className="text-gray-800 bg-gray-50 p-3 rounded-lg">{results.text}</p>
              </div>
              <div>
                <h3 className="text-lg font-medium text-gray-600 mb-2">예측 결과</h3>
                <div className="bg-green-50 p-3 rounded-lg">
                  <p className="text-green-800 font-semibold">{results.predicted_label}</p>
                  <p className="text-green-600 text-sm">신뢰도: {(results.confidence * 100).toFixed(1)}%</p>
                </div>
              </div>
            </div>

            <div className="mt-6">
              <h3 className="text-lg font-medium text-gray-600 mb-3">상위 3개 예측 점수</h3>
              <div className="space-y-2">
                {results.all_predictions.slice(0, 3).map((pred, index) => (
                  <div key={index} className="flex justify-between items-center bg-gray-50 p-3 rounded-lg">
                    <span className="text-gray-700">{pred.label}</span>
                    <span className="text-gray-600">{(pred.score * 100).toFixed(1)}%</span>
                  </div>
                ))}
              </div>
            </div>
          </div>
        )}

        {showFeedback && !feedbackSubmitted && (
          <div className="bg-white rounded-lg shadow-lg p-8 mb-8">
            <h2 className="text-2xl font-semibold mb-4 text-gray-700">피드백 제공</h2>
            <p className="text-gray-600 mb-4">
              AI 모델의 학습을 위해 예측이 맞았는지 알려주세요.
            </p>
            
            <div className="space-y-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  실제 라벨 *
                </label>
                <input
                  type="text"
                  value={actualLabel}
                  onChange={(e) => setActualLabel(e.target.value)}
                  placeholder="실제 정답 라벨을 입력하세요"
                  className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                />
              </div>
              
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  추가 메모 (선택사항)
                </label>
                <textarea
                  value={feedbackNote}
                  onChange={(e) => setFeedbackNote(e.target.value)}
                  placeholder="추가적인 피드백이나 설명을 입력하세요"
                  rows={3}
                  className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                />
              </div>

              <div className="flex gap-4">
                <button
                  onClick={() => handleFeedback(true)}
                  className="flex-1 px-6 py-3 bg-green-600 text-white rounded-lg hover:bg-green-700 transition-colors"
                >
                  ✅ 정답입니다
                </button>
                <button
                  onClick={() => handleFeedback(false)}
                  disabled={!actualLabel.trim()}
                  className="flex-1 px-6 py-3 bg-red-600 text-white rounded-lg hover:bg-red-700 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
                >
                  ❌ 오답입니다
                </button>
              </div>
            </div>
          </div>
        )}

        {feedbackSubmitted && (
          <div className="bg-white rounded-lg shadow-lg p-8 mb-8">
            <h2 className="text-2xl font-semibold mb-4 text-gray-700">피드백 제출 완료</h2>
            <div className="bg-green-50 p-4 rounded-lg mb-4">
              <p className="text-green-800">
                피드백이 성공적으로 제출되었습니다! AI 모델이 이 정보를 바탕으로 학습합니다.
              </p>
            </div>
            
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mb-4">
              <div>
                <h3 className="text-sm font-medium text-gray-600">입력 텍스트</h3>
                <p className="text-gray-800">{feedbackData?.text}</p>
              </div>
              <div>
                <h3 className="text-sm font-medium text-gray-600">예측 라벨</h3>
                <p className="text-gray-800">{feedbackData?.predicted_label}</p>
              </div>
              <div>
                <h3 className="text-sm font-medium text-gray-600">실제 라벨</h3>
                <p className="text-gray-800">{feedbackData?.actual_label}</p>
              </div>
              <div>
                <h3 className="text-sm font-medium text-gray-600">정답 여부</h3>
                <p className={`font-semibold ${feedbackData?.is_correct ? 'text-green-600' : 'text-red-600'}`}>
                  {feedbackData?.is_correct ? '정답' : '오답'}
                </p>
              </div>
            </div>

            <button
              onClick={handleNewInput}
              className="px-6 py-3 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors"
            >
              새로운 텍스트 입력하기
            </button>
          </div>
        )}

        {showLearningInfo && (
          <div className="bg-white rounded-lg shadow-lg p-8 mb-8">
            <h2 className="text-2xl font-semibold mb-4 text-gray-700">🚀 실시간 학습 시작!</h2>
            <div className="bg-blue-50 p-4 rounded-lg mb-4">
              <p className="text-blue-800 font-medium">
                AI 모델이 새로운 피드백을 바탕으로 실시간 학습을 시작했습니다!
              </p>
            </div>
            
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mb-4">
              <div>
                <h3 className="text-sm font-medium text-gray-600">학습 트리거 조건</h3>
                <p className="text-gray-800">
                  {learningStatus?.triggered ? '✅ 충족됨' : '⏳ 대기 중'}
                </p>
              </div>
              <div>
                <h3 className="text-sm font-medium text-gray-600">다음 학습까지</h3>
                <p className="text-gray-800">
                  {learningStatus?.next_learning_threshold || 0}개 피드백 필요
                </p>
              </div>
            </div>

            <div className="bg-green-50 p-3 rounded-lg">
              <p className="text-green-700 text-sm">
                💡 <strong>실시간 학습 특징:</strong> 피드백을 제공할 때마다 AI 모델이 자동으로 개선됩니다.
                오답 피드백에는 더 높은 가중치를 부여하여 빠르게 학습합니다.
              </p>
            </div>
          </div>
        )}

        {/* 실시간 학습 상태 표시 */}
        {learningStatus && (
          <div className="bg-white rounded-lg shadow-lg p-8 mb-8">
            <h2 className="text-2xl font-semibold mb-4 text-gray-700">📊 실시간 학습 현황</h2>
            
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6 mb-6">
              <div className="bg-blue-50 p-4 rounded-lg">
                <h3 className="text-lg font-medium text-blue-800 mb-2">총 피드백</h3>
                <p className="text-2xl font-bold text-blue-600">{learningStatus.feedback_count}</p>
              </div>
              
              <div className="bg-green-50 p-4 rounded-lg">
                <h3 className="text-lg font-medium text-green-800 mb-2">학습 상태</h3>
                <p className="text-2xl font-bold text-green-600">
                  {learningStatus.will_trigger_learning ? '🔄 학습 중' : '✅ 대기 중'}
                </p>
              </div>
            </div>

            <div className="bg-blue-50 p-4 rounded-lg">
              <h3 className="text-sm font-medium text-blue-700 mb-2">💡 실시간 학습 특징</h3>
              <ul className="text-blue-600 text-sm space-y-1">
                <li>• 오답 피드백 시 즉시 자동 학습</li>
                <li>• 가중치: 최근 피드백 1.2배, 오답 피드백 1.3배</li>
                <li>• 빠른 학습: 1 에포크, 상위 5개 예측</li>
                <li>• 백그라운드에서 자동 진행</li>
              </ul>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
