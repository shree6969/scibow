#!/bin/bash

set -e

FRONTEND_PORT=80
BACKEND_PORT=8000

usage() {
    echo "Usage: $0 [OPTIONS]"
    echo ""
    echo "Options:"
    echo "  -f, --frontend-port PORT    Set frontend port (default: 80)"
    echo "  -b, --backend-port PORT     Set backend port (default: 8000)"
    echo "  -h, --help                  Show this help message"
    echo ""
    echo "Examples:"
    echo "  $0                          # Use default ports (80, 8000)"
    echo "  $0 -f 3000 -b 8080          # Frontend on 3000, backend on 8080"
    echo "  $0 --frontend-port 8080     # Only change frontend port"
    exit 0
}

while [[ $# -gt 0 ]]; do
    case $1 in
        -f|--frontend-port)
            FRONTEND_PORT="$2"
            if ! [[ "$FRONTEND_PORT" =~ ^[0-9]+$ ]] || [ "$FRONTEND_PORT" -lt 1 ] || [ "$FRONTEND_PORT" -gt 65535 ]; then
                echo "❌ Error: Invalid frontend port. Must be a number between 1 and 65535"
                exit 1
            fi
            shift 2
            ;;
        -b|--backend-port)
            BACKEND_PORT="$2"
            if ! [[ "$BACKEND_PORT" =~ ^[0-9]+$ ]] || [ "$BACKEND_PORT" -lt 1 ] || [ "$BACKEND_PORT" -gt 65535 ]; then
                echo "❌ Error: Invalid backend port. Must be a number between 1 and 65535"
                exit 1
            fi
            shift 2
            ;;
        -h|--help)
            usage
            ;;
        *)
            echo "❌ Error: Unknown option: $1"
            echo ""
            usage
            ;;
    esac
done

export FRONTEND_PORT
export BACKEND_PORT

echo "=========================================="
echo "  Science Bowl Quiz - Docker Startup"
echo "=========================================="
echo ""
echo "Configuration:"
echo "  Frontend port: $FRONTEND_PORT"
echo "  Backend port:  $BACKEND_PORT"
echo ""

if ! command -v docker &> /dev/null; then
    echo "❌ Error: Docker is not installed or not in PATH"
    echo "Please install Docker: https://docs.docker.com/get-docker/"
    exit 1
fi

if ! command -v docker-compose &> /dev/null && ! docker compose version &> /dev/null; then
    echo "❌ Error: Docker Compose is not installed or not in PATH"
    echo "Please install Docker Compose: https://docs.docker.com/compose/install/"
    exit 1
fi

COMPOSE_CMD="docker-compose"
if ! command -v docker-compose &> /dev/null; then
    COMPOSE_CMD="docker compose"
fi

echo "Building and starting Docker containers..."
echo ""

$COMPOSE_CMD down -v 2>/dev/null || true

echo "Building images (this may take a few minutes)..."
$COMPOSE_CMD build

echo ""
echo "Starting services..."
$COMPOSE_CMD up -d

echo ""
echo "Waiting for services to be ready..."
sleep 5

max_attempts=30
attempt=0

echo "Checking backend health..."
while [ $attempt -lt $max_attempts ]; do
    if curl -f http://localhost:${BACKEND_PORT}/docs > /dev/null 2>&1; then
        echo "✓ Backend is ready"
        break
    fi
    attempt=$((attempt + 1))
    if [ $((attempt % 5)) -eq 0 ]; then
        echo "  Still waiting for backend... ($attempt/$max_attempts)"
    fi
    sleep 2
done

if [ $attempt -eq $max_attempts ]; then
    echo "⚠ Warning: Backend may not be fully ready yet"
    echo "  Check logs with: $COMPOSE_CMD logs backend"
fi

attempt=0
echo "Checking frontend..."
FRONTEND_URL="http://localhost"
if [ "$FRONTEND_PORT" != "80" ]; then
    FRONTEND_URL="http://localhost:${FRONTEND_PORT}"
fi

while [ $attempt -lt $max_attempts ]; do
    if curl -f "$FRONTEND_URL" > /dev/null 2>&1; then
        echo "✓ Frontend is ready"
        break
    fi
    attempt=$((attempt + 1))
    sleep 1
done

echo ""
echo "=========================================="
echo "  ✅ Application is ready!"
echo "=========================================="
echo ""
echo "🌐 Frontend URL: $FRONTEND_URL"
echo "📚 Backend API Docs: http://localhost:${BACKEND_PORT}/docs"
echo "🔌 Backend API: http://localhost:${BACKEND_PORT}/api"
echo ""
echo "Useful commands:"
echo "  View logs:        $COMPOSE_CMD logs -f"
echo "  Stop services:    $COMPOSE_CMD down"
echo "  Restart:          $COMPOSE_CMD restart"
echo ""

