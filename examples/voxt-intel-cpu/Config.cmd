@echo off
setlocal DisableDelayedExpansion
chcp 65001 >nul
call "%~dp0src\env.cmd" || goto failed
if not exist "%VOICE_PY%" goto failed
echo 此窗口会显示本机密钥，请先停止录屏和屏幕共享。
echo 在 Voxt 中选择阿里云百炼 ASR。请填写完整的本机地址，留空会连接云端。
"%VOICE_PY%" -B "%~dp0src\local_key.py" %*
if errorlevel 1 goto failed
if not defined VOXT_UNATTENDED pause
exit /b 0
:failed
echo 请先运行 Start.cmd，等到出现 Ready。
if not defined VOXT_UNATTENDED pause
exit /b 1
