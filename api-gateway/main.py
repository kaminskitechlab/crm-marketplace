from fastapi import FastAPI, Request, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import httpx
import redis
import json
from datetime import datetime, timedelta
from typing import Optional
import os

app = FastAPI(title="API Gateway", version="1.0.0")

# Redis connection for rate limiting
redis_client = redis.Redis(host='redis', port=6379, db=4, decode_responses=True)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Service URLs
SERVICES = {
    "auth": "http://auth-service:8001",
    "real-estate": "http://real-estate-service:8002",
    "automotive": "http://automotive-service:8003",
    "crm": "http://crm-service:8004",
    "marketplace": "http://marketplace-service:8005"
}

# Rate limiting configuration
RATE_LIMIT_REQUESTS = 100  # requests per minute
RATE_LIMIT_WINDOW = 60  # seconds

def get_client_ip(request: Request) -> str:
    """Extract client IP address from request"""
    forwarded = request.headers.get("X-Forwarded-For")
    if forwarded:
        return forwarded.split(",")[0].strip()
    return request.client.host

def check_rate_limit(client_ip: str) -> bool:
    """Check if client has exceeded rate limit"""
    key = f"rate_limit:{client_ip}"
    current_requests = redis_client.get(key)
    
    if current_requests is None:
        redis_client.setex(key, RATE_LIMIT_WINDOW, 1)
        return True
    
    if int(current_requests) >= RATE_LIMIT_REQUESTS:
        return False
    
    redis_client.incr(key)
    return True

async def proxy_request(service_url: str, path: str, request: Request):
    """Proxy request to appropriate service"""
    client_ip = get_client_ip(request)
    
    # Check rate limit
    if not check_rate_limit(client_ip):
        raise HTTPException(status_code=429, detail="Rate limit exceeded")
    
    # Prepare request data
    headers = dict(request.headers)
    headers.pop("host", None)  # Remove host header to avoid conflicts
    
    async with httpx.AsyncClient() as client:
        try:
            response = await client.request(
                method=request.method,
                url=f"{service_url}{path}",
                headers=headers,
                params=request.query_params,
                content=await request.body(),
                timeout=30.0
            )
            
            return JSONResponse(
                content=response.json() if response.headers.get("content-type", "").startswith("application/json") else response.text,
                status_code=response.status_code,
                headers=dict(response.headers)
            )
        except httpx.TimeoutException:
            raise HTTPException(status_code=504, detail="Service timeout")
        except httpx.ConnectError:
            raise HTTPException(status_code=503, detail="Service unavailable")

# Health check endpoint
@app.get("/health")
async def health_check():
    """Check health of all services"""
    service_status = {}
    
    for service_name, service_url in SERVICES.items():
        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(f"{service_url}/health", timeout=5.0)
                service_status[service_name] = {
                    "status": "healthy" if response.status_code == 200 else "unhealthy",
                    "response_time": response.elapsed.total_seconds()
                }
        except Exception as e:
            service_status[service_name] = {
                "status": "unhealthy",
                "error": str(e)
            }
    
    overall_status = "healthy" if all(
        status["status"] == "healthy" for status in service_status.values()
    ) else "degraded"
    
    return {
        "status": overall_status,
        "services": service_status,
        "timestamp": datetime.utcnow().isoformat()
    }

# Authentication routes
@app.api_route("/auth/{path:path}", methods=["GET", "POST", "PUT", "DELETE"])
async def auth_proxy(path: str, request: Request):
    return await proxy_request(SERVICES["auth"], f"/{path}", request)

# Real Estate routes
@app.api_route("/real-estate/{path:path}", methods=["GET", "POST", "PUT", "DELETE"])
async def real_estate_proxy(path: str, request: Request):
    return await proxy_request(SERVICES["real-estate"], f"/{path}", request)

# Automotive routes
@app.api_route("/automotive/{path:path}", methods=["GET", "POST", "PUT", "DELETE"])
async def automotive_proxy(path: str, request: Request):
    return await proxy_request(SERVICES["automotive"], f"/{path}", request)

# CRM routes
@app.api_route("/crm/{path:path}", methods=["GET", "POST", "PUT", "DELETE"])
async def crm_proxy(path: str, request: Request):
    return await proxy_request(SERVICES["crm"], f"/{path}", request)

# Marketplace routes
@app.api_route("/marketplace/{path:path}", methods=["GET", "POST", "PUT", "DELETE"])
async def marketplace_proxy(path: str, request: Request):
    return await proxy_request(SERVICES["marketplace"], f"/{path}", request)

# Direct service access (for backward compatibility)
@app.api_route("/api/v1/{service}/{path:path}", methods=["GET", "POST", "PUT", "DELETE"])
async def api_v1_proxy(service: str, path: str, request: Request):
    if service not in SERVICES:
        raise HTTPException(status_code=404, detail="Service not found")
    
    return await proxy_request(SERVICES[service], f"/{path}", request)

# Root endpoint
@app.get("/")
async def root():
    return {
        "message": "CRM & Marketplace API Gateway",
        "version": "1.0.0",
        "services": list(SERVICES.keys()),
        "documentation": "/docs"
    }

# Error handlers
@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.detail, "timestamp": datetime.utcnow().isoformat()}
    )

@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error", "timestamp": datetime.utcnow().isoformat()}
    )
