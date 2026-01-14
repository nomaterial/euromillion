@echo off
REM Script d'initialisation de l'environnement virtuel pour Windows

echo 🚀 Configuration de l'environnement Euromillions...

REM Créer l'environnement virtuel s'il n'existe pas
if not exist "venv" (
    echo 📦 Création de l'environnement virtuel...
    python -m venv venv
) else (
    echo ✅ Environnement virtuel déjà créé
)

REM Activer l'environnement virtuel
echo 🔧 Activation de l'environnement virtuel...
call venv\Scripts\activate.bat

REM Installer les dépendances
echo 📥 Installation des dépendances...
python -m pip install --upgrade pip
pip install -r requirements.txt

echo.
echo ✅ Configuration terminée !
echo.
echo Pour activer l'environnement virtuel manuellement :
echo   venv\Scripts\activate
echo.
echo Pour lancer l'analyse :
echo   python analyze_euromillions.py

pause


