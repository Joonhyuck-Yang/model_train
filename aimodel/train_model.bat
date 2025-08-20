@echo off
echo 🚀 AI Text Classification Model Training 시작!
echo.

cd /d "%~dp0service"

echo Python 가상환경 활성화 중...
if exist venv\Scripts\activate.bat (
    call venv\Scripts\activate.bat
    echo ✅ 가상환경이 활성화되었습니다.
) else (
    echo 🔧 가상환경이 없습니다. 새로 생성합니다...
    python -m venv venv
    call venv\Scripts\activate.bat
    echo ✅ 가상환경이 생성되고 활성화되었습니다.
)

echo.
echo 📦 필요한 패키지들을 설치 중...
pip install -r requirements.txt

echo.
echo 🎯 모델 학습을 시작합니다!
echo 📍 학습 데이터: C:\Users\bitcamp\OneDrive\바탕 화면\LCA proj\AI service\학습용 데이터\tableConvert.com_6aomyt.jsonl
echo 📍 출력 디렉토리: ./trained_model
echo.
echo ⚠️  주의: 이 과정은 시간이 오래 걸릴 수 있습니다 (GPU 사용 시 빠름, CPU 사용 시 느림)
echo.

python train_model.py

echo.
echo 🎉 학습이 완료되었습니다!
echo 📁 학습된 모델은 ./trained_model 폴더에 저장되었습니다.
echo.

pause
