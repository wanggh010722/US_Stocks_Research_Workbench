@echo off
setlocal
pushd "%~dp0"
chcp 65001 >nul
set "PYTHON=%LocalAppData%\Programs\Python\Python313\python.exe"
if exist "%PYTHON%" (
  "%PYTHON%" -X utf8 -B "工作台\server.py" %*
) else (
  py -3.13 -X utf8 -B "工作台\server.py" %*
)
if errorlevel 1 pause
popd

