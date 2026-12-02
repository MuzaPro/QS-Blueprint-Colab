@echo off
setlocal enabledelayedexpansion

:: ================================================================
::  BLENDER SAFE RENDER  -  TEMPLATE
::  GPU cool-downs, resume, re-render lists, render-time overrides,
::  optional hang watchdog, live avg sec/frame and ETA, appended log.
:: ================================================================
::
::  WEBSITE PENTET LOOP v02 FINAL (user, Dec 1): website_pentet_loop_v02.blend, frames 1-280.
::  FHD 100% (1920x1080), 256 samples (user, Dec 1: "at least 256 for the final"; v02.blend still holds draft 32 / 50%), max 38 s per frame.
::  Frames 1-14 were rendered at 128 samples before the change; the user keeps them (no re-render).
::  User, Dec 1: "slow and safe" - max 45 s of rendering, then 60 s cool-down. Stricter than the studio 90/30 rule. No hurry.
::  Output format from the .blend: EXR half float, DWAB, RGBA, scene-linear ACEScg
::  (set the clip's input colour space to ACEScg in DaVinci). Bloom baked in by the compositor.
::  Output: Render\web_loop_v02_FHD\web_loop_v02_FHD_####.exr  (watchdog on: long unattended run)
::  Loop: frame 281 = frame 1, so play 1-280 on repeat.
::  FACTORY_STARTUP=1: the user's add-ons print errors on load; the file's drivers are
::  simple expressions and were checked to work without auto-run (Dec 1).
::  RESUME=1: close the window any time and double-click again to continue.
::
::  HOW TO USE
::  -------------------------------------------------------
::  1. Copy this file next to the .blend, together with render_setup.py
::     (and render_frame_watchdog.ps1 if WATCHDOG=1).
::  2. Fill in the settings marked  <-- EDIT THIS.
::  3. Double-click it, or run it in a terminal.
::
::  Keep this file plain ASCII with CRLF line endings. Don't edit it while
::  it runs: cmd reads .bat files line by line as it goes.
::  Paths must not contain "!".
::
::  WHAT "SAFE" MEANS
::  -------------------------------------------------------
::  - One Blender process per frame, with GPU rests between batches.
::  - The .blend is never changed: overrides apply to this render only.
::  - A frame only counts when its file exists and carries Cycles'
::    "RenderTime" stamp, so playblasts and half-written files are redone.
::  - Any failure stops the script with a readable error and a log line.
::  - WATCHDOG=1 kills and retries frames that hang.
:: ================================================================



:: ================================================================
::  STEP 1 - BLEND FILE AND FRAMES                     <-- EDIT THIS
:: ================================================================
set "BLEND_NAME=website_pentet_loop_v02.blend"
set /a START_FRAME=1
set /a END_FRAME=280

:: FRAME LIST (re-render passes). Empty = the whole range above.
:: Otherwise ONLY these frames (inside the range): "90 120-145 300".
:: To overwrite frames that already exist, also set RESUME=0.
set "FRAME_LIST="


:: ================================================================
::  STEP 2 - OUTPUT                                    <-- EDIT THIS
:: ================================================================
:: Prefix of the output files; Blender appends the 4-digit frame number.
:: Usually the same path as the .blend's own output, so renders replace
:: viewport playblasts.
set "OUT_PREFIX=%~dp0Render\web_loop_v02_FHD\web_loop_v02_FHD_"
:: Extension Blender writes with the .blend's file format (exr, png...).
set "OUT_EXT=exr"

:: RESUME=1 skips frames that are already rendered. RESUME=0 renders all.
set /a RESUME=1
:: REQUIRE_STAMP=1: a frame counts as rendered only if its file contains
:: Cycles' "RenderTime" metadata. render_setup.py turns the stamp on.
:: Set 0 only for engines/formats that can't carry metadata.
set /a REQUIRE_STAMP=1


:: ================================================================
::  STEP 3 - QUALITY OVERRIDES (optional)              <-- EDIT THIS
:: ================================================================
:: Applied for this render only; the .blend is not changed.
:: Leave empty to use the .blend's own settings.
set "SAMPLES=256"
set "RES_PCT=100"
:: Max seconds of rendering per frame (Cycles time limit).
set "TIME_LIMIT=38"
:: GPU backend: OPTIX, CUDA, HIP, METAL, ONEAPI or CPU.
set "DEVICE=OPTIX"


:: ================================================================
::  STEP 4 - GPU COOL-DOWN                             <-- EDIT THIS
:: ================================================================
:: STUDIO RULE: never more than 90 s of GPU work without a 30 s rest.
:: Keep FRAMES_PER_BATCH=0 (time window). Set TIME_LIMIT so one frame fits in the window.
:: Rest after this many frames...
set /a FRAMES_PER_BATCH=0
:: ...or, with FRAMES_PER_BATCH=0, after this many seconds of rendering.
:: A frame that starts inside the window finishes.
set /a RENDER_WINDOW_SEC=45
:: Seconds the GPU rests.
set /a COOLDOWN_SEC=60


:: ================================================================
::  STEP 5 - HANG PROTECTION (optional)                <-- EDIT THIS
:: ================================================================
:: WATCHDOG=1 renders each frame through render_frame_watchdog.ps1:
:: kills a frame that runs past FRAME_TIMEOUT_SEC (set it to 3-5x a normal
:: frame), cleans up, retries, and stops Windows throttling the render.
set /a WATCHDOG=1
set /a FRAME_TIMEOUT_SEC=300
set /a FRAME_RETRIES=3
:: FACTORY_STARTUP=1 starts Blender without the user's add-ons (they can
:: hang background renders). It also disables Python auto-run: check one
:: test frame if the file uses Python drivers or scripts.
set /a FACTORY_STARTUP=1


