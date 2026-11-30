@echo off
setlocal enabledelayedexpansion

:: ================================================================
::  BLENDER SAFE RENDER  -  TEMPLATE
::  GPU overheating protection with live avg sec/frame display.
:: ================================================================
::
::  SH_02 v04 CRISP ATOMS (Nov 30): SH_02_Tweezers_to_logic_v04_crisp_atoms.blend, scene "Scene", frames 1-250. Draft: 50 pct, 16 samples.
::  Output (forced with -o):
::    08_renders\Final_draft\sh_02_v04_crisp_atoms_draft\SH_02_v04_crisp_####.exr
::  Samples, resolution and EXR settings come from the .blend
::  (64 samples max, no time limit, 1920x1080, 32-bit EXR),
::  except RES_PCT and SAMPLES set below (Nov 26: 100 pct, 32 samples). Renders on the GPU with OptiX.
::  Blender starts with --factory-startup so add-ons don't load; render_gpu_setup.py
::  (same folder) turns OptiX back on.
::  RESUME=1 skips frames that are already rendered, so you can stop the
::  window and double-click again to continue. Delete a frame's EXR (or
::  set RESUME=0) to re-render it.
::  05_shots\overnight-render-nov25.bat runs this script too (it sets NO_PAUSE).
::
::  HOW TO USE THIS TEMPLATE
::  -------------------------------------------------------
::  1.  Copy this file into the SAME FOLDER as your .blend file.
::  2.  Fill in the three sections below marked  <-- EDIT THIS
::      (blend file name, frame range, and optionally batch settings).
::  3.  Double-click the .bat file to start rendering.
::
::  That's it. Everything else is handled automatically.
::
::  WHAT DOES "SAFE RENDER" MEAN?
::  -------------------------------------------------------
::  Blender renders one frame at a time and takes a short break
::  every few frames. This prevents your GPU from overheating
::  during long render sessions. The script shows you the average
::  render time per frame in real time so you always know how
::  long the job will take.
::
:: ================================================================



:: ================================================================
::  STEP 1 - YOUR BLEND FILE                          <-- EDIT THIS
:: ----------------------------------------------------------------
::  Type the name of your .blend file below (just the filename,
::  not the full path). This .bat file must be in the same folder.
::
::  Example:  set "BLEND_NAME=my_shot.blend"
:: ================================================================

set "BLEND_NAME=SH_02_Tweezers_to_logic_v04_crisp_atoms.blend"
:: The scene to render ("Scene.001" in this file is the old logic layer, unused)
set "SCENE=Scene"


:: ================================================================
::  STEP 2 - FRAME RANGE                              <-- EDIT THIS
:: ----------------------------------------------------------------
::  Set the first and last frame you want to render.
::  You can find these numbers in Blender's Timeline or
::  Output Properties panel (camera icon in the Properties panel).
::
::  Example:  START_FRAME=1  /  END_FRAME=250  renders frames 1-250
:: ================================================================

:: Nov 30: crisp-atoms draft, 50 pct / 16 samples, frames 1-250 (user)
set /a START_FRAME=1
set /a END_FRAME=250


:: ================================================================
::  STEP 3 - SAFETY SETTINGS (OPTIONAL)               <-- EDIT THIS
:: ----------------------------------------------------------------
::  BATCH_SIZE   - Number of frames rendered before each break.
::                 Lower = more breaks = cooler GPU.
::                 Recommended: 5 (default). Use 2-3 for heavy scenes.
::
::  COOLDOWN_SEC - How many seconds to wait between batches.
::                 Recommended: 120 (2 minutes).
::                 Increase to 180-300 if your GPU runs very hot.
:: ================================================================

:: SH_02 v04: a rest after every frame (user, Nov 26; 45 s at 64 samples, 15 s since the 32-sample render)
set /a BATCH_SIZE=1
set /a COOLDOWN_SEC=15

:: ================================================================
::  FRAME LIST (second pass / re-renders)                <-- EDIT THIS
:: ----------------------------------------------------------------
::  Leave empty to render the whole START_FRAME..END_FRAME range.
::  Fill it to render ONLY these frames: single frames and ranges,
::  separated by spaces. Example:
::      set "FRAME_LIST=90 120-145 300 598-640"
::  To OVERWRITE frames that already exist, also set RESUME=0 below
::  (with RESUME=1 listed frames that already have an EXR are skipped).
:: ================================================================
set "FRAME_LIST="

