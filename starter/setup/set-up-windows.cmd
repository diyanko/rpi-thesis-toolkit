@echo off
rem Set up this Windows PC for the RPI Thesis Toolkit starter: LaTeX (TeX Live),
rem VS Code, and its LaTeX Workshop extension, then open this folder in VS Code.
rem It asks before each install, skips what is already there, and changes
rem nothing in your thesis files. Unofficial and community-made.
rem RPI_SETUP_YES=1 answers yes to every question and skips the pauses;
rem RPI_SETUP_TL_ARGS is passed to the TeX Live installer and RPI_SETUP_CTAN picks
rem the CTAN mirror (all used by the toolkit's own tests on fresh machines).
setlocal
cd /d "%~dp0"
set "FOLDER=%~dp0"
set "CODE=%LOCALAPPDATA%\Programs\Microsoft VS Code\bin\code.cmd"
set "WORK=%TEMP%\rpi-thesis-setup"
if not exist "%WORK%" mkdir "%WORK%"

echo.
echo This sets up your PC for the thesis starter in this folder:
echo   %FOLDER%
echo It installs only what is missing: LaTeX (TeX Live, several GB, allow an hour or more),
echo VS Code, and the LaTeX Workshop extension.

rem 1. LaTeX
rem TeX Live's own installer: its ZIP, unpacked here, then its install-tl-windows.bat,
rem which opens the installer window and returns when it closes.
where latexmk >nul 2>&1
if %errorlevel%==0 (
  echo.
  echo LaTeX: already installed.
  goto :code
)
if defined RPI_SETUP_YES (ver >nul) else (choice /c YN /m "Download the TeX Live installer and open it now")
if errorlevel 2 goto :nolatex
if not defined RPI_SETUP_CTAN set "RPI_SETUP_CTAN=https://mirror.ctan.org"
echo Downloading the TeX Live installer...
curl.exe -fL --progress-bar -o "%WORK%\install-tl.zip" "%RPI_SETUP_CTAN%/systems/texlive/tlnet/install-tl.zip"
if errorlevel 1 goto :fail
tar -xf "%WORK%\install-tl.zip" -C "%WORK%"
if errorlevel 1 goto :fail
set "TLDIR="
for /d %%D in ("%WORK%\install-tl-2*") do set "TLDIR=%%D"
if not defined TLDIR goto :fail
echo In the installer, keep the default folder and choose Install. This window waits until it finishes.
call "%TLDIR%\install-tl-windows.bat" %RPI_SETUP_TL_ARGS%
if errorlevel 1 goto :fail

:code
rem 2. VS Code
if exist "%CODE%" (
  echo.
  echo VS Code: already installed.
) else (
  if defined RPI_SETUP_YES (ver >nul) else (choice /c YN /m "Download and install VS Code now")
  if errorlevel 2 goto :nocode
  echo Downloading VS Code...
  curl.exe -fL --progress-bar -o "%WORK%\VSCodeUserSetup.exe" "https://update.code.visualstudio.com/latest/win32-x64-user/stable"
  if errorlevel 1 goto :fail
  start "" /wait "%WORK%\VSCodeUserSetup.exe" /silent /mergetasks=!runcode,addtopath
)
if not exist "%CODE%" goto :fail

rem 3. LaTeX Workshop
echo.
echo Installing the LaTeX Workshop extension...
call "%CODE%" --install-extension James-Yu.latex-workshop
if errorlevel 1 goto :fail

rem 4. Open the folder. A new VS Code window finds the LaTeX just installed.
echo.
echo Done. Opening this folder in VS Code: open main.tex and save to make the PDF.
echo If VS Code says latexmk is not found, restart the computer once.
if not defined RPI_SETUP_YES call "%CODE%" "%FOLDER%"
rmdir /s /q "%WORK%" >nul 2>&1
if not defined RPI_SETUP_YES pause
exit /b 0

:nolatex
echo.
echo Stopped: LaTeX is needed to make the PDF. Nothing else was changed.
if not defined RPI_SETUP_YES pause
exit /b 1
:nocode
echo.
echo Stopped: VS Code is the editor the starter is set up for. Another editor works too; see the guide.
if not defined RPI_SETUP_YES pause
exit /b 1
:fail
echo.
echo Stopped: a step did not finish. Nothing else was changed.
echo Follow the guide's Step 3a by hand instead, or run this again.
if not defined RPI_SETUP_YES pause
exit /b 1
