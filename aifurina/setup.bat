@echo off
chcp 65001 >nul
echo ========================================
echo   Furina AI 女友 — 一键安装脚本
echo ========================================
echo.

REM 检查 Python 是否安装
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [错误] 未找到 Python，请先安装 Python 3.9+
    echo 下载地址: https://www.python.org/downloads/
    pause
    exit /b 1
)

echo [1/3] 创建虚拟环境...
python -m venv .venv

echo [2/3] 激活虚拟环境并安装依赖...
call .venv\Scripts\activate.bat
pip install --upgrade pip
pip install -r requirements.txt

echo [3/3] 初始化配置文件...
if not exist "config\.env" (
    copy "config\.env.example" "config\.env"
    echo [提示] 已从模板创建 config\.env，请编辑填入你的 API 密钥！
) else (
    echo [提示] config\.env 已存在，跳过创建
)

echo.
echo ========================================
echo   安装完成！下一步:
echo   1. 编辑 config\.env 填入你的 API 密钥
echo   2. 运行: python src\main.py --now 测试发送
echo   3. 运行: install_task.bat 设置每日定时
echo ========================================
pause