:: ================================================================
::  BLENDER LOCATION                                   <-- EDIT THIS
:: ================================================================
set "BLENDER_EXE=C:\Program Files\Blender Foundation\Blender 5.2\blender.exe"


:: ================================================================
::  !! DO NOT EDIT ANYTHING BELOW THIS LINE !!
:: ================================================================

set "BLEND_FILE=%~dp0%BLEND_NAME%"
for %%F in ("%BLEND_NAME%") do set "BLEND_BASE=%%~nF"
set "LOG_FILE=%~dp0%BLEND_BASE%_render_log.txt"
set "SETUP_PY=%~dp0render_setup.py"
set "WATCHDOG_PS1=%~dp0render_frame_watchdog.ps1"

:: Overrides reach render_setup.py as environment variables.
set "RENDER_SAMPLES=%SAMPLES%"
set "RENDER_RES_PCT=%RES_PCT%"
set "RENDER_TIME_LIMIT=%TIME_LIMIT%"
set "RENDER_DEVICE=%DEVICE%"

set "FS_FLAG="
if %FACTORY_STARTUP% equ 1 set "FS_FLAG=--factory-startup"


:: ================================================================
::  PRE-FLIGHT CHECKS
:: ================================================================
if exist "%BLENDER_EXE%" goto blender_found
echo [INFO] Blender not found at the configured path. Searching PATH...
for /f "tokens=*" %%i in ('where blender 2^>nul') do (
    set "BLENDER_EXE=%%i"
    goto blender_found
)
set "ERR_MSG=Blender not found. Update BLENDER_EXE near the top of this file."
goto preflight_error

:blender_found
echo [OK] Blender:    %BLENDER_EXE%

set "ERR_MSG=Blend file not found: %BLEND_FILE%"
if not exist "%BLEND_FILE%" goto preflight_error
echo [OK] Blend file: %BLEND_FILE%

set "ERR_MSG=render_setup.py not found next to this .bat."
if not exist "%SETUP_PY%" goto preflight_error
echo [OK] Setup:      %SETUP_PY%

if %WATCHDOG% neq 1 goto preflight_done
set "ERR_MSG=WATCHDOG=1 but render_frame_watchdog.ps1 is not next to this .bat."
if not exist "%WATCHDOG_PS1%" goto preflight_error
echo [OK] Watchdog:   %FRAME_TIMEOUT_SEC%s per frame, %FRAME_RETRIES% attempts
goto preflight_done

