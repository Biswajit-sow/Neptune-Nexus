@echo off
REM ============================================================
REM NetGuard ML - Windows Setup Script
REM ============================================================
REM This script automates environment setup for Windows

echo.
echo ========================================
echo NetGuard ML - Setup Script (Windows)
echo ========================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Python is not installed or not in PATH
    echo Please download Python 3.8+ from https://www.python.org/downloads/
    echo Make sure to check "Add Python to PATH" during installation
    pause
    exit /b 1
)

echo [OK] Python is installed
python --version
echo.

REM Create virtual environment
echo [STEP 1] Creating virtual environment...
if exist venv (
    echo Virtual environment already exists. Skipping creation.
) else (
    python -m venv venv
    if %errorlevel% neq 0 (
        echo [ERROR] Failed to create virtual environment
        pause
        exit /b 1
    )
    echo [OK] Virtual environment created
)
echo.

REM Activate virtual environment
echo [STEP 2] Activating virtual environment...
call venv\Scripts\activate.bat
if %errorlevel% neq 0 (
    echo [ERROR] Failed to activate virtual environment
    pause
    exit /b 1
)
echo [OK] Virtual environment activated
echo.

REM Upgrade pip
echo [STEP 3] Upgrading pip...
python -m pip install --upgrade pip
if %errorlevel% neq 0 (
    echo [WARNING] Failed to upgrade pip (non-critical)
)
echo.

REM Install dependencies
echo [STEP 4] Installing dependencies...
if exist requirements.txt (
    pip install -r requirements.txt
    if %errorlevel% neq 0 (
        echo [ERROR] Failed to install dependencies from requirements.txt
        pause
        exit /b 1
    )
) else (
    echo requirements.txt not found. Installing manually...
    pip install flask numpy scikit-learn pandas
    if %errorlevel% neq 0 (
        echo [ERROR] Failed to install dependencies
        pause
        exit /b 1
    )
)
echo [OK] Dependencies installed
echo.

REM Create models directory if not exists
echo [STEP 5] Checking models directory...
if not exist models (
    mkdir models
    echo [WARNING] Created models directory. Please add model files (isolation_forest_v2.pkl, model_metadata.json)
) else (
    echo [OK] Models directory exists
)
echo.

REM Create scripts directory if not exists
echo [STEP 6] Checking scripts directory...
if not exist scripts (
    mkdir scripts
    echo [WARNING] Created scripts directory
) else (
    echo [OK] Scripts directory exists
)
echo.

REM Verify Flask can be imported
echo [STEP 7] Verifying Flask installation...
python -c "import flask; print('Flask version:', flask.__version__)" >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Flask import failed
    pause
    exit /b 1
)
echo [OK] Flask verified
echo.

REM Summary
echo ========================================
echo Setup Complete!
echo ========================================
echo.
echo Next steps:
echo   1. Verify model files in models/ directory
echo   2. Run: scripts\run_api.bat
echo   3. Test: python scripts\test_api.py
echo.
echo For help: See README.md
echo.
pause