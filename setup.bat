@echo off
cd /d "%~dp0"

echo [1/3] Creating virtual environment...
if not exist ".venv" (
    python -m venv .venv
    if errorlevel 1 (
        echo Python not found. Please install Python 3.12 from python.org
        pause
        exit /b 1
    )
)

echo [2/3] Installing libraries, this may take a few minutes...
call ".venv\Scripts\activate.bat"
python -m pip install --upgrade pip
pip install -r requirements.txt
if errorlevel 1 (
    echo Installation failed. Check your internet connection and try again.
    pause
    exit /b 1
)

echo [3/3] Preparing .env file...
if not exist ".env" (
    copy ".env.example" ".env" >nul
    echo .env file created. Open it and add your API key.
) else (
    echo .env already exists.
)

echo.
echo Setup complete! Put your API key in .env, then run start_app.bat
pause