@echo off
setlocal DisableDelayedExpansion
set "VOXT_TARGET=CPU"
"%~dp0src\launch.cmd" %*
