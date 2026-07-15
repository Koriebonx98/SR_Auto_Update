@echo off
setlocal

REM Get script directory
set "SCRIPT_DIR=%~dp0"

REM Python script path
set "PY_SCRIPT=%SCRIPT_DIR%UpdateVersion.py"

REM Try to find real Python (ignore Microsoft Store alias)
for %%P in (python.exe python3.exe) do (
    for /f "tokens=*" %%X in ('where %%P 2^>nul') do (
        echo %%X | find /i "WindowsApps" >nul
        if errorlevel 1 (
            set "PYTHON_EXE=%%X"
            goto :found
        )
    )
)

echo ERROR: Real Python installation not found.
echo Install Python from https://www.python.org/downloads/
pause
exit /b 1

:found
echo Using Python: %PYTHON_EXE%
echo.

REM Run Python and WAIT for it to finish
"%PYTHON_EXE%" "%PY_SCRIPT%"

echo.
echo ===== Update Log =====
if exist "%SCRIPT_DIR%output.log" (
    type "%SCRIPT_DIR%output.log"
) else (
    echo No log file found.
)

echo.
echo Done.
pause
