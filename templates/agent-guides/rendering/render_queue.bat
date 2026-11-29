@echo off
setlocal enabledelayedexpansion

:: ================================================================
::  RENDER QUEUE  -  TEMPLATE (e.g. an overnight run)
:: ================================================================
::  Runs several units' own render scripts one after the other:
::    1. <UNIT_A> v<N>  (<frames>)
::    2. <UNIT_B> v<N>  (<frames>)
::
::  It only starts each unit's own render_safe-style .bat. All settings
::  (frames, samples, cool-down, output) stay in those scripts and .blends.
::
::  Those scripts resume, so you can close this window and double-click
::  again to continue. If a unit stops with an error, it is retried after
::  RETRY_WAIT seconds, up to MAX_TRIES times; then the next unit starts.
::  Results: <name>_log.txt next to this file.
:: ================================================================

:: The units' scripts skip their pause prompts when NO_PAUSE is set.
set "NO_PAUSE=1"
set /a MAX_TRIES=3
set /a RETRY_WAIT=120
:: Rest between units (Blender unloads one scene and loads the next).
set /a BETWEEN_UNITS_SEC=180
set "MASTER_LOG=%~dp0%~n0_log.txt"
set /a FAILED=0

echo.>> "%MASTER_LOG%"
echo ==== STARTED %date% %time% ====>> "%MASTER_LOG%"

:: ---- The queue ------------------------------------  <-- EDIT THIS
call :run_unit "<UNIT_A> v<N>" "%~dp0<UNIT_A>\<UNIT_A>_v<N>_render_script.bat"
call :rest
call :run_unit "<UNIT_B> v<N>" "%~dp0<UNIT_B>\<UNIT_B>_v<N>_render_script.bat"
:: ---------------------------------------------------------------

echo ==== FINISHED %date% %time%  ^(units not finished: !FAILED!^) ====>> "%MASTER_LOG%"
echo.
echo  ================================================================
echo   RENDER QUEUE FINISHED   %date%  %time%
echo   Units not finished: !FAILED!
echo   Details: %MASTER_LOG%
echo  ================================================================
title Render queue finished - units not finished: !FAILED!
if not defined MASTER_NO_PAUSE pause
exit /b !FAILED!


:run_unit
set /a TRY=0
:try_again
set /a TRY+=1
echo.
echo  ================================================================
echo   %~1  -  attempt !TRY! of %MAX_TRIES%   %date%  %time%
echo  ================================================================
echo [%date% %time%]  %~1: attempt !TRY! started>> "%MASTER_LOG%"
if not exist "%~2" (
    echo [%date% %time%]  %~1: SCRIPT NOT FOUND %~2>> "%MASTER_LOG%"
    set /a FAILED+=1
    exit /b 1
)
call "%~2"
if not errorlevel 1 (
    echo [!date! !time!]  %~1: COMPLETE>> "%MASTER_LOG%"
    exit /b 0
)
echo [%date% %time%]  %~1: stopped with an error on attempt !TRY!>> "%MASTER_LOG%"
if !TRY! lss %MAX_TRIES% (
    echo   Retrying in %RETRY_WAIT% seconds...
    ping -n %RETRY_WAIT% 127.0.0.1 >nul
    goto try_again
)
echo [%date% %time%]  %~1: GIVEN UP after %MAX_TRIES% attempts>> "%MASTER_LOG%"
set /a FAILED+=1
exit /b 1


:rest
echo   Resting %BETWEEN_UNITS_SEC% s before the next unit...
ping -n %BETWEEN_UNITS_SEC% 127.0.0.1 >nul
exit /b 0
