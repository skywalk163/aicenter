@echo off
REM 家庭智能中心 - Windows快速启动脚本

echo ==========================================================
echo      Home Intelligence Center - 家庭智能中心
echo ==========================================================
echo.

REM 检查Python版本
python --version
if %errorlevel% neq 0 (
    echo ❌ Python未安装或不在PATH中
    pause
    exit /b 1
)

echo.
echo ✅ Python已安装
echo.

REM 检查是否已安装
python -c "import home_intelligence_center" 2>nul
if %errorlevel% neq 0 (
    echo ❌ 家庭智能中心未安装
    echo 请先运行: pip install dist\home_intelligence_center-1.0.0-py3-none-any.whl
    pause
    exit /b 1
)

echo ✅ 家庭智能中心已安装
echo.

REM 检查配置文件
set "config_dir=%APPDATA%\home-intelligence-center\config"
if not exist "%config_dir%" (
    echo ⚠️  配置目录不存在，首次启动将自动创建
    echo 配置目录: %config_dir%
) else (
    echo ✅ 配置目录存在: %config_dir%
)

echo.
echo ==========================================================
echo 正在启动服务...
echo ==========================================================
echo.

REM 启动服务
python -m src.api.main

REM 如果服务异常退出
echo.
echo ==========================================================
echo 服务已停止
echo ==========================================================
pause
