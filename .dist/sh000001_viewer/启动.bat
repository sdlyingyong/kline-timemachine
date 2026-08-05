@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo 正在启动 K 线查看器服务...
start "" http://127.0.0.1:8771
python -m http.server 8771
pause
