@echo off
REM VWAP Scalping Strategy - Run Script
REM This batch file runs the VWAP Scalping Strategy backtest

echo ========================================
echo VWAP Scalping Strategy
echo ========================================
echo.

REM Check if Python is available
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.7 or higher
    pause
    exit /b 1
)

REM Check if virtual environment exists
if exist ".venv\Scripts\activate.bat" (
    echo Activating virtual environment...
    call .venv\Scripts\activate.bat
) else (
    echo WARNING: Virtual environment not found
    echo Running with system Python...
    echo.
)

REM Check if main.py exists
if not exist "main.py" (
    echo ERROR: main.py not found in current directory
    pause
    exit /b 1
)

REM Check if CSV file exists
if not exist "EURUSD_Candlestick_5_M_Data.csv" (
    echo WARNING: EURUSD_Candlestick_5_M_Data.csv not found
    echo Please ensure the CSV file is in the current directory
    echo.
)

echo Starting backtest...
echo.

REM Run the Python script
python main.py

REM Check if script ran successfully
if errorlevel 1 (
    echo.
    echo ERROR: Script execution failed
    pause
    exit /b 1
)

echo.
echo ========================================
echo Backtest completed successfully!
echo ========================================
echo.
echo Output files created:
echo   - backtest_statistics.csv
echo   - backtest_statistics.json
echo   - backtest_statistics.txt
echo   - backtest_results.html
echo   - candlestick_with_signals.html
echo.
pause

