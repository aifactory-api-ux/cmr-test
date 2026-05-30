#!/bin/bash
set -e

echo "======================================"
echo "  CMR test - Starting Services"
echo "======================================"

if [ ! -f .env ]; then
    cp .env.example .env
    echo "✓ .env created from .env.example"
else
    echo "✓ .env already exists"
fi

if ! command -v docker &> /dev/null; then
    echo "✗ Docker is not installed"
    echo "  Please install Docker: https://docs.docker.com/get-docker/"
    exit 1
fi
echo "✓ Docker found"

if ! command -v docker-compose &> /dev/null && ! docker compose version &> /dev/null; then
    echo "✗ Docker Compose is not installed"
    echo "  Please install Docker Compose: https://docs.docker.com/compose/install/"
    exit 1
fi
echo "✓ Docker Compose found"

DOCKER_COMPOSE="docker-compose"
if docker compose version &> /dev/null; then
    DOCKER_COMPOSE="docker compose"
fi

echo ""
echo "Building Docker images..."
$DOCKER_COMPOSE build

echo ""
echo "Starting services..."
$DOCKER_COMPOSE up -d

echo ""
echo "Waiting for backend to be healthy..."
sleep 5

MAX_RETRIES=30
RETRY_COUNT=0
while [ $RETRY_COUNT -lt $MAX_RETRIES ]; do
    if docker compose exec -T backend python -c "import urllib.request; urllib.request.urlopen('http://localhost:8000/api/health')" 2>/dev/null; then
        echo "✓ Backend is healthy"
        break
    fi
    RETRY_COUNT=$((RETRY_COUNT + 1))
    echo "  Waiting for backend... ($RETRY_COUNT/$MAX_RETRIES)"
    sleep 2
done

if [ $RETRY_COUNT -eq $MAX_RETRIES ]; then
    echo "✗ Backend failed to become healthy"
    echo ""
    echo "Backend logs:"
    docker compose logs backend
    exit 1
fi

echo ""
echo "======================================"
echo "  CMR test - All Services Running"
echo "======================================"
echo ""
echo "  API:        http://localhost:8000"
echo "  API Docs:   http://localhost:8000/docs"
echo "  Frontend:   http://localhost:3000"
echo ""
echo "  Default login:"
echo "  Email:    juan.perez@apiux.cl"
echo "  Password: password123"
echo ""
echo "======================================"
echo ""
echo "To view logs: $DOCKER_COMPOSE logs -f"
echo "To stop:     $DOCKER_COMPOSE down"
echo ""
