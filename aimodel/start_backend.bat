@echo off
echo AI Text Classification Service Backend 시작 중...
echo.

cd /d "%~dp0service"

echo Python 가상환경 활성화 중...
if exist venv\Scripts\activate.bat (
    call venv\Scripts\activate.bat
    echo 가상환경이 활성화되었습니다.
) else (
    echo 가상환경이 없습니다. 새로 생성합니다...
    python -m venv venv
    call venv\Scripts\activate.bat
    echo 가상환경이 생성되고 활성화되었습니다.
)

echo 의존성 설치 중...
pip install -r requirements.txt

echo.
echo 백엔드 서버를 시작합니다...
echo 서버는 http://localhost:8000 에서 실행됩니다.
echo.
echo 중지하려면 Ctrl+C를 누르세요.
echo.

python main.py

pause
