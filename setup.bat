@echo off
REM MindEase Setup Script for Windows

echo 🧠 MindEase Setup Script
echo ==========================

REM Check Python version
python --version >nul 2>&1
if %errorlevel% equ 0 (
    echo ✅ Python found
) else (
    echo ❌ Python 3.9+ required. Please install Python first.
    pause
    exit /b 1
)

REM Check Node.js version
node --version >nul 2>&1
if %errorlevel% equ 0 (
    echo ✅ Node.js found
) else (
    echo ❌ Node.js 16+ required. Please install Node.js first.
    pause
    exit /b 1
)

echo.
echo Setting up Backend...
echo =====================

REM Backend setup
cd backend

REM Create virtual environment
echo Creating Python virtual environment...
python -m venv venv

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate.bat

REM Install Python dependencies
echo Installing Python dependencies...
python -m pip install --upgrade pip
pip install -r requirements.txt

REM Copy environment file
if not exist .env (
    echo Creating .env file...
    copy .env.example .env
    echo ⚠️  Please edit backend\.env file with your configurations
)

cd ..

echo.
echo Setting up Frontend...
echo ======================

REM Frontend setup
cd frontend

REM Install Node.js dependencies
echo Installing Node.js dependencies...
npm install

REM Create environment file
if not exist .env (
    echo Creating frontend .env file...
    echo REACT_APP_API_URL=http://localhost:8000 > .env
)

cd ..

echo.
echo 🎉 Setup Complete!
echo ==================
echo.
echo To start the application:
echo.
echo 1. Start Backend (Command Prompt 1):
echo    cd backend
echo    venv\Scripts\activate
echo    python main.py
echo.
echo 2. Start Frontend (Command Prompt 2):
echo    cd frontend
echo    npm start
echo.
echo 3. Open your browser:
echo    http://localhost:3000
echo.
echo 📖 Read README.md for detailed instructions
echo.
pause
