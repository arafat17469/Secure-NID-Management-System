@echo off
setlocal
cd /d "%~dp0"
set NEXUS_LOCAL=1
set DJANGO_SETTINGS_MODULE=nexus.settings
set NEXUS_TEST_DB=
if not exist .venv-nexus\Scripts\python.exe python -m venv .venv-nexus
if errorlevel 1 goto failed
set "PATH=%CD%\.venv-nexus\Scripts;%PATH%"
python -m pip install -r requirements-web.txt || goto failed
if not exist .demo-keys.json python init_demo.py
if not exist nexus-private.pem python nexus\keygen.py
pushd web
call npm ci && call npm run build
if errorlevel 1 goto failed
popd
python manage.py migrate --noinput || goto failed
python manage.py collectstatic --noinput || goto failed
python manage.py bootstrap || goto failed
echo Open http://127.0.0.1:8031/
waitress-serve --listen=127.0.0.1:8031 portal.wsgi:application
exit /b
:failed
echo Setup failed. Review the message above.
pause
exit /b 1
