@echo off
echo ========================================
echo Indian Law AI Chatbot Setup
echo ========================================
echo.

echo Step 1: Installing Python dependencies...
pip install -r requirements.txt
echo.

echo Step 2: Setup complete!
echo.
echo ========================================
echo IMPORTANT: Configure your API key
echo ========================================
echo.
echo 1. Get your free Gemini API key from:
echo    https://makersuite.google.com/app/apikey
echo.
echo 2. Create a .env file and add:
echo    GEMINI_API_KEY=your_api_key_here
echo.
echo 3. Run the application:
echo    python main.py
echo.
echo 4. Open browser at:
echo    http://localhost:5000
echo.
echo Default Login: admin / lawai123
echo ========================================
pause

