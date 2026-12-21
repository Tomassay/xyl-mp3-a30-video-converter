@echo off
title XYL-MP3-A30 Video Converter - Installer
echo ========================================================
echo   XYL-MP3-A30 Video Converter - Installer
echo ========================================================
echo.
echo Select language / Valassz nyelvet:
echo   [1] English (Default)
echo   [2] Magyar
echo.
set "LANG_CHOICE=1"
set /p "LANG_CHOICE=Choice / Valasztas [1/2]: "

if "%LANG_CHOICE%"=="2" goto lang_hu

:lang_en
set "MSG_ERR_PY=ERROR: 'a30_video_converter.py' was not found next to Installer.bat!"
set "MSG_ERR_PY2=Please put both files into the same folder and run Installer.bat again."
set "MSG_STEP1=[1/4] Checking and installing Python..."
set "MSG_PY_OK=- Python is already installed."
set "MSG_PY_INST=- Installing Python..."
set "MSG_STEP2=[2/4] Checking and installing FFmpeg..."
set "MSG_FF_OK=- FFmpeg is already installed."
set "MSG_FF_INST=- Installing FFmpeg..."
set "MSG_STEP3=[3/4] Copying program files..."
set "MSG_STEP4=[4/4] Creating Desktop shortcut..."
set "MSG_DONE=DONE! Installation completed successfully."
set "MSG_DONE2=You can now launch 'A30 Video Converter' from your Desktop!"
set "SHORTCUT_NAME=A30 Video Converter.lnk"
goto start_install

:lang_hu
set "MSG_ERR_PY=HIBA: Az 'a30_video_converter.py' nem talalhato az Installer.bat mellett!"
set "MSG_ERR_PY2=Tedd mindket fajlt ugyanabba a mappaba, es inditsd el ujra a telepitot."
set "MSG_STEP1=[1/4] Python ellenorzese es telepitese..."
set "MSG_PY_OK=- A Python mar telepitve van."
set "MSG_PY_INST=- Python telepitese folyamatban..."
set "MSG_STEP2=[2/4] FFmpeg ellenorzese es telepitese..."
set "MSG_FF_OK=- Az FFmpeg mar telepitve van."
set "MSG_FF_INST=- FFmpeg telepitese folyamatban..."
set "MSG_STEP3=[3/4] Programfajlok masolasa..."
set "MSG_STEP4=[4/4] Asztali parancsikon letrehozasa..."
set "MSG_DONE=KESZ! A telepites sikeresen befejezodott."
set "MSG_DONE2=Az Asztalrol mar indithatod az 'A30 Video Converter' ikont!"
set "SHORTCUT_NAME=A30 Video Converter.lnk"

:start_install
echo.
if not exist "%~dp0a30_video_converter.py" (
    echo %MSG_ERR_PY%
    echo %MSG_ERR_PY2%
    echo.
    pause
    exit /b 1
)

echo %MSG_STEP1%
where python >nul 2>&1
if errorlevel 1 goto install_python
echo %MSG_PY_OK%
goto check_ffmpeg

:install_python
echo %MSG_PY_INST%
winget install -e --id Python.Python.3.12 --accept-package-agreements --accept-source-agreements

:check_ffmpeg
echo.
echo %MSG_STEP2%
where ffmpeg >nul 2>&1
if errorlevel 1 goto install_ffmpeg
echo %MSG_FF_OK%
goto copy_files

:install_ffmpeg
echo %MSG_FF_INST%
winget install -e --id Gyan.FFmpeg --accept-package-agreements --accept-source-agreements

:copy_files
echo.
echo %MSG_STEP3%
set "INSTALL_DIR=%LOCALAPPDATA%\A30VideoConverter"
if not exist "%INSTALL_DIR%" mkdir "%INSTALL_DIR%"
copy /Y "%~dp0a30_video_converter.py" "%INSTALL_DIR%\a30_video_converter.pyw" >nul
if exist "%~dp0assets\player_thumb.png" copy /Y "%~dp0assets\player_thumb.png" "%INSTALL_DIR%\player_thumb.png" >nul

echo.
echo %MSG_STEP4%
powershell -NoProfile -Command "$ws = New-Object -ComObject WScript.Shell; $s = $ws.CreateShortcut([Environment]::GetFolderPath('Desktop') + '\%SHORTCUT_NAME%'); $s.TargetPath = 'pythonw.exe'; $s.Arguments = '\"%INSTALL_DIR%\a30_video_converter.pyw\"'; $s.WorkingDirectory = '%INSTALL_DIR%'; $s.IconLocation = 'shell32.dll,115'; $s.Save()"

echo.
echo ========================================================
echo   %MSG_DONE%
echo   %MSG_DONE2%
echo ========================================================
echo.
pause