@echo off
echo Configurando ambiente...
.\.venv\Scripts\pip install -r requirements.txt
.\.venv\Scripts\python manage.py migrate
echo Pronto.
