from fastapi import FastAPI, Depends, HTTPException, Query, BackgroundTasks
from sqlalchemy.orm import Session
from typing import List, Optional, Dict, Any
import redis
import json
import httpx
from datetime import datetime, timedelta
import asyncio

from shared_models.database import get_db
from shared_models.schemas import (
    RealEstateListing as RealEstateListingSchema,
    AutomotiveListing as AutomotiveListingSchema
)

app = FastAPI(title="Marketplace Service", version="1.0.0")

# Redis connection
redis_client = redis.Redis(host='redis', port=6379, db=3, decode_responses=True)

# Service URLs
REAL_ESTATE_SERVICE_URL = "http://real-estate-service:8002"
AUTOMOTIVE_SERVICE_URL = "http://automotive-service:8003"

class MarketplaceListing:
    def __init__(self, listing_data: dict, listing_type: str):
        self.id = listing_data.get("id")
        self.title = listing_data.get("title")
        self.description = listing_data.get("description")
        self.price = listing_data.get("price")
        self.status = listing_data.get("status")
        self.created_at = listing_data.get("created_at")
        self.updated_at = listing_data.get("updated_at")
        self.listing_type = listing_type
        
        # Real estate specific fields
        if listing_type == "real_estate":
            self.property_type = listing_data.get("property_type")
            self.bedrooms = listing_data.get("bedrooms")
            self.bathrooms = listing_data.get("bathrooms")
            self.square_feet = listing_data.get("square_feet")
            self.address = listing_data.get("address")
            self.city = listing_data.get("city")
            self.state = listing_data.get("state")
            self.zip_code = listing_data.get("zip_code")
            self.latitude = listing_data.get("latitude")
            self.longitude = listing_data.get("longitude")
        
        # Automotive specific fields
        elif listing_type == "automotive":
            self.vehicle_type = listing_data.get("vehicle_type")
            self.make = listing_data.get("make")
            self.model = listing_data.get("model")
            self.year = listing_data.get("year")
            self.mileage = listing_data.get("mileage")
            self.color = listing_data.get("color")
            self.vin = listing_data.get("vin")

async def fetch_real_estate_listings(
    skip: int = 0,
    limit: int = 100,
    property_type: Optional[str] = None,
    min_price: Optional[float] = None,
    max_price: Optional[float] = None,
    city: Optional[str] = None,
    state: Optional[str] = None,
    bedrooms: Optional[int] = None,
    bathrooms: Optional[int] = None
) -> List[Dict[str, Any]]:
    async with httpx.AsyncClient() as client:
        params = {
            "skip": skip,
            "limit": limit
        }
        if property_type:
            params["property_type"] = property_type
        if min_price:
            params["min_price"] = min_price
        if max_price:
            params["max_price"] = max_price
        if city:
            params["city"] = city
        if state:
            params["state"] = state
        if bedrooms:
            params["bedrooms"] = bedrooms
        if bathrooms:
            params["bathrooms"] = bathrooms
        
        response = await client.get(f"{REAL_ESTATE_SERVICE_URL}/listings", params=params)
        if response.status_code == 200:
            return response.json()
        return []

async def fetch_automotive_listings(
    skip: int = 0,
    limit: int = 100,
    vehicle_type: Optional[str] = None,
    make: Optional[str] = None,
    model: Optional[str] = None,
    min_year: Optional[int] = None,
    max_year: Optional[int] = None,
    min_price: Optional[float] = None,
    max_price: Optional[float] = None,
    max_mileage: Optional[int] = None,
    color: Optional[str] = None
) -> List[Dict[str, Any]]:
    async with httpx.AsyncClient() as client:
        params = {
            "skip": skip,
            "limit": limit
        }
        if vehicle_type:
            params["vehicle_type"] = vehicle_type
        if make:
            params["make"] = make
        if model:
            params["model"] = model
        if min_year:
            params["min_year"] = min_year
        if max_year:
            params["max_year"] = max_year
        if min_price:
            params["min_price"] = min_price
        if max_price:
            params["max_price"] = max_price
        if max_mileage:
            params["max_mileage"] = max_mileage
        if color:
            params["color"] = color
        
        response = await client.get(f"{AUTOMOTIVE_SERVICE_URL}/listings", params=params)
        if response.status_code == 200:
            return response.json()
        return []

