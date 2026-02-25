@echo off
cd /d "%~dp0httpdocs"
python -m http.server 8000
