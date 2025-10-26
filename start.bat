@echo off
echo ========================================
echo Indian Law AI Chatbot
echo ========================================
echo.
echo Checking for existing server...
echo.

REM Kill any process running on port 5000
for /f "tokens=5" %%a in ('netstat -aon ^| findstr :5000 ^| findstr LISTENING') do (
    echo Stopping existing server (PID: %%a)
    taskkill /F /PID %%a >nul 2>&1
)

echo Starting server on http://localhost:5000
echo Press Ctrl+C to stop the server
echo.
python main.py

