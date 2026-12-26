@echo off
setlocal DisableDelayedExpansion
chcp 65001 >nul
set "VOXT_NO_PAUSE=1"
call "%~dp0env.cmd" || goto failed
if /i not "%~1"=="--setup" if exist "%VOICE_PY%" if exist "%VOXT_ENV%\.video-01" goto launch
echo 首次准备本地听写。会下载运行环境和约 974 MB 的模型。请保持窗口开启。
echo 数据目录 "%AI_ROOT%"
call "%~dp0setup.cmd" || goto failed
> "%VOXT_ENV%\.video-01" echo Qwen3-ASR-0.6B-20261226
:launch
"%VOICE_PY%" -B "%~dp0local_key.py" --init || goto failed
if /i "%~1"=="--setup" exit /b 0
echo 正在加载 Qwen3-ASR，解码设备为 %VOXT_TARGET%。看到 Ready 后，单独打开 Config.cmd 查看 Voxt 配置。
echo 请不要录制 Config.cmd 窗口。本窗口保持开启，按 Ctrl+C 停止。
"%VOICE_PY%" -u -B "%~dp0bridge.py" "%VOICE_MODEL%" --device %VOXT_TARGET% --chunk 1 --language Chinese %*
if errorlevel 1 goto failed
exit /b 0
:failed
if "%VOXT_TARGET%"=="NPU" echo NPU 实验模式未启动。请检查 Intel NPU 驱动，或手动打开 Start.cmd 使用 CPU。
echo 启动失败。请查看上方第一条错误。检查网络、磁盘空间或旧窗口是否仍在运行。
echo 修复后重新双击 Start.cmd。需要重装依赖时在本目录运行 Start.cmd --setup。
if not defined VOXT_UNATTENDED pause
exit /b 1
