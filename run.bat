@echo off
cd /d "%~dp0"
echo Instalando dependencias...
python -m pip install -r requirements.txt
if errorlevel 1 (
  echo Fallo pip. Proba: py -m pip install -r requirements.txt
  pause
  exit /b 1
)
echo.
echo Servidor en http://localhost:8000
python main.py
pause
