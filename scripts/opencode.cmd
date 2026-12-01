@echo off
setlocal
set "OC_ROOT=D:\[01] WORKSPACE_AI\opencode"
set "XDG_DATA_HOME=%OC_ROOT%\home"
set "XDG_CONFIG_HOME=%OC_ROOT%\home"
set "XDG_CACHE_HOME=%OC_ROOT%\home\cache"
set "XDG_STATE_HOME=%OC_ROOT%\home\state"
set "TEMP=%OC_ROOT%\temp"
set "TMP=%OC_ROOT%\temp"
set "TMPDIR=%OC_ROOT%\temp"
"%OC_ROOT%\bin\opencode.exe" %*
endlocal
