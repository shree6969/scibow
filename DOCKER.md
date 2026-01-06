# Docker Setup for Science Bowl Quiz

This guide explains how to run the Science Bowl Quiz application using Docker.

## Prerequisites

- Docker (version 20.10 or later)
- Docker Compose (version 2.0 or later)

## Quick Start

1. **Start the application (default ports):**
   ```bash
   ./docker-start.sh
   ```

2. **Start with custom ports:**
   ```bash
   # Custom frontend and backend ports
   ./docker-start.sh -f 3000 -b 8080
   
   # Only change frontend port
   ./docker-start.sh --frontend-port 8080
   
   # Only change backend port
   ./docker-start.sh --backend-port 9000
   
   # Show help
   ./docker-start.sh --help
   ```

3. **Or start manually with environment variables:**
   ```bash
   FRONTEND_PORT=3000 BACKEND_PORT=8080 docker-compose up -d
   ```

4. **Access the application:**
   - Frontend: http://localhost (or http://localhost:PORT if custom)
   - Backend API Docs: http://localhost:8000/docs (or custom port)

## Services

The Docker setup includes three services:

1. **MongoDB** - Database server (port 27017, fixed)
2. **Backend** - FastAPI application (default port 8000, configurable)
3. **Frontend** - React application served via Nginx (default port 80, configurable)

### Port Configuration

- **Default ports**: Frontend (80), Backend (8000)
- **Custom ports**: Use `-f`/`--frontend-port` and `-b`/`--backend-port` options
- **Port range**: Must be between 1 and 65535
- **MongoDB port**: Fixed at 27017 (internal container port remains 27017)

## Useful Commands

### View logs
```bash
docker-compose logs -f
```

### View logs for a specific service
```bash
docker-compose logs -f backend
docker-compose logs -f frontend
docker-compose logs -f mongodb
```

### Stop services
```bash
docker-compose down
```

### Stop and remove volumes (clears database)
```bash
docker-compose down -v
```

### Rebuild after code changes
```bash
docker-compose build
docker-compose up -d
```

### Restart a specific service
```bash
docker-compose restart backend
```

## Environment Variables

### Backend
- `DB_HOST` - MongoDB host (default: mongodb)
- `DB_PORT` - MongoDB port (default: 27017)
- `DB_NAME` - Database name (default: scibow)
- `DB_USER` - MongoDB username (optional)
- `DB_PASSWORD` - MongoDB password (optional)
- `CORS_ORIGINS` - Allowed CORS origins (comma-separated)

### Frontend
- `VITE_API_BASE_URL` - Backend API URL (optional, defaults to current host)

## Data Persistence

- MongoDB data is persisted in a Docker volume named `mongodb_data`
- Quiz data files are mounted from `./data` directory

## Troubleshooting

### Services won't start
1. Check if ports are available (default: 80, 8000, 27017)
2. Use custom ports if defaults are in use: `./docker-start.sh -f 3000 -b 8080`
3. View logs: `docker-compose logs`
4. Try rebuilding: `docker-compose build --no-cache`

### Database connection issues
1. Ensure MongoDB container is healthy: `docker-compose ps`
2. Check MongoDB logs: `docker-compose logs mongodb`
3. Verify environment variables in docker-compose.yml

### Frontend can't connect to backend
1. Check backend health: `curl http://localhost:8000/docs`
2. Verify CORS settings in backend/main.py
3. Check nginx configuration in frontend/nginx.conf

## Development Mode

For development with hot-reload, you can override the Dockerfile commands:

```bash
# Backend
docker-compose run --rm -p 8000:8000 backend poetry run uvicorn backend.main:app --reload --host 0.0.0.0

# Frontend
cd frontend && npm run dev
```

