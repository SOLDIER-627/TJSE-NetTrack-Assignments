@echo off
echo Installing Foundry for Windows...
echo.

REM Check if running as administrator
net session >nul 2>&1
if %errorLevel% neq 0 (
    echo Please run this script as Administrator!
    pause
    exit /b 1
)

echo Step 1: Installing Foundry...
powershell -Command "& {Set-ExecutionPolicy Bypass -Scope Process -Force; irm 'https://foundry.paradigm.xyz' | iex}"

if %errorLevel% neq 0 (
    echo Installation failed! Trying alternative method...
    echo.
    echo Please follow these manual steps:
    echo 1. Open PowerShell as Administrator
    echo 2. Run: irm https://foundry.paradigm.xyz ^| iex
    echo 3. Follow the prompts
    echo 4. After installation, run: foundryup
    pause
    exit /b 1
)

echo.
echo Step 2: Setting up Foundry components...
foundryup

echo.
echo Step 3: Verifying installation...
anvil --version
cast --version
forge --version

if %errorLevel% equ 0 (
    echo.
    echo ✅ Foundry installation completed successfully!
    echo You can now use: anvil, forge, cast commands
) else (
    echo.
    echo ❌ Installation verification failed
    echo Please restart your terminal and try: anvil --version
)

pause