@echo off
REM Romantic Gifts - Auto Setup Script for Windows
REM This script will set up the entire project automatically

echo 🌹 Romantic Gifts - Auto Setup Script
echo ======================================

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python is not installed. Please install Python 3.8+ first.
    pause
    exit /b 1
)

REM Check if pip is installed
pip --version >nul 2>&1
if errorlevel 1 (
    echo ❌ pip is not installed. Please install pip first.
    pause
    exit /b 1
)

echo ✅ Python and pip found

REM Create virtual environment
echo 📦 Creating virtual environment...
python -m venv venv

REM Activate virtual environment
echo 🔧 Activating virtual environment...
call venv\Scripts\activate.bat

REM Upgrade pip
echo ⬆️ Upgrading pip...
python -m pip install --upgrade pip

REM Install requirements
echo 📚 Installing requirements...
pip install -r requirements.txt

REM Create .env file if it doesn't exist
if not exist .env (
    echo 📝 Creating .env file...
    copy .env.example .env
    echo ✅ .env file created. Please edit it with your settings.
)

REM Run migrations
echo 🗄️ Running database migrations...
python manage.py makemigrations
python manage.py migrate

REM Ask about superuser creation
set /p create_superuser="👤 Do you want to create a superuser? (y/n): "
if /i "%create_superuser%"=="y" (
    python manage.py createsuperuser
)

REM Collect static files
echo 🎨 Collecting static files...
python manage.py collectstatic --noinput

REM Load demo data
echo 🎁 Loading demo data...
python manage.py create_demo_data

echo.
echo 🎉 Setup completed successfully!
echo.
echo 🚀 To start the development server:
echo    venv\Scripts\activate.bat
echo    python manage.py runserver 0.0.0.0:8000
echo.
echo 🌐 Access the application at: http://localhost:8000
echo 🔧 Admin panel at: http://localhost:8000/admin
echo.
echo 💡 Don't forget to:
echo    - Edit .env file with your settings
echo    - Set up Redis for Celery (optional)
echo    - Configure payment gateways for production
echo.
pause
