@echo off
chcp 65001 >nul
setlocal
cd /d "%~dp0"
set "APPDIR=%~dp0"
set "LNK=%APPDATA%\Microsoft\Windows\Start Menu\Programs\Startup\Telecommande Apple Music.lnk"
title Installation - Télécommande Apple Music
echo.
echo   ============================================
echo     Installation de la télécommande Apple Music
echo   ============================================
echo.

rem ---- 1. Python -------------------------------------------------------
where py >nul 2>nul
if not errorlevel 1 goto :python_ok
echo   Python n'est pas installé : installation automatique...
winget install -e --id Python.Python.3.12 --scope user --accept-package-agreements --accept-source-agreements
if errorlevel 1 goto :erreur_python
echo.
echo   Python vient d'être installé.
echo   Ferme cette fenêtre et double-clique encore sur Installer.bat pour terminer.
pause
exit /b 0
:python_ok

rem ---- 2. Composants ----------------------------------------------------
echo   [1/4] Installation des composants, patiente un peu...
py -m pip install --disable-pip-version-check -q -r requirements.txt
if errorlevel 1 goto :erreur_pip

for /f "delims=" %%i in ('where pyw 2^>nul') do if not defined PYW set "PYW=%%i"
if not defined PYW goto :erreur_python

rem ---- 3. Pare-feu (Windows demande une autorisation une seule fois) ----
echo   [2/4] Autorisation dans le pare-feu - clique sur OUI si Windows le demande...
netsh advfirewall firewall show rule name=TelecommandeAppleMusic >nul 2>nul
if errorlevel 1 powershell -NoProfile -Command "Start-Process netsh -Verb RunAs -Wait -WindowStyle Hidden -ArgumentList 'advfirewall firewall add rule name=TelecommandeAppleMusic dir=in action=allow protocol=TCP localport=8765'"

rem ---- 4. Démarrage automatique avec Windows ----------------------------
echo   [3/4] Démarrage automatique avec Windows...
powershell -NoProfile -Command "$q=[char]34; $s=(New-Object -ComObject WScript.Shell).CreateShortcut($env:LNK); $s.TargetPath=$env:PYW; $s.Arguments=$q+$env:APPDIR+'apple-music-remote.py'+$q; $s.WorkingDirectory=$env:APPDIR; $s.WindowStyle=7; $s.Save()"

rem ---- 5. Lancement maintenant (en arrière-plan, sans fenêtre) ----------
echo   [4/4] Lancement de la télécommande...
call :arreter
start "" "%PYW%" "%APPDIR%apple-music-remote.py"
set /a essais=0
:attendre
timeout /t 1 /nobreak >nul
curl -s -o nul http://localhost:8765/status && goto :pret
set /a essais+=1
if %essais% lss 20 goto :attendre
goto :erreur_demarrage

:pret
start "" http://localhost:8765/connecter
echo.
echo   C'est prêt ! Une page avec un QR code vient de s'ouvrir :
echo   scanne-le avec le téléphone puis ajoute l'icône à l'écran d'accueil.
echo.
echo   La télécommande démarrera toute seule à chaque allumage du PC.
echo   Tu peux fermer cette fenêtre.
echo.
pause
exit /b 0

:arreter
powershell -NoProfile -Command "$ids=@(Get-NetTCPConnection -LocalPort 8765 -State Listen -ErrorAction SilentlyContinue | ForEach-Object OwningProcess); $ids+=@(Get-CimInstance Win32_Process | Where-Object { $_.ProcessId -ne $PID -and $_.CommandLine -like '*apple-music-remote.py*' } | ForEach-Object ProcessId); $ids | Select-Object -Unique | Where-Object { $_ -gt 4 } | ForEach-Object { Stop-Process -Id $_ -Force -ErrorAction SilentlyContinue }; Start-Sleep -Seconds 1"
exit /b 0

:erreur_python
echo.
echo   Impossible d'installer Python automatiquement.
echo   Installe-le depuis https://www.python.org/downloads/
echo   puis double-clique encore sur Installer.bat.
pause
exit /b 1

:erreur_pip
echo.
echo   L'installation des composants a échoué. Vérifie la connexion Internet
echo   puis double-clique encore sur Installer.bat.
pause
exit /b 1

:erreur_demarrage
echo.
echo   La télécommande n'a pas démarré. Voici le message d'erreur :
echo.
call :arreter
py apple-music-remote.py
pause
exit /b 1
