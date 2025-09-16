#!/bin/bash

# CRM & Marketplace Microservices Setup Script

echo "Setting up CRM & Marketplace Microservices..."

# Make scripts executable
chmod +x scripts/*.sh

# Create .env file if it doesn't exist
if [ ! -f .env ]; then
    echo "Creating .env file from template..."
    cp env.example .env
    echo "Please update the .env file with your configuration."
fi

# Create necessary directories
mkdir -p logs
mkdir -p data/postgres
mkdir -p data/redis

# Check Docker installation
if ! command -v docker &> /dev/null; then
    echo "Error: Docker is not installed. Please install Docker and try again."
    exit 1
fi

# Check Docker Compose installation
if ! command -v docker-compose &> /dev/null; then
    echo "Error: Docker Compose is not installed. Please install Docker Compose and try again."
    exit 1
fi

# Check if jq is installed (for JSON parsing in health checks)
if ! command -v jq &> /dev/null; then
    echo "Warning: jq is not installed. Health checks may not display properly."
    echo "Install jq for better output formatting: https://stedolan.github.io/jq/"
fi

echo "Setup completed successfully!"
echo ""
echo "Next steps:"
echo "1. Review and update the .env file if needed"
echo "2. Run './scripts/start.sh' to start all services"
echo "3. Access the application at http://localhost:3000"