:: Resume: 1 = skip frames that already have a real render in OUT_PREFIX, 0 = render all
set /a RESUME=1

:: Output folder (passed to Blender with -o). Resume only skips REAL renders: an EXR counts
:: as rendered only if its header has Cycles' "RenderTime" stamp (playblasts don't).
set "OUT_PREFIX=%~dp0..\..\08_renders\Final_draft\sh_02_v04_crisp_atoms_draft\SH_02_v04_crisp_"
:: Overrides passed to render_gpu_setup.py (the .blend itself keeps 100 pct / 64 samples)
set "RES_PCT=50"
set "SAMPLES=16"


:: ================================================================
::  BLENDER LOCATION
:: ----------------------------------------------------------------
::  This should work automatically if you installed Blender to the
::  default location. If Blender is not found, update the path below
::  to point to your blender.exe.
::
::  Common locations (copy one of these and replace the line below):
::    C:\Program Files\Blender Foundation\Blender 5.0\blender.exe
::    C:\Program Files\Blender Foundation\Blender 4.3\blender.exe
::    C:\Program Files\Blender Foundation\Blender 4.2\blender.exe
::    C:\Program Files\Blender Foundation\Blender 4.1\blender.exe
:: ================================================================

set "BLENDER_EXE=C:\Program Files\Blender Foundation\Blender 5.2\blender.exe"


:: ================================================================
::  !! DO NOT EDIT ANYTHING BELOW THIS LINE !!
::  The rest of the script runs automatically.
:: ================================================================


:: ----------------------------------------------------------------
::  INTERNAL PATHS
:: ----------------------------------------------------------------
::  %~dp0 means "the folder this .bat file is sitting in".
::  As long as the .bat and .blend are in the same folder, this works.
set "BLEND_FILE=%~dp0%BLEND_NAME%"
for %%F in ("%BLEND_NAME%") do set "BLEND_BASE=%%~nF"
set "LOG_FILE=%~dp0%BLEND_BASE%_render_log.txt"


:: ================================================================
::  PRE-FLIGHT CHECKS
:: ================================================================

if not exist "%BLENDER_EXE%" (
    echo [INFO] Blender not found at configured path. Searching PATH...
    where blender >nul 2>&1
    if !errorlevel! equ 0 (
        for /f "tokens=*" %%i in ('where blender') do (
            set "BLENDER_EXE=%%i"
            goto :blender_found
        )
    )
    echo.
    echo  ================================================================
    echo   [ERROR] Blender not found.
    echo.
    echo   The script looked here:
    echo     %BLENDER_EXE%
    echo.
    echo   Fix: Open this .bat file in Notepad and update the
    echo   BLENDER_EXE line near the top to the correct path.
    echo  ================================================================
    echo.
    if not defined NO_PAUSE pause
    exit /b 1
)

:blender_found
echo [OK] Blender:    %BLENDER_EXE%

if not exist "%BLEND_FILE%" (
    echo.
    echo  ================================================================
    echo   [ERROR] Blend file not found.
    echo.
    echo   The script looked for:
    echo     %BLEND_FILE%
    echo.
    echo   Fixes to check:
    echo     1. Is this .bat file in the same folder as the .blend file?
    echo     2. Is the BLEND_NAME spelling correct ^(including .blend^)?
    echo  ================================================================
    echo.
    if not defined NO_PAUSE pause
    exit /b 1
)
echo [OK] Blend file: %BLEND_FILE%


:: ================================================================
::  INITIALISE LOG FILE
:: ================================================================
echo. >> "%LOG_FILE%"
echo ================================================================ >> "%LOG_FILE%"
echo  SESSION STARTED: %date%  %time%                               >> "%LOG_FILE%"
echo  Blender:    %BLENDER_EXE%                                     >> "%LOG_FILE%"
echo  Blend file: %BLEND_FILE%                                      >> "%LOG_FILE%"
echo  Frames:     %START_FRAME% to %END_FRAME%                      >> "%LOG_FILE%"
echo  Batch size: %BATCH_SIZE%  ^|  Cooldown: %COOLDOWN_SEC%s       >> "%LOG_FILE%"
echo ================================================================ >> "%LOG_FILE%"


