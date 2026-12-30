@echo off
rem Set up this Windows PC for the RPI Thesis Toolkit starter: a small LaTeX
rem (TeX Live), VS Code, and its LaTeX Workshop extension. Then make the PDF and
rem open it beside your text. It asks first, skips what is already there, and needs no
rem administrator password. Run it again any time: it installs LaTeX packages your
rem thesis now needs, and offers the newest formatting file. That file,
rem rpi-thesis.cls, is the only thesis file it ever changes. To undo the setup,
rem open TeX Live in the Start menu and choose Uninstall TeX Live. Unofficial and
rem community-made.
rem
rem To run it without questions: RPI_SETUP_YES=1 answers yes, RPI_SETUP_YES=e also
rem leaves VS Code out, and both skip pauses. For the toolkit's own tests:
rem RPI_SETUP_CTAN is the CTAN mirror to try first, RPI_SETUP_CLASS the newest rpi-thesis.cls.
setlocal
cd /d "%~dp0"
set "FOLDER=%CD%"
set "LIST=%FOLDER%\scripts\latex-packages.txt"
set "CODE=%LOCALAPPDATA%\Programs\Microsoft VS Code\bin\code.cmd"
if not exist "%CODE%" if exist "%ProgramFiles%\Microsoft VS Code\bin\code.cmd" set "CODE=%ProgramFiles%\Microsoft VS Code\bin\code.cmd"
set "WORK=%TEMP%\rpi-thesis-setup"
set "WHY=a step did not finish."
title Set up my thesis
if not exist main.tex goto :notunzipped
if not exist "%LIST%" goto :notunzipped
if exist "%WORK%" rmdir /s /q "%WORK%"
mkdir "%WORK%"

rem LaTeX goes in C:\texlive, where TeX Live expects it (it dislikes spaces, which
rem user names can have), or in the user's own folder when C:\ is locked.
set "TL=%SystemDrive%\texlive\rpi-thesis"
if exist "%TL%\bin\windows\tlmgr.bat" goto :chosen
mkdir "%SystemDrive%\texlive" >nul 2>&1
if not exist "%SystemDrive%\texlive" set "TL=%LOCALAPPDATA%\texlive\rpi-thesis"
:chosen
rem While LaTeX is being installed, this file is there. Still there next time? Then a
rem closed window or a sleeping PC cut the install off: replace it.
set "CUT=%TL%.unfinished"
if exist "%TL%\bin\windows\tlmgr.bat" set "PATH=%TL%\bin\windows;%PATH%"
call :havelatex

if not defined RPI_SETUP_YES cls
echo.
echo Set up this PC for your thesis
echo ------------------------------
echo.
echo This installs what is missing, makes your first PDF, and opens your thesis:
rem In quotes, or Windows would run what follows an & in the name.
echo   "%FOLDER%"
echo.
set "WAIT=about 10 minutes, longer on slow internet"
if defined HAVE_LATEX set "WAIT=a few minutes"
if defined HAVE_LATEX echo   LaTeX, which makes the PDF:   already here
if not defined HAVE_LATEX echo   LaTeX, which makes the PDF:   to install, about 200 MB, in %TL%
if exist "%CODE%" echo   VS Code, where you write:     already here
if not exist "%CODE%" echo   VS Code, where you write:     to install, with its LaTeX and spelling extensions
echo.
echo It takes %WAIT%. It is free and needs no
echo administrator password.
echo.
set "OTHER="
if /i "%RPI_SETUP_YES%"=="e" set "OTHER=1"
if defined RPI_SETUP_YES goto :class
echo   Y   Start
echo   E   Start, but leave VS Code out: I write in another editor
echo   N   Not now
echo.
choice /c YEN /n /m "Press Y, E, or N: "
if errorlevel 3 echo.& echo Nothing was installed. Open this file again any time.& goto :end
if errorlevel 2 set "OTHER=1"

