@echo off
chcp 65001 > nul
cd /d "%~dp0"
python web_app.py --lang en
if errorlevel 1 (
    echo.
    echo [ERROR] Failed to launch AutoScenarioWriter.
    echo Please check Python installation and run: pip install -r requirements.txt
    pause
)
