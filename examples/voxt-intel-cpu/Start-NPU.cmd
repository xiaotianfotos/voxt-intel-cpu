@echo off
setlocal DisableDelayedExpansion
set "VOXT_TARGET=NPU"
"%~dp0src\launch.cmd" %*
