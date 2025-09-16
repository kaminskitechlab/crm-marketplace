# CRM & Marketplace Microservices

A comprehensive microservices platform supporting real estate agents and automotive dealers with day-to-day workflows and live listings delivery.

## Architecture

- **Authentication Service**: JWT-based auth with role management
- **Real Estate Service**: Property listings, search, and management
- **Automotive Service**: Vehicle inventory and dealer management
- **CRM Service**: Customer relationship management
- **Marketplace Service**: Live listings aggregation and delivery
- **API Gateway**: Request routing and rate limiting
- **Frontend**: React-based dashboard and mobile-responsive UI

## Tech Stack

- **Backend**: Python, FastAPI, SQLAlchemy, PostgreSQL
- **Frontend**: React, TypeScript, Material-UI
- **Database**: PostgreSQL with Redis caching
- **Message Queue**: RabbitMQ
- **Containerization**: Docker & Docker Compose

## Quick Start

```bash
# Start all services
docker-compose up -d

# Access the application
http://localhost:3000
```

## Services

- Auth Service: `http://localhost:8001`
- Real Estate Service: `http://localhost:8002`
- Automotive Service: `http://localhost:8003`
- CRM Service: `http://localhost:8004`
- Marketplace Service: `http://localhost:8005`
- API Gateway: `http://localhost:8000`

## Support

For support and questions, please open an issue in the repository or [contact me](mailto:kaminski0530@proton.me).