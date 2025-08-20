@echo off
echo AI Text Classification Service Frontend 시작 중...
echo.

cd /d "%~dp0frontend"

echo Node.js 의존성 설치 중...
if exist node_modules (
    echo 의존성이 이미 설치되어 있습니다.
) else (
    npm install
    echo 의존성 설치가 완료되었습니다.
)

echo.
echo 프론트엔드 개발 서버를 시작합니다...
echo 서버는 http://localhost:3000 에서 실행됩니다.
echo.
echo 중지하려면 Ctrl+C를 누르세요.
echo.

npm run dev

pause
