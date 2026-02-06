# Docker Setup for Romantic Gifts Django Project

This guide will help you set up and run the Romantic Gifts Django project using Docker and Docker Compose.

## 🐳 Docker Architecture

The project uses a multi-container architecture with:

- **web**: Django application container
- **db**: PostgreSQL database container  
- **redis**: Redis container for caching and Celery
- **celery**: Celery worker container
- **celery-beat**: Celery beat scheduler container

## 📋 Prerequisites

- Docker Desktop installed and running
- Docker Compose (included with Docker Desktop)

## 🚀 Quick Start

1. **Build and start all containers:**
   ```bash
   docker-compose build
   docker-compose up
   ```

2. **Access the application:**
   - Main site: http://localhost:8000
   - Admin panel: http://localhost:8000/admin
   - Database: localhost:5432 (postgres/postgres)
   - Redis: localhost:6379

3. **Default superuser credentials:**
   - Username: `admin`
   - Password: `admin123`

## 🛠️ Development Commands

### Start containers
```bash
# Start all services in foreground
docker-compose up

# Start all services in background
docker-compose up -d

# Start specific service
docker-compose up web
```

### Stop containers
```bash
# Stop all services
docker-compose down

# Stop and remove volumes (WARNING: deletes all data)
docker-compose down -v
```

### Build containers
```bash
# Build all containers
docker-compose build

# Rebuild without cache
docker-compose build --no-cache

# Build specific service
docker-compose build web
```

### View logs
```bash
# View all logs
docker-compose logs

# View specific service logs
docker-compose logs web
docker-compose logs db

# Follow logs in real-time
docker-compose logs -f web
```

### Execute commands in containers
```bash
# Run Django management commands
docker-compose exec web python manage.py migrate
docker-compose exec web python manage.py createsuperuser
docker-compose exec web python manage.py collectstatic

# Access shell
docker-compose exec web bash

# Access database
docker-compose exec db psql -U postgres -d romantic_gifts
```

## 📁 Project Structure

```
romantic_gifts/
├── Dockerfile              # Django app container definition
├── docker-compose.yml      # Multi-container orchestration
├── .dockerignore          # Files to exclude from Docker context
├── entrypoint.sh          # Container startup script
├── .env.example           # Environment variables template
├── requirements.txt       # Python dependencies
└── romantic_gifts/
    └── settings.py        # Django settings with Docker support
```

## 🔧 Configuration

### Environment Variables

Copy `.env.example` to `.env` and customize:

```bash
cp .env.example .env
```

Key environment variables:

- `SECRET_KEY`: Django secret key (change in production!)
- `DEBUG`: Enable/disable debug mode
- `DATABASE_URL`: PostgreSQL connection string
- `ALLOWED_HOSTS`: Comma-separated list of allowed hosts
- `CELERY_BROKER_URL`: Redis connection for Celery

### Database Configuration

The project automatically uses PostgreSQL when `DATABASE_URL` is set (Docker environment). For local development without Docker, it falls back to SQLite.

### Volume Persistence

- `postgres_data`: PostgreSQL data persistence
- `redis_data`: Redis data persistence  
- `static_volume`: Collected static files
- `media_volume`: User uploaded media files

## 🔄 Automatic Setup

The `entrypoint.sh` script automatically:

1. Waits for database and Redis to be ready
2. Runs Django migrations
3. Collects static files
4. Creates superuser if not exists
5. Loads demo data if fixtures are available

## 🐛 Troubleshooting

### Database Connection Issues

```bash
# Check database status
docker-compose exec db pg_isready -U postgres

# Reset database
docker-compose down -v
docker-compose up db
```

### Port Conflicts

If ports are already in use, modify `docker-compose.yml`:

```yaml
ports:
  - "8001:8000"  # Change to different port
```

### Permission Issues

```bash
# Fix file permissions on Linux/Mac
sudo chown -R $USER:$USER .
```

### Rebuild After Changes

```bash
# After changing requirements.txt or Dockerfile
docker-compose build --no-cache web
```

## 📊 Monitoring

### Container Status
```bash
docker-compose ps
```

### Resource Usage
```bash
docker stats
```

### Health Checks
```bash
docker-compose exec web curl http://localhost:8000
docker-compose exec db pg_isready -U postgres
docker-compose exec redis redis-cli ping
```

## 🚀 Production Deployment

For production deployment:

1. Change `DEBUG=False` in environment
2. Set a strong `SECRET_KEY`
3. Configure proper `ALLOWED_HOSTS`
4. Use production-ready database credentials
5. Set up SSL/TLS termination
6. Configure proper logging
7. Set up backup strategy for database

### Production docker-compose.yml example

```yaml
environment:
  - DEBUG=False
  - SECRET_KEY=your-super-secret-key-here
  - ALLOWED_HOSTS=yourdomain.com,www.yourdomain.com
  - DATABASE_URL=postgresql://user:pass@db:5432/romantic_gifts_prod
```

## 📚 Additional Resources

- [Docker Compose Documentation](https://docs.docker.com/compose/)
- [Django Docker Best Practices](https://docs.docker.com/samples/django/)
- [PostgreSQL Docker Hub](https://hub.docker.com/_/postgres)
- [Redis Docker Hub](https://hub.docker.com/_/redis)

## 🤝 Contributing

When making changes:

1. Test locally with `docker-compose up`
2. Ensure all containers start successfully
3. Verify database migrations work
4. Update documentation as needed

---

**Note**: This Docker setup is optimized for development. For production, consider additional security measures, monitoring, and scaling strategies.
