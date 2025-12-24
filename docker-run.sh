#!/bin/bash

echo "========================================"
echo "Starting Subscription SaaS in Docker"
echo "========================================"
echo ""

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    echo "ERROR: Docker is not running. Please start Docker first."
    exit 1
fi

echo "Building and starting all services..."
echo ""

# Build and start all services in detached mode
docker-compose up -d --build

if [ $? -ne 0 ]; then
    echo ""
    echo "ERROR: Failed to start Docker containers."
    echo "Please check the error messages above."
    exit 1
fi

echo ""
echo "========================================"
echo "Docker containers started successfully!"
echo "========================================"
echo ""
echo "Application is running at: http://localhost:8008"
echo ""
echo "To view logs: docker-compose logs -f"
echo "To stop: docker-compose down"
echo ""

