@echo off
setlocal
cd /d "%~dp0.."
if exist ".venv\Scripts\python.exe" (
  ".venv\Scripts\python.exe" scripts\demo.py %*
) else if defined PYTHON_EXE (
  "%PYTHON_EXE%" scripts\demo.py %*
) else (
  py -3 scripts\demo.py %*
)
exit /b %errorlevel%