:preflight_error
echo.
echo  ================================================================
echo   [ERROR] %ERR_MSG%
echo  ================================================================
echo.
if not defined NO_PAUSE pause
exit /b 1

:preflight_done


:: ================================================================
::  LOG FILE (always appended)
:: ================================================================
echo. >> "%LOG_FILE%"
echo ================================================================ >> "%LOG_FILE%"
echo  SESSION STARTED: %date%  %time% >> "%LOG_FILE%"
echo  Blender:    %BLENDER_EXE% >> "%LOG_FILE%"
echo  Blend file: %BLEND_FILE% >> "%LOG_FILE%"
echo  Output:     %OUT_PREFIX%####.%OUT_EXT% >> "%LOG_FILE%"
echo  Frames:     %START_FRAME% to %END_FRAME%  ^|  List: %FRAME_LIST% >> "%LOG_FILE%"
echo  Overrides:  samples=%SAMPLES% res=%RES_PCT% limit=%TIME_LIMIT% device=%DEVICE% ^(empty = .blend^) >> "%LOG_FILE%"
echo  Cool-down:  every %FRAMES_PER_BATCH% frames / %RENDER_WINDOW_SEC%s window, rest %COOLDOWN_SEC%s  ^|  Watchdog: %WATCHDOG%  Factory: %FACTORY_STARTUP% >> "%LOG_FILE%"
echo ================================================================ >> "%LOG_FILE%"


:: ================================================================
::  RENDER LOOP
:: ================================================================
set /a TOTAL_FRAMES=END_FRAME-START_FRAME+1

:: ---- Expand FRAME_LIST ("90 120-145") into " 90 120 121 ... " ----
set "LIST_EXP= "
if not defined FRAME_LIST goto list_done
set /a TOTAL_FRAMES=0
for %%t in (%FRAME_LIST%) do (
    for /f "tokens=1,2 delims=-" %%a in ("%%t") do (
        if "%%b"=="" (
            set "LIST_EXP=!LIST_EXP!%%a "
            set /a TOTAL_FRAMES+=1
        ) else (
            for /l %%f in (%%a,1,%%b) do (
                set "LIST_EXP=!LIST_EXP!%%f "
                set /a TOTAL_FRAMES+=1
            )
        )
    )
)
echo [OK] Frame list: %FRAME_LIST%  ^(%TOTAL_FRAMES% frames^)
:list_done

echo.
echo  ================================================================
echo   BLENDER SAFE RENDER  -  %BLEND_NAME%
echo   %date%  %time%
echo   Frames : %START_FRAME% - %END_FRAME%  ^(%TOTAL_FRAMES% frames to check^)
echo   Output : %OUT_PREFIX%####.%OUT_EXT%
echo  ================================================================
echo.

set /a CURRENT=START_FRAME
set /a BATCH_CS=0
set /a BATCH_FRAMES=0
set /a BATCH_NUM=0
set /a WINDOW_CS=RENDER_WINDOW_SEC*100
set /a FRAMES_DONE=0
set /a SKIPPED=0
set /a TOTAL_CS=0
set /a AVG_CS=0
set /a AVG_S=0
set /a AVG_D=0

:render_loop
if %CURRENT% gtr %END_FRAME% goto done

:: ---- Frame list: skip frames that aren't in it ----
if defined FRAME_LIST if "!LIST_EXP: %CURRENT% =!"=="!LIST_EXP!" (
    set /a CURRENT+=1
    goto render_loop
)

:: ---- Output file name, zero-padded as Blender writes it (50 -> 0050) ----
set "PAD=000%CURRENT%"
set "PAD=%PAD:~-4%"
set "OUT_FILE=%OUT_PREFIX%%PAD%.%OUT_EXT%"

:: ---- Resume: skip frames that already have a real render ----
if %RESUME% neq 1 goto render_frame
if not exist "%OUT_FILE%" goto render_frame
if %REQUIRE_STAMP% neq 1 goto skip_frame
findstr /m /c:"RenderTime" "%OUT_FILE%" >nul 2>&1
if not errorlevel 1 goto skip_frame
echo [%time%]  Frame %CURRENT% has no render stamp ^(playblast or partial^) - re-rendering.
goto render_frame

