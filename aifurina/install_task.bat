@echo off
chcp 65001 >nul
echo ========================================
echo   Furina — 安装 Windows 定时任务
echo   每天早上 08:00 自动发送早安消息
echo ========================================
echo.

REM 获取当前脚本所在目录
set "SCRIPT_DIR=%~dp0"
set "PYTHON_PATH=%SCRIPT_DIR%.venv\Scripts\python.exe"
set "MAIN_SCRIPT=%SCRIPT_DIR%src\main.py"

REM 检查虚拟环境是否存在
if not exist "%PYTHON_PATH%" (
    echo [错误] 未找到虚拟环境，请先运行 setup.bat
    pause
    exit /b 1
)

REM 检查配置文件
if not exist "%SCRIPT_DIR%config\.env" (
    echo [错误] 未找到 config\.env 配置文件
    echo 请复制 config\.env.example 为 config\.env 并填入你的信息
    pause
    exit /b 1
)

echo [信息] Python: %PYTHON_PATH%
echo [信息] 脚本: %MAIN_SCRIPT%
echo.

REM 先删除旧任务（如果存在）
schtasks /delete /tn "Furina早安消息" /f 2>nul

REM 创建新的定时任务
echo [创建] 每天 08:00 运行 Furina...
schtasks /create ^
    /tn "Furina早安消息" ^
    /tr "\"%PYTHON_PATH%\" \"%MAIN_SCRIPT%\" --now" ^
    /sc daily ^
    /st 08:00 ^
    /ru "%USERNAME%" ^
    /f

if %errorlevel% equ 0 (
    echo.
    echo ========================================
    echo   定时任务安装成功！
    echo   每天早上 8:00 Furina 会准时给你发早安消息~
    echo.
    echo   手动测试: 运行 run.bat
    echo   查看任务: taskschd.msc 搜索 "Furina"
    echo   删除任务: schtasks /delete /tn "Furina早安消息" /f
    echo ========================================
) else (
    echo.
    echo [错误] 任务创建失败，请以管理员身份运行此脚本
)

pause
