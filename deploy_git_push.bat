@echo off
echo ====================================================================
echo  RoboGrip AI -- 1-Click Git Repository Initialization and Push
echo ====================================================================
echo.

if not exist .git (
    echo [*] Initializing Git repository...
    git init
    git branch -M main
)

echo [*] Staging all files...
git add .

echo [*] Creating commit...
git commit -m "Initial Release: RoboGrip AI Warehouse Robotic Gripper Force Platform v1.0"

echo.
echo ====================================================================
echo  Git commit created successfully!
echo  To connect and push to your GitHub repository, run:
echo.
echo    git remote add origin https://github.com/YOUR_USERNAME/RoboGrip-AI-Platform.git
echo    git push -u origin main
echo ====================================================================
echo.
pause
