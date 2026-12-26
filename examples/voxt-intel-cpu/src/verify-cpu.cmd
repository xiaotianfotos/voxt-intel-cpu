@echo off
setlocal
call "%~dp0env.cmd" || exit /b 1
if not exist "%VOICE_PY%" (
    echo First run Start.cmd
    if not defined VOXT_NO_PAUSE pause
    exit /b 1
)
if "%~1"=="" (
    echo Drag a short mono PCM16 16 kHz WAV onto this file. Stop start.cmd first.
    if not defined VOXT_NO_PAUSE pause
    exit /b 2
)
"%VOICE_PY%" -B -u "%~dp0cpu_proof.py" "%VOICE_MODEL%" "%~f1"
set "RC=%ERRORLEVEL%"
if not defined VOXT_NO_PAUSE pause
exit /b %RC%