:class
rem A newer formatting file? Only with a yes, and the old one is kept.
set "OLDCLASS="
set "HAVE="
if not defined RPI_SETUP_CLASS set "RPI_SETUP_CLASS=https://diyanko.github.io/rpi-thesis-toolkit/downloads/rpi-thesis.cls"
curl.exe -fsL --max-time 20 -o "%WORK%\new.cls" "%RPI_SETUP_CLASS%"
if errorlevel 1 goto :latex
for /f "usebackq tokens=1,2" %%A in (`powershell -NoProfile -Command "$v=foreach($f in 'rpi-thesis.cls',(Join-Path $env:WORK 'new.cls')){[regex]::Match((Get-Content -Raw $f),'ProvidesClass\{rpi-thesis\}\[\S+ v([\d.]+)').Groups[1].Value}; if($v[0] -and $v[1] -and ([version]$v[1]).CompareTo([version]$v[0]) -eq 1){$v -join ' '}"`) do set "HAVE=%%A"& set "NEW=%%B"
if not defined HAVE goto :latex
echo.
echo A newer formatting file is out: yours is version %HAVE%, the newest is %NEW%.
echo   What changed: https://diyanko.github.io/rpi-thesis-toolkit/project/changelog.html
echo   Your writing stays as it is, and the old file is kept as rpi-thesis-v%HAVE%.cls.
if defined RPI_SETUP_YES goto :newclass
choice /c YN /n /m "Update rpi-thesis.cls? Press Y or, close to a deadline, N: "
if errorlevel 2 goto :latex
:newclass
copy /y rpi-thesis.cls "rpi-thesis-v%HAVE%.cls" >nul
if errorlevel 1 goto :latex
copy /y "%WORK%\new.cls" rpi-thesis.cls >nul
set "OLDCLASS=rpi-thesis-v%HAVE%.cls"