:: ================================================================
::  RENDER LOOP
:: ================================================================
set /a TOTAL_FRAMES=END_FRAME-START_FRAME+1

:: ---- Expand FRAME_LIST ("90 120-145") into " 90 120 121 ... " ----
set "LIST_EXP= "
if defined FRAME_LIST (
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
    echo [OK] Frame list: %FRAME_LIST%  ^(!TOTAL_FRAMES! frames^)
    echo  Frame list: %FRAME_LIST% >> "%LOG_FILE%"
)

echo.
echo  ================================================================
echo   BLENDER SAFE RENDER  -  %BLEND_NAME%
echo   %date%  %time%
echo   Frames : %START_FRAME% - %END_FRAME%  ^(%TOTAL_FRAMES% frames total^)
echo   Batch  : %BATCH_SIZE% frames  /  Cooldown: %COOLDOWN_SEC%s between batches
echo  ================================================================
echo.

set /a CURRENT=%START_FRAME%
set /a IN_BATCH=0
set /a BATCH_NUM=0
set /a FRAMES_DONE=0
set /a TOTAL_CS=0
set /a AVG_S=0
set /a AVG_D=0

:render_loop
if %CURRENT% gtr %END_FRAME% goto done

:: ---- Frame list: skip frames not in the list ----
if defined FRAME_LIST if "!LIST_EXP: %CURRENT% =!"=="!LIST_EXP!" (
    set /a CURRENT+=1
    goto render_loop
)

:: ---- Zero-padded frame number, as Blender writes it (50 -> 0050) ----
set "PAD=000%CURRENT%"
set "PAD=!PAD:~-4!"

:: ---- Resume: skip frames already on disk ----
::      (a playblast EXR has no "RenderTime" in its header -> gets overwritten)
if %RESUME% equ 1 if exist "%OUT_PREFIX%!PAD!.exr" (
    findstr /m /c:"RenderTime" "%OUT_PREFIX%!PAD!.exr" >nul 2>&1
    if !errorlevel! equ 0 (
        echo [%time%]  Frame %CURRENT% already rendered - skipping.
        set /a CURRENT+=1
        goto render_loop
    )
    echo [%time%]  Frame %CURRENT% is a playblast - will be overwritten.
)

:: ---- Capture start time ----
call :get_cs T_START

:: ---- Render single frame ----
title [Rendering] Frame %CURRENT% / %END_FRAME%  ^|  Avg: !AVG_S!.!AVG_D!s/frame
echo [%time%]  Rendering frame %CURRENT% / %END_FRAME% ...
echo [%time%]  Rendering frame %CURRENT% ... >> "%LOG_FILE%"

"%BLENDER_EXE%" -b --factory-startup "%BLEND_FILE%" -S "%SCENE%" --python "%~dp0render_gpu_setup.py" -o "%OUT_PREFIX%####" -f %CURRENT% -- --cycles-device OPTIX --res-pct %RES_PCT% --samples %SAMPLES%

set "FRAME_FAILED="
if errorlevel 1 set "FRAME_FAILED=1"
if not exist "%OUT_PREFIX%!PAD!.exr" set "FRAME_FAILED=1"
if defined FRAME_FAILED (
    echo.
    echo  ================================================================
    echo   [ERROR] Frame %CURRENT% failed to render.
    echo   Review the Blender output above for details.
    echo   The script has stopped safely - no further frames will render.
    echo  ================================================================
    echo [%time%] ERROR - Frame %CURRENT% FAILED. Script halted. >> "%LOG_FILE%"
    echo.
    title [STOPPED] Error on frame %CURRENT% - check render_log.txt
    if not defined NO_PAUSE pause
    exit /b 1
)

:: ---- Capture end time, accumulate totals ----
call :get_cs T_END
set /a FRAME_CS=!T_END!-!T_START!
if !FRAME_CS! lss 0 set /a FRAME_CS+=8640000
set /a TOTAL_CS+=FRAME_CS
set /a FRAMES_DONE+=1

:: ---- Compute per-frame and running-average timings ----
set /a FRAME_S=FRAME_CS/100
set /a FRAME_D=FRAME_CS%%100/10
set /a AVG_CS=TOTAL_CS/FRAMES_DONE
set /a AVG_S=AVG_CS/100
set /a AVG_D=AVG_CS%%100/10
set /a PCT=FRAMES_DONE*100/TOTAL_FRAMES

