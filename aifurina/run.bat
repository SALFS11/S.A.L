@echo off
chcp 65001 >nul
echo ========================================
echo   Furina — 手动运行
echo ========================================
echo.

cd /d "%~dp0"

REM 激活虚拟环境并运行
call .venv\Scripts\activate.bat
python src\main.py --now

echo.
echo ========================================
echo   运行完成！请检查微信是否收到消息~
echo ========================================
pause
