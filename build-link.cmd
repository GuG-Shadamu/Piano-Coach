@echo off
rem Builds piano-link.exe from piano-link.cs with the compiler that comes with Windows.
set FW=%SystemRoot%\Microsoft.NET\Framework64\v4.0.30319
set MD=%SystemRoot%\System32\WinMetadata
"%FW%\csc.exe" /nologo /platform:x64 "/out:%~dp0piano-link.exe" "/r:%MD%\Windows.Foundation.winmd" "/r:%MD%\Windows.Devices.winmd" "/r:%MD%\Windows.Storage.winmd" "/r:%FW%\System.Runtime.dll" "/r:%FW%\System.Runtime.InteropServices.WindowsRuntime.dll" "/r:%FW%\System.Threading.Tasks.dll" "%~dp0piano-link.cs"
if errorlevel 1 (echo piano-link.exe was not built. See the message above.) else (echo Done: piano-link.exe is ready. Now open start.cmd.)
if "%~1"=="" pause
