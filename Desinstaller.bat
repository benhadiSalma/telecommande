@echo off
chcp 65001 >nul
title Désinstallation - Télécommande Apple Music
echo.
echo   Arrêt de la télécommande...
powershell -NoProfile -Command "Get-CimInstance Win32_Process | Where-Object { $_.ProcessId -ne $PID -and $_.CommandLine -like '*apple-music-remote.py*' } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }"
echo   Suppression du démarrage automatique...
del "%APPDATA%\Microsoft\Windows\Start Menu\Programs\Startup\Telecommande Apple Music.lnk" >nul 2>nul
echo   Retrait de l'autorisation du pare-feu - clique sur OUI si Windows le demande...
netsh advfirewall firewall show rule name=TelecommandeAppleMusic >nul 2>nul
if not errorlevel 1 powershell -NoProfile -Command "Start-Process netsh -Verb RunAs -Wait -WindowStyle Hidden -ArgumentList 'advfirewall firewall delete rule name=TelecommandeAppleMusic'"
echo.
echo   Terminé. Tu peux supprimer ce dossier si tu veux.
pause