:: ---- Per-frame timing display ----
echo  ^> Frame !FRAMES_DONE!/%TOTAL_FRAMES% ^(!PCT!%%^)  ^|  This frame: !FRAME_S!.!FRAME_D!s
echo.
echo   +-----------------------------------------+
echo   ^|  AVG RENDER TIME: !AVG_S!.!AVG_D! sec / frame       ^|
echo   +-----------------------------------------+
echo.
echo [%time%]  Frame %CURRENT% OK - !FRAME_S!.!FRAME_D!s  ^|  avg !AVG_S!.!AVG_D!s/frame  ^|  !FRAMES_DONE!/%TOTAL_FRAMES% done >> "%LOG_FILE%"

set /a IN_BATCH+=1
set /a CURRENT+=1

:: ---- End-of-batch: cooldown before continuing ----
if !IN_BATCH! equ %BATCH_SIZE% (
    set /a IN_BATCH=0
    set /a BATCH_NUM+=1

    if %CURRENT% leq %END_FRAME% (

        :: Estimate remaining render time ^(excludes cooldown periods^)
        set /a REMAIN_F=END_FRAME-CURRENT+1
        set /a EST_CS=!REMAIN_F!*!AVG_CS!
        set /a EST_MIN=EST_CS/100/60
        set /a EST_H=EST_MIN/60
        set /a EST_M=EST_MIN%%60

        echo.
        echo  ================================================================
        echo   BATCH !BATCH_NUM! COMPLETE
        echo   ----------------------------------------------------------------
        echo   Frames done      :  !FRAMES_DONE! / %TOTAL_FRAMES%  ^(!PCT!%%^)
        echo   *** AVG TIME/FRAME:  !AVG_S!.!AVG_D! sec / frame ***
        echo   Est. render left :  ~!EST_H!h !EST_M!m  ^(render time only^)
        echo   ----------------------------------------------------------------
        echo   Cooling down for %COOLDOWN_SEC% seconds to protect GPU...
        echo  ================================================================
        echo.
        echo [%time%]  Batch !BATCH_NUM! complete. !FRAMES_DONE!/%TOTAL_FRAMES% done. Avg !AVG_S!.!AVG_D!s/frame. Est ~!EST_H!h!EST_M!m left. Cooling %COOLDOWN_SEC%s. >> "%LOG_FILE%"

        for /l %%c in (%COOLDOWN_SEC%,-1,1) do (
            title [Cooling] %%c s remaining  ^|  Batch !BATCH_NUM! done  ^|  Avg: !AVG_S!.!AVG_D!s/frame  ^|  !FRAMES_DONE!/%TOTAL_FRAMES% frames
            timeout /t 1 /nobreak >nul
        )

        echo   Cooldown complete. Resuming render...
        echo.
        echo [%time%]  Cooldown complete. Resuming. >> "%LOG_FILE%"
        title [Rendering] Frame %CURRENT% / %END_FRAME%
    )
)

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
echo   Frames rendered    :  !FRAMES_DONE!  ^(%START_FRAME% - %END_FRAME%^)
echo   Total render time  :  !TOTAL_H!h !TOTAL_M!m !TOTAL_R!s  ^(render only, no cooldowns^)
echo.
echo   *** AVG TIME / FRAME:  !AVG_S!.!AVG_D! sec / frame ***
echo.
echo  ================================================================
echo.
echo [%time%]  RENDER COMPLETE - !FRAMES_DONE! frames done. Avg !AVG_S!.!AVG_D!s/frame. Total render time !TOTAL_H!h!TOTAL_M!m!TOTAL_R!s. >> "%LOG_FILE%"
echo ================================================================ >> "%LOG_FILE%"
echo. >> "%LOG_FILE%"

title Render Complete  ^|  !FRAMES_DONE! frames  ^|  Avg !AVG_S!.!AVG_D!s/frame
if not defined NO_PAUSE pause
exit /b 0


:: ================================================================
::  SUBROUTINE: get_cs
::  Reads the system clock and converts it to centiseconds.
::  (Used internally for per-frame timing - do not edit.)
:: ================================================================
:get_cs
set "_T=%time: =0%"
set /a "%1=(1%_T:~0,2%-100)*360000+(1%_T:~3,2%-100)*6000+(1%_T:~6,2%-100)*100+(1%_T:~9,2%-100)"
exit /b 0
