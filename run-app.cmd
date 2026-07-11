@echo off
setlocal
set PYTHON_EXE=C:\Users\Dell\AppData\Local\Programs\Python\Python314\python.exe

where netstat >nul 2>nul
if %ERRORLEVEL% EQU 0 (
  for /f "tokens=5" %%a in ('netstat -ano ^| findstr :3000') do (
    taskkill /F /PID %%a >nul 2>&1
  )
)

if not exist "%PYTHON_EXE%" (
  echo Python was not found at %PYTHON_EXE%
  exit /b 1
)

"%PYTHON_EXE%" "%~dp0app.py" %*
