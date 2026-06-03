@echo off
chcp 65001 > nul
title Installation - Zéa Mays Automata
color 0A

echo ============================================
echo    Installation de Zea Mays Automata
echo ============================================
echo.

REM Vérifier que Python est installé
python --version > nul 2>&1
if errorlevel 1 (
    color 0C
    echo [ERREUR] Python n'est pas installe ou pas dans le PATH.
    echo.
    echo Pour l'installer :
    echo   1. Allez sur https://www.python.org/downloads/
    echo   2. Téléchargez Python 3.10 ou plus récent
    echo   3. IMPORTANT : cochez "Add Python to PATH" pendant l'installation
    echo   4. Relancez ce script
    echo.
    pause
    exit /b 1
)

echo [OK] Python détecté :
python --version
echo.

REM Vérifier que pip est disponible
pip --version > nul 2>&1
if errorlevel 1 (
    color 0C
    echo [ERREUR] pip n'est pas disponible.
    echo Réinstallez Python en cochant "Add Python to PATH".
    echo.
    pause
    exit /b 1
)

echo [OK] pip détecté.
echo.

REM Installation des dépendances
echo Installation des dépendances...
echo.

pip install --upgrade pip
if errorlevel 1 (
    echo [AVERTISSEMENT] Mise à jour de pip échouée, on continue quand même.
)

pip install customtkinter pyserial
if errorlevel 1 (
    color 0C
    echo.
    echo [ERREUR] L'installation des dépendances a échoué.
    echo Vérifiez votre connexion internet et réessayez.
    echo.
    pause
    exit /b 1
)

echo.
echo ============================================
echo    Installation terminée avec succès !
echo ============================================
echo.
echo Pour lancer l'application, double-cliquez sur :
echo    lancer.bat
echo.

REM Créer un lanceur dans le dossier courant
(
    echo @echo off
    echo chcp 65001 ^> nul
    echo cd /d "%%~dp0"
    echo python main.py
    echo if errorlevel 1 pause
) > lancer.bat

echo Le fichier lancer.bat a été créé.
echo.
pause
