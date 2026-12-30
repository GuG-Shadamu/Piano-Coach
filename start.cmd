@echo off
rem Piano practice page: serves this folder to this computer and, with a private address, to an iPad at home. Then opens it.
set URL=http://127.0.0.1:8750/
curl.exe -s -f -o nul --max-time 2 %URL%relay/info && goto open
curl.exe -s -f -o nul --max-time 2 %URL% && goto old
rem Python may be there without the "python" command; then the "py" command works.
set PY=python
python -c "" >nul 2>nul || set PY=py -3
start "Piano - close this window to stop" /min %PY% "%~dp0serve.py"
for /l %%i in (1,1,15) do (
  curl.exe -s -f -o nul --max-time 2 %URL%relay/info && goto open
  ping -n 2 127.0.0.1 >nul
)
echo The page did not start. Check that Python is installed (python.org).
if not "%~1"=="noopen" pause
exit /b 1
:old
echo An older piano window is still running.
echo Close the minimized window called "Piano - close this window to stop", then open start.cmd again.
if not "%~1"=="noopen" pause
exit /b 2
:open
if "%~1"=="noopen" exit /b 0
rem The changing number makes the browser load the newest page.
start "" chrome %URL%?v=%RANDOM%%RANDOM% 2>nul || start "" msedge %URL%?v=%RANDOM%%RANDOM%
