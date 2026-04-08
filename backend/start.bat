@echo off
echo ========================================
echo   跨模态图文检索系统 - 启动脚本
echo ========================================
echo.

REM 检查 Python
python --version >nul 2>&1
if errorlevel 1 (
    echo [错误] 未找到 Python，请先安装 Python 3.8+
    pause
    exit /b 1
)

REM 检查并创建虚拟环境
if not exist "venv" (
    echo [1/4] 创建虚拟环境...
    python -m venv venv
)

REM 激活虚拟环境
call venv\Scripts\activate.bat

REM 安装依赖
echo [2/4] 安装依赖包...
pip install -r requirements.txt -q

REM 创建必要目录
echo [3/4] 创建数据目录...
if not exist "data\uploads\images" mkdir data\uploads\images
if not exist "data\faiss" mkdir data\faiss

REM 启动应用
echo [4/4] 启动服务...
echo.
echo 服务将在 http://localhost:8000 运行
echo API 文档: http://localhost:8000/docs
echo.
python main.py

pause
