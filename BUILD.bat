@echo off
rem Builds Warpline for the MPC (arm32 + arm64) and packages it. Double-click me.
rem The Vital engine is big: the first build takes a few minutes per target.
rem Works from any plugins\<folder> name inside the SDK.
for %%I in ("%~dp0.") do set "PLUGDIR=%%~nxI"
cd /d "%~dp0..\.."
rem 1.6: the SDK's build.py has no build-extra.json (the Vital engine's include folders): add it (once).
python "plugins\%PLUGDIR%\tools\patch_sdk_build.py" tools\build.py
if errorlevel 1 goto end
rem 1.6: the MPC preset files (by type and by genre) from the factory patches.
python "plugins\%PLUGDIR%\tools\make_presets.py" "plugins\%PLUGDIR%"
if errorlevel 1 goto end
python tools\build.py "plugins\%PLUGDIR%"
if errorlevel 1 goto end
python tools\package.py "plugins\%PLUGDIR%"
:end
pause