:skip_frame
echo [%time%]  Frame %CURRENT% already rendered - skipping.
set /a SKIPPED+=1
set /a CURRENT+=1
goto render_loop

:render_frame
call :get_cs T_START
title [Rendering] Frame %CURRENT% / %END_FRAME%  ^|  Avg: %AVG_S%.%AVG_D%s/frame
echo [%time%]  Rendering frame %CURRENT% / %END_FRAME% ...
echo [%time%]  Rendering frame %CURRENT% ... >> "%LOG_FILE%"

if %WATCHDOG% equ 1 goto run_watchdog
"%BLENDER_EXE%" -b %FS_FLAG% "%BLEND_FILE%" --python "%SETUP_PY%" -o "%OUT_PREFIX%####" -f %CURRENT%
goto check_frame

:run_watchdog
powershell -NoProfile -ExecutionPolicy Bypass -File "%WATCHDOG_PS1%" -Blender "%BLENDER_EXE%" -Blend "%BLEND_FILE%" -Setup "%SETUP_PY%" -OutPrefix "%OUT_PREFIX%" -OutFile "%OUT_FILE%" -Frame %CURRENT% -TimeoutSec %FRAME_TIMEOUT_SEC% -Retries %FRAME_RETRIES% -FactoryStartup %FACTORY_STARTUP% -Log "%LOG_FILE%"

:check_frame
if errorlevel 1 goto frame_failed
if not exist "%OUT_FILE%" goto frame_failed
if %REQUIRE_STAMP% neq 1 goto frame_ok
findstr /m /c:"RenderTime" "%OUT_FILE%" >nul 2>&1
if errorlevel 1 goto frame_failed
goto frame_ok

:frame_failed
echo.
echo  ================================================================
echo   [ERROR] Frame %CURRENT% failed to render.
echo   Review the Blender output above for details.
echo   The script has stopped safely - no further frames will render.
echo   Fix the problem, then run this file again: RESUME continues here.
echo  ================================================================
echo [%time%]  ERROR - Frame %CURRENT% FAILED. Script halted. >> "%LOG_FILE%"
echo.
title [STOPPED] Error on frame %CURRENT% - check the render log
if not defined NO_PAUSE pause
exit /b 1

:frame_ok
call :get_cs T_END
set /a FRAME_CS=T_END-T_START
if %FRAME_CS% lss 0 set /a FRAME_CS+=8640000
set /a TOTAL_CS+=FRAME_CS
set /a FRAMES_DONE+=1

set /a FRAME_S=FRAME_CS/100
set /a FRAME_D=FRAME_CS%%100/10
set /a AVG_CS=TOTAL_CS/FRAMES_DONE
set /a AVG_S=AVG_CS/100
set /a AVG_D=AVG_CS%%100/10
set /a HANDLED=FRAMES_DONE+SKIPPED
set /a PCT=HANDLED*100/TOTAL_FRAMES

echo  ^> Frame %HANDLED%/%TOTAL_FRAMES% ^(%PCT%%%^)  ^|  This frame: %FRAME_S%.%FRAME_D%s
echo.
echo   +-----------------------------------------+
echo   ^|  AVG RENDER TIME: %AVG_S%.%AVG_D% sec / frame
echo   +-----------------------------------------+
echo.
echo [%time%]  Frame %CURRENT% OK - %FRAME_S%.%FRAME_D%s  ^|  avg %AVG_S%.%AVG_D%s/frame  ^|  %HANDLED%/%TOTAL_FRAMES% done ^(%SKIPPED% skipped^) >> "%LOG_FILE%"

set /a BATCH_CS+=FRAME_CS
set /a BATCH_FRAMES+=1
set /a CURRENT+=1

:: ---- Cool-down at the end of a batch, if frames remain ----
if %CURRENT% gtr %END_FRAME% goto render_loop
if %FRAMES_PER_BATCH% gtr 0 if %BATCH_FRAMES% lss %FRAMES_PER_BATCH% goto render_loop
:: Look-ahead: rest now if the next frame would not fit in the window
:: (slower of last frame and average, +10%%), so GPU work never exceeds RENDER_WINDOW_SEC.
set /a EST_NEXT=FRAME_CS
if %AVG_CS% gtr %EST_NEXT% set /a EST_NEXT=AVG_CS
set /a EST_NEXT=EST_NEXT*11/10
set /a PROJ_CS=BATCH_CS+EST_NEXT
if %FRAMES_PER_BATCH% leq 0 if %PROJ_CS% leq %WINDOW_CS% goto render_loop

