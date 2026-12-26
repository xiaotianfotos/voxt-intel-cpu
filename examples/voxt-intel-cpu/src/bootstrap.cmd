@echo off
setlocal DisableDelayedExpansion
set "PS=%SystemRoot%\System32\WindowsPowerShell\v1.0\powershell.exe"
set "ZIP=%AI_ROOT%\cache\uv-0.14.0-win_amd64.whl"
set "USHA=6f6a56ca3972fb9cee588969bb47ae8578c8a19e484eb3cb6bea3aeaca8f4646"
set "ZSHA=bf2aa77b0798ddc74520593c4a89f37deca603761eec08a792587a934f42ecb3"
if exist "%UV%" goto verify
if not exist "%AI_ROOT%\tools\" mkdir "%AI_ROOT%\tools"
if exist "%ZIP%" goto extract
echo Downloading uv 0.14.0 for Windows x64 from PyPI...
"%SystemRoot%\System32\curl.exe" -q -fSL --proto "=https" --proto-redir "=https" --connect-timeout 15 --max-time 240 --retry 2 -o "%ZIP%.part" "https://files.pythonhosted.org/packages/bf/58/06a44d31faa6c149eb8ff52b5f8788a1a7ab49a99600d648c49c96d0f53d/uv-0.14.0-py3-none-win_amd64.whl" || exit /b 1
"%PS%" -NonInteractive -NoProfile -Command "if ((Get-FileHash -LiteralPath ($env:ZIP+'.part') -Algorithm SHA256).Hash -ne $env:ZSHA) { throw 'uv archive mismatch' }" || exit /b 1
move /Y "%ZIP%.part" "%ZIP%" >nul || exit /b 1
:extract
"%PS%" -NonInteractive -NoProfile -Command "$ErrorActionPreference='Stop'; if ((Get-FileHash -LiteralPath $env:ZIP -Algorithm SHA256).Hash -ne $env:ZSHA) { throw 'uv archive mismatch' }; Add-Type -AssemblyName System.IO.Compression.FileSystem; $zipObject=[IO.Compression.ZipFile]::OpenRead($env:ZIP); try { [IO.Compression.ZipFileExtensions]::ExtractToFile($zipObject.GetEntry('uv-0.14.0.data/scripts/uv.exe'),$env:UV,$false) } finally { $zipObject.Dispose() }" || exit /b 1
:verify
"%PS%" -NonInteractive -NoProfile -Command "$ErrorActionPreference='Stop'; if ((Get-FileHash -LiteralPath $env:UV -Algorithm SHA256).Hash -ne $env:USHA) { throw 'uv executable mismatch' }" || exit /b 1
exit /b 0
