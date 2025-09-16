#!/bin/bash

# CRM & Marketplace Microservices Stop Script

echo "Stopping CRM & Marketplace Microservices..."

# Stop main services
echo "Stopping microservices..."
docker-compose down

# Stop database services
echo "Stopping database services..."
docker-compose -f database/docker-compose.yml down

echo "All services stopped successfully!"
