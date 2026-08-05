@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo 正在启动上证指数 K 线查看器...
echo 稍后请在浏览器打开： http://127.0.0.1:8771
echo （关闭此窗口即停止服务）
start http://127.0.0.1:8771
python -m http.server 8771
pause
