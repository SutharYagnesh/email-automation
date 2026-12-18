@echo off
setlocal
cd /d "%~dp0"
set "ROOT=%~dp0.."
python -m pip install -r "%~dp0requirements.txt"
python -m pip install -r "%ROOT%\requirements.txt"
python -m PyInstaller --noconfirm --clean --onefile --name Dashboard ^
  --paths "%ROOT%" ^
  --collect-submodules app ^
  --collect-all webview ^
  --add-data "%ROOT%\app\templates;app/templates" ^
  --add-data "%ROOT%\app\static;app/static" ^
  dashboard.py
echo.
echo Dashboard.exe location: %~dp0dist\Dashboard.exe
endlocal
