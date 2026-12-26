@echo off
setlocal DisableDelayedExpansion
chcp 65001 >nul
call "%~dp0src\env.cmd" || goto failed
if not exist "%~dp0..\..\Voxt\go.mod" (
  echo 需要完整仓库的 Voxt 目录。请在源码原位置运行本脚本。
  goto failed
)
where.exe go.exe >nul 2>&1
if errorlevel 1 (
  echo 请从 https://go.dev/dl/ 安装 Windows x64 的 Go 1.27.5，再打开这个脚本。
  goto failed
)
set "CGO_ENABLED=0"
set "GOOS=windows"
set "GOARCH=amd64"
set "GOWORK=off"
set "GOCACHE=%AI_ROOT%\cache\voxt-go\build"
set "GOPATH=%AI_ROOT%\cache\voxt-go\path"
set "GOMODCACHE=%AI_ROOT%\cache\voxt-go\modules"
set "MYGO_UPDATER_PRIVATE_KEY="
pushd "%~dp0..\..\Voxt" || goto failed
echo 正在本机编译 Voxt，仅使用 Go 桌面端和录音助手。首次构建需要下载依赖和打包工具。
go version || goto build_failed
if not exist "resources\windows-amd64" mkdir "resources\windows-amd64" || goto build_failed
go build -trimpath -ldflags="-s -w -H=windowsgui" -o resources/windows-amd64/voxtnew-helper.exe ./helper-windows || goto build_failed
go tool mygo build -platform windows/amd64 -o build/video || goto build_failed
if not exist "build\video\windows-amd64\Voxt.exe" goto build_failed
if not exist "build\video\windows-amd64\voxtnew-helper.exe" goto build_failed
echo 构建完成。程序与资源文件请放在一起。输出目录
echo "%CD%\build\video\windows-amd64"
popd
if not defined VOXT_UNATTENDED pause
exit /b 0
:build_failed
popd
:failed
echo 构建失败。请检查第一条错误、Go 版本、网络和磁盘空间。
if not defined VOXT_UNATTENDED pause
exit /b 1
