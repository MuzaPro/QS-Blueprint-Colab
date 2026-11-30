@echo off
setlocal
:: ================================================================
::  QUEUE: start the SH_9 v06 final render once SH_8 v15 has finished.
::  SH_8's safe render writes its frames in order and frame 424 is its last, so this waits
::  for ..\SH_8\Render\sh_08_v15\sh_08_v15_0424.exr. If SH_8 stops early (error, or its window
::  is closed) frame 424 never appears and SH_9 never starts: close this window and run
::  Sh09_v06_render_script.bat yourself when ready.
::  After SH_8 ends, the GPU rests 60 s, then Sh09_v06_render_script.bat runs here
::  (90 s render window / 30 s cool-down, resume on).
::  Waits use ping, which also works without a console keyboard (timeout does not).
:: ================================================================
set "SH8_LAST=%~dp0..\SH_8\Render\sh_08_v15\sh_08_v15_0424.exr"
set "SH9_BAT=%~dp0Sh09_v06_render_script.bat"
title [Queued] SH_9 v06 starts after SH_8 v15
echo.
echo  SH_9 v06 final render is queued.
echo  Waiting for SH_8 v15 to finish (its last frame, 424) ...
echo  Checking every 60 s. Close this window to cancel the queue.
echo.
:wait_sh8
if exist "%SH8_LAST%" goto sh8_done
ping -n 61 127.0.0.1 >nul
goto wait_sh8

:sh8_done
echo [%time%]  SH_8 v15 frame 424 found. Letting the GPU rest 60 s ...
title [Queued] SH_8 done - GPU resting 60 s before SH_9
ping -n 61 127.0.0.1 >nul
echo [%time%]  Starting SH_9 v06 final render.
call "%SH9_BAT%"
