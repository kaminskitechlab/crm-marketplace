#!/bin/bash

# CRM & Marketplace Microservices Startup Script

echo "Starting CRM & Marketplace Microservices..."

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    echo "Error: Docker is not running. Please start Docker and try again."
    exit 1
fi

# Check if Docker Compose is available
if ! command -v docker-compose &> /dev/null; then
    echo "Error: Docker Compose is not installed. Please install Docker Compose and try again."
    exit 1
fi

# Create .env file if it doesn't exist
if [ ! -f .env ]; then
    echo "Creating .env file from template..."
    cp env.example .env
    echo "Please update the .env file with your configuration before running again."
    exit 1
fi

# Start the services
echo "Starting database services..."
docker-compose -f database/docker-compose.yml up -d

# Wait for database to be ready
echo "Waiting for database to be ready..."
sleep 10

# Start the main services
echo "Starting microservices..."
docker-compose up -d

# Wait for services to be ready
echo "Waiting for services to start..."
sleep 15

# Check service health
echo "Checking service health..."
curl -s http://localhost:8000/health | jq '.' || echo "API Gateway not ready yet"

echo ""
echo "Services started successfully!"
echo ""
echo "Access points:"
echo "  Frontend: http://localhost:3000"
echo "  API Gateway: http://localhost:8000"
echo "  API Documentation: http://localhost:8000/docs"
echo "  RabbitMQ Management: http://localhost:15672 (admin/password)"
echo ""
echo "Default login credentials:"
echo "  Username: admin, Password: password"
echo "  Username: agent, Password: password"
echo "  Username: dealer, Password: password"
echo ""
echo "To stop services: docker-compose down"
echo "To view logs: docker-compose logs -f"
