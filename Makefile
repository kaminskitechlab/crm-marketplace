# CRM & Marketplace Microservices Makefile

.PHONY: help setup start stop restart logs clean build test

help: ## Show this help message
	@echo "CRM & Marketplace Microservices"
	@echo "Available commands:"
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-15s\033[0m %s\n", $$1, $$2}'

setup: ## Initial setup and configuration
	@echo "Setting up CRM & Marketplace Microservices..."
	@chmod +x scripts/*.sh
	@if [ ! -f .env ]; then cp env.example .env; echo "Created .env file from template"; fi
	@mkdir -p logs data/postgres data/redis
	@echo "Setup completed! Please review .env file and run 'make start'"

start: ## Start all services
	@echo "Starting all services..."
	@docker-compose -f database/docker-compose.yml up -d
	@sleep 10
	@docker-compose up -d
	@sleep 15
	@echo "Services started! Access at http://localhost:3000"

stop: ## Stop all services
	@echo "Stopping all services..."
	@docker-compose down
	@docker-compose -f database/docker-compose.yml down
	@echo "All services stopped"

restart: stop start ## Restart all services

logs: ## View logs from all services
	@docker-compose logs -f

logs-db: ## View database logs
	@docker-compose -f database/docker-compose.yml logs -f

clean: ## Clean up containers and volumes
	@echo "Cleaning up..."
	@docker-compose down -v
	@docker-compose -f database/docker-compose.yml down -v
	@docker system prune -f
	@echo "Cleanup completed"

build: ## Build all service images
	@echo "Building service images..."
	@docker-compose build

test: ## Run tests (placeholder)
	@echo "Running tests..."
	@echo "Test suite not implemented yet"

health: ## Check service health
	@echo "Checking service health..."
	@curl -s http://localhost:8000/health | jq '.' || echo "API Gateway not ready"

dev: ## Start in development mode with live reloading
	@echo "Starting in development mode..."
	@docker-compose -f docker-compose.yml -f docker-compose.dev.yml up

prod: ## Start in production mode
	@echo "Starting in production mode..."
	@docker-compose -f docker-compose.yml -f docker-compose.prod.yml up -d
