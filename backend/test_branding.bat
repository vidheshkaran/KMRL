@echo off
echo Testing Branding Functionality...
echo.

cd /d "%~dp0"

echo Running branding functionality test...
python test_branding.py

echo.
echo If the test passed, the branding features are working correctly!
echo You can now start the server using: start_server.bat
echo.

pause
