@echo off
REM Lance le pipeline depuis le dossier du projet (utilisé par schtasks).
cd /d "%~dp0"
uv run python src\pipeline.py
exit /b %ERRORLEVEL%
