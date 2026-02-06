# Deployment Folder - پوشه استقرار

این پوشه شامل تمام فایل‌های مورد نیاز برای نصب و استقرار پروژه Romantic Gifts است.

## 📁 فایل‌های موجود

### 🐳 فایل‌های Docker
- **Dockerfile**: تعریف کانتینر اپلیکیشن Django
- **docker-compose.yml**: اورکستراسیون چند کانتینری (PostgreSQL, Redis, Celery)
- **.dockerignore**: فایل‌هایی که از کانتکست Docker حذف می‌شوند
- **entrypoint.sh**: اسکریپت راه‌اندازی کانتینر

### 📦 فایل‌های نصب
- **requirements.txt**: وابستگی‌های Python پروژه
- **setup.sh**: اسکریپت نصب خودکار برای Linux/Mac
- **setup.bat**: اسکریپت نصب خودکار برای Windows

### ⚙️ تنظیمات
- **.env.example**: الگوی متغیرهای محیطی
- **DOCKER.md**: مستندات کامل راه‌اندازی با Docker

## 🚀 روش‌های نصب

### ۱- نصب با Docker (توصیه شده)
```bash
# ساخت و اجرا کانتینرها
docker-compose build
docker-compose up

# دسترسی به اپلیکیشن
# وب‌سایت: http://localhost:8000
# پنل ادمین: http://localhost:8000/admin
```

### ۲- نصب محلی بدون Docker
```bash
# Linux/Mac
chmod +x setup.sh
./setup.sh

# Windows
setup.bat
```

## 🔧 پیکربندی

1. کپی فایل `.env.example` به `.env`
2. تنظیم متغیرهای محیطی مورد نیاز
3. اجرای اسکریپت نصب متناسب با سیستم‌عامل

## 📋 نیازمندی‌ها

- Python 3.8+
- Docker & Docker Compose (برای روش Docker)
- Git

## 🆘 راهنما

برای اطلاعات بیشتر به فایل `DOCKER.md` مراجعه کنید.
