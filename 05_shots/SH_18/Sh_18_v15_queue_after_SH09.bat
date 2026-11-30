@echo off
setlocal
:: ================================================================
::  QUEUE: start the SH_18 v15 final render once SH_9 v06b has finished.
::  SH_9's safe render writes its frames in order and frame 575 is its last, so this waits
::  for ..\SH_9\Render\sh_09_v06b\sh_09_v06b_0575.exr, checking every 20 minutes (user, Nov 29).
::  If SH_9 stops early (error, or its window is closed) frame 575 never appears and SH_18
::  never starts: close this window and run Sh_18_v15_render_script.bat yourself when ready.
::  After SH_9 ends, the GPU rests 60 s, then Sh_18_v15_render_script.bat runs here
::  (90 s render window / 30 s cool-down, resume on).
::  Waits use ping, which also works without a console keyboard (timeout does not).
::  Keep this file CRLF + ASCII.
:: ================================================================
set "SH9_LAST=%~dp0..\SH_9\Render\sh_09_v06b\sh_09_v06b_0575.exr"
set "SH18_BAT=%~dp0Sh_18_v15_render_script.bat"
title [Queued] SH_18 v15 starts after SH_9 v06b
echo.
echo  SH_18 v15 final render is queued.
echo  Waiting for SH_9 v06b to finish (its last frame, 575) ...
echo  Checking every 20 minutes. Close this window to cancel the queue.
echo.
:wait_sh9
if exist "%SH9_LAST%" goto sh9_done
echo [%time%]  SH_9 not finished yet. Next check in 20 minutes.
ping -n 1201 127.0.0.1 >nul
goto wait_sh9

:sh9_done
echo [%time%]  SH_9 v06b frame 575 found. Letting the GPU rest 60 s ...
title [Queued] SH_9 done - GPU resting 60 s before SH_18
ping -n 61 127.0.0.1 >nul
echo [%time%]  Starting SH_18 v15 final render.
call "%SH18_BAT%"