@app.get("/listings")
async def get_all_listings(
    skip: int = 0,
    limit: int = 100,
    listing_type: Optional[str] = Query(None, description="Filter by listing type: real_estate or automotive"),
    min_price: Optional[float] = None,
    max_price: Optional[float] = None,
    city: Optional[str] = None,
    state: Optional[str] = None,
    search: Optional[str] = None
):
    # Check cache first
    cache_key = f"marketplace_listings:{skip}:{limit}:{listing_type}:{min_price}:{max_price}:{city}:{state}:{search}"
    cached_result = redis_client.get(cache_key)
    
    if cached_result:
        return json.loads(cached_result)
    
    all_listings = []
    
    if not listing_type or listing_type == "real_estate":
        real_estate_listings = await fetch_real_estate_listings(
            skip=skip,
            limit=limit,
            min_price=min_price,
            max_price=max_price,
            city=city,
            state=state
        )
        for listing in real_estate_listings:
            listing["listing_type"] = "real_estate"
            all_listings.append(listing)
    
    if not listing_type or listing_type == "automotive":
        automotive_listings = await fetch_automotive_listings(
            skip=skip,
            limit=limit,
            min_price=min_price,
            max_price=max_price
        )
        for listing in automotive_listings:
            listing["listing_type"] = "automotive"
            all_listings.append(listing)
    
    # Sort by price if no search query
    if not search:
        all_listings.sort(key=lambda x: x.get("price", 0))
    
    # Apply search filter if provided
    if search:
        search_lower = search.lower()
        all_listings = [
            listing for listing in all_listings
            if (search_lower in listing.get("title", "").lower() or
                search_lower in listing.get("description", "").lower() or
                search_lower in listing.get("make", "").lower() or
                search_lower in listing.get("model", "").lower() or
                search_lower in listing.get("city", "").lower())
        ]
    
    # Cache the result for 2 minutes
    redis_client.setex(cache_key, 120, json.dumps(all_listings, default=str))
    
    return all_listings

@app.get("/listings/real-estate")
async def get_real_estate_listings(
    skip: int = 0,
    limit: int = 100,
    property_type: Optional[str] = None,
    min_price: Optional[float] = None,
    max_price: Optional[float] = None,
    city: Optional[str] = None,
    state: Optional[str] = None,
    bedrooms: Optional[int] = None,
    bathrooms: Optional[int] = None
):
    listings = await fetch_real_estate_listings(
        skip=skip,
        limit=limit,
        property_type=property_type,
        min_price=min_price,
        max_price=max_price,
        city=city,
        state=state,
        bedrooms=bedrooms,
        bathrooms=bathrooms
    )
    
    for listing in listings:
        listing["listing_type"] = "real_estate"
    
    return listings

@app.get("/listings/automotive")
async def get_automotive_listings(
    skip: int = 0,
    limit: int = 100,
    vehicle_type: Optional[str] = None,
    make: Optional[str] = None,
    model: Optional[str] = None,
    min_year: Optional[int] = None,
    max_year: Optional[int] = None,
    min_price: Optional[float] = None,
    max_price: Optional[float] = None,
    max_mileage: Optional[int] = None,
    color: Optional[str] = None
):
    listings = await fetch_automotive_listings(
        skip=skip,
        limit=limit,
        vehicle_type=vehicle_type,
        make=make,
        model=model,
        min_year=min_year,
        max_year=max_year,
        min_price=min_price,
        max_price=max_price,
        max_mileage=max_mileage,
        color=color
    )
    
    for listing in listings:
        listing["listing_type"] = "automotive"
    
    return listings

