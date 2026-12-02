@echo off
cd /d "%~dp0"
where node >nul 2>nul || (echo Install Node.js 22 first from nodejs.org. & pause & exit /b 1)
start "" http://localhost:3000
npm run dev
pause
