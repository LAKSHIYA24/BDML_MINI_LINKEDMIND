@echo off
echo 🧠 LinkedMind - No ML Dependencies
echo ===================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python is not installed or not in PATH!
    echo Please install Python 3.8 or higher from https://python.org
    pause
    exit /b 1
)

echo ✅ Python found!
echo.

REM Install only basic packages
echo 📦 Installing basic packages (no scikit-learn)...
pip install flask pandas nltk
if errorlevel 1 (
    echo ⚠️  Some packages failed, but continuing...
)

echo.
echo 🚀 Starting LinkedMind...
echo ========================================
echo 🌐 Application will be available at: http://localhost:5000
echo 📱 Open your browser and navigate to the URL above
echo 🛑 Press Ctrl+C to stop the server
echo ========================================
echo.

REM Start the application
python run_no_sklearn.py

pause
