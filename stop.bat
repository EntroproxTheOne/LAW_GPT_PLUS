@echo off
echo ========================================
echo Stopping Indian Law AI Chatbot
echo ========================================
echo.

REM Kill any process running on port 5000
for /f "tokens=5" %%a in ('netstat -aon ^| findstr :5000 ^| findstr LISTENING') do (
    echo Killing server process (PID: %%a)
    taskkill /F /PID %%a
    echo Server stopped successfully!
    goto :done
)

echo No server found running on port 5000
:done
echo.
pause

