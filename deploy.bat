@echo off
REM MindEase Deployment Script for Windows

echo 🚀 MindEase Deployment Script
echo =============================

REM Check if Docker is installed
docker --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Docker is not installed. Please install Docker Desktop first.
    pause
    exit /b 1
)

docker-compose --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Docker Compose is not installed. Please install Docker Compose first.
    pause
    exit /b 1
)

echo ✅ Docker and Docker Compose are installed

REM Setup environment file
if not exist .env (
    echo ℹ️ Creating .env file from template...
    copy .env.example .env
    echo ✅ .env file created
    echo ⚠️ Please edit .env file with your preferred settings
    echo Key settings to review:
    echo   - SECRET_KEY (change from default)
    echo   - OLLAMA_MODEL (choose your preferred AI model)
    echo   - Ports (if you need different ports)
    echo.
    set /p edit_env="Do you want to edit .env now? (y/n): "
    if /i "%edit_env%"=="y" (
        notepad .env
    )
) else (
    echo ✅ .env file already exists
)

REM Handle command line arguments
set command=%1
if "%command%"=="" set command=deploy

if "%command%"=="deploy" (
    goto deploy
) else if "%command%"=="update" (
    goto update
) else if "%command%"=="stop" (
    goto stop
) else if "%command%"=="start" (
    goto start
) else if "%command%"=="logs" (
    goto logs
) else if "%command%"=="status" (
    goto status
) else if "%command%"=="help" (
    goto help
) else (
    echo ❌ Unknown command: %command%
    echo Use '%0 help' for usage information
    pause
    exit /b 1
)

:deploy
echo ℹ️ Starting MindEase deployment...
echo ℹ️ Building and starting services...
docker-compose up -d --build
if errorlevel 1 (
    echo ❌ Deployment failed
    pause
    exit /b 1
)
echo ✅ Services started!

echo ℹ️ Waiting for services to be ready...
timeout /t 15 /nobreak >nul

goto show_info

:update
echo ℹ️ Updating MindEase deployment...
echo ℹ️ Rebuilding services...
docker-compose down
docker-compose up -d --build
if errorlevel 1 (
    echo ❌ Update failed
    pause
    exit /b 1
)
echo ✅ Update complete!
goto show_info

:stop
echo ℹ️ Stopping MindEase services...
docker-compose down
echo ✅ Services stopped
pause
exit /b 0

:start
echo ℹ️ Starting MindEase services...
docker-compose up -d
goto show_info

:logs
docker-compose logs -f
exit /b 0

:status
docker-compose ps
echo.
echo ℹ️ Checking service health...
curl -f http://localhost:8000/health >nul 2>&1
if errorlevel 1 (
    echo ⚠️ Backend health check failed
) else (
    echo ✅ Backend is healthy!
)
pause
exit /b 0

:show_info
echo.
echo 🎉 MindEase Deployment Complete!
echo ================================
echo.
echo 📱 Frontend:    http://localhost:3000
echo 🔧 API Docs:    http://localhost:8000/docs
echo ❤️ Health:      http://localhost:8000/health
echo 🤖 Ollama:      http://localhost:11434
echo.
echo 📊 Useful Commands:
echo   View logs:           deploy.bat logs
echo   Check status:        deploy.bat status
echo   Stop services:       deploy.bat stop
echo   Restart services:    deploy.bat start
echo   Update deployment:   deploy.bat update
echo.
echo 🔍 Troubleshooting:
echo   Backend logs:        docker-compose logs mindease-app
echo   Ollama logs:         docker-compose logs ollama
echo   Model status:        docker-compose exec ollama ollama list
echo.
pause
exit /b 0

:help
echo MindEase Deployment Script for Windows
echo.
echo Usage: %0 [command]
echo.
echo Commands:
echo   deploy    Deploy MindEase (default)
echo   update    Update existing deployment
echo   start     Start services
echo   stop      Stop services
echo   logs      View logs
echo   status    Check service status
echo   help      Show this help
echo.
pause
exit /b 0
