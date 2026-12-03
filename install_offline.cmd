@echo off
setlocal
cd /d "%~dp0"
if not exist packages\*.whl (echo Missing packages. Run download_packages.cmd on a connected matching Windows PC first. & exit /b 1)
py -3.14 --version || (echo Python 3.14 is required. Install it first and try again. & exit /b 1)
py -3.14 -m venv .venv314 || exit /b 1
.venv314\Scripts\python.exe -m pip install --no-index --find-links=packages --only-binary=:all: -r requirements.txt || exit /b 1
.venv314\Scripts\python.exe -m pip check || exit /b 1
.venv314\Scripts\python.exe -c "from pywebrtc_audio import EchoCanceller; EchoCanceller(); print('AEC3 ready')" || exit /b 1
echo Run .venv314\Scripts\python.exe aec3_demo.py --self-test
