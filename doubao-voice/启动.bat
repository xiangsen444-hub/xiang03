@echo off
chcp 65001 >nul
cd /d %~dp0
set PYTHONUTF8=1
echo ============================================
echo  豆包语音助手已启动（常驻）
echo  用法：复制文字 - 切到微信聊天 - 按 Ctrl+Alt+V
echo  关闭：直接关掉本窗口
echo ============================================
python send_voice.py
pause