set /a BATCH_CS=0
set /a BATCH_FRAMES=0
set /a BATCH_NUM+=1
set /a REMAIN_F=TOTAL_FRAMES-HANDLED
set /a EST_CS=REMAIN_F*AVG_CS
set /a EST_MIN=EST_CS/100/60
set /a EST_H=EST_MIN/60
set /a EST_M=EST_MIN%%60

echo.
echo  ================================================================
echo   BATCH %BATCH_NUM% COMPLETE
echo   ----------------------------------------------------------------
echo   Frames handled   :  %HANDLED% / %TOTAL_FRAMES%  ^(%PCT%%%, %SKIPPED% skipped^)
echo   *** AVG TIME/FRAME:  %AVG_S%.%AVG_D% sec / frame ***
echo   Est. render left :  ~%EST_H%h %EST_M%m  ^(render time only, at most^)
echo   ----------------------------------------------------------------
echo   Cooling down for %COOLDOWN_SEC% seconds to protect the GPU...
echo  ================================================================
echo.
echo [%time%]  Batch %BATCH_NUM% complete. %HANDLED%/%TOTAL_FRAMES% done. Avg %AVG_S%.%AVG_D%s/frame. Est ~%EST_H%h%EST_M%m left. Cooling %COOLDOWN_SEC%s. >> "%LOG_FILE%"

for /l %%c in (%COOLDOWN_SEC%,-1,1) do (
    title [Cooling] %%c s remaining  ^|  Batch %BATCH_NUM% done  ^|  Avg: %AVG_S%.%AVG_D%s/frame  ^|  %HANDLED%/%TOTAL_FRAMES% frames
    ping -n 2 127.0.0.1 >nul
)

echo   Cool-down complete. Resuming render...
echo.
echo [%time%]  Cool-down complete. Resuming. >> "%LOG_FILE%"
goto render_loop


:: ================================================================
::  DONE
:: ================================================================
:done
set /a TOTAL_S=TOTAL_CS/100
set /a TOTAL_MIN=TOTAL_S/60
set /a TOTAL_H=TOTAL_MIN/60
set /a TOTAL_M=TOTAL_MIN%%60
set /a TOTAL_R=TOTAL_S%%60

echo.
echo  ================================================================
echo   RENDER COMPLETE  -  %BLEND_NAME%
echo   %date%  %time%
echo   ----------------------------------------------------------------
echo   Frames rendered    :  %FRAMES_DONE%  ^(%SKIPPED% already done, skipped^)
echo   Total render time  :  %TOTAL_H%h %TOTAL_M%m %TOTAL_R%s  ^(render only, no cool-downs^)
echo.
echo   *** AVG TIME / FRAME:  %AVG_S%.%AVG_D% sec / frame ***
echo.
echo  ================================================================
echo.
echo [%time%]  RENDER COMPLETE - %FRAMES_DONE% rendered, %SKIPPED% skipped. Avg %AVG_S%.%AVG_D%s/frame. Total render time %TOTAL_H%h%TOTAL_M%m%TOTAL_R%s. >> "%LOG_FILE%"
echo ================================================================ >> "%LOG_FILE%"
echo. >> "%LOG_FILE%"

title Render Complete  ^|  %FRAMES_DONE% frames  ^|  Avg %AVG_S%.%AVG_D%s/frame
if not defined NO_PAUSE pause
exit /b 0


:: ================================================================
::  SUBROUTINE: get_cs  -  current time of day in centiseconds
:: ================================================================
:get_cs
set "_T=%time: =0%"
set /a "%1=(1%_T:~0,2%-100)*360000+(1%_T:~3,2%-100)*6000+(1%_T:~6,2%-100)*100+(1%_T:~9,2%-100)"
exit /b 0
