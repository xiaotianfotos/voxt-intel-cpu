@echo off
setlocal DisableDelayedExpansion
call "%~dp0env.cmd" || exit /b 1
set "UV=%AI_ROOT%\tools\voxt-uv-0.14.0.exe"
call "%~dp0bootstrap.cmd" || exit /b 1
"%UV%" --version || exit /b 1
if not exist "%VOICE_PY%" (
    "%UV%" --no-config venv --python 3.12.16 "%VOXT_ENV%" || exit /b 1
)
"%VOICE_PY%" -B -c "import sys,platform;sys.exit(0 if sys.version_info[:2]==(3,12) and platform.machine().lower() in ('amd64','x86_64') and sys.maxsize>2**32 else 'Requires 64-bit CPython 3.12')" || exit /b 1
if defined VOXT_WHEELS goto install
"%VOICE_PY%" -B "%~dp0fetch-wheels.py" || exit /b 1
set "VOXT_WHEELS=%AI_ROOT%\cache\voice-wheels"
:install
"%UV%" --no-config --offline pip install --python "%VOICE_PY%" --only-binary :all: --no-index --find-links "%VOXT_WHEELS%" --require-hashes -r "%~dp0win-local.txt" || exit /b 1
"%VOICE_PY%" -B "%~dp0fetch-asr.py" --root "%AI_ROOT%" --download || exit /b 1
"%VOICE_PY%" -u -B "%~dp0bridge.py" "%VOICE_MODEL%" --self-test || exit /b 1
exit /b 0