@app.get("/listings/{listing_type}/{listing_id}")
async def get_listing_details(
    listing_type: str,
    listing_id: int
):
    if listing_type == "real_estate":
        async with httpx.AsyncClient() as client:
            response = await client.get(f"{REAL_ESTATE_SERVICE_URL}/listings/{listing_id}")
            if response.status_code == 200:
                listing = response.json()
                listing["listing_type"] = "real_estate"
                return listing
            else:
                raise HTTPException(status_code=404, detail="Real estate listing not found")
    
    elif listing_type == "automotive":
        async with httpx.AsyncClient() as client:
            response = await client.get(f"{AUTOMOTIVE_SERVICE_URL}/listings/{listing_id}")
            if response.status_code == 200:
                listing = response.json()
                listing["listing_type"] = "automotive"
                return listing
            else:
                raise HTTPException(status_code=404, detail="Automotive listing not found")
    
    else:
        raise HTTPException(status_code=400, detail="Invalid listing type")

@app.get("/search")
async def search_listings(
    q: str = Query(..., description="Search query"),
    skip: int = 0,
    limit: int = 100,
    listing_type: Optional[str] = None
):
    # Check cache first
    cache_key = f"marketplace_search:{q}:{skip}:{limit}:{listing_type}"
    cached_result = redis_client.get(cache_key)
    
    if cached_result:
        return json.loads(cached_result)
    
    all_results = []
    
    if not listing_type or listing_type == "real_estate":
        async with httpx.AsyncClient() as client:
            response = await client.get(f"{REAL_ESTATE_SERVICE_URL}/search", params={"q": q, "skip": skip, "limit": limit})
            if response.status_code == 200:
                real_estate_results = response.json()
                for listing in real_estate_results:
                    listing["listing_type"] = "real_estate"
                    all_results.append(listing)
    
    if not listing_type or listing_type == "automotive":
        async with httpx.AsyncClient() as client:
            response = await client.get(f"{AUTOMOTIVE_SERVICE_URL}/search", params={"q": q, "skip": skip, "limit": limit})
            if response.status_code == 200:
                automotive_results = response.json()
                for listing in automotive_results:
                    listing["listing_type"] = "automotive"
                    all_results.append(listing)
    
    # Cache the result for 1 minute
    redis_client.setex(cache_key, 60, json.dumps(all_results, default=str))
    
    return all_results

@app.get("/stats")
async def get_marketplace_stats():
    # Check cache first
    cached_result = redis_client.get("marketplace_stats")
    
    if cached_result:
        return json.loads(cached_result)
    
    stats = {
        "real_estate": {"total": 0, "active": 0},
        "automotive": {"total": 0, "active": 0}
    }
    
    # Get real estate stats
    async with httpx.AsyncClient() as client:
        response = await client.get(f"{REAL_ESTATE_SERVICE_URL}/listings", params={"skip": 0, "limit": 1})
        if response.status_code == 200:
            # This is a simplified approach - in production you'd want a dedicated stats endpoint
            stats["real_estate"]["total"] = len(response.json())
            stats["real_estate"]["active"] = len([l for l in response.json() if l.get("status") == "active"])
    
    # Get automotive stats
    async with httpx.AsyncClient() as client:
        response = await client.get(f"{AUTOMOTIVE_SERVICE_URL}/listings", params={"skip": 0, "limit": 1})
        if response.status_code == 200:
            stats["automotive"]["total"] = len(response.json())
            stats["automotive"]["active"] = len([l for l in response.json() if l.get("status") == "active"])
    
    # Cache for 5 minutes
    redis_client.setex("marketplace_stats", 300, json.dumps(stats))
    
    return stats

@app.get("/health")
def health_check():
    return {"status": "healthy", "service": "marketplace-service"}