:latex
rem 1. LaTeX: TeX Live's own installer, its basic set, then the package list.
rem mirror.ctan.org forwards to a random mirror, and some are broken, so try a few
rem and keep the one that answers for everything that follows: first a quick one,
rem then any that works (the number is bytes a second).
set "TEXLIVE_INSTALL_ENV_NOCHECK=1"
set "NEWLATEX="
rem What the installers say goes to a log, kept only if something stops. TeX Live
rem names each package on its own line; this shows one line that fills up (without
rem the installer's own first four).
set "LOG=%WORK%\log.txt"
set "PROGRESS=$show=-not [Console]::IsOutputRedirected; while($null -ne ($line=[Console]::In.ReadLine())){ [IO.File]::AppendAllText($env:LOG, $line+[Environment]::NewLine); if($show -and $line -match '\[ *(\d+)/(\d\d+), '){ $part=[int]$Matches[1]/[int]$Matches[2]; [Console]::Write('{0}  {1} [{2}] {3,3}{4}', [char]13, $env:LABEL, ('#'*[Math]::Floor(25*$part)).PadRight(25), [Math]::Floor(100*$part), [char]37) } }; if($show){ [Console]::WriteLine() }"
echo.
echo Step 1 of 3: LaTeX
if defined HAVE_LATEX echo   Already here.
if defined HAVE_LATEX goto :code
echo   You can use your PC meanwhile. Keep this window open and the PC awake.
echo   A bar that rests for a few minutes is on a large package; that is normal.
echo   Finding a fast download server...
set "ANY=https://mirror.ctan.org"
if not defined RPI_SETUP_CTAN set "RPI_SETUP_CTAN=%ANY%"
set "SERVERS=0"
rem A server in the middle of its daily update hands out files that do not match: try another.
:server
set /a SERVERS+=1
set "MIRROR="
for /d %%D in ("%WORK%\install-tl-2*") do rmdir /s /q "%%D"
call :mirror "%RPI_SETUP_CTAN%" 200000
set "RPI_SETUP_CTAN=%ANY%"
for %%N in (200000 200000 20000 20000) do if not defined MIRROR call :mirror "%ANY%" %%N
set "WHY=the LaTeX download did not answer. Check your internet connection."
if not defined MIRROR goto :fail
if not exist "%CUT%" if exist "%TL%\bin\windows\tlmgr.bat" goto :packages
rem Only ever a half-finished install by this file:
if exist "%TL%" rmdir /s /q "%TL%"
for %%D in ("%TL%\..") do if not exist "%%~fD" mkdir "%%~fD"
type nul > "%CUT%"
set "WHY=the LaTeX installer did not finish."
set "TLDIR="
for /d %%D in ("%WORK%\install-tl-2*") do set "TLDIR=%%D"
if not defined TLDIR goto :fail
set "TLF=%TL:\=/%"
> "%WORK%\profile.txt" (
  echo selected_scheme scheme-basic
  echo TEXDIR %TLF%
  echo TEXMFLOCAL %TLF%/texmf-local
  echo TEXMFSYSCONFIG %TLF%/texmf-config
  echo TEXMFSYSVAR %TLF%/texmf-var
  echo instopt_adjustpath 1
  echo instopt_letter 1
  echo tlpdbopt_install_docfiles 0
  echo tlpdbopt_install_srcfiles 0
  echo tlpdbopt_autobackup 0
  echo tlpdbopt_desktop_integration 0
  echo tlpdbopt_file_assocs 0
  echo tlpdbopt_w32_multi_user 0
)
set "LABEL=LaTeX itself   "
pushd "%WORK%"
call "%TLDIR%\install-tl-windows.bat" -no-gui -profile "%WORK%\profile.txt" -repository "%MIRROR%" < nul 2>&1 | powershell -NoProfile -InputFormat None -Command "%PROGRESS%"
popd
rem The installer writes this log last, and only when it got that far.
if not exist "%TL%\install-tl.log" goto :nextserver
set "PATH=%TL%\bin\windows;%PATH%"
:packages
set "WHY=some LaTeX packages did not install."
set "PACKAGES="
for /f "usebackq eol=# delims=" %%L in ("%LIST%") do call set "PACKAGES=%%PACKAGES%% %%L"
set "LABEL=Thesis packages"
type nul > "%CUT%"
call tlmgr --repository "%MIRROR%" install --force scheme-basic %PACKAGES% < nul 2>&1 | powershell -NoProfile -InputFormat None -Command "%PROGRESS%"
del "%CUT%"
rem tlmgr also succeeds when a package failed: ask what it would still install.
set "LEFT="
call tlmgr --repository "%MIRROR%" --dry-run install --force scheme-basic %PACKAGES% > "%WORK%\left.txt" 2>&1 < nul
if errorlevel 1 set "LEFT=1"
findstr /c:"] install: " "%WORK%\left.txt" >nul && set "LEFT=1"
if defined LEFT if %SERVERS% lss 3 goto :nextserver
echo   Starting LaTeX for the first time. This can take two minutes...
call :havelatex
if not defined HAVE_LATEX goto :fail
if exist "%TL%.old" rmdir /s /q "%TL%.old"
echo   LaTeX is ready.
set "NEWLATEX=1"
goto :code
:nextserver
if %SERVERS% geq 3 goto :fail
echo   That server did not finish. Trying another...
goto :server

:code
rem A LaTeX installed for all users of this PC, such as MiKTeX, comes before this
rem one in a new window. Then this folder's VS Code settings name this one.
if exist "%TL%\bin\windows\tlmgr.bat" powershell -NoProfile -Command "$own=$env:TL+'\bin\windows'; $other=[Environment]::GetEnvironmentVariable('Path','Machine') -split ';' | Where-Object { $_ -and $_.TrimEnd('\') -ne $own -and (Test-Path ($_.TrimEnd('\')+'\latexmk.*')) }; $file=$env:FOLDER+'\.vscode\settings.json'; if($other -and (Test-Path -LiteralPath $file)){ $q=[string][char]34; $key=$q+'command'+$q+': '+$q; [IO.File]::WriteAllText($file, [IO.File]::ReadAllText($file).Replace($key+'latexmk'+$q, $key+$own.Replace('\','/')+'/latexmk.exe'+$q)) }"

rem 2. VS Code and LaTeX Workshop, unless the answer was E
echo.
echo Step 2 of 3: VS Code
if defined OTHER echo   VS Code is left out.
if defined OTHER goto :pdf
if exist "%CODE%" goto :workshop
set "WHY=VS Code did not install."
echo   Downloading VS Code...
curl.exe -fL --progress-bar -o "%WORK%\VSCodeUserSetup.exe" "https://update.code.visualstudio.com/latest/win32-x64-user/stable"
if errorlevel 1 goto :fail
echo   Installing it...
start "" /wait "%WORK%\VSCodeUserSetup.exe" /silent /mergetasks=!runcode,addtopath
if not exist "%CODE%" goto :fail
:workshop
echo   Checking its LaTeX and spelling extensions...
rem Both that .vscode/extensions.json recommends, or VS Code covers the thesis with an offer.
call :extension James-Yu.latex-workshop "LaTeX Workshop"
call :extension streetsidesoftware.code-spell-checker "Code Spell Checker"

rem VS Code keeps LaTeX off in a folder until you trust it, and no longer asks. On a
rem VS Code without settings yet, have it ask once per folder; you still decide.
if not exist "%APPDATA%\Code\User\settings.json" (
  mkdir "%APPDATA%\Code\User" >nul 2>&1
  > "%APPDATA%\Code\User\settings.json" echo { "security.workspace.trust.startupPrompt": "once" }
)
set "ASKS="
findstr /c:"startupPrompt" "%APPDATA%\Code\User\settings.json" >nul 2>&1 && set "ASKS=1"
echo   VS Code is ready.
:pdf
rem 3. The PDF. When LaTeX cannot find a file, install the package that has it and
rem try again. Another LaTeX on this PC is never changed: if it lacks a file, this
rem file's own LaTeX goes in beside it and is used instead.
echo.
echo Step 3 of 3: Your PDF
echo   Making it. This can take a minute.
if exist build\main.pdf del /q build\main.pdf
set "max_print_line=1000"
set "LAST="
set "TRIES=0"
:compile
set /a TRIES+=1
latexmk -pdf -g -interaction=nonstopmode -file-line-error -synctex=1 -outdir=build main.tex > "%WORK%\build.log" 2>&1 < nul
call :missing
if not defined MISSING goto :built
if "%MISSING%"=="%LAST%" goto :built
if not exist "%TL%\bin\windows\tlmgr.bat" goto :ownlatex
if %TRIES% gtr 25 goto :built
set "LAST=%MISSING%"
set "PACKAGE="
set "SERVERS=0"
:search
rem Three tries, each at another download server when one does not answer.
set "WHY=the server with the LaTeX packages did not answer. Check your internet connection."
call tlmgr search --global --file "/%MISSING%" > "%WORK%\search.txt" 2> "%WORK%\search.log" < nul
set "FAILED=%ERRORLEVEL%"
findstr /i /c:"cross release" "%WORK%\search.log" >nul && goto :newyear
if "%FAILED%"=="0" goto :searched
set /a SERVERS+=1
if %SERVERS% geq 3 goto :fail
call tlmgr option repository ctan >nul 2>&1 < nul
goto :search
:searched
for /f "usebackq delims=" %%P in (`powershell -NoProfile -Command "$p=''; foreach($l in Get-Content (Join-Path $env:WORK 'search.txt')){ if($l -match '^(\S.*):$'){$p=$Matches[1]} elseif($l.EndsWith('/'+$env:MISSING)){$p; break} }"`) do set "PACKAGE=%%P"
if not defined PACKAGE goto :built
echo   Your thesis uses %MISSING%. Installing the LaTeX package %PACKAGE%.
rem --force: without it, tlmgr refuses once TeX Live has a newer tlmgr.
call tlmgr install --force "%PACKAGE%" > "%WORK%\package.log" 2>&1 < nul
if not errorlevel 1 goto :compile
call tlmgr --repository ctan install --force "%PACKAGE%" > "%WORK%\package.log" 2>&1 < nul
if not errorlevel 1 goto :compile
set "WHY=the LaTeX package %PACKAGE% did not install."
type "%WORK%\package.log" >> "%LOG%"
goto :fail
:ownlatex
echo   The LaTeX on this PC does not have %MISSING%, so a small complete one goes in beside it.
set "HAVE_LATEX="
goto :latex
:newyear
rem TeX Live starts a new edition each spring; the old one then takes no more
rem packages. It goes only once the new one is in; if that fails, it comes back.
echo   TeX Live has a new yearly edition. Replacing the LaTeX this file installed with it.
if exist "%TL%.old" rmdir /s /q "%TL%.old"
move "%TL%" "%TL%.old" >nul
set "WHY=%TL% could not be replaced. Close VS Code and open this file again."
if exist "%TL%\bin\windows\tlmgr.bat" goto :fail
set "HAVE_LATEX="
goto :latex
:built
if not exist build\main.pdf goto :notclean
findstr /r /c:"^!" /c:"^[^ ]*:[0-9][0-9]*: " build\main.log >nul && goto :notclean
echo.
echo All set. Your PDF is build\main.pdf in your thesis folder.
goto :open
:notclean
echo.
echo Setup is done, but this thesis has a LaTeX error.
echo The Check your thesis page finds the first one and says what to do. Drop this folder there:
echo   https://diyanko.github.io/rpi-thesis-toolkit/guide/check-your-thesis.html
if defined OLDCLASS echo Did it compile before this update? To go back, delete rpi-thesis.cls and
if defined OLDCLASS echo rename %OLDCLASS% to rpi-thesis.cls.
if defined RPI_SETUP_YES type "%WORK%\build.log"
if defined RPI_SETUP_YES exit /b 1
:open
if not defined OTHER goto :opencode
echo.
echo Open main.tex in your own editor. If it asks where LaTeX is:
for /f "delims=" %%P in ('where pdflatex') do echo   %%~dpP& goto :shown
:shown
echo Or open this file again, any time, to make the PDF.
if defined RPI_SETUP_YES exit /b 0
if exist build\main.pdf start "" build\main.pdf
goto :end
:opencode
if defined RPI_SETUP_YES exit /b 0
echo.
echo Next, in VS Code:
if defined ASKS echo   1. When it asks, choose Yes, I trust the authors.
if not defined ASKS echo   1. In the Restricted Mode bar at the top, choose Manage, then Trust, and go
if not defined ASKS echo      back to your text. No bar? Then this folder is trusted already.
echo   2. Click the magnifying glass at the top right. Your PDF opens beside your text.
echo.
echo From then on, just write: VS Code saves, and the PDF follows.
echo Next time, open VS Code, and your thesis is there.
echo.
rem A VS Code that is already open does not know the new LaTeX yet.
if defined NEWLATEX tasklist /fi "imagename eq Code.exe" 2>nul | findstr /i "Code.exe" >nul && echo VS Code is open. Save your work and close it first, so that it finds LaTeX.
echo Press any key to open VS Code.
pause >nul
rem The first chapter, where the writing is; main.tex if that one is gone.
set "FIRST=chapters\01-introduction.tex"
if not exist "%FIRST%" set "FIRST=main.tex"
call "%CODE%" --skip-welcome "%FOLDER%" "%FIRST%"
:end
rmdir /s /q "%WORK%" >nul 2>&1
echo You can close this window now.
if not defined RPI_SETUP_YES pause >nul
exit /b 0

rem HAVE_LATEX: the three programs are found, and run (MiKTeX's latexmk needs Perl)
:havelatex
set "HAVE_LATEX="
if exist "%CUT%" exit /b 0
call latexmk -v >nul 2>&1 < nul && call biber --version >nul 2>&1 < nul && call pdflatex --version >nul 2>&1 < nul && set "HAVE_LATEX=1"
exit /b 0

rem MIRROR: the CTAN address given, if it answers at the speed given, with the installer downloaded from it
:mirror
set "URL="
for /f "usebackq delims=" %%U in (`curl.exe -fsIL --max-time 30 -o NUL -w "%%{url_effective}" "%~1/systems/texlive/tlnet/install-tl.zip"`) do set "URL=%%U"
if not defined URL exit /b 1
curl.exe -fsL --speed-limit %~2 --speed-time 15 -o "%WORK%\install-tl.zip" "%URL%"
if errorlevel 1 exit /b 1
rem Windows' own tar: one that Git or another program put first cannot read a ZIP.
"%SystemRoot%\System32\tar.exe" -xf "%WORK%\install-tl.zip" -C "%WORK%"
if errorlevel 1 exit /b 1
set "MIRROR=%URL:/install-tl.zip=%"
exit /b 0

rem Install one VS Code extension unless it is there: its ID, then its name.
:extension
call "%CODE%" --list-extensions 2>nul | findstr /i /x "%~1" >nul && exit /b 0
call "%CODE%" --install-extension %~1 >> "%LOG%" 2>&1
if errorlevel 1 echo The %~2 extension did not install. In VS Code, open Extensions, search for %~2, and choose Install.
exit /b 0

rem MISSING: the first package, class, style, or font the last compile could not
rem find (never a figure or chapter: those are the student's)
:missing
set "MISSING="
if not exist build\main.log exit /b 0
for /f "usebackq delims=" %%F in (`powershell -NoProfile -Command "$t=Get-Content -Raw 'build\main.log'; if($t -match 'File .([^''/]+\.(sty|cls|def|clo|bbx|cbx))'' not found'){$Matches[1]} elseif($t -match 'Style ''([^'']+)'' not found'){$Matches[1]+'.bbx'} elseif($t -match ' Font [^ ]+=([A-Za-z0-9-]+) .*Metric \(TFM\)'){$Matches[1]+'.tfm'}"`) do set "MISSING=%%F"
exit /b 0

:notunzipped
echo.
echo This file must stay in the starter folder, next to main.tex.
echo If you opened it from inside the ZIP: close this window, right-click the ZIP,
echo choose Extract All, and open this file in the new folder.
if not defined RPI_SETUP_YES pause
exit /b 1
:fail
if exist "%CUT%" if exist "%TL%" rmdir /s /q "%TL%"
if exist "%CUT%" if not exist "%TL%" del "%CUT%"
if exist "%TL%.old" if not exist "%TL%\bin\windows\tlmgr.bat" (
  if exist "%TL%" rmdir /s /q "%TL%"
  move "%TL%.old" "%TL%" >nul
)
echo.
echo Stopped: %WHY%
echo Your writing was not changed. Open this file again to continue where it stopped.
if not exist "%WORK%\log.txt" goto :closing
if defined RPI_SETUP_YES type "%WORK%\log.txt"
if not exist build mkdir build
copy /y "%WORK%\log.txt" build\setup-log.txt >nul
echo Asking for help? Send along build\setup-log.txt, which has the details.
:closing
if not defined RPI_SETUP_YES pause
exit /b 1
