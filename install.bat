@echo off
REM Installation de l'environnement virtuel et des dépendances (Windows)

python -m venv .venv
call .venv\Scripts\activate.bat
pip install --upgrade pip
pip install -r requirements.txt

echo Installation terminee. Lancez : .venv\Scripts\activate && python main.py
pause
